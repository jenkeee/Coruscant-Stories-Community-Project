"""Developer-only Win32 client captures. Use a visible, unlocked Windows session.
No Setup entry point, game detection, transactions, or desktop capture.
"""
import argparse
import ctypes as C
from ctypes import wintypes as W
import os
from pathlib import Path
import struct
import subprocess
import sys
import zlib

SCALES = ('100', '125', '150')
SAMPLE = r'D:\Games\Steam\steamapps\common\swkotor'


def png(w, h, bgra):
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag+data))

    rgb = bytearray(w*h*3)
    for i in range(3):
        rgb[i::3] = bgra[2-i::4]
    rows = b''.join(b'\0'+rgb[x:x+3*w] for x in range(0, len(rgb), 3*w))
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b''))


def fixed_tiles(scene):
    """Logical positions are taken from the same layout as the visible controls."""
    import win_style as style
    rect = style.RECT
    yield 'header', rect['header']
    yield 'brand', rect['brand']
    if scene == 'home':
        yield 'folder-label',style.HOME_TITLE
        yield 'tips', rect['tips']
        yield 'platform', rect['platform']
        yield f"Browse-{rect['browse'][2]}-idle", rect['browse']
        labels = style.HOME_ACTIONS
    elif scene in ('normal','easy'):
        for name,_ in style.MODES:
            frame = 'checked' if scene==name.lower() else 'idle'
            yield name+'-'+frame,rect[name.lower()]
        labels = ('Install','Back')
    elif scene == 'error':
        labels = ('Back','Close')
    elif scene=='finish':
        labels = ('Finish',)
    else:
        raise ValueError(f'Unknown scene {scene}')
    for label,box,_ in style.actions(labels):
        yield f'{label}-{box[2]}-idle',box


def compare_art(name, w, h, bgra, panel, mem, pixels):
    """Compare visible areas to the shared atlas, scaled by the same GDI filter."""
    from win_view import Canvas, gdi
    import win_style as style
    scale, scene = name.split('-', 1)
    def px(v):
        return round(v*int(scale)/100)
    if (w,h) != (px(style.WIDTH),px(style.HEIGHT)):
        raise ValueError(f'Unexpected client size {w}x{h} at {scale}%')
    canvas = Canvas(panel,mem)
    for key,box in fixed_tiles(scene):
        x,y,cw,ch = map(px,box)
        # Header is sampled from the full-size panel, as in RF.
        tile = 'panel' if key == 'header' else key
        dest = (0,0,style.WIDTH,style.HEIGHT) if key == 'header' else (0,0,box[2],box[3])
        if x+cw>w or y+ch>h or not canvas.image(tile,dest):
            raise ValueError(f'Invalid region {key}')
        # The client snapshot has already been copied out of this memory DC.
        # Reuse the DC at origin zero, as for individual controls.
        gdi.GdiFlush()
        expected = bytearray()
        target = bytearray()
        for row in range(ch):
            expected.extend(C.string_at(pixels.value+4*row*w,4*cw))
            offset = 4*((y+row)*w+x)
            target.extend(bgra[offset:offset+4*cw])
        # Ignore the alpha channel, which is not defined by GDI.
        delta = sum(1 for channel in range(3)
                    for a,b in zip(target[channel::4],expected[channel::4]) if a!=b)
        print(f'{name} {key} {delta}/{cw*ch*3} channel differences')


