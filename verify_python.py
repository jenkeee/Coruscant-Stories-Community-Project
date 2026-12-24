"""Read-only check for the English um.vision release, CPython 3.12.

Run: python -I verify_python.py SOURCE_DIRECTORY EXE_OR_ZIP
The source directory is the project root (CSCP or RF), not its parent.
Checks the exact release EXE and local first-party Python code. This does
not reproduce the entire executable or validate external dependencies.
No application module is imported or executed.
"""
import argparse
import hashlib
from importlib.util import MAGIC_NUMBER
import marshal
from pathlib import Path
import struct
import sys
import zipfile
import zlib

# The pinned file hashes must match before reading marshalled bytecode.
PIN = {
    'Setup.exe': '3092f33077e4e62e2251d897abfb016a2f7165d2936b4a0d9e58d39d5bead17d',
    'K1ResolutionFix.exe': '7bd1e7112dcd894cc9a6927ea4c65e2c4e400f14bb2e24a2b4159c5bcbf04dd8',
}
COOKIE = struct.Struct('!8sIIII64s')
ROW = struct.Struct('!IIIIBc')


def read_release(path, name):
    if path.suffix.lower() == '.zip':
        with zipfile.ZipFile(path) as archive:
            if archive.namelist().count(name) != 1 or archive.getinfo(name).file_size > 32 << 20:
                raise ValueError('Missing or unexpected release EXE')
            return archive.read(name)
    if path.stat().st_size > 32 << 20:
        raise ValueError('Unexpected file size')
    return path.read_bytes()


def modules(payload, entry):
    magic, size, offset, length, version, _ = COOKIE.unpack_from(payload, -COOKIE.size)
    if magic != b'MEI\014\013\012\013\016' or version != 312:
        raise ValueError('Unexpected PyInstaller release')
    start = len(payload) - size
    cursor = start + offset
    found = {}
    while cursor < start + offset + length:
        step, pos, packed, raw, compressed, _ = ROW.unpack_from(payload, cursor)
        name = payload[cursor + ROW.size:cursor + step].rstrip(b'\0').decode()
        if name in (entry, 'PYZ.pyz'):
            body = payload[start + pos:start + pos + packed]
            found[name] = zlib.decompress(body) if compressed else body
            if len(found[name]) != raw:
                raise ValueError('Unexpected size for ' + name)
        cursor += step
    pyz = found['PYZ.pyz']
    if pyz[:8] != b'PYZ\0' + MAGIC_NUMBER:
        raise ValueError('Wrong Python bytecode version')
    index = dict(marshal.loads(pyz[int.from_bytes(pyz[8:12], 'big'):]))
    return found[entry], pyz, index


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('program', type=Path)
    args = parser.parse_args()
    if sys.implementation.name != 'cpython' or sys.version_info[:2] != (3, 12):
        parser.error('Use CPython 3.12, preferably the original build version 3.12.10')
    root = args.source
    if (root / 'installer/setup.pyw').is_file():
        root = root / 'installer'
        name, script = 'Setup.exe', 'setup.pyw'
        files = 'engine folder_data merge review_bridge setup_language setup_report stamp steam_k1 win_style win_view'
    elif (root / 'onefile.py').is_file():
        name, script = 'K1ResolutionFix.exe', 'onefile.py'
        files = 'controller engine game_gui native_layout presentation settings steam_start steam_ui swoop windows_host'
    else:
        parser.error('Expected an extracted CSCP or RF source directory')
    data = read_release(args.program, name)
    if hashlib.sha256(data).hexdigest() != PIN[name]:
        raise ValueError('Not the exact published file. Bytecode was not read.')
    entry, pyz, table = modules(data, Path(script).stem)
    checks = [(script, entry)]
    for mod in files.split() + ['um_shared', 'um_shared.metrics']:
        kind, start, size = table[mod]
        source = mod.replace('.', '/') + ('/__init__.py' if kind == 1 else '.py')
        checks.append((source, zlib.decompress(pyz[start:start + size])))
    for path, obj in checks:
        # Keep the frozen code object's relative Windows filename.
        rebuilt = compile((root / path).read_bytes(), path.replace('/', chr(92)), 'exec',
                          dont_inherit=True, optimize=0)
        # Compare bytecode, nested objects, constants and position tables.
        # Marshal v2 avoids differences in shared-object references.
        if marshal.dumps(rebuilt, 2) != marshal.dumps(marshal.loads(obj), 2):
            raise ValueError('Compiled code differs: ' + path)
        print('MATCH', path)
    print(f'{name}: SHA-256 verified. {len(checks)} Python code objects match at module level.')
    print('This is not a full executable rebuild.')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, OSError, zipfile.BadZipFile) as exc:
        sys.exit('FAIL: ' + str(exc))
