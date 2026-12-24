"""Small synthetic fixtures for the offline Setup inspection tool."""
from contextlib import redirect_stdout
import hashlib
from io import StringIO
import json
from pathlib import Path
import struct
import tempfile
import unittest
import zipfile
import zlib

if __package__:
    from . import inspect_setup as tool
else:
    import inspect_setup as tool


def pe(machine=0x8664):
    return b"MZ" + bytes(58) + struct.pack("<I4sH", 64, b"PE\0\0", machine) + bytes(18)


def bundle(*names):
    payload = bytearray()
    toc = bytearray()
    for i, name in enumerate(names):
        raw = pe()
        blob = zlib.compress(raw) if i % 2 == 0 else raw
        label = name.encode() + b"\0"
        toc.extend(tool.ENTRY.pack(tool.ENTRY.size + len(label), len(payload),
                                   len(blob), len(raw), int(i % 2 == 0), b"b"))
        toc.extend(label)
        payload.extend(blob)
    cookie = tool.COOKIE.pack(tool.MAGIC, len(payload) + len(toc) + tool.COOKIE.size,
                              len(payload), len(toc), 312, b"python312.dll")
    return pe() + payload + toc + cookie


class InspectionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.exe = self.root / "Setup.exe"
        self.exe.write_bytes(bundle("PySide6\\Qt6Core.dll", "PySide6/QtWidgets.pyd",
                                    "python312.dll", "shiboken6/Shiboken.pyd"))
        self.player = self.root / "Player.zip"
        self.table = self.root / "inventory.tsv"

    def run_tool(self, *args, status=0):
        stream = StringIO()
        with redirect_stdout(stream):
            self.assertEqual(tool.main(list(map(str, args))), status)
        return json.loads(stream.getvalue())

    def test_inventory_and_comparison(self):
        with zipfile.ZipFile(self.player, "w", zipfile.ZIP_DEFLATED) as z:
            z.write(self.exe, "Setup.exe")
        self.assertEqual(self.run_tool(self.player), self.run_tool(self.exe))
        report = self.run_tool(self.exe, "--compare-player", self.player,
                               "--inventory", self.table)
        self.assertTrue(report["player_setup_identical"])
        self.assertEqual(report["architecture"], "x64")
        self.assertEqual(report["setup_sha256"], hashlib.sha256(self.exe.read_bytes()).hexdigest())
        self.assertEqual(report["packaging"], "PyInstaller CArchive")
        self.assertEqual((report["dll_count"], report["pyd_count"]), (2, 2))
        self.assertTrue(all(report["library_evidence"].values()))
        rows = self.table.read_text().splitlines()[1:]
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows, sorted(rows))
        for row in rows:
            self.assertEqual(row.split("\t")[1:],
                             ["x64", str(len(pe())), hashlib.sha256(pe()).hexdigest()])
        self.run_tool(self.exe, "--inventory", self.table, status=1)
        self.assertEqual(rows, self.table.read_text().splitlines()[1:])

    def test_mismatch_does_not_create_table(self):
        with zipfile.ZipFile(self.player, "w") as z:
            z.writestr("Setup.exe", pe())
        report = self.run_tool(self.exe, "--compare-player", self.player,
                               "--inventory", self.table, status=1)
        self.assertFalse(report["player_setup_identical"])
        self.assertFalse(self.table.exists())

    def test_zip_requires_unique_root_exe(self):
        for names in (["nested/Setup.exe"], ["Setup.exe", "SETUP.EXE"]):
            with zipfile.ZipFile(self.player, "w") as z:
                for name in names:
                    z.writestr(name, pe())
            self.run_tool(self.player, status=1)

    def test_unknown_packaging_has_no_dependency_conclusion(self):
        self.exe.write_bytes(pe(0x14C) + b"PySide6/Qt6Core.dll")
        report = self.run_tool(self.exe)
        self.assertEqual(report["architecture"], "x86")
        self.assertEqual(report["packaging"], "unknown")
        self.assertIsNone(report["library_evidence"])
        self.run_tool(self.exe, "--inventory", self.table, status=1)
        self.assertFalse(self.table.exists())

    def test_invalid_pe_or_cookie(self):
        sample = bundle("python312.dll")
        for data in (b"MZ", sample[:-tool.COOKIE.size] + tool.MAGIC + bytes(80)):
            with self.assertRaises(ValueError):
                tool.inspect(data)

    def test_duplicate_and_invalid_library_names(self):
        for names in (("x.dll", "X.DLL"), ("../outside.dll",), ("C:\\bad.dll",),
                      ("row\tbreak.dll",), ("=formula.dll",)):
            with self.assertRaisesRegex(ValueError, "duplicate archive name"):
                tool.inspect(bundle(*names))

    def test_unrelated_library_name_not_counted_as_qt(self):
        report, _ = tool.inspect(bundle("example/Qt6Core.dll"))
        self.assertEqual(report["library_evidence"]["Qt"], [])
        self.assertIn("Missing evidence", report["scope"])

    def test_wrong_uncompressed_size(self):
        sample = bytearray(bundle("python312.dll"))
        offset = len(pe()) + len(zlib.compress(pe())) + 12
        struct.pack_into("!I", sample, offset, 1)
        with self.assertRaisesRegex(ValueError, "compressed binary"):
            tool.inspect(sample)


if __name__ == "__main__":
    unittest.main()
