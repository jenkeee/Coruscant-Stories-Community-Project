"""Coruscant Stories — standalone Windows setup."""

from setup_language import tr, VERSION
import argparse
import ctypes
import os
import queue
import sys
import threading
import traceback
import winreg
from pathlib import Path
NATIVE = getattr(sys, 'frozen', False) or __name__ == '__main__'
if NATIVE:
    from win_view import Panel, View
else:
    from um_ui import QApplication, Panel, View, Message
from engine import file_json, RECEIPT, Package, Plan, STATE, JOURNAL, recover, safe, encode
from stamp import CATALOG_SHA, CATALOG_BYTES
from folder_data import distribution_root
from steam_k1 import find_k1
from setup_report import save_error


def load():
    return Package(distribution_root(), CATALOG_SHA, CATALOG_BYTES)


def locate():
    candidates = [Path(r"C:\Program Files (x86)\Steam")]
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as key:
            candidates.insert(0, Path(winreg.QueryValueEx(key, "SteamPath")[0]))
    except OSError:
        pass
    matches = find_k1(candidates)
    # With several valid installations, leave the existing browse control blank.
    return str(matches[0]) if len(matches) == 1 else ""


class Wizard(View):
    def __init__(self,window):
        self.events = queue.Queue()
        self.stop = threading.Event()
        self.busy = False
        self.pkg = self.root = None
        super().__init__(window, locate())
        self.home()

    def home(self):
        self.layout("home")
        self.plan = None
        self.title.setText("Choose your game folder")
        self.status.setText("No game files will change until you confirm.")
        self.home_tips()
        self.buttons(
            ("Check", lambda: self.scan("install")),
            ("Remove mod…", lambda: self.scan("remove")),
            ("Exit", self.close),
        )

    def close(self):
        if self.busy:
            self.stop.set()
            self.status.describe("Stopping safely", "warning")
            self.status.setText("Please wait for the operation to finish.")
        else:
            self.window.close()

    def run(self, func, stage):
        self.busy = True
        self.stop.clear()
        self.bar.show()
        self.buttons(("Cancel", self.close))

        def task():
            phase = "package"
            try:
                if not self.pkg:
                    self.pkg = load()
                phase = stage
                self.events.put(("done", func()))
            except Exception as exc:
                message = str(exc) or type(exc).__name__
                if not self.stop.is_set() or message != "Cancelled":
                    report = save_error(
                        phase,
                        exc,
                        game=self.root,
                        mode=self.pkg.m.get("mode") if self.pkg else None,
                        build=self.pkg.m.get("build") if self.pkg else None,
                    )
                    if report:
                        message += f"\n\nLocal error report\n{report}"
                self.events.put(("error", message))

        threading.Thread(target=task, daemon=False).start()

    def scan(self, action, mode=None):
        if self.busy:
            return
        if not self.path.text().strip():
            self.browse()
            if not self.path.text().strip():
                return
        root = Path(self.path.text().strip()).resolve()
        self.root = root
        if action == "install" and not mode and not (root / STATE / JOURNAL).exists():
            receipt = file_json(safe(safe(root, STATE), RECEIPT)) or {}
            self.difficulty(receipt.get("mode"))
            return
        self.layout("result")
        self.title.setText("Checking compatibility")
        self.status.describe("Reading the mod catalog", "info")
        self.status.setText("Checking the game files for conflicts.")
        self.show(str(root))

        def make():
            if (root / STATE / JOURNAL).exists():
                return "pending"
            return Plan(
                self.pkg, root, lambda t: self.events.put(("log", t)), self.stop.is_set
            ).prepare(action, mode)

        self.run(make, "preflight" if action == "install" else "scan")

    def confirm(self):
        def finish():
            self.plan.apply()
            if self.plan.action == "remove":
                return "removed"
            if not self.plan.changes and not self.plan.result:
                return "unchanged"
            return "installed"

        self.title.setText("Applying changes")
        self.status.describe("Applying changes", "info")
        self.status.setText("Please keep Setup open until the operation finishes.")
        if self.plan.action == "install":
            self.show(str(self.root))
        phase = self.plan.action
        if phase == "install" and self.plan.previous:
            phase = "update"
        self.run(finish, phase)

    def begin_recovery(self):
        self.title.setText("Restoring game files")
        self.show(str(self.root))
        self.status.describe("Recovery in progress", "info")
        self.status.setText("Please keep Setup open until recovery finishes.")
        self.run(lambda: recover(self.root, self.pkg) or "restored", "recover")

    def complete(self, result):
        self.result_banner(result, str(self.root))
        if result == "pending":
            self.title.setText("Interrupted operation")
            self.steps(("Recover your files", "Restore the state before the interrupted operation."),
                       ("Run Setup again", "Check the game folder once recovery is complete."))
            self.buttons(
                (
                    "Recover",
                    self.begin_recovery,
                ),
                ("Back", self.home),
            )
        elif isinstance(result, Plan):
            self.plan = result
            if result.action == "install":
                if result.preview and not self.stop.is_set():
                    self.title.setText("Workbench preview detected")
                    self.steps(("Restore RC5", "Setup verified the preview and all nine RC5 backups."),
                               ("Install the selected version", "Continue runs both steps. Your saves will stay intact."))
                    self.buttons(("Continue", self.confirm), ("Back", self.home))
                    return
                # The player has already pressed Install on the difficulty screen.
                if self.stop.is_set():
                    self.home()
                else:
                    self.confirm()
                return
            self.title.setText("Check results")
            if not result.changes and not result.result:
                self.show(self.pkg.m["mode"] + " · " + result.message)
                self.buttons(
                    ("Close", self.close),
                    ("Back", self.home),
                )
                return
            text = [
                str(self.root),
                self.pkg.m["mode"],
                f"Build {self.pkg.m['build'][:12]}  ·  files to change: {len(result.changes)}",
                f"Backup: {result.backup / 2**20:.1f} MiB. Estimated space required: {result.space / 2**30:.2f} GiB.",
                "Your saves and swkotor.exe will not change.",
            ]
            text.append(
                "After removal, do not load saves that use Coruscant Stories areas or items."
            )
            text.extend(["Files to change:", *result.changes])
            self.show("\n".join(text))
            self.removal_warning()
            self.buttons(
                (result.message, self.confirm), ("Back", self.home)
            )
        elif result == "unchanged":
            self.title.setText("Installation complete")
            self.show(self.pkg.m["mode"] + " · " + self.plan.message)
            self.buttons(("Finish", self.close))
        else:
            self.title.setText({
                    "installed": "Mod installed",
                    "removed": "Mod removed",
                    "restored": "Recovery complete",
                }[result]
            )
            if result == "installed":
                self.steps(("Start a new game", "Launch KOTOR through Steam and select New Game."),
                           ("Use the terminal", "Look for it in your starting cabin."))
            else:
                self.show("Game files restored. Your saves have not changed.")
                if result == "removed":
                    self.removal_warning()
            self.buttons(("Finish", self.close))

    def poll(self):
        while not self.events.empty():
            kind, msg = self.events.get()
            if kind == "log":
                self.status.setText(msg)
                continue
            self.busy = False
            self.bar.hide()
            if kind == "error":
                self.title.setText("Operation stopped")
                self.status.setText("Check the details and try again.")
                self.operation_error(msg, str(self.root))
                self.buttons(
                    ("Back", self.home),
                    ("Close", self.close),
                )
            else:
                self.complete(msg)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--action", choices=("check", "install", "remove", "recover"))
    parser.add_argument("--game", type=Path)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--mode", choices=("Easy", "Normal"))
    args = parser.parse_args()
    if args.action:
        if not args.game or not args.report:
            parser.error("--game --report")
        if (
            args.report.resolve().is_relative_to(args.game.resolve())
            or args.report.exists()
            or not args.report.parent.is_dir()
        ):
            parser.error("Provide a new report path outside the game")
        report = {"setup": VERSION}
        try:
            root = args.game.resolve(strict=True)
            pkg = load()
            if args.action == "recover":
                recover(root, pkg)
            else:
                plan = Plan(pkg, root).prepare(
                    "remove" if args.action == "remove" else "install", args.mode
                )
                report.update(
                    mode=pkg.m["mode"], files=plan.changes, summary=plan.message, rows=plan.entries
                )
                if args.action != "check":
                    plan.apply()
            report.update(ok=True, build=pkg.m["build"])
        except Exception as exc:
            report.update(ok=False, error=str(exc), trace=traceback.format_exc())
        with args.report.open("xb") as f:
            f.write(encode(report))
        return 0 if report["ok"] else 1
    app = None if NATIVE else QApplication(sys.argv[:1])
    try:
        window = Panel(VERSION)
        wizard = Wizard(window)
        if args.game:
            wizard.path.setText(str(args.game.resolve(strict=True)))
    except Exception as exc:
        report = save_error("startup", exc, game=None, build=None)
        text = str(exc) or type(exc).__name__
        if report:
            text += f"\n\nLocal error report\n{report}"
        try:
            ctypes.windll.user32.MessageBoxW(None, text, VERSION, 0x10)
        except Exception:
            # Last resort when even the presentation assets cannot be loaded.
            ctypes.windll.user32.MessageBoxW(None, text, "Coruscant Stories", 0x10)
        return 1

    def callback_error(exc_type, exc, tb):
        report = save_error(
            "callback",
            exc,
            game=getattr(wizard, "root", None),
            build=wizard.pkg.m.get("build") if wizard.pkg else None,
        )
        text = str(exc) or exc_type.__name__
        if report:
            text += f"\n\nLocal error report\n{report}"
        ctypes.windll.user32.MessageBoxW(None, text, VERSION, 0x10)

    sys.excepthook = callback_error
    window.show()
    return window.loop() if NATIVE else app.exec()


if __name__ == "__main__":
    sys.exit(main())
