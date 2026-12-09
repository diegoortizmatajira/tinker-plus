"""Tests for Steam environment variable parsing."""

import logging

from core.steam.steam_parser import SteamParser
from model import SteamEnvironmentData


def test_base_folder_falls_back_to_client_install_path(monkeypatch):
    """As a compatibility tool Steam sets no STEAM_BASE_FOLDER."""
    monkeypatch.delenv("STEAM_BASE_FOLDER", raising=False)
    monkeypatch.setenv("STEAM_COMPAT_CLIENT_INSTALL_PATH", "/steam")
    data = SteamEnvironmentData()
    SteamParser.parse_environment_variables(data, logging.getLogger("test"))
    assert data.steam_base_folder == "/steam"


def test_base_folder_prefers_explicit_variable(monkeypatch):
    """STEAM_BASE_FOLDER wins when it is set."""
    monkeypatch.setenv("STEAM_BASE_FOLDER", "/explicit")
    monkeypatch.setenv("STEAM_COMPAT_CLIENT_INSTALL_PATH", "/steam")
    data = SteamEnvironmentData()
    SteamParser.parse_environment_variables(data, logging.getLogger("test"))
    assert data.steam_base_folder == "/explicit"
