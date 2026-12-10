"""
Module for selecting proton version.
"""

import logging
import os
from dataclasses import dataclass
from typing import override

from core import (
    FeatureAction,
    FeatureProvider,
    LogFactory,
    SteamUtil,
)
from model import (
    Command,
    ConfigurationProperty,
    ListItem,
    CommandCategory,
    get_proton_major_version,
    CommandWrapper,
    RuntimeConfiguration,
    ConfigurationDictionary,
)
from repositories import CompatToolInfoRepository


def get_proton_versions_list(
    _configuration: RuntimeConfiguration, logger: logging.Logger
) -> list[ListItem[str]]:
    """
    Retrieves a list of available proton versions from the specified
    steam compatibility tools path.
    """
    result = [
        ListItem(item.name, item.name)
        for item in CompatToolInfoRepository.get_cache(logger).values()
    ]
    result.sort(key=lambda x: x.name)
    return result


PROTON_VERSION_PROPERTY = ConfigurationProperty(
    str,
    "PROTON_VERSION",
    "Proton Version to use",
    "Defines which proton version to use.",
    values_provider=get_proton_versions_list,
)
PROTON_LOG_PROPERTY = ConfigurationProperty(
    bool,
    "PROTON_LOG",
    "Enable Proton Logs",
    "Enables proton logging when set to 'True'.",
    generated_environment_variable="PROTON_LOG",
)
PROTON_NO_D3D10_PROPERTY = ConfigurationProperty(
    bool,
    "PROTON_NO_D3D10",
    "PROTON_NO_D3D10",
    "Disable d3d10.dll and dxgi.dll, for D3D10 games which can fall back to and run"
    + " better with D3D9",
    generated_environment_variable="PROTON_NO_D3D10",
)
PROTON_NO_D3D11_PROPERTY = ConfigurationProperty(
    bool,
    "PROTON_NO_D3D11",
    "PROTON_NO_D3D11",
    "Disable d3d11.dll, for D3D11 games which can fall back to and run better with D3D9",
    generated_environment_variable="PROTON_NO_D3D11",
)
PROTON_NO_ESYNC_PROPERTY = ConfigurationProperty(
    bool,
    "PROTON_NO_ESYNC",
    "PROTON_NO_ESYNC (obsolete in Proton 11)",
    "Do not use eventfd-based in-process synchronization primitives."
    + " Obsolete in Proton 11.0; use PROTON_NO_NTSYNC / PROTON_NO_FSYNC instead.",
    generated_environment_variable="PROTON_NO_ESYNC",
)
PROTON_NO_FSYNC_PROPERTY = ConfigurationProperty(
    bool,
    "PROTON_NO_FSYNC",
    "PROTON_NO_FSYNC",
    "Do not use futex-based in-process synchronization primitives",
    generated_environment_variable="PROTON_NO_FSYNC",
)
PROTON_FORCE_LARGE_ADDRESS_AWARE_PROPERTY = ConfigurationProperty(
    bool,
    "PROTON_FORCE_LARGE_ADDRESS_AWARE",
    "PROTON_FORCE_LARGE_ADDRESS_AWARE",
    "Force Wine to enable the LARGE_ADDRESS_AWARE flag",
    generated_environment_variable="PROTON_FORCE_LARGE_ADDRESS_AWARE",
)
PROTON_USE_WINED3D_PROPERTY = ConfigurationProperty(
    bool,
    "PROTON_USE_WINED3D",
    "PROTON_USE_WINED3D",
    "Use OpenGL-based WineD3D instead of Vulkan-based DXVK for D3D11, D3D10 and D3D9",
    generated_environment_variable="PROTON_USE_WINED3D",
)
PROTON_DXVK_D3D8_PROPERTY = ConfigurationProperty(
    bool,
    "PROTON_DXVK_D3D8",
    "PROTON_DXVK_D3D8",
    "Enable DXVK's D3D8 support. Not needed in GE-Proton 11-14 or later, where"
    + " d8vk is the default (see PROTON_NO_D8VK to turn it off).",
    generated_environment_variable="PROTON_DXVK_D3D8",
)
PROTON_ENABLE_NVAPI_PROPERTY = ConfigurationProperty(
    bool,
    "PROTON_ENABLE_NVAPI",
    "PROTON_ENABLE_NVAPI (Proton 8 or earlier)",
    "Enables Proton support for Nvidia's NVAPI GPU and DLSS (in Proton 8 or earlier)",
    generated_environment_variable="PROTON_ENABLE_NVAPI",
)
PROTON_DISABLE_NVAPI_PROPERTY = ConfigurationProperty(
    bool,
    "PROTON_DISABLE_NVAPI",
    "PROTON_DISABLE_NVAPI (Proton 9 or later)",
    "Disable Proton support for Nvidia's NVAPI GPU and DLSS (in Proton 9 or later)",
    generated_environment_variable="PROTON_DISABLE_NVAPI",
)
PROTON_HIDE_NVIDIA_GPU_PROPERTY = ConfigurationProperty(
    bool,
    "PROTON_HIDE_NVIDIA_GPU",
    "PROTON_HIDE_NVIDIA_GPU",
    "Proton hide Nvidia GPU",
    generated_environment_variable="PROTON_HIDE_NVIDIA_GPU",
)

