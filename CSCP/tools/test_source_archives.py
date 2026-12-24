"""Offline and mocked-network tests. No requests are sent."""

from contextlib import redirect_stdout
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import source_archives as check


class SourceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.directory = root / "sources"
        self.manifest = root / "sources.json"
        self.data = b"fixture"
        self.item = dict(name="source-1.0.tar.gz", url="https://example.invalid/src",
                         sha256=hashlib.sha256(self.data).hexdigest())
        self.dest = self.directory / self.item["name"]
        self.output = io.StringIO()
        opener = patch.object(check, "build_opener")
        self.network = opener.start()
        self.addCleanup(opener.stop)

    def verify(self, *rows, download=False):
        self.manifest.write_text(json.dumps(rows or [self.item]), encoding="utf-8")
        with redirect_stdout(self.output):
            return check.run(self.directory, manifest=self.manifest, download=download)

    def test_missing_offline_lists_all(self):
        self.assertEqual(self.verify(self.item, dict(self.item, name="second.zip")), 1)
        self.assertIn("MISSING source-1.0.tar.gz", self.output.getvalue())
        self.assertIn("MISSING second.zip", self.output.getvalue())
        self.network.assert_not_called()
        self.assertFalse(self.directory.exists())

    def test_existing_and_wrong_digest_no_overwrite(self):
        self.directory.mkdir()
        for data, expected in [(self.data, 0), (b"other", 1)]:
            self.dest.write_bytes(data)
            self.assertEqual(self.verify(download=True), expected)
            self.assertEqual(self.dest.read_bytes(), data)
        self.network.assert_not_called()

    def test_download_in_chunks(self):
        self.network.return_value.open.return_value = io.BytesIO(self.data)
        with patch.object(check, "CHUNK", 2):
            self.assertEqual(self.verify(download=True), 0)
        self.network.return_value.open.assert_called_once_with(self.item["url"], timeout=60)
        self.assertEqual(list(self.directory.iterdir()), [self.dest])
        self.assertEqual(self.dest.read_bytes(), self.data)

    def test_bad_download_removed(self):
        self.network.return_value.open.return_value = io.BytesIO(b"bad")
        self.assertEqual(self.verify(download=True), 1)
        self.assertEqual(list(self.directory.iterdir()), [])

    def test_concurrent_file_preserved(self):
        def raced(*args, **kwargs):
            self.dest.write_bytes(b"concurrent")
            return io.BytesIO(self.data)
        self.network.return_value.open.side_effect = raced
        self.assertEqual(self.verify(download=True), 1)
        self.assertEqual(self.dest.read_bytes(), b"concurrent")
        self.assertEqual(list(self.directory.iterdir()), [self.dest])

    def test_reject_unsafe_manifest_before_any_network(self):
        cases = [dict(name=n) for n in ("../bad", "/bad", "sub/file", "C:\\bad", "a:b", "CON.txt",
                                        "a.", "..", "SOURCE-1.0.tar.gz")]
        cases.extend([dict(name="next", sha256="wrong"), dict(name="next", url="http://example.invalid")])
        for item in cases:
            with self.subTest(**item), self.assertRaises(ValueError):
                self.verify(self.item, dict(self.item, **item), download=True)
        self.network.assert_not_called()

    def test_reject_downgrade(self):
        with self.assertRaises(ValueError):
            check.SecureRedirect().redirect_request(None, None, 301, None, None, "http://example.invalid")


if __name__ == "__main__":
    unittest.main()
