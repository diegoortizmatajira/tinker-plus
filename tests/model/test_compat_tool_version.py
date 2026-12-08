"""Unit tests for the Proton version parsing helpers."""
# pylint: disable=missing-function-docstring,missing-class-docstring

import tempfile
import unittest
from pathlib import Path

from model import get_proton_major_version, parse_proton_major_version


class TestParseProtonMajorVersion(unittest.TestCase):
    def test_known_name_formats(self):
        cases = {
            "GE-Proton10-25": 10,
            "GE-Proton11-17-x86_64": 11,
            "UMU-Proton-9.0-4e": 9,
            "ULWGL-Proton-8.0-5-3": 8,
            "Proton 10.0": 10,
            "Proton 9.0 (Beta)": 9,
            "proton_9": 9,
            "1769265517 GE-Proton10-29-1-g43b24f58": 10,
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(parse_proton_major_version(text), expected)

    def test_names_without_version(self):
        for text in [
            None,
            "",
            "Proton - Experimental",
            "Proton Hotfix",
            "Proton-GE Latest",
            "proton_experimental",
            "SteamTinkerLaunch",
        ]:
            with self.subTest(text=text):
                self.assertIsNone(parse_proton_major_version(text))


class TestGetProtonMajorVersion(unittest.TestCase):
    def test_name_wins_over_version_file(self):
        with tempfile.TemporaryDirectory() as tool_dir:
            Path(tool_dir, "version").write_text("1 GE-Proton9-1", encoding="utf-8")
            self.assertEqual(get_proton_major_version("GE-Proton10-25", tool_dir), 10)

    def test_falls_back_to_version_file(self):
        with tempfile.TemporaryDirectory() as tool_dir:
            Path(tool_dir, "version").write_text(
                "1769265517 GE-Proton10-29-1-g43b24f58\n", encoding="utf-8"
            )
            self.assertEqual(get_proton_major_version("Proton-GE Latest", tool_dir), 10)

    def test_unknown_when_no_name_version_and_no_file(self):
        with tempfile.TemporaryDirectory() as tool_dir:
            self.assertIsNone(get_proton_major_version("Proton-GE Latest", tool_dir))
        self.assertIsNone(get_proton_major_version("Proton-GE Latest", None))