PROTON_DLSS_INDICATOR_PROPERTY = ConfigurationProperty(
    bool,
    "PROTON_DLSS_INDICATOR",
    "PROTON_DLSS_INDICATOR (Proton 10.26 or later)",
    "Enables an on-screen indicator when DLSS is active in Proton games.",
    generated_environment_variable="PROTON_DLSS_INDICATOR",
)
PROTON_FSR4_INDICATOR_PROPERTY = ConfigurationProperty(
    bool,
    "PROTON_FSR4_INDICATOR",
    "PROTON_FSR4_INDICATOR (Proton 10.26 or later)",
    "Enables an on-screen indicator when FSR 4 is active in Proton games.",
    generated_environment_variable="PROTON_FSR4_INDICATOR",
)
PROTON_ENABLE_WAYLAND_PROPERTY = ConfigurationProperty(
    bool,
    "PROTON_ENABLE_WAYLAND",
    "PROTON_ENABLE_WAYLAND (Proton 10.1 or later)",
    "Enable Wayland support in Proton",
    generated_environment_variable="PROTON_ENABLE_WAYLAND",
)
PROTON_ENABLE_HDR_PROPERTY = ConfigurationProperty(
    bool,
    "PROTON_ENABLE_HDR",
    "PROTON_ENABLE_HDR (Proton 10.1 or later)",
    "Enable HDR support in Proton. GE-Proton 11-9 or later no longer needs it;"
    + " see also PROTON_FORCE_HDR and DXVK_NO_HDR.",
    generated_environment_variable="PROTON_ENABLE_HDR",
)

PROTON_USE_WOW64_PROPERTY = ConfigurationProperty(
    bool,
    "PROTON_USE_WOW64",
    "PROTON_USE_WOW64 (32-bit Wine prefix) support",
    "Enable Proton WoW64 (32-bit Wine prefix) support",
    generated_environment_variable="PROTON_USE_WOW64",
)

PROTON_PREFER_SDL_PROPERTY = ConfigurationProperty(
    bool,
    "PROTON_PREFER_SDL",
    "PROTON_PREFER_SDL",
    "Expose SDL video driver along with Hidraw (Can fix input issues in some games)",
    generated_environment_variable="PROTON_PREFER_SDL",
)

