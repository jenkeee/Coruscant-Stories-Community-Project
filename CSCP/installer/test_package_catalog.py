import hashlib
import importlib.util
import marshal
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile
import zlib

from freeze import catalog_stamp
import package_rc


def make_pyz(module, name='stamp', duplicate=False):
    code = zlib.compress(marshal.dumps(compile(module, 'stamp.py', 'exec')))
    names = [(name, (0, 12, len(code)))]
    if duplicate:
        names += names
    return (b'PYZ\0' + importlib.util.MAGIC_NUMBER
            + (12 + len(code)).to_bytes(4, 'big') + code + marshal.dumps(names))


class CatalogPackageTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.exe = self.root / 'Setup.exe'
        self.exe.write_bytes(b'validated executable')
        self.original = self.exe.read_bytes()
        self.repo = self.root / 'repo'
        self.notices = self.repo / 'LICENSES'
        self.notices.mkdir(parents=True)
        (self.repo / 'LICENSE').write_bytes(b'project MIT')
        (self.repo / 'CREDITS.txt').write_bytes(b'current credits')
        for name in package_rc.REQUIRED_NOTICES:
            (self.notices / name).write_bytes(('repo ' + name).encode())
        # A previous build in the docs folder must never override the checkout.
        (self.root / 'LICENSES').mkdir()
        for name in ('CHANGELOG.txt', 'README_EN.txt', 'LICENSES/NOTICES.txt',
                     'LICENSES/retired.txt', 'CREDITS.txt'):
            (self.root / name).write_text('test', encoding='utf-8')
        (self.root / 'Data').mkdir()
        profile = b'{}'
        (self.root / 'Data/profile.json').write_bytes(profile)
        raw = b'{"format":1,"release":4,"profile":{"size":2,"sha256":"'+hashlib.sha256(profile).hexdigest().encode()+b'"},"files":[]}'
        (self.root / 'Data/catalog.json').write_bytes(raw)
        self.pin = (hashlib.sha256(raw).hexdigest(), len(raw))
        constants = patch.multiple(package_rc, REPO=self.repo,
                                   CATALOG_SHA=self.pin[0], CATALOG_BYTES=self.pin[1])
        constants.start()
        self.addCleanup(constants.stop)

    def invoke(self, cli, output):
        args = (self.exe, self.root, self.root, output)
        if cli:
            with patch.object(sys, 'argv', ['package_rc.py', *map(str, args)]):
                package_rc.main()
        else:
            package_rc.package(*args)

    def scenarios(self, validate, error=None):
        for cli in (False, True):
            with self.subTest(cli=cli):
                output = self.root / f'out-{cli}.zip'
                self.exe.write_bytes(self.original)
                with patch.object(package_rc, 'validate', side_effect=validate):
                    if error:
                        with self.assertRaisesRegex(ValueError, error):
                            self.invoke(cli, output)
                        self.assertFalse(output.exists())
                    else:
                        self.invoke(cli, output)
                        with zipfile.ZipFile(output) as archive:
                            self.assertEqual(archive.read('Setup.exe'), self.original)

    def stamp(self, pin, **kwargs):
        return catalog_stamp(make_pyz(f'"""pin"""\nCATALOG_SHA={pin[0]!r}\nCATALOG_BYTES={pin[1]}', **kwargs))

    def test_matched_pair(self):
        self.scenarios(lambda *a, **k: self.stamp(self.pin))

    def test_checked_in_notices_and_checksums(self):
        (self.notices / 'Additional.TXT').write_bytes(b'additional license')
        self.scenarios(lambda *a, **k: self.stamp(self.pin))
        outputs = [self.root / f'out-{cli}.zip' for cli in (False, True)]
        self.assertEqual(outputs[0].read_bytes(), outputs[1].read_bytes())
        with zipfile.ZipFile(outputs[0]) as z:
            self.assertEqual(z.read('CREDITS.txt'), b'current credits')
            self.assertEqual(z.read('LICENSES/CSCP-MIT.txt'), b'project MIT')
            self.assertEqual(z.read('LICENSES/Additional.TXT'), b'additional license')
            self.assertNotIn('LICENSES/retired.txt', z.namelist())
            for name in package_rc.REQUIRED_NOTICES:
                self.assertEqual(z.read('LICENSES/' + name), ('repo ' + name).encode())
            for name in ('README_EN.txt', 'CHANGELOG.txt'):
                self.assertEqual(z.read(name), b'test')
            names = sorted(set(z.namelist()) - {'SHA256SUMS.txt'})
            self.assertEqual(z.namelist(), names + ['SHA256SUMS.txt'])
            sums = ''.join(hashlib.sha256(z.read(n)).hexdigest() + '  ' + n + '\n'
                           for n in names)
            self.assertEqual(z.read('SHA256SUMS.txt'), sums.encode())
            self.assertEqual(z.getinfo('SHA256SUMS.txt').date_time,
                             z.getinfo('Setup.exe').date_time)

    def test_missing_project_license_or_credits(self):
        for name in ('LICENSE', 'CREDITS.txt'):
            with self.subTest(name=name):
                path = self.repo / name
                original = path.read_bytes()
                path.unlink()
                self.scenarios(lambda *a, **k: self.pin, 'Missing release document')
                path.write_bytes(original)

    def test_missing_notices_do_not_fall_back_to_docs(self):
        self.assertEqual(len(package_rc.REQUIRED_NOTICES), 23)
        self.assertTrue({'CSCP-ASSETS.txt', 'SOURCES.txt', 'Expat.txt', 'libmpdec.txt',
                         'zlib.txt', 'XZ-COPYING.txt', 'OpenSSL-AUTHORS.txt',
                         'OpenSSL-LICENSE.txt'} <= package_rc.REQUIRED_NOTICES)
        for name in ('NOTICES.txt', 'PyKotor.txt', 'Exo2-OFL.txt', 'Native.txt', 'bioware-kaitai-formats.txt'):
            (self.notices / name).unlink()
        self.scenarios(lambda *a, **k: self.pin,
                       r'Missing notices: Exo2-OFL\.txt, NOTICES\.txt, Native\.txt, PyKotor\.txt, bioware-kaitai-formats\.txt')

    def test_empty_documents(self):
        for path in (self.repo / 'LICENSE', self.repo / 'CREDITS.txt',
                     self.notices / 'NOTICES.txt', self.root / 'README_EN.txt'):
            with self.subTest(path=path):
                original = path.read_bytes()
                path.write_bytes(b'\xef\xbb\xbf \r\n\t')
                self.scenarios(lambda *a, **k: self.pin, 'Empty release document')
                path.write_bytes(original)
        (self.notices / 'extra.txt').write_bytes(b'')
        self.scenarios(lambda *a, **k: self.pin, 'Empty release document')

    def test_case_collision_with_project_mit(self):
        (self.notices / 'cscp-Mit.TXT').write_bytes(b'other')
        self.scenarios(lambda *a, **k: self.pin, 'Duplicate release document')

    def test_notice_name_collision(self):
        # Model a case-sensitive checkout even when tests run on Windows.
        original = list(self.notices.iterdir())
        with patch.object(Path, 'iterdir', return_value=original + [self.notices / 'notices.TXT']):
            with self.assertRaisesRegex(ValueError, 'Duplicate release document'):
                package_rc.release_documents(self.root)

    def test_directory_named_like_notice(self):
        (self.notices / 'directory.txt').mkdir()
        self.scenarios(lambda *a, **k: self.pin, 'Invalid release document path')

    def test_old_exe_new_catalog(self):
        self.scenarios(lambda *a, **k: self.stamp(('a' * 64, self.pin[1] - 1)), 'does not match')

    def test_length_only(self):
        self.scenarios(lambda *a, **k: self.stamp((self.pin[0], self.pin[1] + 1)), 'does not match')

    def test_sha_only_same_length(self):
        self.scenarios(lambda *a, **k: self.stamp(('a' * 64, self.pin[1])), 'does not match')

    def test_missing_and_duplicate_stamp(self):
        self.scenarios(lambda *a, **k: self.stamp(self.pin, name='other'), 'missing or ambiguous')
        self.scenarios(lambda *a, **k: self.stamp(self.pin, duplicate=True), 'missing or ambiguous')

    def test_unreadable_or_executable_stamp(self):
        for pyz in (b'invalid', make_pyz('raise RuntimeError("never execute")')):
            self.scenarios(lambda *a, **k: catalog_stamp(pyz), 'Cannot verify embedded Setup stamp')

    def test_replaced_exe_after_validation(self):
        def replace(path, *, read_stamp):
            self.assertTrue(read_stamp)
            self.assertEqual(path.read_bytes(), self.original)
            self.exe.write_bytes(b'replacement')
            return self.pin

        self.scenarios(replace, 'changed after validation')

    def test_replaced_exe_during_zip_is_removed(self):

        def replace_before_open(archive, name, mode='r', *args, **kwargs):
            if getattr(name, 'filename', None) == 'Setup.exe':
                self.exe.write_bytes(b'replacement')
            return original_open(archive, name, mode, *args, **kwargs)

        original_open = zipfile.ZipFile.open
        with patch.object(zipfile.ZipFile, 'open', replace_before_open):
            self.scenarios(lambda *a, **k: self.pin, 'ZIP mismatch: Setup.exe')

    def test_existing_output_preserved(self):
        output = self.root / 'existing.zip'
        output.write_bytes(b'original')
        with patch.object(package_rc, 'validate') as validate:
            for cli in (False, True):
                with self.assertRaises(FileExistsError):
                    self.invoke(cli, output)
                self.assertEqual(output.read_bytes(), b'original')
            validate.assert_not_called()
