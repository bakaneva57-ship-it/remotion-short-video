"""Регрессия: _deliver_on_mark отказывает в выдаче для видео < 1080px или < 9 Мбит/с (21.11, 22.11)."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch


def _ffprobe_mock(width: int, bit_rate: int = 10_000_000) -> MagicMock:
    m = MagicMock()
    m.stdout = json.dumps({
        "streams": [{"width": width}],
        "format": {"bit_rate": str(bit_rate)},
    })
    m.returncode = 0
    return m


class DeliverResolutionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.renders = Path(self.tmp.name)
        (self.renders / "ЧИСТОВЫЕ").mkdir()
        self.src = self.renders / "video.mp4"
        self.src.write_bytes(b"fake")
        self.fake_event = {"data": {"path": str(self.src), "version": "v1"}}

    def _call(self, width: int, bit_rate: int = 10_000_000) -> str | None:
        import engine.factory.api as A
        with patch.object(A.E, "find", return_value=[self.fake_event]), \
             patch("engine.factory.api.subprocess.run", return_value=_ffprobe_mock(width, bit_rate)), \
             patch("engine.factory.api.RENDERS", self.renders), \
             patch.object(A.E, "emit", return_value={"id": "x"}):
            return A._deliver_on_mark("yujisi/test")

    def test_540p_refused(self):
        """540p черновик не попадает в ЧИСТОВЫЕ."""
        self.assertIsNone(self._call(540))

    def test_960p_refused(self):
        """Нестандартный размер < 1080 тоже не проходит."""
        self.assertIsNone(self._call(720))

    def test_1080p_delivered(self):
        """1080p с нормальным битрейтом не блокируется."""
        result = self._call(1080, 10_000_000)
        self.assertIsNotNone(result)

    def test_width_unknown_allowed(self):
        """Если ffprobe не смог определить (0) — не блокировать."""
        result = self._call(0)
        self.assertIsNotNone(result)

    def test_low_bitrate_1080p_refused(self):
        """1080p но < 9 Мбит/с (crf=20 без --video-bitrate) → не чистовик."""
        self.assertIsNone(self._call(1080, 5_400_000))

    def test_exactly_9mbit_refused(self):
        """8.9 Мбит/с — ниже порога, отказ."""
        self.assertIsNone(self._call(1080, 8_900_000))

    def test_exactly_9mbit_accepted(self):
        """9 Мбит/с и выше — принимается."""
        result = self._call(1080, 9_000_000)
        self.assertIsNotNone(result)

    def test_bitrate_unknown_allowed(self):
        """Если битрейт не определён (0) — не блокировать."""
        result = self._call(1080, 0)
        self.assertIsNotNone(result)