PROTON_NO_NTSYNC_PROPERTY = ConfigurationProperty(
    bool,
    "PROTON_NO_NTSYNC",
    "PROTON_NO_NTSYNC (Proton 11 or later)",
    "Do not use ntsync-based in-process synchronization primitives (ntsync is"
    + " the default in Proton 11)",
    generated_environment_variable="PROTON_NO_NTSYNC",
)
PROTON_USE_XALIA_PROPERTY = ConfigurationProperty(
    bool,
    "PROTON_USE_XALIA",
    "PROTON_USE_XALIA",
    "Enable Xalia, a gamepad UI for some launchers. Leave unset for Proton's"
    + " dynamic default.",
    generated_environment_variable="PROTON_USE_XALIA",
)
PROTON_HEAP_DELAY_FREE_PROPERTY = ConfigurationProperty(
    bool,
    "PROTON_HEAP_DELAY_FREE",
    "PROTON_HEAP_DELAY_FREE",
    "Delay some memory frees to work around use-after-free bugs in games",
    generated_environment_variable="PROTON_HEAP_DELAY_FREE",
)
PROTON_SET_GAME_DRIVE_PROPERTY = ConfigurationProperty(
    bool,
    "PROTON_SET_GAME_DRIVE",
    "PROTON_SET_GAME_DRIVE",
    "Create an S: drive pointing to the game's Steam library",
    generated_environment_variable="PROTON_SET_GAME_DRIVE",
)
HOST_LC_ALL_PROPERTY = ConfigurationProperty(
    str,
    "HOST_LC_ALL",
    "HOST_LC_ALL",
    "Override the system locale for the game (e.g. 'ja_JP.UTF-8'). Use this"
    + " instead of LC_ALL.",
    generated_environment_variable="HOST_LC_ALL",
)
WINE_FULLSCREEN_INTEGER_SCALING_PROPERTY = ConfigurationProperty(
    bool,
    "WINE_FULLSCREEN_INTEGER_SCALING",
    "WINE_FULLSCREEN_INTEGER_SCALING",
    "Enable integer scaling mode in fullscreen (useful for pixel-art games)",
    generated_environment_variable="WINE_FULLSCREEN_INTEGER_SCALING",
)

PROTON_OLD_GL_STRING_PROPERTY = ConfigurationProperty(
    bool,
    "PROTON_OLD_GL_STRING",
    "PROTON_OLD_GL_STRING",
    "Limit the GL extension string length, needed by some old games",
    generated_environment_variable="PROTON_OLD_GL_STRING",
)

# Options that Proton reads from the comma-separated STEAM_COMPAT_CONFIG
# variable instead of from dedicated environment variables.
PROTON_VKD3D_FL12_PROPERTY = ConfigurationProperty(
    bool,
    "PROTON_VKD3D_FL12",
    "Force Direct3D 12 feature level 12 (vkd3dfl12)",
    "Forces the Direct3D 12 feature level to 12, for games that require it",
)
PROTON_VKD3D_BINDLESS_TB_PROPERTY = ConfigurationProperty(
    bool,
    "PROTON_VKD3D_BINDLESS_TB",
    "VKD3D force bindless texel buffer (vkd3dbindlesstb)",
    "Adds force_bindless_texel_buffer to VKD3D_CONFIG",
)
PROTON_NATIVE_VULKAN_LOADER_PROPERTY = ConfigurationProperty(
    bool,
    "PROTON_NATIVE_VULKAN_LOADER",
    "Use the game's Vulkan loader (nativevulkanloader)",
    "Uses the Vulkan loader bundled with the game. Breaks VR, but some games"
    + " need it.",
)
PROTON_CMDLINE_APPEND_PROPERTY = ConfigurationProperty(
    list,
    "PROTON_CMDLINE_APPEND",
    "Additional game command line arguments (cmdlineappend)",
    "A list of arguments Proton appends to the game command line, one per entry.",
)


def escape_compat_config_value(value: str) -> str:
    """Escapes backslashes and commas, as required inside STEAM_COMPAT_CONFIG."""
    return value.replace("\\", "\\\\").replace(",", "\\,")


