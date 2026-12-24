import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from setup_report import save_error


class SupportReports(unittest.TestCase):
    def setUp(self):
        tree = tempfile.TemporaryDirectory()
        self.addCleanup(tree.cleanup)
        self.base = Path(tree.name).resolve()
        self.game = self.base / "swkotor"
        self.game.mkdir()
        self.enterContext(patch.dict(os.environ, {"LOCALAPPDATA": str(self.base)}, clear=True))

    def test_trace_and_privacy(self):
        private = r"C:\USERS\TempName\Steam\userdata\76561100011122233\dialog.TLK"
        try:
            raise PermissionError(13, r"\\Machine\Private\user", private)
        except PermissionError as exc:
            path = save_error("install", exc, game=None, build="48b80a82d63f")
        text = path.read_text("utf-8")
        for marker in ("TempName", "76561100011122233", "Private", "Machine", "USERS", str(self.base)):
            self.assertNotIn(marker, text)
        data = json.loads(text)
        self.assertEqual(data["resources"], ["dialog.tlk"])
        self.assertEqual(data["errno"], 13)
        self.assertEqual(data["stage"], "install")
        self.assertEqual(data["error"], "PermissionError")
        self.assertTrue(data["trace"])

    def test_distinct_and_filtered(self):
        files = [save_error("PRIVATE", ValueError("PRIVATE"), game=self.game,
                            build="PRIVATE") for _ in range(2)]
        self.assertNotEqual(*files)
        for f in files:
            self.assertNotIn("PRIVATE", f.read_text("utf-8"))
            self.assertFalse(f.is_relative_to(self.game))

    def test_reject_game_and_fall_back_to_temp(self):
        os.environ["LOCALAPPDATA"] = str(self.game)
        self.assertIsNone(save_error("load", OSError(), game=self.game, build=None))
        os.environ["TEMP"] = str(self.base)
        file = save_error("load", OSError(), game=self.game, build=None)
        self.assertTrue(file.is_relative_to(self.base))
        self.assertFalse(list(self.game.iterdir()))

    def test_unavailable_directory(self):
        (self.base / "Coruscant-Stories").touch()
        self.assertIsNone(save_error("gui", RuntimeError(), game=self.game, build=None))

    def test_never_overwrite(self):
        with patch("setup_report.uuid.uuid4") as make:
            make.return_value.hex = "a" * 32
            file = save_error("load", ValueError(), game=self.game, build=None)
            data = file.read_bytes()
            self.assertIsNone(save_error("plan", RuntimeError(), game=self.game, build=None))
            self.assertEqual(file.read_bytes(), data)


if __name__ == "__main__":
    unittest.main()
