"""Unit tests for the Proton version gating of options."""
# pylint: disable=missing-function-docstring,missing-class-docstring

import unittest

from features.proton_selection import (
    ProtonSelection,
    VersionRange,
    find_unsupported_options,
)
from model import RuntimeConfiguration


class TestVersionRange(unittest.TestCase):
    def test_contains(self):
        self.assertTrue(VersionRange(minimum=10).contains(10))
        self.assertFalse(VersionRange(minimum=10).contains(9))
        self.assertTrue(VersionRange(maximum=8).contains(8))
        self.assertFalse(VersionRange(maximum=8).contains(9))

    def test_describe(self):
        self.assertEqual(VersionRange(minimum=11).describe(), "Proton 11 or later")
        self.assertEqual(VersionRange(maximum=8).describe(), "Proton 8 or earlier")
        self.assertEqual(VersionRange(9, 10).describe(), "Proton 9 to 10")


class TestFindUnsupportedOptions(unittest.TestCase):
    def test_only_enabled_options_are_reported(self):
        configuration = {"PROTON_NO_NTSYNC": True, "PROTON_NO_ESYNC": False}
        found = [name for name, _ in find_unsupported_options(configuration, 10)]
        self.assertEqual(found, ["PROTON_NO_NTSYNC"])

    def test_obsolete_esync_reported_on_proton_11(self):
        found = [
            name
            for name, _ in find_unsupported_options({"PROTON_NO_ESYNC": True}, 11)
        ]
        self.assertEqual(found, ["PROTON_NO_ESYNC"])

    def test_nvapi_options_follow_their_version_ranges(self):
        configuration = {"PROTON_ENABLE_NVAPI": True, "PROTON_DISABLE_NVAPI": True}
        self.assertEqual(
            [n for n, _ in find_unsupported_options(configuration, 10)],
            ["PROTON_ENABLE_NVAPI"],
        )
        self.assertEqual(
            [n for n, _ in find_unsupported_options(configuration, 8)],
            ["PROTON_DISABLE_NVAPI"],
        )

    def test_nothing_reported_when_all_supported(self):
        configuration = {"PROTON_ENABLE_WAYLAND": True, "PROTON_NO_NTSYNC": True}
        self.assertEqual(find_unsupported_options(configuration, 11), [])


class TestWarnUnsupportedOptions(unittest.TestCase):
    def setUp(self):
        self.feature = ProtonSelection()
        self.runtime = RuntimeConfiguration.empty()

    def _warn(self, configuration):
        # pylint: disable=protected-access
        self.feature._ProtonSelection__warn_unsupported_options(
            configuration, self.runtime
        )

    def test_logs_warning_for_unsupported_option(self):
        self.runtime.steam_compatibility_tool = "GE-Proton9-27"
        with self.assertLogs(self.feature.logger, level="WARNING") as logs:
            self._warn({"PROTON_ENABLE_WAYLAND": True})
        self.assertIn("PROTON_ENABLE_WAYLAND", logs.output[0])
        self.assertIn("Proton 10 or later", logs.output[0])

    def test_no_warning_when_version_unknown(self):
        self.runtime.steam_compatibility_tool = "Proton - Experimental"
        self.runtime.steam_compatibility_tools_path = None
        with self.assertNoLogs(self.feature.logger, level="WARNING"):
            self._warn({"PROTON_ENABLE_WAYLAND": True})

    def test_no_warning_when_supported(self):
        self.runtime.steam_compatibility_tool = "GE-Proton11-17"
        with self.assertNoLogs(self.feature.logger, level="WARNING"):
            self._warn({"PROTON_ENABLE_WAYLAND": True, "PROTON_NO_NTSYNC": True})


if __name__ == "__main__":
    unittest.main()
