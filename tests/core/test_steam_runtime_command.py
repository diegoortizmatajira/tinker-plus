"""Tests for resolving the Steam Linux Runtime required by a compatibility tool."""

import logging
import re
import tempfile
import unittest
from pathlib import Path

from core.steam.steam_parser import REGEX_SNIPER
from core.steam.steam_util import SteamUtil
from model import RuntimeConfiguration


class TestSteamRuntimeCommand(unittest.TestCase):
    """Runtime lookup via toolmanifest.vdf and appmanifest files."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.logger = logging.getLogger("test")
        self.cfg = RuntimeConfiguration.empty()
        self.cfg.steam_environment_data.steam_base_folder = self.base.as_posix()
        self.cfg.steam_compatibility_tools_path = (
            self.base / "compatibilitytools.d"
        ).as_posix()
        self.cfg.steam_compatibility_tool = "GE-Proton11-17"

    def _write(self, appid: str, installdir: str):
        tool = self.base / "compatibilitytools.d" / "GE-Proton11-17"
        tool.mkdir(parents=True)
        (tool / "toolmanifest.vdf").write_text(
            f'"manifest"\n{{\n "require_tool_appid" "{appid}"\n}}\n'
        )
        apps = self.base / "steamapps"
        apps.mkdir()
        (apps / f"appmanifest_{appid}.acf").write_text(
            f'"AppState"\n{{\n\t"installdir"\t\t"{installdir}"\n}}\n'
        )

    def test_resolves_runtime_from_manifests(self):
        self._write("4183110", "SteamLinuxRuntime_4")
        self.assertEqual(
            SteamUtil.get_runtime_command(self.cfg, self.logger),
            f"{self.base}/steamapps/common/SteamLinuxRuntime_4/_v2-entry-point "
            "--verb=waitforexitandrun",
        )

    def test_returns_none_without_manifest(self):
        self.assertIsNone(SteamUtil.get_runtime_command(self.cfg, self.logger))

    def test_returns_none_without_selected_tool(self):
        self.cfg.steam_compatibility_tool = None
        self.assertIsNone(SteamUtil.get_runtime_command(self.cfg, self.logger))

    def test_parser_regex_matches_any_runtime(self):
        for name in ("sniper", "4", "soldier"):
            cmd = f"/s/steamapps/common/SteamLinuxRuntime_{name}/_v2-entry-point --verb=waitforexitandrun -- x"
            match = re.search(REGEX_SNIPER, cmd)
            self.assertIsNotNone(match, name)
            self.assertIn(f"SteamLinuxRuntime_{name}", match.group("sniper"))  # pyright: ignore


if __name__ == "__main__":
    unittest.main()
