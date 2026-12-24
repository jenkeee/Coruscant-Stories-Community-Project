"""Run with python -B -m unittest test_steam_k1 from the installer directory."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from steam_k1 import _read_vdf, find_k1


class Discovery(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "Steam"
        self.other = Path(temp.name) / '\u0418\u0433\u0440\u044b 2'
        self.index = self.root / "steamapps/libraryfolders.vdf"
        self.index.parent.mkdir(parents=True)

    def game(self, root, name="swkotor", *, appid="32370", state="4"):
        folder = root / "steamapps/common" / name
        (folder / "data").mkdir(parents=True, exist_ok=True)
        for marker in ("swkotor.exe", "chitin.key", "dialog.tlk", "data/2da.bif"):
            (folder / marker).touch()
        if appid:
            (root / "steamapps/appmanifest_32370.acf").write_text(
                f'"APPstate" {{ "appID" "{appid}" "StateFlags" "{state}" '
                f'"InstallDir" "{name}" }}', encoding="utf-8"
            )
        return folder

    def test_modern_index_preferred_and_deduplicated(self):
        self.game(self.root, appid=None)
        valid = self.game(self.other, "KOTOR I")
        self.index.write_text(
            '"LibraryFolders" { // Unicode and duplicate entries\n'
            f'"0" {{ "Path" "{self.other.as_posix()}" "apps" {{ "32370" "123" }} }}'
            f'"1" {{ "path" "{self.other.as_posix()}" }} }}', encoding="utf-8-sig"
        )
        self.assertEqual(find_k1([self.root, self.other]), [valid])

    def test_escaped_windows_path(self):
        self.index.write_text('"Path" "D:\\\\\u0418\u0433\u0440\u044b\\\\SteamLibrary"', encoding="utf-8")
        self.assertEqual(_read_vdf(self.index)["path"], 'D:\\\u0418\u0433\u0440\u044b\\SteamLibrary')

    def test_no_unc_access_in_roots_or_index(self):
        index = {"libraryfolders": {
            "0": {"path": r"\\server\share"},
            "1": "//host/steam",
        }}
        with patch("steam_k1._read_vdf", return_value=index) as read:
            find_k1([Path(r"\\remote\games"), Path("//remote/share"), self.root])
        self.assertEqual(
            [call.args[0] for call in read.call_args_list],
            [self.index, self.root / "steamapps/appmanifest_32370.acf"],
        )

    def test_legacy_and_default(self):
        valid = self.game(self.other, appid=None)
        self.index.write_text(
            f'"LibraryFolders" {{ "1" "{self.other.as_posix()}" }}', encoding="utf-8"
        )
        self.assertEqual(find_k1([self.root]), [valid])
        self.assertEqual(find_k1([self.other]), [valid])

    def test_two_confirmed_candidates_require_manual_choice(self):
        first, second = self.game(self.root), self.game(self.other)
        self.assertEqual(find_k1([self.root, self.other]), [first, second])

    def test_incomplete_or_workbench(self):
        game = self.game(self.root)
        (game / ".cs-runtime").mkdir()
        self.assertEqual(find_k1([self.root]), [])
        (game / ".cs-runtime").rmdir()
        (game / "chitin.key").unlink()
        self.assertEqual(find_k1([self.root]), [])

    def test_wrong_game_or_downloading(self):
        self.game(self.root, appid="208580")
        self.assertEqual(find_k1([self.root]), [])
        self.game(self.root, state="1026")
        self.assertEqual(find_k1([self.root]), [])

    def test_no_guess_for_unverified_modern_or_broken_index(self):
        self.game(self.root, appid=None)
        for text in ('"LibraryFolders" { "0" { "path" "stale" } }', '"bad" {'):
            self.index.write_text(text, encoding="utf-8")
            self.assertEqual(find_k1([self.root]), [])

    def test_no_stale_manifest_fallback(self):
        self.game(self.root, appid=None)
        self.game(self.root, "swkotor_backup201226")
        self.assertEqual(find_k1([self.root]), [])
        manifest = self.root / "steamapps/appmanifest_32370.acf"
        for name in ("missing", "../common/swkotor", r"..\common\swkotor", "swkotor."):
            manifest.write_text(
                f'AppState {{ appid 32370 InstallDir "{name}" }}', encoding="utf-8"
            )
            self.assertEqual(find_k1([self.root]), [])
        for text in ('"AppState" {', 'AppState { AppID 32370 appid 32370 installdir swkotor }'):
            manifest.write_text(text, encoding="utf-8")
            self.assertEqual(find_k1([self.root]), [])
