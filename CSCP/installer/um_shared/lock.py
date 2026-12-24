"""Build-only gate. Both repositories pin the same files and design inputs."""
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent
FILES=('__init__.py','metrics.py','paint.py','lock.py')
ART=('UM-Detail.svg','umblack.webp','Exo2-Variable.ttf','Exo2-Italic-Variable.ttf','RussoOne-Regular.ttf')


def fingerprint(assets):
    entries={}
    for path in [*(ROOT/f for f in FILES), *(assets/f for f in ART)]:
        data=path.read_bytes()
        if path.suffix in ('.py','.svg'):
            data=data.replace(b'\r\n',b'\n')
        entries[path.name]=hashlib.sha256(data).hexdigest()
    data=json.dumps(entries,sort_keys=True,separators=(',',':')).encode('ascii')
    return {'version':'UM-Win32-01','files':entries,'style_sha256':hashlib.sha256(data).hexdigest()}


def verify(assets):
    actual=fingerprint(assets)
    if actual!=json.loads((ROOT/'style.lock.json').read_text(encoding='ascii')):
        raise RuntimeError('UM style hash mismatch. Review the shared change in both apps.')
    return actual


def record(assets,output,component):
    from PIL import __version__
    if __version__!='13.0.0':
        raise RuntimeError('Use the pinned Pillow build dependency.')
    values=dict(verify(assets),component=component,pillow=__version__,python=sys.version.split()[0])
    with (output/'um-style.json').open('x',encoding='ascii',newline='\n') as stream:
        json.dump(values,stream,sort_keys=True,indent=2)
        stream.write('\n')
