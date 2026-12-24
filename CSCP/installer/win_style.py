"""Setup-only controls within the common RF/CSCP Win32 design."""
from functools import lru_cache
import json
from pathlib import Path
import struct

from um_shared.metrics import (ART_SCALE, BADGE, BLUE, BRAND, BROWSE, FIELD, FIELD_LABEL, GAP,
                               HEIGHT, INK, MUTED, PAD, PATH_BOX, PRIMARY, RED,
                               SECONDARY, STATES, STATUS, TONES, WIDTH, fit_scale)

ASSETS = Path(__file__).parent / 'assets'
INNER, STATUS_Y = STATUS[2], STATUS[1]
TIPS = ('Close KOTOR and select the folder containing swkotor.exe.',
        'Start a new game after installing. Keep your existing saves.',
        'Setup checks for conflicts before it changes any files.')
MODES = (('Normal','Experience the battle as the designer intended.'),
         ('Easy','Face a slightly easier battle on Coruscant.'))
RECT = dict(header=(0,0,WIDTH,124), footer=(0,420,WIDTH,HEIGHT-420),
            title=(FIELD_LABEL[0],FIELD_LABEL[1]-14,INNER,28), platform=BADGE, input=FIELD, path=PATH_BOX,
            browse=BROWSE, brand=BRAND, status=STATUS,
            tips=(PAD,217,INNER,124), normal=(PAD,172,268,114), easy=(316,172,268,114),
            mode_note=(PAD,300,INNER,31), bar=(PAD,346,INNER,4),
            details=(PAD,165,INNER,176), report=(PAD,304,429,32), copy=(474,304,110,32),
            first=(PAD,169,INNER,76), second=(PAD,255,INNER,76))
FOLDER_TITLE = 'Choose your game folder'
HOME_TITLE = (PAD, RECT['title'][1], BADGE[0]-PAD-GAP, RECT['title'][3])
HOME_ACTIONS = ('Check','Remove mod…','Exit')


def actions(labels):
    """Controller order is primary first. Visual order is left to right reversed."""
    x = WIDTH - PAD
    two = len(labels)==2 and labels[0] not in ('Cancel','Back','Select Folder')
    for i, caption in enumerate(labels):
        primary = i == 0 and caption not in ('Cancel','Back')
        if two:
            yield caption, (PRIMARY,SECONDARY)[i], primary
            continue
        width = ((144,148,80)[i] if len(labels)==3 else
                 180 if caption=='Select Folder' else PRIMARY[2] if primary else 128)
        x -= width
        yield caption, (x,PRIMARY[1],width,PRIMARY[3]), primary
        x -= GAP


def split_report(text, root=''):
    message, sep, path = text.rpartition('\n\nLocal error report\n')
    ok = sep and path.strip() and '\n' not in path.strip()
    return ((message if ok else text) + ('\n\n'+root if root else ''),
            path.strip() if ok else '')


def required_tiles():
    """Only require reachable controls. Future shared sprites may coexist."""
    yield 'panel', (WIDTH, HEIGHT)
    yield 'home-panel', (WIDTH, HEIGHT)
    yield 'folder-label', HOME_TITLE[2:]
    for name in ('header','footer','brand','tips','platform'):
        yield name, RECT[name][2:]
    for name in ('field','field-focus'):
        yield name, FIELD[2:]
    for tone in TONES:
        yield 'status-'+tone, STATUS[2:]
    for name,_ in MODES:
        for state in ('idle','hot','checked'):
            yield name+'-'+state, RECT[name.lower()][2:]
    for state in STATES:
        yield f'Browse-{BROWSE[2]}-{state}', BROWSE[2:]
        for labels in (HOME_ACTIONS, ('Back','Close'), ('Cancel',), ('Finish',),
                       ('Install','Back'), ('Remove','Back'), ('Continue','Back'),
                       ('Update','Back'), ('Recover','Back'), ('Close','Back')):
            for label,rect,_ in actions(labels):
                yield f'{label}-{rect[2]}-{state}',rect[2:]


def validate_artwork(assets):
    """Check 24-bit BMP dimensions and logical sprite coordinates before GDI loads it."""
    path = assets/'panel.bmp'
    with path.open('rb') as stream:
        header = stream.read(54)
    if len(header)!=54 or header[:2]!=b'BM':
        raise ValueError('Invalid UM panel header')
    offset, info, w, h, planes, depth, compression = struct.unpack_from('<IIiiHHI',header,10)
    if (info<40 or offset<14+info or w!=WIDTH*ART_SCALE or h<=0 or h%ART_SCALE
            or (planes,depth,compression)!=(1,24,0)
            or offset+((3*w+3)//4*4)*h != path.stat().st_size):
        raise ValueError('Invalid UM panel format')
    entries = json.loads((assets/'panel.json').read_text(encoding='utf-8-sig'))
    if not isinstance(entries,dict):
        raise ValueError('Invalid UM panel index')
    tiles = {}
    for key, rect in entries.items():
        if not (isinstance(rect,list) and len(rect)==4 and all(type(n) is int for n in rect)):
            raise ValueError(f'Invalid UM panel coordinates: {key}')
        x,y,cw,ch = rect
        if not (0<=x<x+cw<=WIDTH and 0<=y<y+ch<=h//ART_SCALE):
            raise ValueError(f'UM tile outside bitmap: {key}')
        tiles[key] = tuple(rect)
    for key,size in required_tiles():
        if key not in tiles or tiles[key][2:]!=tuple(size):
            raise ValueError(f'Missing or incorrectly sized UM tile: {key}')
    return tiles


@lru_cache(maxsize=1)
def artwork():
    try:
        return validate_artwork(ASSETS)
    except FileNotFoundError as exc:
        raise FileNotFoundError('Missing panel.bmp or panel.json. Prepare the preview with '
                                'make_setup_panel.py --preview before running from source.') from exc
