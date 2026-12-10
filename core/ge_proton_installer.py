"""Download, verify and install GE-Proton releases from GitHub."""

import hashlib
import json
import logging
import shutil
import tarfile
import tempfile
import urllib.request
from urllib.parse import urlparse
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import cast

from core.steam.defaults import (
    DEFAULT_STEAM_COMPATIBILITY_TOOLS_FOLDER,
    DEFAULT_STEAM_FOLDER,
)

GE_PROTON_RELEASES_URL = (
    "https://api.github.com/repos/GloriousEggroll/proton-ge-custom/releases"
)
PLATFORM_SUFFIX = "x86_64"
REQUEST_TIMEOUT_SECONDS = 30
DOWNLOAD_CHUNK_SIZE = 1024 * 1024


ProgressCallback = Callable[[int, int | None], None]
"""Called with (bytes downloaded, total bytes or None when unknown)."""


class GeProtonInstallError(Exception):
    """Raised when a GE-Proton release cannot be found, verified or installed."""


@dataclass(frozen=True)
class GeProtonRelease:
    """A GE-Proton release with the assets needed to install it."""

    tag: str
    tarball_url: str
    checksum_url: str | None


def _open(url: str):
    request = urllib.request.Request(  # noqa: S310
        url, headers={"User-Agent": "tinker-plus", "Accept": "application/json"}
    )
    return urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT_SECONDS)  # noqa: S310


def parse_release(data: dict[str, object]) -> GeProtonRelease | None:
    """Builds a GeProtonRelease from a GitHub release payload, if it has a tarball."""
    tag = str(data.get("tag_name", ""))
    tarball: str | None = None
    checksum: str | None = None
    # Newer releases are published per architecture ("<tag>-x86_64.tar.gz");
    # older ones have a single "<tag>.tar.gz".
    suffixes = (f"-{PLATFORM_SUFFIX}", "")
    for asset in cast(list[dict[str, object]], data.get("assets") or []):
        name = str(asset.get("name", ""))
        url = str(asset.get("browser_download_url", ""))
        if name in [f"{tag}{suffix}.tar.gz" for suffix in suffixes]:
            tarball = url
        elif name in [f"{tag}{suffix}.sha512sum" for suffix in suffixes]:
            checksum = url
    if not tag or not tarball:
        return None
    return GeProtonRelease(tag, tarball, checksum)


def fetch_releases(limit: int = 15) -> list[GeProtonRelease]:
    """Returns the most recent GE-Proton releases, newest first."""
    try:
        with _open(f"{GE_PROTON_RELEASES_URL}?per_page={limit}") as response:
            payload = cast(list[dict[str, object]], json.load(response))
    except (OSError, ValueError) as error:
        raise GeProtonInstallError(f"Could not fetch releases: {error}") from error
    releases = (parse_release(item) for item in payload)
    return [release for release in releases if release]


def find_release(tag: str | None) -> GeProtonRelease:
    """Finds a release by tag, or the latest one when no tag is given."""
    releases = fetch_releases()
    if not releases:
        raise GeProtonInstallError("No GE-Proton releases found.")
    if tag is None:
        return releases[0]
    for release in releases:
        if release.tag == tag:
            return release
    raise GeProtonInstallError(
        f"Release '{tag}' not found among the latest {len(releases)} releases."
    )


def list_installed(install_dir: Path) -> list[str]:
    """Lists the GE-Proton versions installed in the given folder."""
    if not install_dir.is_dir():
        return []
    return sorted(
        folder.name
        for folder in install_dir.glob("GE-Proton*")
        if folder.is_dir()
    )


def _download(
    url: str, destination: Path, progress: ProgressCallback | None = None
) -> str:
    """Downloads a URL to a file and returns its SHA-512 hex digest."""
    digest = hashlib.sha512()
    done = 0
    with _open(url) as response, destination.open("wb") as output:
        length = response.headers.get("Content-Length") if response.headers else None
        total = int(length) if length and length.isdigit() else None
        while chunk := response.read(DOWNLOAD_CHUNK_SIZE):
            digest.update(chunk)
            _ = output.write(chunk)
            done += len(chunk)
            if progress:
                progress(done, total)
    return digest.hexdigest()


def _expected_checksum(url: str, filename: str) -> str:
    with _open(url) as response:
        for line in response.read().decode().splitlines():
            parts = line.split()
            if len(parts) >= 2 and parts[-1].lstrip("*") == filename:
                return parts[0].lower()
    raise GeProtonInstallError(f"No checksum for '{filename}' in the checksum file.")


def install(
    release: GeProtonRelease,
    install_dir: Path,
    logger: logging.Logger,
    dry_run: bool = False,
    progress: ProgressCallback | None = None,
) -> Path:
    """Downloads, verifies and extracts a release into the install folder.

    Returns the folder where the release is (or would be) installed.
    """
    target = install_dir / release.tag
    if target.exists():
        raise GeProtonInstallError(f"{release.tag} is already installed.")
    if dry_run:
        logger.info("[dry-run] Would install %s into %s", release.tag, install_dir)
        return target

    install_dir.mkdir(parents=True, exist_ok=True)
    # Work on the same filesystem so the final move is atomic.
    with tempfile.TemporaryDirectory(dir=install_dir, prefix=".ge-proton-") as tmp:
        tmp_dir = Path(tmp)
        archive = tmp_dir / Path(urlparse(release.tarball_url).path).name
        logger.info("Downloading %s", release.tarball_url)
        actual = _download(release.tarball_url, archive, progress)
        if release.checksum_url:
            expected = _expected_checksum(release.checksum_url, archive.name)
            if actual != expected:
                raise GeProtonInstallError(
                    f"Checksum mismatch for {archive.name}: "
                    f"expected {expected}, got {actual}."
                )
            logger.info("Checksum verified.")
        else:
            logger.warning("No checksum published for %s; skipping check.", release.tag)

        extract_dir = tmp_dir / "extracted"
        with tarfile.open(archive) as tar:
            tar.extractall(extract_dir, filter="data")
        # The archive holds one top-level folder, named "<tag>" in older
        # releases and "<tag>-x86_64" in newer ones; install it as "<tag>".
        folders = [entry for entry in extract_dir.iterdir() if entry.is_dir()]
        if len(folders) != 1:
            raise GeProtonInstallError(
                f"Archive should contain a single top-level folder, found {len(folders)}."
            )
        extracted = folders[0]
        _ = shutil.move(str(extracted), str(target))
    logger.info("Installed %s into %s", release.tag, target)
    return target


def remove(
    tag: str, install_dir: Path, logger: logging.Logger, dry_run: bool = False
) -> None:
    """Removes an installed GE-Proton version."""
    target = install_dir / tag
    if not tag.startswith("GE-Proton") or target.parent != install_dir:
        raise GeProtonInstallError(f"'{tag}' is not a GE-Proton version name.")
    if not target.is_dir():
        raise GeProtonInstallError(f"{tag} is not installed in {install_dir}.")
    if dry_run:
        logger.info("[dry-run] Would remove %s", target)
        return
    shutil.rmtree(target)
    logger.info("Removed %s", target)


def compat_tools_dir(steam_base_folder: str | None = None) -> Path:
    """Returns Steam's compatibilitytools.d folder for the given Steam folder."""
    return Path(
        DEFAULT_STEAM_COMPATIBILITY_TOOLS_FOLDER.format(
            steam_base_folder or DEFAULT_STEAM_FOLDER
        )
    )
