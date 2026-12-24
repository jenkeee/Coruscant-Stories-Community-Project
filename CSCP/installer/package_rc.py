"""Build the player ZIP. Only README_EN.txt and CHANGELOG.txt come from docs.

The source checkout supplies LICENSE, CREDITS.txt and all LICENSES/*.txt.
"""
import argparse
import hashlib
from pathlib import Path
import shutil
import stat
from tempfile import TemporaryDirectory
import zipfile

from folder_data import FolderData
from freeze import validate
from stamp import CATALOG_SHA, CATALOG_BYTES

REPO = Path(__file__).resolve().parents[1]
REQUIRED_NOTICES = frozenset({
    'CSCP-ASSETS.txt', 'SOURCES.txt', 'Exo2-OFL.txt', 'GPL-3.0.txt', 'NOTICES.txt', 'PLY.txt', 'PyInstaller.txt',
    'PyKotor.txt', 'Python.txt', 'RussoOne-OFL.txt', 'Native.txt', 'bioware-kaitai-formats.txt',
    'bsdiff4.txt', 'colorama.txt', 'defusedxml.txt', 'kaitaistruct.txt',
    'typing_extensions.txt', 'Expat.txt', 'libmpdec.txt', 'zlib.txt',
    'XZ-COPYING.txt', 'OpenSSL-AUTHORS.txt', 'OpenSSL-LICENSE.txt',
})


def _check_document_path(path, *, directory=False):
    try:
        info = path.lstat()
    except FileNotFoundError as exc:
        raise ValueError('Missing release document: ' + path.name) from exc
    expected = stat.S_ISDIR if directory else stat.S_ISREG
    if (not expected(info.st_mode) or
            getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
        raise ValueError('Invalid release document path: ' + path.name)


def release_documents(docs):
    folder = REPO / 'LICENSES'
    _check_document_path(folder, directory=True)
    notices = sorted((p for p in folder.iterdir() if p.suffix.casefold() == '.txt'),
                     key=lambda p: p.name)
    documents = {'README_EN.txt': docs / 'README_EN.txt',
                 'CHANGELOG.txt': docs / 'CHANGELOG.txt',
                 'CREDITS.txt': REPO / 'CREDITS.txt',
                 'LICENSES/CSCP-MIT.txt': REPO / 'LICENSE'}
    names = {name.casefold() for name in documents}
    for path in notices:
        if any(c in '\\:<>"|?*' or ord(c) < 32 for c in path.name):
            raise ValueError('Invalid notice name: ' + repr(path.name))
        name = 'LICENSES/' + path.name
        if name.casefold() in names:
            raise ValueError('Duplicate release document: ' + name)
        names.add(name.casefold())
        documents[name] = path
    missing = REQUIRED_NOTICES.difference(p.name for p in notices)
    if missing:
        raise ValueError('Missing notices: ' + ', '.join(sorted(missing)))
    return documents


def document_sha(path):
    _check_document_path(path)
    raw = path.read_bytes()
    if not raw.removeprefix(b'\xef\xbb\xbf').strip():
        raise ValueError('Empty release document: ' + path.name)
    return hashlib.sha256(raw).hexdigest()


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def package(exe,inputs,docs,output):
    if output.exists():
        raise FileExistsError(output)
    # PyInstaller opens the archive more than once. Inspect a private snapshot
    # and pin its digest to the actual ZIP entry checked at the end.
    with TemporaryDirectory(prefix='cs-setup-check-') as tmp:
        snapshot = Path(tmp) / 'Setup.exe'
        shutil.copyfile(exe, snapshot)
        exe_sha = sha(snapshot)
        try:
            embedded = validate(snapshot, read_stamp=True)
        except Exception as exc:
            raise ValueError(f'Cannot validate Setup.exe: {exc}') from exc
    catalog = (inputs / 'Data/catalog.json').read_bytes()
    actual = (hashlib.sha256(catalog).hexdigest(), len(catalog))
    if embedded != (CATALOG_SHA, CATALOG_BYTES) or embedded != actual:
        raise ValueError('Setup.exe embedded stamp does not match the build stamp and Data/catalog.json')
    if sha(exe) != exe_sha:
        raise ValueError('Setup.exe changed after validation')

    data = FolderData(inputs,CATALOG_SHA,CATALOG_BYTES)
    data.verify()
    files = {'Setup.exe':exe, 'Data/catalog.json':inputs/'Data/catalog.json',
             'Data/profile.json':inputs/'Data/profile.json'}
    for rel,_ in data.files.values():
        files[rel]=inputs/rel
    documents = release_documents(docs)
    files.update(documents)
    checks = {name: document_sha(path) if name in documents else sha(path)
              for name, path in sorted(files.items())}
    if checks['Setup.exe'] != exe_sha:
        raise ValueError('Setup.exe changed after validation')
    if checks['Data/catalog.json']!=CATALOG_SHA:
        raise ValueError('Changed catalog')
    for key,(name,_) in data.files.items():
        if checks[name]!=key:
            raise ValueError('Changed mod file: '+name)
    data.verify()
    sums=''.join(v+'  '+k+'\n' for k,v in checks.items()).encode('utf-8')
    with output.open('xb') as dest:
        try:
            with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
                for name in checks:
                    path = files[name]
                    info=zipfile.ZipInfo(name)
                    info.create_system=0
                    info.external_attr=0x20
                    info.compress_type=zipfile.ZIP_STORED if name=='Setup.exe' else zipfile.ZIP_DEFLATED
                    with archive.open(info,'w') as stream,path.open('rb') as source:
                        shutil.copyfileobj(source,stream,1024*1024)
                # Use the same fixed ZIP timestamp for the checksum file.
                info = zipfile.ZipInfo('SHA256SUMS.txt')
                info.create_system = 0
                info.external_attr = 0x20
                info.compress_type = zipfile.ZIP_DEFLATED
                archive.writestr(info, sums)
        except BaseException:
            dest.close()
            output.unlink(missing_ok=True)
            raise
    try:
        with zipfile.ZipFile(output) as archive:
            if len(archive.infolist())!=len(checks)+1 or archive.read('SHA256SUMS.txt')!=sums:
                raise ValueError('Inventory mismatch')
            for name,expected in checks.items():
                with archive.open(name) as f:
                    if hashlib.file_digest(f,'sha256').hexdigest()!=expected:
                        raise ValueError('ZIP mismatch: '+name)
    except BaseException:
        output.unlink(missing_ok=True)
        raise
    print('Verified',len(checks),'files plus checksums.',sha(output),output)


def main():
    a=argparse.ArgumentParser(description=__doc__)
    for name in ('exe','inputs','docs','output'):
        a.add_argument(name,type=Path)
    args=a.parse_args()
    package(**vars(args))


if __name__=='__main__':
    main()
