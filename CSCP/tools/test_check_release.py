"""Small synthetic archives only. No dependencies or network required."""

import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

import check_release as check


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(obj):
    return json.dumps(obj).encode()


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.player = self.root / "Player.zip"
        (self.root / "installer").mkdir()
        (self.root / "LICENSES").mkdir()
        self.payload = {
            check.SETUP: b"mock installer",
            check.DLL: b"mock library",
            "README_EN.txt": b"Instructions",
            "CHANGELOG.txt": b"Changes",
            "CREDITS.txt": b"Names",
            "LICENSES/CSCP-MIT.txt": b"MIT",
            check.NOTICES: b"Notices",
        }
        for name in ("CREDITS.txt", check.NOTICES, "LICENSES/CSCP-MIT.txt"):
            (self.root / ("LICENSE" if "MIT" in name else name)).write_bytes(self.payload[name])
        self.setup = sha(self.payload[check.SETUP])
        self.dll = sha(self.payload[check.DLL])
        targets = {"opengl32.dll": self.dll}
        self.profile = {"release": 4, "files": targets, "modes": {
            name: {"mode": name, "files": targets.copy()} for name in ("Normal", "Easy")}}
        self.catalog = {"format": 1, "release": 4, "files": [
            {"path": check.DLL, "size": len(self.payload[check.DLL]), "sha256": self.dll}]}

    def write(self, *, extra_row=b"", change_after_hash=False):
        profile = encode(self.profile)
        self.catalog["profile"] = {"size": len(profile), "sha256": sha(profile)}
        catalog = encode(self.catalog)
        (self.root / "installer/stamp.py").write_text(
            f'CATALOG_SHA="{sha(catalog)}"\nCATALOG_BYTES={len(catalog)}\n', encoding="utf-8")
        files = {**self.payload, check.CATALOG: catalog, check.PROFILE: profile}
        files[check.SUMS] = b"".join(f"{sha(v)}  {k}\n".encode() for k, v in files.items()) + extra_row
        if change_after_hash:
            files[check.SETUP] += b"!"
        with ZipFile(self.player, "w") as archive:
            for name, raw in files.items():
                archive.writestr(name, raw)

    def verify(self, internal=False):
        return check.verify(self.player, self.setup, self.dll, root=self.root, internal_reference=internal)

    def test_pending_native_redistribution(self):
        path = self.root / "LICENSES/Native.txt"
        for text in (b"VC and UCRT redistribution review pending.",
                     b"REDISTRIBUTION  review\nPending."):
            with self.subTest(text=text):
                path.write_bytes(text)
                self.payload["LICENSES/Native.txt"] = text
                self.write()
                issues = self.verify()[-1]
                self.assertEqual(len(issues), 1)
                self.assertIn("Unreleased text in LICENSES/Native.txt", issues[0])

    def test_unapproved_artwork_and_future_sources(self):
        for name, text in (
            ("CSCP-ASSETS.txt", '\u041f\u0420\u041e\u0415\u041a\u0422 \u0414\u041b\u042f \u0421\u041e\u0413\u041b\u0410\u0421\u041e\u0412\u0410\u041d\u0418\u042f. \u0412 \u043f\u0440\u0435\u0434\u0435\u043b\u0430\u0445 \u043d\u0430\u0448\u0438\u0445 \u043f\u0440\u0430\u0432'),
            ("SOURCES.txt", '\u041f\u0435\u0440\u0435\u0434 \u0432\u044b\u043f\u0443\u0441\u043a\u043e\u043c \u0434\u0430\u0442\u044c \u0440\u044f\u0434\u043e\u043c \u0441 Player \u0431\u0435\u0441\u043f\u043b\u0430\u0442\u043d\u044b\u0435 \u0441\u0441\u044b\u043b\u043a\u0438'),
            ("SOURCES.txt", '\u0421\u0441\u044b\u043b\u043a\u0438 \u043d\u0430 \u0431\u0443\u0434\u0443\u0449\u0438\u0439 \u0440\u0435\u043b\u0438\u0437 \u0435\u0449\u0451 \u043d\u0435 \u043e\u043f\u0443\u0431\u043b\u0438\u043a\u043e\u0432\u0430\u043d\u044b.'),
            ("SOURCES.txt", '\u0421\u0441\u044b\u043b\u043a\u0438 \u043d\u0430 \u0431\u0443\u0434\u0443\u0449\u0438\u0439 \u0440\u0435\u043b\u0438\u0437 \u0435\u0449\u0435\n\u043d\u0435 \u043e\u043f\u0443\u0431\u043b\u0438\u043a\u043e\u0432\u0430\u043d\u044b.'),
        ):
            with self.subTest(text=text):
                path = self.root / "LICENSES" / name
                raw = text.encode("utf-8-sig")
                path.write_bytes(raw)
                self.payload["LICENSES/" + name] = raw
                self.write()
                issues = self.verify()[-1]
                self.assertEqual(len(issues), 1)
                self.assertIn("Unreleased text in LICENSES/" + name, issues[0])
                del self.payload["LICENSES/" + name]
                path.unlink()

    def test_final_artwork_consent(self):
        raw = '\u0414\u043b\u044f \u043f\u043e\u0432\u0442\u043e\u0440\u043d\u043e\u0433\u043e \u0440\u0430\u0437\u043c\u0435\u0449\u0435\u043d\u0438\u044f \u043f\u0440\u043e\u0435\u043a\u0442\u0430 \u043f\u043e\u043b\u0443\u0447\u0438\u0442\u0435 \u0441\u043e\u0433\u043b\u0430\u0441\u0438\u0435 \u043a\u043e\u043c\u0430\u043d\u0434\u044b.'.encode()
        (self.root / "LICENSES/CSCP-ASSETS.txt").write_bytes(raw)
        self.payload["LICENSES/CSCP-ASSETS.txt"] = raw
        self.write()
        self.assertFalse(self.verify()[-1])

    def test_normal_licence_text(self):
        text = b"Redistribution is permitted. See the licence for conditions."
        (self.root / "LICENSES/Native.txt").write_bytes(text)
        self.payload["LICENSES/Native.txt"] = text
        self.write()
        self.assertFalse(self.verify()[-1])

    def test_mixed_case_extension_and_internal_review(self):
        path = self.root / "LICENSES/Other.TXT"
        path.write_bytes(b"INTERNAL REVIEW")
        self.payload["LICENSES/Other.TXT"] = path.read_bytes()
        self.write()
        issues = self.verify()[-1]
        self.assertEqual(len(issues), 1)
        self.assertIn("Unreleased text", issues[0])

    def test_public_pass(self):
        self.write()
        self.assertEqual(self.verify(), (9, 1, 1, []))

    def test_private_markers_and_missing_documents(self):
        self.payload["README_EN.txt"] = b"INTERNAL WINDOWS TEST"
        del self.payload["CREDITS.txt"]
        self.payload[check.NOTICES] = b"Not cleared for distribution"
        self.write()
        issues = self.verify()[-1]
        self.assertTrue(any("Missing CREDITS" in x for x in issues))
        self.assertEqual(sum("Unreleased text" in x for x in issues), 2)
        self.assertTrue(any("Different from repository" in x for x in issues))
        self.assertEqual(self.verify(internal=True)[-1], [])

    def test_wrong_mit_or_omitted_licenses(self):
        self.payload["LICENSES/CSCP-MIT.txt"] = b"Other license"
        (self.root / "LICENSES/missing.txt").write_bytes(b"Notice")
        self.write()
        self.assertEqual(len(self.verify()[-1]), 2)

    def test_digests_pinned_externally(self):
        self.write()
        with self.assertRaisesRegex(ValueError, "Setup.exe"):
            check.verify(self.player, "a" * 64, self.dll, root=self.root)
        with self.assertRaisesRegex(ValueError, "game DLL"):
            check.verify(self.player, self.setup, "b" * 64, root=self.root)

    def test_duplicate_paths_and_escapes(self):
        for name in ("setup.exe", "../outside", "D:/outside", "/absolute", "Mod/..\\outside",
                     "Mod/CON.txt", "Mod/file.", "Mod/file:stream", "Mod/Runtime"):
            with self.subTest(name=name):
                self.payload[name] = b"extra"
                self.write()
                with self.assertRaises(ValueError):
                    self.verify(internal=True)
                del self.payload[name]

    def test_duplicate_checksum_or_unlisted_path(self):
        for name in ("Setup.exe", "setup.exe", "../extra", "Missing.exe"):
            with self.subTest(name=name):
                self.write(extra_row=f"{self.setup}  {name}\n".encode())
                with self.assertRaises(ValueError):
                    self.verify()

    def test_changed_binary(self):
        self.write(change_after_hash=True)
        with self.assertRaisesRegex(ValueError, "Digest mismatch"):
            self.verify(internal=True)

    def test_catalog_stamp_required(self):
        self.write()
        (self.root / "installer/stamp.py").write_text(
            f'CATALOG_SHA="{"0" * 64}"\nCATALOG_BYTES=1\n', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "stamp.py"):
            self.verify()

    def test_unknown_mod_file(self):
        self.payload["Mod/extra.mdl"] = b"extra"
        self.write()
        with self.assertRaisesRegex(ValueError, "differ from catalog"):
            self.verify()

    def test_wrong_profile_target(self):
        self.profile["modes"]["Easy"]["files"]["opengl32.dll"] = "0" * 64
        self.write()
        with self.assertRaisesRegex(ValueError, "Wrong DLL"):
            self.verify()

    def test_catalog_size_mismatch(self):
        self.catalog["files"][0]["size"] += 1
        self.write()
        with self.assertRaisesRegex(ValueError, "Catalog mismatch"):
            self.verify()


if __name__ == "__main__":
    unittest.main()
