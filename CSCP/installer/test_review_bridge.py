"""Regression: only our verified RC5 review may enter the restore path."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from types import SimpleNamespace

import review_bridge as bridge
from engine import Conflict, STATE, RECEIPT, sha


class ReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "Other Steam Library" / "swkotor"
        self.root.mkdir(parents=True)
        self.home = bridge.review_home(self.root)
        self.journal = self.home / "review.json"
        game = self.root
        (game / STATE).mkdir()
        (game / STATE / RECEIPT).write_bytes(b"receipt")
        (game / "swkotor.exe").write_bytes(b"exe")
        self.name = "override/preview.dlg"
        self.live = game / self.name
        self.held = self.home / "held" / self.name
        self.retired = self.home / "retired" / self.name
        self.live.parent.mkdir()
        self.held.parent.mkdir(parents=True)
        self.live.write_bytes(b"new")
        self.held.write_bytes(b"old")
        originals = {self.name: sha(self.held)}
        pin = patch.object(bridge, "ORIGINALS", originals)
        pin.start()
        self.addCleanup(pin.stop)
        self.state = dict(
            phase="active", version=bridge.PREVIEW, before=originals,
            game_id=bridge.file_identity(game, directory=True),
            protected={n: sha(game / n) for n in [STATE + "/" + RECEIPT, "swkotor.exe"]},
            before_ids={self.name: bridge.file_identity(self.held)},
            after_ids={self.name: bridge.file_identity(self.live)})
        self.previous = dict(release=3, mode="Easy", build=bridge.PARENT,
                             before={self.name: None}, after=originals)
        self.profile = {"modes": {"Easy": {"build": bridge.PREVIEW,
                                          "files": {self.name: sha(self.live)}}}}
        self.write()

    def write(self):
        self.journal.write_text(json.dumps(self.state))

    def inspect(self):
        return bridge.inspect_preview(self.root, self.profile, self.previous,
                                      {self.name: sha(self.live)})

    def test_check_is_read_only(self):
        self.assertEqual(self.inspect(), self.state)
        self.assertEqual(self.live.read_bytes(), b"new")
        self.assertTrue(self.held.exists())

    def test_foreign_file(self):
        self.live.write_bytes(b"foreign")
        with self.assertRaises(Conflict):
            self.inspect()

    def test_bad_backup(self):
        self.held.write_bytes(b"foreign")
        with self.assertRaises(Conflict):
            self.inspect()

    def test_replaced_identity(self):
        self.live.rename(self.live.with_suffix(".old"))
        self.live.write_bytes(b"new")
        with self.assertRaises(Conflict):
            self.inspect()

    def test_other_game(self):
        self.state["game_id"] = "other"
        self.write()
        self.assertIsNone(self.inspect())

    @unittest.skipUnless(bridge.os.name == "nt", "Windows writer lock")
    def test_resume_between_renames(self):
        self.state["phase"] = "restoring"
        self.write()
        self.retired.parent.mkdir(parents=True)
        self.live.rename(self.retired)
        lock = self.home.with_suffix(".lock")
        lock.mkdir()
        (lock / "writer.lock").write_bytes(b"0")
        plan = SimpleNamespace(root=self.root, pkg=SimpleNamespace(m=self.profile),
                               previous=self.previous, preview=self.inspect(),
                               snapshot=lambda: {self.name: sha(self.live)})
        bridge.restore_preview(plan)
        self.assertEqual(self.live.read_bytes(), b"old")
        self.assertEqual(bridge.file_identity(self.live), self.state["before_ids"][self.name])
        self.assertEqual(json.loads(self.journal.read_bytes())["phase"], "restored")
