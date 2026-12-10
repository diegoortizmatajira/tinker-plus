"""Background worker that runs GE-Proton operations away from the Tk thread."""

import logging
import queue
import threading
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from core import ge_proton_installer as installer
from repositories.compat_tool_info_repository import CompatToolInfoRepository
from model import CompatToolInfo


@dataclass(frozen=True)
class WorkerEvent:
    """A message sent from the worker thread to the GUI.

    kind is one of: "releases", "progress", "done", "error".
    """

    kind: str
    payload: object = None


class GeProtonWorker:
    """Runs list/install/remove in a thread and reports through a queue.

    The GUI polls `events` (a thread-safe queue) from the Tk thread, so no Tk
    call is ever made from the worker thread.
    """

    def __init__(self, install_dir: Path, logger: logging.Logger):
        self.install_dir: Path = install_dir
        self.logger: logging.Logger = logger
        self.events: queue.Queue[WorkerEvent] = queue.Queue()
        self.busy: bool = False

    def _run(self, job: Callable[[], None]) -> None:
        if self.busy:
            return
        self.busy = True

        def target() -> None:
            try:
                job()
            except installer.GeProtonInstallError as error:
                self.events.put(WorkerEvent("error", str(error)))
            except Exception as error:  # pylint: disable=broad-exception-caught
                self.logger.exception("Unexpected GE-Proton error")
                self.events.put(WorkerEvent("error", f"Unexpected error: {error}"))
            finally:
                self.busy = False

        threading.Thread(target=target, daemon=True).start()

    def load_releases(self) -> None:
        """Fetches the release list; emits a "releases" event."""

        def job() -> None:
            releases = installer.fetch_releases()
            self.events.put(WorkerEvent("releases", releases))

        self._run(job)

    def install(self, release: installer.GeProtonRelease) -> None:
        """Installs a release; emits "progress" events and then "done"."""

        def progress(done: int, total: int | None) -> None:
            self.events.put(WorkerEvent("progress", (done, total)))

        def job() -> None:
            target = installer.install(
                release, self.install_dir, self.logger, progress=progress
            )
            CompatToolInfoRepository.put_in_cache(
                CompatToolInfo(release.tag, target.parent.as_posix()), self.logger
            )
            self.events.put(WorkerEvent("done", f"Installed {release.tag}"))

        self._run(job)

    def remove(self, tag: str) -> None:
        """Removes an installed version; emits "done"."""

        def job() -> None:
            installer.remove(tag, self.install_dir, self.logger)
            cache = CompatToolInfoRepository.get_cache(self.logger)
            if cache.pop(tag, None) is not None:
                CompatToolInfoRepository.save_cache(cache, self.logger, False)
            self.events.put(WorkerEvent("done", f"Removed {tag}"))

        self._run(job)
