import hashlib
import io
import logging
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from core import ge_proton_installer as gpi

LOGGER = logging.getLogger("test")
TAG = "GE-Proton10-1"


def _make_tarball(tag: str = TAG) -> bytes:
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as tar:
        data = b"proton"
        info = tarfile.TarInfo(f"{tag}/proton")
        info.size = len(data)
        tar.addfile(info, io.BytesIO(data))
    return buffer.getvalue()


class _FakeResponse(io.BytesIO):
    headers: dict[str, str] = {}

    def __enter__(self):
        return self

    def __exit__(self, *_args: object):
        return False


class TestParseRelease(unittest.TestCase):
    def test_parses_tarball_and_checksum(self):
        release = gpi.parse_release(
            {
                "tag_name": TAG,
                "assets": [
                    {"name": f"{TAG}.tar.gz", "browser_download_url": "http://t"},
                    {"name": f"{TAG}.sha512sum", "browser_download_url": "http://c"},
                ],
            }
        )
        self.assertEqual(release, gpi.GeProtonRelease(TAG, "http://t", "http://c"))

    def test_parses_per_architecture_assets(self):
        release = gpi.parse_release(
            {
                "tag_name": TAG,
                "assets": [
                    {"name": f"{TAG}-aarch64.tar.gz", "browser_download_url": "http://a"},
                    {"name": f"{TAG}-x86_64.tar.gz", "browser_download_url": "http://t"},
                    {"name": f"{TAG}-aarch64.sha512sum", "browser_download_url": "http://ca"},
                    {"name": f"{TAG}-x86_64.sha512sum", "browser_download_url": "http://c"},
                ],
            }
        )
        self.assertEqual(release, gpi.GeProtonRelease(TAG, "http://t", "http://c"))

    def test_returns_none_without_tarball(self):
        self.assertIsNone(gpi.parse_release({"tag_name": TAG, "assets": []}))


class TestInstall(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name) / "compatibilitytools.d"
        self.tarball = _make_tarball()
        self.release = gpi.GeProtonRelease(TAG, f"http://t/{TAG}.tar.gz", "http://c")

    def _fake_open(self, checksum: str):
        def opener(url: str):
            if url.startswith("http://t/"):
                return _FakeResponse(self.tarball)
            return _FakeResponse(f"{checksum}  {TAG}.tar.gz\n".encode())

        return opener

    def test_installs_and_verifies(self):
        good = hashlib.sha512(self.tarball).hexdigest()
        with patch.object(gpi, "_open", self._fake_open(good)):
            target = gpi.install(self.release, self.dir, LOGGER)
        self.assertTrue((target / "proton").is_file())
        self.assertEqual(gpi.list_installed(self.dir), [TAG])
        self.assertEqual([p.name for p in self.dir.iterdir()], [TAG])

    def test_installs_per_architecture_archive_under_tag_name(self):
        tarball = _make_tarball(f"{TAG}-x86_64")
        name = f"{TAG}-x86_64.tar.gz"
        good = hashlib.sha512(tarball).hexdigest()

        def opener(url: str):
            if url.endswith(name):
                return _FakeResponse(tarball)
            return _FakeResponse(f"{good}  {name}\n".encode())

        release = gpi.GeProtonRelease(TAG, f"http://h/{name}", "http://h/c.sha512sum")
        with patch.object(gpi, "_open", opener):
            target = gpi.install(release, self.dir, LOGGER)
        self.assertEqual(target.name, TAG)
        self.assertTrue((target / "proton").is_file())

    def test_checksum_mismatch_installs_nothing(self):
        with patch.object(gpi, "_open", self._fake_open("0" * 128)):
            with self.assertRaises(gpi.GeProtonInstallError):
                gpi.install(self.release, self.dir, LOGGER)
        self.assertEqual(list(self.dir.iterdir()), [])

    def test_dry_run_does_nothing(self):
        with patch.object(gpi, "_open", side_effect=AssertionError("network")):
            gpi.install(self.release, self.dir, LOGGER, dry_run=True)
        self.assertFalse(self.dir.exists())

    def test_already_installed_is_rejected(self):
        (self.dir / TAG).mkdir(parents=True)
        with self.assertRaises(gpi.GeProtonInstallError):
            gpi.install(self.release, self.dir, LOGGER)


class TestRemove(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def test_removes_installed_version(self):
        (self.dir / TAG).mkdir()
        gpi.remove(TAG, self.dir, LOGGER)
        self.assertFalse((self.dir / TAG).exists())

    def test_rejects_non_ge_proton_names(self):
        (self.dir / "other").mkdir()
        for name in ("other", "../x", "GE-Proton/../other"):
            with self.assertRaises(gpi.GeProtonInstallError):
                gpi.remove(name, self.dir, LOGGER)
        self.assertTrue((self.dir / "other").exists())

    def test_dry_run_keeps_folder(self):
        (self.dir / TAG).mkdir()
        gpi.remove(TAG, self.dir, LOGGER, dry_run=True)
        self.assertTrue((self.dir / TAG).exists())
