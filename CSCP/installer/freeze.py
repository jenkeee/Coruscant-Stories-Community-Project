"""Clean Windows build. Run without game content or previous builds."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
MODULES = {'engine','folder_data','merge','review_bridge','setup_language',
           'setup_report','stamp','steam_k1','win_view','win_style','um_shared','um_shared.metrics'}
GENERATED = {'panel.bmp','panel.json'}
ASSETS = GENERATED | {'setup.ico','UM-Detail.svg','umblack.webp','Exo2-Variable.ttf',
          'RussoOne-Regular.ttf','Exo2-Italic-Variable.ttf','Exo2-OFL.txt','RussoOne-OFL.txt'}


def validate(exe, *, read_stamp=False, generated=None):
    from PyInstaller import __version__
    from PyInstaller.archive.readers import CArchiveReader

    class StampArchive(CArchiveReader):
        @classmethod
        def _parse_toc(cls, data):
            # The pinned reader silently collapses duplicate CArchive names.
            import struct
            seen_pyz = False
            cursor = 0
            while cursor < len(data):
                size, _, _, _, _, kind = struct.unpack_from(cls._TOC_ENTRY_FORMAT, data, cursor)
                end = cursor + size
                if size <= cls._TOC_ENTRY_LENGTH or end > len(data):
                    raise ValueError('Malformed Setup archive table')
                name = data[cursor + cls._TOC_ENTRY_LENGTH:end].rstrip(b'\0')
                if name.lower().replace(b'\\', b'/') in (b'stamp', b'stamp.py', b'stamp.pyc'):
                    raise ValueError('Ambiguous embedded stamp outside PYZ')
                if kind == b'z' or name.lower() == b'pyz.pyz':
                    if seen_pyz or name != b'PYZ.pyz' or kind != b'z':
                        raise ValueError('Ambiguous Setup PYZ')
                    seen_pyz = True
                cursor = end
            return super()._parse_toc(data)

    if read_stamp and __version__ != '6.22.3':
        raise ValueError('Setup stamp inspection requires PyInstaller 6.22.3')
    reader = (StampArchive if read_stamp else CArchiveReader)(str(exe))
    pins = catalog_stamp(reader.extract('PYZ.pyz')) if read_stamp else None
    embedded = reader.open_embedded_archive('PYZ.pyz')
    if 'setup' not in reader.toc or not MODULES <= set(embedded.toc):
        raise ValueError('Missing installer code')
    excluded = {'um_ui','export_um_art','win_capture','pyside2','pyside6',
                'pyqt5','pyqt6','shiboken2','shiboken6'}
    excluded.update(('pil','make_setup_panel'))
    if {'um_shared.paint','um_shared.lock'}.intersection(embedded.toc):
        raise ValueError('Build-only UM modules in Setup')
    if excluded.intersection(k.partition('.')[0].casefold() for k in embedded.toc):
        raise ValueError('Reference or developer module in native Setup')
    assets = {}
    for key in reader.toc:
        path = key.replace(chr(92), '/')
        low = path.lower()
        if any(tag in low for tag in ('pyside', 'pyqt', 'shiboken', 'qt6', 'qt5')):
            raise ValueError('Qt dependency in native build: '+path)
        if (low.startswith(('mod/','data/')) or low.endswith(
                ('stories.zip','opengl32.dll','profile.json','catalog.json',
                 '.mod','.tga','.tpc','.ncs','.tlk','.2da','.dlg','.mdl','.mdx','.bsdiff'))):
            raise ValueError('Unexpected mod content: '+path)
        if path.startswith('assets/'):
            assets[path[7:]] = key
    if set(assets) != ASSETS:
        raise ValueError('Unexpected or missing presentation assets')
    from um_shared.lock import verify
    verify(HERE/'assets')

    def check_bytes(folder):
        for name,key in assets.items():
            parent = folder if name in GENERATED else HERE/'assets'
            if reader.extract(key) != (parent/name).read_bytes():
                raise ValueError('Asset mismatch: '+name)

    if generated is not None:
        check_bytes(generated)
    else:
        # The packer rebuilds the art in isolation. Never trust a stale preview.
        from make_setup_panel import generate
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            generate(HERE/'assets',Path(tmp))
            check_bytes(Path(tmp))
    return pins


def catalog_stamp(pyz):
    """Read the fixed two-constant stamp format; never execute the module."""
    import importlib.util
    import marshal
    import re
    import types
    import zlib

    try:
        if pyz[:8] != b'PYZ\0' + importlib.util.MAGIC_NUMBER:
            raise ValueError('unsupported Python bytecode')
        toc_offset = int.from_bytes(pyz[8:12], 'big')
        if not 12 <= toc_offset < len(pyz):
            raise ValueError('invalid PYZ table offset')
        entries = marshal.loads(pyz[toc_offset:])
        if not isinstance(entries, list):
            raise ValueError('unexpected PYZ table format')
        stamps = [entry for name, entry in entries if name.casefold() == 'stamp']
        if len(stamps) != 1 or ('stamp', stamps[0]) not in entries:
            raise ValueError('missing or ambiguous stamp module')
        kind, offset, size = stamps[0]
        if kind != 0 or not (12 <= offset < offset + size <= toc_offset):
            raise ValueError('invalid stamp entry')
        decoder = zlib.decompressobj()
        raw = decoder.decompress(pyz[offset:offset + size], 4096)
        if not decoder.eof or decoder.unused_data:
            raise ValueError('invalid stamp compressed data')
        code = marshal.loads(raw)
        if not isinstance(code, types.CodeType):
            raise ValueError('stamp is not a module')
        doc, digest, length, end = code.co_consts
        if (type(doc) is not str or type(digest) is not str
                or not re.fullmatch('[0-9a-f]{64}', digest)
                or type(length) is not int or length <= 0 or end is not None):
            raise ValueError('invalid stamp constants')
        expected = compile(f'{doc!r}\nCATALOG_SHA = {digest!r}\nCATALOG_BYTES = {length}', '<stamp>', 'exec',
                           dont_inherit=True, optimize=0)
        if any(getattr(code, field) != getattr(expected, field) for field in (
            'co_code', 'co_consts', 'co_names', 'co_flags', 'co_exceptiontable',
            'co_nlocals', 'co_freevars', 'co_cellvars'
        )):
            raise ValueError('unexpected stamp instructions')
        return digest, length
    except (AttributeError, EOFError, TypeError, ValueError, zlib.error) as exc:
        raise ValueError(f'Cannot verify embedded Setup stamp: {exc}') from exc


def build(out):
    if sys.platform != 'win32' or sys.maxsize < 2**32 or sys.version_info[:3] != (3,12,10):
        raise RuntimeError('Use Windows x64 and CPython 3.12.10 x64')
    out.mkdir(parents=True,exist_ok=False)
    from um_shared.lock import record
    from make_setup_panel import generate
    record(HERE/'assets',out,'CSCP')
    generated=out/'art'
    generate(HERE/'assets',generated)
    options = [
        sys.executable,'-m','PyInstaller','--onefile','--windowed','--noupx',
        '--name','Setup','--icon',str(HERE/'assets'/'setup.ico'),
        '--paths',str(HERE),'--workpath',str(out/'work'),
        '--specpath',str(out),'--distpath',str(out/'dist'),
    ]
    for name in sorted(ASSETS):
        parent = generated if name in GENERATED else HERE/'assets'
        options.extend(['--add-data',str(parent/name)+os.pathsep+'assets'])
    for name in ('PySide6','shiboken6','um_ui','um_shared.paint','make_setup_panel','numpy','matplotlib','scipy','tkinter','PIL','IPython','pytest'):
        options.extend(['--exclude-module',name])
    env = dict(os.environ,PYKOTOR_SKIP_MDL_PATCH='1',PYTHONHASHSEED='0')
    # Windows 10/11 supply UCRT. Never collect Windows Performance Toolkit binaries.
    env['PATH'] = os.pathsep.join(str(p) for p in (
        Path(sys.executable).parent, Path(sys.base_prefix),
        Path(os.environ['SystemRoot'])/'System32', Path(os.environ['SystemRoot'])))
    from PyInstaller import __file__ as pyinstaller_file
    loader = Path(pyinstaller_file).parent/'bootloader/Windows-64bit-intel/runw.exe'
    import runpy
    startup = Path(__file__).resolve().parent.parent / 'startup'
    runpy.run_path(str(startup/'guard.py'))['verify'](loader, startup)
    subprocess.run(options+[str(HERE/'setup.pyw')],check=True,cwd=out,env=env)
    exe = out/'dist'/'Setup.exe'
    validate(exe,generated=generated)
    print(hashlib.sha256(exe.read_bytes()).hexdigest(),exe)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('new_output_directory',type=Path)
    build(parser.parse_args().new_output_directory.resolve())
