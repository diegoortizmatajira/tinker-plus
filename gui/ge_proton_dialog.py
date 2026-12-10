"""Modal dialog to install and remove GE-Proton versions."""

import logging
import tkinter
from pathlib import Path
from tkinter import ttk as tk_ttk

import ttkbootstrap as ttk
from ttkbootstrap.style import DANGER, INFO, SUCCESS, STRIPED

from core import ge_proton_installer as installer
from gui.ge_proton_worker import GeProtonWorker

POLL_INTERVAL_MS = 100


def format_progress(done: int, total: int | None) -> tuple[float, str]:
    """Returns (percentage, label) for a download progress report."""
    done_mb = done / (1024 * 1024)
    if not total:
        return 0.0, f"Downloaded {done_mb:.1f} MB"
    total_mb = total / (1024 * 1024)
    return done * 100 / total, f"{done_mb:.1f} / {total_mb:.1f} MB"


class GeProtonDialog:  # pylint: disable=too-many-instance-attributes,too-few-public-methods
    """Lists GE-Proton releases and lets the user install or remove them.

    The dialog is modal: `show()` returns once it is closed. Network and disk
    work happens in a `GeProtonWorker` thread; this class only touches Tk.
    """

    def __init__(self, install_dir: Path, logger: logging.Logger):
        self.install_dir: Path = install_dir
        self.worker: GeProtonWorker = GeProtonWorker(install_dir, logger)
        self.releases: dict[str, installer.GeProtonRelease] = {}
        self.window = ttk.Toplevel(title="Manage GE-Proton")
        self.window.geometry("520x460")
        _ = self.window.protocol("WM_DELETE_WINDOW", self.__on_close)

        ttk.Label(
            self.window, text=f"Install folder: {install_dir}", wraplength=490
        ).pack(anchor="w", padx=10, pady=(10, 0))
        list_frame = ttk.Frame(self.window)
        list_frame.pack(fill="both", expand=True, padx=10, pady=10)
        self.tree = tk_ttk.Treeview(
            list_frame, columns=("status",), selectmode="browse", height=10
        )
        self.tree.heading("#0", text="Version")
        self.tree.heading("status", text="Status")
        self.tree.column("status", width=100, anchor="center", stretch=False)
        scrollbar = ttk.Scrollbar(list_frame, command=self.tree.yview)  # pyright: ignore
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.status = tkinter.StringVar(value="Loading releases...")
        ttk.Label(self.window, textvariable=self.status, wraplength=490).pack(
            anchor="w", padx=10
        )
        self.progress = ttk.Progressbar(
            self.window, mode="determinate", maximum=100, bootstyle=(INFO, STRIPED)
        )
        self.progress.pack(fill="x", padx=10, pady=5)

        buttons = ttk.Frame(self.window)
        buttons.pack(fill="x", padx=10, pady=10)
        self.install_button = ttk.Button(
            buttons, text="Install", command=self.__on_install, bootstyle=SUCCESS
        )
        self.install_button.pack(side="left", padx=5)
        self.remove_button = ttk.Button(
            buttons, text="Remove", command=self.__on_remove, bootstyle=DANGER
        )
        self.remove_button.pack(side="left", padx=5)
        self.close_button = ttk.Button(buttons, text="Close", command=self.__on_close)
        self.close_button.pack(side="right", padx=5)

        self.worker.load_releases()
        _ = self.window.after(POLL_INTERVAL_MS, self.__poll)

    def show(self) -> None:
        """Shows the dialog and blocks until it is closed."""
        self.window.transient(self.window.master)  # pyright: ignore
        self.window.grab_set()
        self.window.wait_window()

    def __selected(self) -> str | None:
        selection = self.tree.selection()
        return selection[0] if selection else None

    def __set_busy(self, busy: bool) -> None:
        state = "disabled" if busy else "normal"
        for button in (self.install_button, self.remove_button, self.close_button):
            button.configure(state=state)

    def __on_install(self) -> None:
        tag = self.__selected()
        release = self.releases.get(tag) if tag else None
        if not release:
            self.status.set("Select a release to install.")
            return
        if tag in installer.list_installed(self.install_dir):
            self.status.set(f"{tag} is already installed.")
            return
        self.progress["value"] = 0
        self.status.set(f"Downloading {tag}...")
        self.__set_busy(True)
        self.worker.install(release)

    def __on_remove(self) -> None:
        tag = self.__selected()
        if not tag or tag not in installer.list_installed(self.install_dir):
            self.status.set("Select an installed version to remove.")
            return
        self.status.set(f"Removing {tag}...")
        self.__set_busy(True)
        self.worker.remove(tag)

    def __on_close(self) -> None:
        if not self.worker.busy:
            self.window.destroy()

    def __refresh_tree(self) -> None:
        installed = set(installer.list_installed(self.install_dir))
        selected = self.__selected()
        self.tree.delete(*self.tree.get_children())
        tags = list(self.releases) + sorted(installed - set(self.releases))
        for tag in tags:
            _ = self.tree.insert(
                "", "end", iid=tag, text=tag,
                values=("installed" if tag in installed else "",),
            )
        if selected and self.tree.exists(selected):
            self.tree.selection_set(selected)

    def __poll(self) -> None:
        while not self.worker.events.empty():
            event = self.worker.events.get_nowait()
            match event.kind:
                case "releases":
                    self.releases = {
                        r.tag: r
                        for r in event.payload  # pyright: ignore
                    }
                    self.status.set("Select a version and press Install.")
                    self.__refresh_tree()
                case "progress":
                    done, total = event.payload  # pyright: ignore
                    value, label = format_progress(done, total)
                    self.progress["value"] = value
                    self.status.set(f"Downloading... {label}")
                case "done":
                    self.progress["value"] = 0
                    self.status.set(str(event.payload))
                    self.__refresh_tree()
                    self.__set_busy(False)
                case "error":
                    self.progress["value"] = 0
                    self.status.set(f"Error: {event.payload}")
                    self.__refresh_tree()
                    self.__set_busy(False)
        try:
            if self.window.winfo_exists():
                _ = self.window.after(POLL_INTERVAL_MS, self.__poll)
        except tkinter.TclError:
            pass


def open_ge_proton_dialog(install_dir: Path, logger: logging.Logger) -> None:
    """Opens the dialog, creating a temporary root window if none exists."""
    if tkinter._default_root is None:  # pylint: disable=protected-access
        root = ttk.Window(themename="superhero")
        root.withdraw()
        try:
            GeProtonDialog(install_dir, logger).show()
        finally:
            root.destroy()
    else:
        GeProtonDialog(install_dir, logger).show()
