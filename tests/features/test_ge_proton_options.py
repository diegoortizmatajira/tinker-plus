"""Unit tests for the GE-Proton specific options."""
# pylint: disable=missing-function-docstring,missing-class-docstring

import unittest

from features.ge_proton_options import GE_PROTON_PROPERTIES, GeProtonOptions
from model import RuntimeConfiguration


class TestGeProtonOptions(unittest.TestCase):
    def test_property_names_are_unique(self):
        names = [prop.name for prop in GE_PROTON_PROPERTIES]
        self.assertEqual(len(names), len(set(names)))

    def test_every_property_exports_its_own_name_as_env_var(self):
        for prop in GE_PROTON_PROPERTIES:
            with self.subTest(name=prop.name):
                self.assertEqual(prop.generated_environment_variable, prop.name)

    def test_does_not_clash_with_options_of_other_features(self):
        # pylint: disable=import-outside-toplevel
        from features.proton_selection import ProtonSelection
        from features.wine_config import WineConfig

        existing = {
            prop.name
            for feature in (ProtonSelection(), WineConfig())
            for prop in feature.properties
        }
        clashes = existing & {prop.name for prop in GE_PROTON_PROPERTIES}
        self.assertEqual(clashes, set())

    def test_flag_is_exported_as_environment_variable(self):
        runtime = RuntimeConfiguration.empty()
        feature = GeProtonOptions()
        for prop in feature.properties:
            prop.translate_to_environment_variable(
                {"PROTON_NO_D7VK": True, "PROTON_FSR4_UPGRADE": "4.1.1"},
                runtime,
                feature.logger,
            )
        self.assertEqual(
            runtime.environment_variables,
            {"PROTON_NO_D7VK": "1", "PROTON_FSR4_UPGRADE": "4.1.1"},
        )


if __name__ == "__main__":
    unittest.main()
