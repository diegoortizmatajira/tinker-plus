"""Applies the desktop's interface font to Tk's named fonts."""

import shutil
import subprocess
import tkinter.font as tkfont

from core import LogFactory

NAMED_FONTS = (
    "TkDefaultFont",
    "TkTextFont",
    "TkHeadingFont",
    "TkMenuFont",
)


def _run(*command: str) -> str:
    if not shutil.which(command[0]):
        return ""
    try:
        result = subprocess.run(
            command, capture_output=True, text=True, timeout=2, check=False
        )
    except (OSError, subprocess.SubprocessError):
        return ""
    return result.stdout.strip() if result.returncode == 0 else ""


def _read_gnome_font() -> tuple[str, int] | None:
    """GNOME/GTK format: 'Family Style 10' (style words are part of the string)."""
    value = _run("gsettings", "get", "org.gnome.desktop.interface", "font-name").strip(
        "'\""
    )
    words = value.split()
    if len(words) < 2 or not words[-1].replace(".", "", 1).isdigit():
        return None
    size = round(float(words[-1]))
    families = set(tkfont.families())
    name = words[:-1]
    # Drop trailing style words ("Medium", "Bold"...) until a real family matches.
    while name:
        candidate = " ".join(name)
        if candidate in families:
            return candidate, size
        name.pop()
    return None


def _read_kde_font() -> tuple[str, int] | None:
    """KDE format: 'Family,10,-1,5,50,0,0,0,0,0'."""
    for tool in ("kreadconfig6", "kreadconfig5"):
        value = _run(tool, "--group", "General", "--key", "font")
        parts = value.split(",")
        if len(parts) >= 2 and parts[1].isdigit() and parts[0] in tkfont.families():
            return parts[0], int(parts[1])
    return None


def apply_system_font() -> None:
    """Sets Tk's named fonts to the desktop font; leaves Tk defaults if unknown."""
    logger = LogFactory.singleton().get_logger("SystemFont")
    system_font = _read_gnome_font() or _read_kde_font()
    if not system_font:
        logger.debug("No desktop font found, keeping Tk defaults")
        return
    family, size = system_font
    logger.debug("Using system font %s %s", family, size)
    for name in NAMED_FONTS:
        _ = tkfont.nametofont(name).configure(family=family, size=size)
