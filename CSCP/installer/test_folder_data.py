"""Portable tests. No game, GUI or network."""
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from folder_data import FolderData, PackageError, distribution_root


def sha(b):
    return hashlib.sha256(b).hexdigest()


class FolderTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / '\u041c\u043e\u0439 \u043c\u043e\u0434'
        (self.root/'Data').mkdir(parents=True)
        (self.root/'Mod').mkdir()
        self.blob = self.root/'Mod/sample.txt'
        self.blob.write_bytes(b'original')
        self.profile = self.root/'Data/profile.json'
        self.profile.write_bytes(b'{"release":4}')
        self.index = self.root/'Data/catalog.json'
        self.item = dict(path='Mod/sample.txt', size=8, sha256=sha(b'original'))
        self.pin()

    def pin(self):
        value = dict(format=1, release=4, files=[self.item], profile=dict(
            size=self.profile.stat().st_size, sha256=sha(self.profile.read_bytes())))
        data = json.dumps(value).encode()
        self.index.write_bytes(data)
        self.args = (self.root, sha(data), len(data))

    def test_from_executable(self):
        with patch.object(sys, 'frozen', True, create=True), patch.object(
                sys, 'executable', str(self.root/'Setup.exe')):
            self.assertEqual(distribution_root(), self.root)

    def test_valid(self):
        d = FolderData(*self.args)
        d.verify()
        self.assertEqual(d.profile()['release'],4)
        self.assertEqual(d.read(self.item['sha256']),b'original')
        self.assertEqual(d.size(self.item['sha256']),8)

    def test_missing(self):
        self.blob.unlink()
        with self.assertRaisesRegex(PackageError,'sample.txt'):
            FolderData(*self.args).verify()

    def test_wrong_catalog(self):
        self.index.write_bytes(b'bad')
        with self.assertRaisesRegex(PackageError,'catalog.json'):
            FolderData(*self.args)

    def test_changed_profile(self):
        d = FolderData(*self.args)
        self.profile.write_bytes(b'{"release":3}')
        with self.assertRaisesRegex(PackageError,'profile.json'):
            d.profile()

    def test_after_check(self):
        d = FolderData(*self.args)
        d.verify()
        self.blob.write_bytes(b'modified')
        with self.assertRaisesRegex(PackageError,'sample.txt'):
            d.read(self.item['sha256'])
        with self.assertRaises(PackageError):
            d.verify()

    def test_oversize(self):
        self.blob.write_bytes(b'originalx')
        with self.assertRaises(PackageError):
            FolderData(*self.args).read(self.item['sha256'])

    def test_other_file_is_ignored(self):
        other = self.root/'Mod/extra.exe'
        other.write_bytes(b'unknown')
        d = FolderData(*self.args)
        d.verify()
        with self.assertRaises(KeyError):
            d.read(sha(b'unknown'))

    def test_cancel_before_write(self):
        def stop():
            raise RuntimeError('Cancelled')
        with self.assertRaisesRegex(RuntimeError,'Cancelled'):
            FolderData(*self.args).verify(stop)

    def test_traversal(self):
        for bad in ('Mod/../file','Mod/a:b','Mod/a\\b','Mod//file','/root'):
            self.item['path']=bad
            self.pin()
            with self.assertRaises(PackageError):
                FolderData(*self.args).verify()

    def test_hardlink(self):
        try:
            os.link(self.blob,self.root/'second')
        except OSError:
            self.skipTest('Hard links unavailable')
        with self.assertRaises(PackageError):
            FolderData(*self.args).verify()

    def test_symlink(self):
        self.blob.rename(self.root/'second')
        try:
            self.blob.symlink_to(self.root/'second')
        except OSError:
            self.skipTest('Symbolic links unavailable')
        with self.assertRaises(PackageError):
            FolderData(*self.args).verify()


if __name__ == '__main__':
    unittest.main()
