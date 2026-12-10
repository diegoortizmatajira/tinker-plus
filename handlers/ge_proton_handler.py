"""Module for handling the 'ge-proton' command."""

import argparse
import logging
from pathlib import Path
from typing import Any, override

from core import ge_proton_installer as installer
from core.steam.defaults import (
    DEFAULT_STEAM_COMPATIBILITY_TOOLS_FOLDER,
    DEFAULT_STEAM_FOLDER,
)
from handlers.base_handler import BaseHandler
from model import CompatToolInfo
from repositories.compat_tool_info_repository import CompatToolInfoRepository

GE_PROTON_COMMAND = "ge-proton"


class GeProtonHandler(BaseHandler):
    """Handles the 'ge-proton' command to list, install and remove GE-Proton."""

    def __init__(
        self,
        subparser: Any,  # pyright: ignore[reportExplicitAny, reportAny]
        handlers: dict[str, BaseHandler],
    ) -> None:
        handlers[GE_PROTON_COMMAND] = self
        parser: argparse.ArgumentParser = subparser.add_parser(  # pyright: ignore
            GE_PROTON_COMMAND, help="Manage GE-Proton versions"
        )
        _ = parser.add_argument(
            "--dir",
            default=DEFAULT_STEAM_COMPATIBILITY_TOOLS_FOLDER.format(
                DEFAULT_STEAM_FOLDER
            ),
            help="Folder for GE-Proton versions (default: Steam compatibilitytools.d)",
        )
        _ = parser.add_argument(
            "--dry", action="store_true", help="Do not change anything"
        )
        actions = parser.add_subparsers(dest="ge_action", required=True)
        _ = actions.add_parser("list", help="List available and installed versions")
        install_parser = actions.add_parser("install", help="Install a version")
        _ = install_parser.add_argument(
            "tag", nargs="?", help="Release tag, e.g. GE-Proton10-1 (default: latest)"
        )
        remove_parser = actions.add_parser("remove", help="Remove an installed version")
        _ = remove_parser.add_argument("tag", help="Installed version to remove")

    @override
    def handle(self, args: Any, logger: logging.Logger):  # pyright: ignore
        install_dir = Path(args.dir).expanduser()
        dry_run = bool(args.dry)
        tag = getattr(args, "tag", None)
        try:
            match args.ge_action:
                case "list":
                    self._list(install_dir)
                case "install":
                    self._install(tag, install_dir, logger, dry_run)
                case "remove":
                    installer.remove(tag, install_dir, logger, dry_run)
                    cache = CompatToolInfoRepository.get_cache(logger, dry_run)
                    if cache.pop(tag, None) is not None:
                        CompatToolInfoRepository.save_cache(cache, logger, dry_run)
        except installer.GeProtonInstallError as error:
            logger.error("%s", error)
            print(f"Error: {error}")

    @staticmethod
    def _list(install_dir: Path) -> None:
        installed = set(installer.list_installed(install_dir))
        print("GE-Proton releases (* = installed):\n")
        releases = installer.fetch_releases()
        for release in releases:
            marker = "*" if release.tag in installed else " "
            print(f"  {marker} {release.tag}")
        local_only = installed - {r.tag for r in releases}
        for tag in sorted(local_only):
            print(f"  * {tag}")

    @staticmethod
    def _install(
        tag: str | None, install_dir: Path, logger: logging.Logger, dry_run: bool
    ) -> None:
        release = installer.find_release(tag)
        target = installer.install(release, install_dir, logger, dry_run)
        if not dry_run:
            CompatToolInfoRepository.put_in_cache(
                CompatToolInfo(release.tag, target.parent.as_posix()), logger
            )
        print(f"{'Would install' if dry_run else 'Installed'} {release.tag}")
