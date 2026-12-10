import io
import logging
import queue
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from core import ge_proton_installer as gpi
from gui.ge_proton_dialog import format_progress
from gui.ge_proton_worker import GeProtonWorker, WorkerEvent

LOGGER = logging.getLogger("test")


class _Response(io.BytesIO):
    headers = {"Content-Length": "6"}

    def __enter__(self):
        return self

    def __exit__(self, *_args: object):
        return False


def _drain(worker: GeProtonWorker, until: str) -> list[WorkerEvent]:
    events: list[WorkerEvent] = []
    while True:
        try:
            event = worker.events.get(timeout=5)
        except queue.Empty:
            raise AssertionError(f"no '{until}' event; got {events}")
        events.append(event)
        if event.kind == until:
            return events


class TestDownloadProgress(unittest.TestCase):
    def test_reports_progress_with_total(self):
        calls: list[tuple[int, int | None]] = []
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(gpi, "_open", return_value=_Response(b"abcdef")):
                gpi._download("http://x", Path(tmp) / "f", lambda d, t: calls.append((d, t)))  # pyright: ignore
        self.assertEqual(calls, [(6, 6)])


class TestWorker(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.worker = GeProtonWorker(self.dir, LOGGER)

    def test_load_releases_emits_event(self):
        release = gpi.GeProtonRelease("GE-Proton10-1", "t", None)
        with patch.object(gpi, "fetch_releases", return_value=[release]):
            self.worker.load_releases()
            events = _drain(self.worker, "releases")
        self.assertEqual(events[-1].payload, [release])

    def test_errors_are_reported_not_raised(self):
        with patch.object(
            gpi, "fetch_releases", side_effect=gpi.GeProtonInstallError("offline")
        ):
            self.worker.load_releases()
            events = _drain(self.worker, "error")
        self.assertEqual(events[-1].payload, "offline")

    def test_remove_emits_done_and_deletes(self):
        (self.dir / "GE-Proton10-1").mkdir()
        with patch("gui.ge_proton_worker.CompatToolInfoRepository") as repo:
            repo.get_cache.return_value = {}
            self.worker.remove("GE-Proton10-1")
            events = _drain(self.worker, "done")
        self.assertEqual(events[-1].payload, "Removed GE-Proton10-1")
        self.assertFalse((self.dir / "GE-Proton10-1").exists())


class TestFormatProgress(unittest.TestCase):
    def test_known_total(self):
        value, label = format_progress(512 * 1024, 1024 * 1024)
        self.assertEqual(value, 50.0)
        self.assertEqual(label, "0.5 / 1.0 MB")

    def test_unknown_total(self):
        self.assertEqual(format_progress(1024 * 1024, None), (0.0, "Downloaded 1.0 MB"))