def split_compat_config(value: str) -> list[str]:
    """Splits a STEAM_COMPAT_CONFIG string on unescaped commas."""
    items: list[str] = []
    current = ""
    escaped = False
    for char in value:
        if escaped:
            current += char
            escaped = False
        elif char == "\\":
            current += char
            escaped = True
        elif char == ",":
            items.append(current)
            current = ""
        else:
            current += char
    items.append(current)
    return [item for item in items if item]


def build_compat_config_items(configuration: ConfigurationDictionary) -> list[str]:
    """Builds the STEAM_COMPAT_CONFIG entries requested by the configuration."""
    items: list[str] = []
    if PROTON_VKD3D_FL12_PROPERTY.get(configuration):
        items.append("vkd3dfl12")
    if PROTON_VKD3D_BINDLESS_TB_PROPERTY.get(configuration):
        items.append("vkd3dbindlesstb")
    if PROTON_NATIVE_VULKAN_LOADER_PROPERTY.get(configuration):
        items.append("nativevulkanloader")
    for argument in PROTON_CMDLINE_APPEND_PROPERTY.get(configuration, []):
        items.append("cmdlineappend:" + escape_compat_config_value(str(argument)))
    return items


@dataclass(frozen=True)
class VersionRange:
    """Range of Proton major versions in which an option has an effect."""

    minimum: int | None = None
    maximum: int | None = None

    def contains(self, version: int) -> bool:
        """Whether the given Proton major version is inside the range."""
        return (self.minimum is None or version >= self.minimum) and (
            self.maximum is None or version <= self.maximum
        )

    def describe(self) -> str:
        """Human readable description of the range."""
        if self.minimum is not None and self.maximum is not None:
            return f"Proton {self.minimum} to {self.maximum}"
        if self.minimum is not None:
            return f"Proton {self.minimum} or later"
        return f"Proton {self.maximum} or earlier"


# Boolean options that only have an effect in some Proton major versions.
VERSION_GATED_OPTIONS: dict[str, VersionRange] = {
    PROTON_NO_ESYNC_PROPERTY.name: VersionRange(maximum=10),
    PROTON_NO_NTSYNC_PROPERTY.name: VersionRange(minimum=11),
    PROTON_ENABLE_NVAPI_PROPERTY.name: VersionRange(maximum=8),
    PROTON_DISABLE_NVAPI_PROPERTY.name: VersionRange(minimum=9),
    PROTON_ENABLE_WAYLAND_PROPERTY.name: VersionRange(minimum=10),
    PROTON_ENABLE_HDR_PROPERTY.name: VersionRange(minimum=10),
    PROTON_DLSS_INDICATOR_PROPERTY.name: VersionRange(minimum=10),
    PROTON_FSR4_INDICATOR_PROPERTY.name: VersionRange(minimum=10),
}


def find_unsupported_options(
    configuration: ConfigurationDictionary, proton_major_version: int
) -> list[tuple[str, VersionRange]]:
    """Returns the enabled options that have no effect in the given Proton version."""
    return [
        (name, version_range)
        for name, version_range in VERSION_GATED_OPTIONS.items()
        if configuration.get(name) is True
        and not version_range.contains(proton_major_version)
    ]


