"""Module for managing compatibility tool information."""

import os
import re
from dataclasses import dataclass


@dataclass
class CompatToolInfo:
    """
    Represents compatibility tool (Proton/GE-Proton) information.

    Caching of instances of this class is handled separately by
    `repositories.CompatToolInfoRepository`.

    Attributes:
        name (str): The name of the compatibility tool.
        dir (str): The directory where the compatibility tool is located.
    """

    name: str
    dir: str

    @staticmethod
    def empty() -> "CompatToolInfo":
        """
        Create and return an empty CompatToolInfo object.

        This static method creates a CompatToolInfo object with default values.
        It is primarily used as a placeholder or default value.

        Returns:
            CompatToolInfo: An instance of CompatToolInfo with "unknown" as the name
            and "." as the directory.
        """
        return CompatToolInfo(name="unknown", dir=".")


_PROTON_MAJOR_VERSION_PATTERN = re.compile(r"proton[ _-]*(\d+)", re.IGNORECASE)


def parse_proton_major_version(text: str | None) -> int | None:
    """
    Extracts the Proton major version from a compatibility tool name or from the
    contents of its `version` file.

    Handles names such as "GE-Proton10-25", "UMU-Proton-9.0-4e", "Proton 10.0" and
    "proton_9". Returns None when no version can be told (e.g. "Proton -
    Experimental" or "Proton-GE Latest").
    """
    if not text:
        return None
    match = _PROTON_MAJOR_VERSION_PATTERN.search(text)
    return int(match.group(1)) if match else None


def get_proton_major_version(
    name: str | None, tool_dir: str | None = None
) -> int | None:
    """
    Resolves the Proton major version of a compatibility tool.

    The tool name is tried first. If it carries no version (e.g. "Proton-GE
    Latest"), the `version` file in the tool directory is read as a fallback; its
    content looks like "1769265517 GE-Proton10-29-1-g43b24f58".
    """
    version = parse_proton_major_version(name)
    if version is not None or not tool_dir:
        return version
    try:
        with open(os.path.join(tool_dir, "version"), encoding="utf-8") as file:
            return parse_proton_major_version(file.read())
    except OSError:
        return None
