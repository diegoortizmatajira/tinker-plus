"""Module providing options that are specific to GE-Proton builds.

These are environment variables documented in the GE-Proton README or release
notes. Valve's Proton ignores them, so they are harmless when another
compatibility tool is selected.
"""

from core import FeatureProvider
from model import ConfigurationProperty, ListItem


def _flag(
    name: str, display_name: str, description: str
) -> ConfigurationProperty[bool]:
    """Creates a boolean option that is exported as the environment variable
    with the same name."""
    return ConfigurationProperty(
        bool,
        name,
        display_name,
        description,
        generated_environment_variable=name,
    )


PROTON_NO_D3D9_PROPERTY = _flag(
    "PROTON_NO_D3D9",
    "PROTON_NO_D3D9 (GE-Proton)",
    "Disable the D3D9 implementation",
)
PROTON_NO_D3D12_PROPERTY = _flag(
    "PROTON_NO_D3D12",
    "PROTON_NO_D3D12 (GE-Proton)",
    "Disable the D3D12 implementation",
)
PROTON_NO_D8VK_PROPERTY = _flag(
    "PROTON_NO_D8VK",
    "PROTON_NO_D8VK (GE-Proton 11-14 or later)",
    "Use wined3d instead of d8vk for Direct3D 8 games (d8vk is the default)",
)
PROTON_NO_D7VK_PROPERTY = _flag(
    "PROTON_NO_D7VK",
    "PROTON_NO_D7VK (GE-Proton 11-14 or later)",
    "Use Wine's ddraw instead of D7VK for 32-bit Direct3D 7/6/5/3 games"
    + " (D7VK is the default)",
)
PROTON_NO_WRITE_WATCH_PROPERTY = _flag(
    "PROTON_NO_WRITE_WATCH",
    "PROTON_NO_WRITE_WATCH (GE-Proton)",
    "Disable ntdll memory write watches",
)
WINE_DISABLE_EXE_ASLR_PROPERTY = _flag(
    "WINE_DISABLE_EXE_ASLR",
    "WINE_DISABLE_EXE_ASLR (GE-Proton)",
    "Disable address space layout randomization for executable images only",
)
PROTON_ENABLE_WINEBTH_PROPERTY = _flag(
    "PROTON_ENABLE_WINEBTH",
    "PROTON_ENABLE_WINEBTH (GE-Proton 11-8 or later)",
    "Enable Bluetooth LE support (requires BlueZ)",
)
PROTON_FORCE_HDR_PROPERTY = _flag(
    "PROTON_FORCE_HDR",
    "PROTON_FORCE_HDR (GE-Proton)",
    "Report HDR support on every output of the Wine Wayland driver",
)
DXVK_NO_HDR_PROPERTY = _flag(
    "DXVK_NO_HDR",
    "DXVK_NO_HDR (GE-Proton 11-9 or later)",
    "Disable HDR reporting",
)
PROTON_SONY_DUALSENSE_AS_DUALSHOCK4_PROPERTY = _flag(
    "PROTON_SONY_DUALSENSE_AS_DUALSHOCK4",
    "PROTON_SONY_DUALSENSE_AS_DUALSHOCK4 (GE-Proton)",
    "Expose a DualSense controller as a DualShock 4 v2. Set it to False to"
    + " override a per-game default.",
)

PROTON_FSR4_UPGRADE_PROPERTY = ConfigurationProperty(
    str,
    "PROTON_FSR4_UPGRADE",
    "PROTON_FSR4_UPGRADE (GE-Proton 11-8 or later)",
    "Downloads and uses the FSR 4 DLL (amdxcffx64.dll). Use '1' for the"
    + " default version, a version such as '4.1.1', or an absolute path to a DLL.",
    generated_environment_variable="PROTON_FSR4_UPGRADE",
)
PROTON_DLSS_UPGRADE_PROPERTY = ConfigurationProperty(
    str,
    "PROTON_DLSS_UPGRADE",
    "PROTON_DLSS_UPGRADE (GE-Proton)",
    "Downloads newer nvngx_dlss DLLs. Use '1' for the default version or a"
    + " version such as '310.2'.",
    generated_environment_variable="PROTON_DLSS_UPGRADE",
)
WINE_FULLSCREEN_FSR_STRENGTH_PROPERTY = ConfigurationProperty(
    str,
    "WINE_FULLSCREEN_FSR_STRENGTH",
    "WINE_FULLSCREEN_FSR_STRENGTH (GE-Proton)",
    "Fullscreen FSR sharpening, from 0 (sharpest) to 5. GE-Proton defaults to 2.",
    generated_environment_variable="WINE_FULLSCREEN_FSR_STRENGTH",
    values_provider=lambda _runtime_configuration, _logger: [
        ListItem(str(level), str(level)) for level in range(6)
    ],
)
PROTON_PRELOAD_DLLS_PROPERTY = ConfigurationProperty(
    str,
    "PROTON_PRELOAD_DLLS",
    "PROTON_PRELOAD_DLLS (GE-Proton 11-15 or later)",
    "Loads the listed DLLs before the process starts, for mods. An 'app.exe='"
    + " prefix scopes an entry to one executable. Not for games with anti-cheat.",
    generated_environment_variable="PROTON_PRELOAD_DLLS",
)

GE_PROTON_PROPERTIES = [
    PROTON_NO_D3D9_PROPERTY,
    PROTON_NO_D3D12_PROPERTY,
    PROTON_NO_D8VK_PROPERTY,
    PROTON_NO_D7VK_PROPERTY,
    PROTON_NO_WRITE_WATCH_PROPERTY,
    WINE_DISABLE_EXE_ASLR_PROPERTY,
    PROTON_ENABLE_WINEBTH_PROPERTY,
    PROTON_FORCE_HDR_PROPERTY,
    DXVK_NO_HDR_PROPERTY,
    PROTON_SONY_DUALSENSE_AS_DUALSHOCK4_PROPERTY,
    PROTON_FSR4_UPGRADE_PROPERTY,
    PROTON_DLSS_UPGRADE_PROPERTY,
    WINE_FULLSCREEN_FSR_STRENGTH_PROPERTY,
    PROTON_PRELOAD_DLLS_PROPERTY,
]


class GeProtonOptions(FeatureProvider):
    """Exposes the GE-Proton specific options as configuration properties.

    The options are exported as environment variables by the generic property
    handling, so the feature has no lifecycle logic of its own.
    """

    def __init__(self):
        super().__init__(
            "GE-Proton Options",
            list(GE_PROTON_PROPERTIES),
            "Proton",
        )
