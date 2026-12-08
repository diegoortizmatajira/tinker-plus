"""Model package for the application."""

from .command import Command, CommandCategory
from .command_wrapper import CommandWrapper
from .runtime_configuration import RuntimeConfiguration
from .steam_environment_data import SteamEnvironmentData
from .game_info import GameInfo
from .compat_tool_info import (
    CompatToolInfo,
    get_proton_major_version,
    parse_proton_major_version,
)
from .configuration_types import ConfigurationDictionary, AcceptedPropertyTypes
from .configuration_property import (
    AnyConfigurationProperty,
    ConfigurationProperty,
    ListItem,
)

__all__ = [
    "Command",
    "CommandCategory",
    "CommandWrapper",
    "RuntimeConfiguration",
    "SteamEnvironmentData",
    "GameInfo",
    "CompatToolInfo",
    "get_proton_major_version",
    "parse_proton_major_version",
    "ConfigurationDictionary",
    "AcceptedPropertyTypes",
    "AnyConfigurationProperty",
    "ConfigurationProperty",
    "ListItem",
]
