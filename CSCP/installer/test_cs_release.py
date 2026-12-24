"""Portable regression tests. No game files, Windows UI or PyKotor needed."""
# Load native Qt modules outside the temporary sys.modules stubs.
import um_ui
import importlib.machinery
import importlib.util
import queue
import tempfile
import threading
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

HERE = Path(__file__).resolve().parent
MIB = 1024**2


def load_local(path, name, stubs):
    loader = importlib.machinery.SourceFileLoader(name, str(HERE / path))
    module = importlib.util.module_from_spec(importlib.util.spec_from_loader(name, loader))
    with patch.dict("sys.modules", stubs):
        loader.exec_module(module)
    return module


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


merge_stub = SimpleNamespace(Conflict=ValueError, Mapping=None, ORDER=(), check=check,
                             digest=None, materialize=None, tlk=None)
engine = load_local("engine.py", "engine", {"merge": merge_stub})
setup = load_local("setup.pyw", "setup_test", {
    "engine": engine, "stamp": SimpleNamespace(CATALOG_SHA="test", CATALOG_BYTES=0),
    "winreg": SimpleNamespace(OpenKey=Mock(side_effect=OSError()), HKEY_CURRENT_USER=0)
})


class BackupTests(unittest.TestCase):
    def test_manual_backup_rejected_before_access(self):
        with tempfile.TemporaryDirectory() as tmp:
            game = Path(tmp) / "swkotor_backup211226"
            game.mkdir()
            with self.assertRaisesRegex(ValueError, "not a backup"):
                engine.Plan(None, game).check_root()
            with self.assertRaisesRegex(ValueError, "backup folder"):
                engine._recover(game, None)


class SpaceTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        game = Path(folder.name)
        package = SimpleNamespace(m={"recipes":{"a":{"blob":"a"}}}, data=Mock())
        package.data.size.return_value = 100
        plan = self.plan = engine.Plan(package, game)
        (game / "b").write_bytes(b"old")
        plan.before = dict(a=None, b="old", c=None, d="untouched")
        plan.result = dict(a="new", b="new", c="new", d="untouched")
        plan.module_sizes = {"c": 400*MIB}
        plan.plan = {"b":b"tlk"}
        plan.action = "install"
        self.free = Mock(return_value=SimpleNamespace(free=2**40))
        limit = patch.object(engine.shutil, "disk_usage", self.free)
        limit.start()
        self.addCleanup(limit.stop)

    def test_exact_stage_and_two_original_copies(self):
        plan = self.plan.finish()
        self.assertEqual(plan.changes, ["a", "b", "c"])
        self.assertEqual(plan.space, 464*MIB + 100 + 3 + 2*3)

    def test_no_counting_original_twice_on_update(self):
        self.plan.previous = {"release":1}
        self.assertEqual(self.plan.finish().space, 464*MIB + 100 + 3 + 3)

    def test_uninstall_counts_only_replacements_and_rollback(self):
        p = self.plan
        p.previous, p.action = {"release":1}, "remove"
        p.before, p.result = {"a":"old","b":"old"}, {"a":None,"b":"stock"}
        (p.root / "a").write_bytes(b"drop")
        d = p.state / "original"
        d.mkdir(parents=True)
        (d / "b").write_bytes(b"stock")
        self.assertEqual(p.finish().space, 64*MIB + 4 + 3 + 5)
        p.pkg.data.size.assert_not_called()

    def test_partial_volume_rejects_large_mod(self):
        self.free.return_value.free = 400*MIB
        with self.assertRaisesRegex(ValueError, "Not enough disk space"):
            self.plan.finish()
        self.assertFalse(self.plan.state.exists())

    def test_space_lost_after_scan_checks_before_writing(self):
        p = self.plan.finish()
        p.check_root = Mock()
        p.snapshot = Mock(return_value=p.before)
        p.foreign = {}
        p.pkg.files = set(p.before)
        self.free.return_value.free = p.space - 1
        with self.assertRaisesRegex(ValueError, "Not enough disk space"):
            p._apply(lambda i:None)
        self.assertFalse(p.state.exists())


class WizardTests(unittest.TestCase):
    def test_english_home_and_difficulty(self):
        app = setup.QApplication.instance() or setup.QApplication([])
        panel = setup.Panel("test")
        w = setup.Wizard(panel)
        self.assertEqual([b.text() for b in w.controls], ["Check", "Remove mod…", "Exit"])
        self.assertEqual(w.title.text(), "Choose your game folder")
        self.assertFalse(hasattr(w, "switch_language"))
        with tempfile.TemporaryDirectory() as folder:
            w.path.setText(folder)
            w.scan("install")
            self.assertEqual([(r.text(), r.isChecked()) for r,_ in w.options],
                             [("Normal", True), ("Easy", False)])
            self.assertEqual([b.text() for b in w.controls], ["Install", "Back"])
            self.assertTrue(w.controls[0].isEnabled())
        panel.close()

    def test_no_language_override(self):
        self.assertEqual(setup.tr("unused", "English"), "English")
        self.assertNotIn("GetUserDefaultUILanguage", (HERE / "setup.pyw").read_text("utf-8"))

    def test_one_or_ambiguous_path(self):
        for choices, expected in [(["only"],"only"),(["a","b"],""),([],"")]:
            with patch.object(setup, "find_k1", return_value=choices):
                self.assertEqual(setup.locate(), expected)

    def run_step(self, *, pkg, failure=None, cancel=False):
        w = object.__new__(setup.Wizard)
        w.root = Path("game")
        w.stop = threading.Event()
        w.events = queue.Queue()
        w.bar = Mock()
        w.buttons = Mock()
        w.pkg = pkg

        def job():
            if cancel:
                w.stop.set()
                raise ValueError("Cancelled")
            raise OSError("test")

        with patch.object(setup, "load", side_effect=failure), patch.object(
            setup, "save_error", return_value=Path("diagnostic.json")
        ) as report:
            w.run(job, "preflight")
            kind, msg = w.events.get(timeout=5)
            self.assertEqual(kind, "error")
            if cancel:
                report.assert_not_called()
            else:
                self.assertEqual(report.call_args.args[0], "package" if failure else "preflight")
                self.assertIn("diagnostic.json", msg)
                self.assertIn("test",msg)

    def test_report_for_package(self):
        self.run_step(pkg=None, failure=ValueError("test"))

    def test_report_for_scan(self):
        self.run_step(pkg=SimpleNamespace(m={"build":"test"}))

    def test_cancel_is_not_failure(self):
        self.run_step(pkg=SimpleNamespace(m={}), cancel=True)


if __name__ == "__main__":
    unittest.main()

