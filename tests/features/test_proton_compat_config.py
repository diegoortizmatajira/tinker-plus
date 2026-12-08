"""Unit tests for the STEAM_COMPAT_CONFIG handling of ProtonSelection."""
# pylint: disable=missing-function-docstring

import os
import unittest
from unittest.mock import patch

from features.proton_selection import (
    ProtonSelection,
    build_compat_config_items,
    escape_compat_config_value,
    split_compat_config,
)
from model import RuntimeConfiguration


class TestCompatConfigHelpers(unittest.TestCase):
    """Tests for the pure STEAM_COMPAT_CONFIG helper functions."""

    def test_build_items_empty_configuration(self):
        self.assertEqual(build_compat_config_items({}), [])

    def test_build_items_flags_and_cmdline(self):
        items = build_compat_config_items(
            {
                "PROTON_VKD3D_FL12": True,
                "PROTON_VKD3D_BINDLESS_TB": False,
                "PROTON_NATIVE_VULKAN_LOADER": True,
                "PROTON_CMDLINE_APPEND": ["-windowed", "-res=1,2"],
            }
        )
        self.assertEqual(
            items,
            [
                "vkd3dfl12",
                "nativevulkanloader",
                "cmdlineappend:-windowed",
                "cmdlineappend:-res=1\\,2",
            ],
        )

    def test_escape_and_split_round_trip(self):
        value = escape_compat_config_value("a,b\\c")
        self.assertEqual(value, "a\\,b\\\\c")
        self.assertEqual(split_compat_config(f"x,cmdlineappend:{value},y"), [
            "x",
            "cmdlineappend:a\\,b\\\\c",
            "y",
        ])

    def test_split_ignores_empty_entries(self):
        self.assertEqual(split_compat_config(""), [])
        self.assertEqual(split_compat_config("a,,b,"), ["a", "b"])


class TestCompatConfigMerge(unittest.TestCase):
    """Tests for merging options into the existing STEAM_COMPAT_CONFIG."""

    def setUp(self):
        self.feature = ProtonSelection()
        self.runtime = RuntimeConfiguration.empty()

    def _apply(self, configuration):
        # pylint: disable=protected-access
        self.feature._ProtonSelection__apply_compat_config(configuration, self.runtime)

    def test_does_nothing_without_requested_options(self):
        with patch.dict(os.environ, {"STEAM_COMPAT_CONFIG": "noforcelgadd"}):
            self._apply({})
        self.assertIsNone(self.runtime.environment_variables)

    def test_sets_variable_when_steam_did_not(self):
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("STEAM_COMPAT_CONFIG", None)
            self._apply({"PROTON_VKD3D_FL12": True})
        self.assertEqual(
            (self.runtime.environment_variables or {})["STEAM_COMPAT_CONFIG"],
            "vkd3dfl12",
        )

    def test_keeps_steam_entries_and_avoids_duplicates(self):
        with patch.dict(
            os.environ, {"STEAM_COMPAT_CONFIG": "noforcelgadd,vkd3dfl12"}
        ):
            self._apply({"PROTON_VKD3D_FL12": True, "PROTON_NATIVE_VULKAN_LOADER": True})
        self.assertEqual(
            (self.runtime.environment_variables or {})["STEAM_COMPAT_CONFIG"],
            "noforcelgadd,vkd3dfl12,nativevulkanloader",
        )


if __name__ == "__main__":
    unittest.main()