def capture(panel, target):
    hwnd = panel.h
    u, g = C.WinDLL('user32'), C.WinDLL('gdi32')
    ptr = C.c_void_p
    for func in (u.GetDCEx, g.CreateCompatibleDC, g.CreateDIBSection, g.SelectObject):
        func.restype = ptr
    hwnd = ptr(hwnd) if isinstance(hwnd, int) else hwnd
    # RDW_INVALIDATE | RDW_ALLCHILDREN | RDW_UPDATENOW
    if not hwnd or not u.RedrawWindow(hwnd, None, None, 0x181):
        raise C.WinError()
    C.WinDLL('dwmapi').DwmFlush()
    rect = W.RECT()
    if not u.GetClientRect(hwnd, C.byref(rect)) or not u.IsWindowVisible(hwnd):
        raise RuntimeError('No visible client window')
    w, h = rect.right, rect.bottom
    # DCX_CACHE | DCX_CLIPSIBLINGS. Include children, reject obscured clients.
    dc = ptr(u.GetDCEx(hwnd, None, 0x12))
    if not dc:
        raise C.WinError()
    mem = bitmap = old = None
    try:
        visible = W.RECT()
        if (g.GetClipBox(dc, C.byref(visible)) != 2 or bytes(visible) != bytes(rect)
                or u.IsIconic(hwnd) or w <= 0 or h <= 0):
            raise RuntimeError('Keep the entire review window visible and unobstructed')
        mem = ptr(g.CreateCompatibleDC(dc))
        info = struct.pack('<IiiHH24x', 40, w, -h, 1, 32)
        pixels = ptr()
        bitmap = ptr(g.CreateDIBSection(dc, info, 0, C.byref(pixels), None, 0))
        if not (mem and bitmap and pixels):
            raise C.WinError()
        old = ptr(g.SelectObject(mem, bitmap))
        if not old or not g.BitBlt(mem, 0, 0, w, h, dc, 0, 0, 0x00CC0020):
            raise C.WinError()
        g.GdiFlush()
        raw = C.string_at(pixels, 4*w*h)
        if len(set(raw[1::4])) < 8:
            raise RuntimeError('Capture appears blank')
        compare_art(target.stem,w,h,raw,panel,mem,pixels)
        image = png(w, h, raw)
        with target.open('xb') as output:
            output.write(image)
        print(target.name, w, h)
        return zlib.crc32(image)
    finally:
        if old:
            g.SelectObject(mem, old)
        if bitmap:
            g.DeleteObject(bitmap)
        if mem:
            g.DeleteDC(mem)
        u.ReleaseDC(hwnd, dc)


def scenes(args):
    from win_view import Panel, View, user

    def noop(*args):
        pass

    calls = []
    errors = []
    panel = Panel('review')
    previous_hook = sys.excepthook
    sys.excepthook = lambda kind, exc, tb: errors.append(exc)

    def save(name):
        photo = capture(panel, args.output / f'{args.scale}-{name}.png')
        if errors:
            raise errors[0]
        return photo

    try:
        view = View(panel, SAMPLE)
        view.home = view.close = view.poll = noop
        view.scan = lambda action, mode: calls.append((action, mode))
        view.layout('home')
        view.title.setText('Choose your game folder')
        view.status.setText('No game files will change until you confirm.')
        view.home_tips()
        view.buttons(('Check', noop), ('Remove mod…', noop), ('Exit', noop))
        panel.show()
        save('home')
        view.difficulty(None)
        normal = save('normal')
        view.install_selected()
        user.SendMessageW(view.radios[1].h, 245, 0, 0)  # BM_CLICK
        view.install_selected()
        if save('easy') == normal or calls != [('install', 'Normal'), ('install', 'Easy')]:
            raise RuntimeError('Difficulty selection did not change correctly')
        view.layout('result')
        view.title.setText('Operation stopped')
        view.status.setText('Check the details and try again.')
        view.operation_error('Choose a folder containing swkotor.exe.', SAMPLE)
        view.buttons(('Back', noop), ('Close', noop))
        save('error')
        view.layout('result')
        view.result_banner('installed', SAMPLE)
        view.title.setText('Mod installed')
        view.steps(('Start a new game', 'Launch KOTOR through Steam and select New Game.'),
                   ('Use the terminal', 'Look for it in your starting cabin.'))
        view.buttons(('Finish', noop))
        save('finish')
    finally:
        sys.excepthook = previous_hook
        panel.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='New output directory')
    parser.add_argument('--scale', choices=SCALES, help=argparse.SUPPRESS)
    options = parser.parse_args()
    if sys.platform != 'win32':
        parser.error('Windows is required')
    if options.scale:
        os.environ['CSCP_TEST_SCALE'] = options.scale
        scenes(options)
    else:
        options.output.mkdir()
        for scale in SCALES:
            subprocess.run([sys.executable, '-B', *sys.argv, '--scale', scale], check=True, timeout=60)
