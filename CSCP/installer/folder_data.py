"""Read only named files from the two directories next to Setup.exe."""
import hashlib
import json
from pathlib import Path
import stat
import sys


class PackageError(ValueError):
    """Report a relative distribution path, never a personal absolute path."""


def distribution_root():
    if getattr(sys, 'frozen', False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def _check_path(root, relative):
    parts = relative.split('/')
    path = root
    for part in parts:
        if part in ('', '.', '..') or any(c in part for c in '\\:\x00') or part.endswith((' ', '.')):
            raise PackageError('Invalid file name in the catalog.')
        path = path / part
        state = path.lstat()
        if stat.S_ISLNK(state.st_mode) or getattr(state, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise PackageError('Extract the mod without links or junctions. Check ' + relative)
    if not stat.S_ISREG(state.st_mode) or state.st_nlink != 1:
        raise PackageError('Expected a separate file for ' + relative)
    return path


def _checked(root, name, size, expected, *, stream=False, poll=None):
    try:
        path = _check_path(root, name)
        with path.open('rb') as f:
            if stream:
                count = 0
                digest = hashlib.sha256()
                while block := f.read(1024*1024):
                    if poll is not None:
                        poll()
                    count += len(block)
                    if count > size:
                        break
                    digest.update(block)
                actual = digest.hexdigest()
                data = None
            else:
                data = f.read(size + 1)
                count = len(data)
                actual = hashlib.sha256(data).hexdigest()
    except OSError as exc:
        raise PackageError('Cannot read ' + name + '. Extract the entire download into a new folder.') from exc
    if count != size or actual != expected:
        raise PackageError('Wrong or damaged file: ' + name + '. Extract a fresh copy of the same release.')
    return data


class FolderData:
    def __init__(self, root, catalog_sha, catalog_bytes):
        self.root = Path(root).resolve(strict=True)
        self._catalog = (catalog_bytes, catalog_sha)
        raw = _checked(self.root, 'Data/catalog.json', *self._catalog)
        meta = json.loads(raw)
        if meta['format'] != 1 or meta['release'] != 4:
            raise PackageError('This version of Setup requires Coruscant Stories data 4.')
        self._profile = (meta['profile']['size'], meta['profile']['sha256'])
        self.files = {}
        names = set()
        for row in meta['files']:
            name, size, key = row['path'], row['size'], row['sha256']
            if (not name.startswith('Mod/') or name.casefold() in names or key in self.files
                    or type(size) is not int or size < 0):
                raise PackageError('Invalid file catalog.')
            self.files[key] = (name, size)
            names.add(name.casefold())

    def profile(self):
        return json.loads(_checked(self.root, 'Data/profile.json', *self._profile))

    def size(self, key):
        return self.files[key][1]

    def read(self, key):
        # Validate the bytes actually returned, even after the initial check.
        name, size = self.files[key]
        return _checked(self.root, name, size, key)

    def verify(self, poll=None):
        _checked(self.root, 'Data/catalog.json', *self._catalog, stream=True)
        _checked(self.root, 'Data/profile.json', *self._profile, stream=True)
        for key, (name, size) in self.files.items():
            _checked(self.root, name, size, key, stream=True, poll=poll)