class ProtonSelection(FeatureProvider):
    """
    A feature provider for selecting the proton version.

    This class utilizes the 'USE_PROTON' configuration property to define
    which proton version to use. It extends the FeatureProvider class and ensures
    the property is properly initialized.
    """

    def __init__(self):
        super().__init__(
            "Options",
            [
                PROTON_VERSION_PROPERTY,
                PROTON_LOG_PROPERTY,
                PROTON_ENABLE_WAYLAND_PROPERTY,
                PROTON_ENABLE_HDR_PROPERTY,
                PROTON_ENABLE_NVAPI_PROPERTY,
                PROTON_DISABLE_NVAPI_PROPERTY,
                PROTON_HIDE_NVIDIA_GPU_PROPERTY,
                PROTON_DLSS_INDICATOR_PROPERTY,
                PROTON_FSR4_INDICATOR_PROPERTY,
                PROTON_NO_D3D10_PROPERTY,
                PROTON_NO_D3D11_PROPERTY,
                PROTON_NO_ESYNC_PROPERTY,
                PROTON_NO_FSYNC_PROPERTY,
                PROTON_NO_NTSYNC_PROPERTY,
                PROTON_USE_WINED3D_PROPERTY,
                PROTON_DXVK_D3D8_PROPERTY,
                PROTON_FORCE_LARGE_ADDRESS_AWARE_PROPERTY,
                PROTON_PREFER_SDL_PROPERTY,
                PROTON_USE_WOW64_PROPERTY,
                PROTON_USE_XALIA_PROPERTY,
                PROTON_HEAP_DELAY_FREE_PROPERTY,
                PROTON_SET_GAME_DRIVE_PROPERTY,
                HOST_LC_ALL_PROPERTY,
                WINE_FULLSCREEN_INTEGER_SCALING_PROPERTY,
                PROTON_OLD_GL_STRING_PROPERTY,
                PROTON_VKD3D_FL12_PROPERTY,
                PROTON_VKD3D_BINDLESS_TB_PROPERTY,
                PROTON_NATIVE_VULKAN_LOADER_PROPERTY,
                PROTON_CMDLINE_APPEND_PROPERTY,
            ],
            "Proton",
            actions=[
                FeatureAction(
                    "manage-ge-proton",
                    "Manage GE-Proton",
                    "Download, install or remove GE-Proton versions.",
                    self.__manage_ge_proton,
                ),
            ],
        )

    def __manage_ge_proton(
        self,
        _configuration: ConfigurationDictionary,
        runtime_configuration: RuntimeConfiguration,
    ) -> None:
        """Opens the GE-Proton install dialog (imported lazily: GUI only)."""
        # pylint: disable=import-outside-toplevel
        from core import ge_proton_installer
        from gui.ge_proton_dialog import open_ge_proton_dialog

        install_dir = ge_proton_installer.compat_tools_dir(
            runtime_configuration.steam_environment_data.steam_base_folder
        )
        open_ge_proton_dialog(install_dir, self.logger)

    def __warn_unsupported_options(
        self,
        configuration: ConfigurationDictionary,
        runtime_configuration: RuntimeConfiguration,
    ):
        """Logs a warning for each enabled option that has no effect in the
        selected Proton version. Options are still applied; the version is not
        checked when it cannot be determined."""
        version = get_proton_major_version(
            runtime_configuration.steam_compatibility_tool,
            runtime_configuration.steam_compatibility_tools_path,
        )
        if version is None:
            self.logger.debug(
                "Proton version of '%s' is unknown; skipping option version checks.",
                runtime_configuration.steam_compatibility_tool,
            )
            return
        for name, version_range in find_unsupported_options(configuration, version):
            self.logger.warning(
                "Option %s is enabled but only applies to %s; the selected tool"
                " '%s' is Proton %s.",
                name,
                version_range.describe(),
                runtime_configuration.steam_compatibility_tool,
                version,
            )

    def __apply_compat_config(
        self,
        configuration: ConfigurationDictionary,
        runtime_configuration: RuntimeConfiguration,
    ):
        """Merges the requested options into STEAM_COMPAT_CONFIG, keeping the
        entries Steam already set for the game."""
        requested = build_compat_config_items(configuration)
        if not requested:
            return
        existing = split_compat_config(
            (runtime_configuration.environment_variables or {}).get(
                "STEAM_COMPAT_CONFIG", os.environ.get("STEAM_COMPAT_CONFIG", "")
            )
        )
        merged = existing + [item for item in requested if item not in existing]
        value = ",".join(merged)
        self.logger.info("Setting STEAM_COMPAT_CONFIG to %s", value)
        runtime_configuration.set_environment_variable("STEAM_COMPAT_CONFIG", value)

    @override
    def apply_configuration(
        self,
        configuration: ConfigurationDictionary,
        runtime_configuration: RuntimeConfiguration,
    ) -> RuntimeConfiguration:
        """
        Applies the given configuration to the runtime configuration.

        Resolves the selected Proton version (or falls back to whatever is
        already set) into `steam_compatibility_tool`/`steam_compatibility_tools_path`,
        resolves the corresponding Wine executable, and adds pipeline wrappers
        that run the game/trainer/compatibility-tool commands through Proton.

        Args:
            configuration (dict): The configuration dictionary containing keys
                and values for runtime adjustments.
            runtime_configuration (RuntimeConfiguration): The runtime configuration
                object to apply the settings.

        Returns:
            RuntimeConfiguration: The updated runtime configuration object.
        """

        custom_proton_version = PROTON_VERSION_PROPERTY.get(configuration)
        if custom_proton_version:
            # Get compatibility tool info from cache to verify it exists
            compat_tool_info = CompatToolInfoRepository.from_cache(
                custom_proton_version, self.logger, runtime_configuration.dry_run
            )
            if compat_tool_info:
                self.logger.info(
                    "Setting custom proton version: %s", custom_proton_version
                )
                runtime_configuration.steam_compatibility_tool = compat_tool_info.name
                runtime_configuration.steam_compatibility_tools_path = (
                    compat_tool_info.dir
                )
            else:
                self.logger.error(
                    "Selected proton version '%s' not found in compatibility tools cache.",
                    custom_proton_version,
                )
                raise RuntimeError(
                    f"Selected proton version '{custom_proton_version}' not found."
                )

        if not runtime_configuration.steam_compatibility_tool:
            self.logger.error("No steam compatibility tool (proton) version selected.")
            raise RuntimeError("There is no proton version selected.")

        self.logger.info(
            "Using Steam Compatibility Tool: %s",
            runtime_configuration.steam_compatibility_tool,
        )
        self.logger.info(
            "Using Steam Compatibility Tools path: %s",
            runtime_configuration.steam_compatibility_tools_path,
        )

        self.__warn_unsupported_options(configuration, runtime_configuration)
        self.__apply_compat_config(configuration, runtime_configuration)

        proton_logs_enabled = PROTON_LOG_PROPERTY.get(configuration)
        if proton_logs_enabled:
            log_dir = LogFactory.singleton().get_log_folder()
            self.logger.info('Enabling proton logs output to directory: "%s"', log_dir)
            runtime_configuration.set_environment_variable("PROTON_LOG_DIR", log_dir)

        # Get the Wine executable path corresponding to the selected proton version
        runtime_configuration.wine = SteamUtil.get_wine(
            runtime_configuration, self.logger
        )

        proton_cmd_path = (
            f"{runtime_configuration.steam_compatibility_tools_path}/"
            + f"{runtime_configuration.steam_compatibility_tool}/proton"
        )
        runtime_configuration.add_pipeline_wrapper(
            CommandWrapper(
                wrapper=lambda cmd, runtime_configuration: Command(
                    [
                        proton_cmd_path,
                        "runinprefix",
                        cmd,
                    ]
                ),
                applies_for=[
                    CommandCategory.COMPATIBILITY_TOOL,
                ],
                use_in_script=True,
            )
        )
        runtime_configuration.add_pipeline_wrapper(
            CommandWrapper(
                wrapper=lambda cmd, runtime_configuration: Command(
                    [
                        proton_cmd_path,
                        "run",
                        cmd,
                    ]
                ),
                applies_for=[
                    CommandCategory.GAME,
                    CommandCategory.TRAINER,
                ],
                use_in_script=True,
            )
        )
        return runtime_configuration
