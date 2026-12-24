"""Native Windows installer using the shared UM metrics and 3x GDI artwork."""
import ctypes as C
from ctypes import wintypes as W
import os
import sys
import time

import win_style as S
from um_shared.metrics import FACE, BOLD, REGULAR, STATUS_HEADING, STATUS_DETAIL, FIELD_LABEL

user, shell, gdi = C.windll.user32, C.windll.shell32, C.windll.gdi32
ole = C.windll.ole32
H, I, L = C.c_void_p, C.c_int, C.c_ssize_t
proc_type = C.WINFUNCTYPE(L, H, W.UINT, W.WPARAM, W.LPARAM)
P = C.POINTER(W.RECT)


def signature(func, result, *args):
    func.restype, func.argtypes = result, args


# Use pointer-width handles throughout, including callbacks in the x64 build.
signature(user.CreateWindowExW, H, W.DWORD, W.LPCWSTR, W.LPCWSTR, W.DWORD,
          I,I,I,I,H,H,H,H)
signature(user.SetWindowLongPtrW, L, H,I,proc_type)
signature(user.DefWindowProcW, L, H,W.UINT,W.WPARAM,W.LPARAM)
signature(user.CallWindowProcW, L, H,H,W.UINT,W.WPARAM,W.LPARAM)
signature(user.SendMessageW, L, H,W.UINT,W.WPARAM,W.LPARAM)
signature(user.LoadImageW, H, H,W.LPCWSTR,W.UINT,I,I,W.UINT)
signature(user.DestroyIcon,I,H)
signature(user.GetFocus,H)
signature(user.GetKeyState,C.c_short,I)
signature(user.SetFocus,H,H)
signature(user.SetTimer,W.WPARAM,H,W.WPARAM,W.UINT,H)
signature(user.GetWindowTextLengthW,I,H)
signature(user.GetWindowTextW,I,H,W.LPWSTR,I)
signature(user.SetWindowTextW,I,H,W.LPCWSTR)
signature(user.MoveWindow,I,H,I,I,I,I,I)
signature(user.ShowWindow,I,H,I)
signature(user.DestroyWindow,I,H)
signature(user.IsWindowVisible,I,H)
signature(user.InvalidateRect,I,H,P,I)
signature(user.BeginPaint,H,H,H)
signature(user.EndPaint,I,H,H)
signature(user.FillRect,I,H,P,H)
signature(user.DrawTextW,I,H,W.LPCWSTR,I,P,W.UINT)
signature(user.DrawFocusRect,I,H,P)
signature(user.GetWindowRect,I,H,P)
signature(user.SetProcessDpiAwarenessContext,I,H)
signature(user.GetDpiForWindow,W.UINT,H)
signature(user.AdjustWindowRectExForDpi,I,P,W.DWORD,I,W.DWORD,W.UINT)
signature(user.GetMonitorInfoW,I,H,H)
signature(user.MonitorFromRect,H,P,W.DWORD)
signature(user.MonitorFromWindow,H,H,W.DWORD)
signature(user.SetWindowPos,I,H,H,I,I,I,I,W.UINT)
signature(user.IsDialogMessageW,I,H,H)
signature(shell.SHBrowseForFolderW,H,H)
signature(shell.SHGetPathFromIDListEx,I,H,W.LPWSTR,W.DWORD,W.DWORD)
signature(shell.ShellExecuteW,H,H,W.LPCWSTR,W.LPCWSTR,W.LPCWSTR,W.LPCWSTR,I)
signature(ole.CoTaskMemFree,None,H)
signature(gdi.GetStockObject,H,I)
signature(gdi.SelectObject,H,H,H)
signature(gdi.DeleteObject,I,H)
signature(gdi.SetBkMode,I,H,I)
signature(gdi.SetTextColor,W.DWORD,H,W.DWORD)
signature(gdi.SetBkColor,W.DWORD,H,W.DWORD)
signature(gdi.SetDCBrushColor,W.DWORD,H,W.DWORD)
signature(gdi.SetDCPenColor,W.DWORD,H,W.DWORD)
signature(gdi.RoundRect,I,H,I,I,I,I,I,I)
signature(gdi.SetStretchBltMode,I,H,I)
signature(gdi.CreateCompatibleDC,H,H)
signature(gdi.DeleteDC,I,H)
signature(gdi.SetBrushOrgEx,I,H,I,I,H)
signature(gdi.StretchBlt,I,H,I,I,I,I,H,I,I,I,I,W.DWORD)
signature(gdi.CreateFontW,H,I,I,I,I,I,*([W.DWORD]*8),W.LPCWSTR)
signature(gdi.AddFontResourceExW,I,W.LPCWSTR,W.DWORD,H)
signature(gdi.RemoveFontResourceExW,I,W.LPCWSTR,W.DWORD,H)


class WindowClass(C.Structure):
    _fields_ = [('style', W.UINT), ('proc', H), ('class_extra', I), ('window_extra', I),
                ('instance', H), ('icon', H), ('cursor', H), ('background', H),
                ('menu', W.LPCWSTR), ('name', W.LPCWSTR)]


signature(user.RegisterClassW, W.ATOM, C.POINTER(WindowClass))
signature(user.LoadCursorW, H, H, H)
signature(C.windll.kernel32.GetModuleHandleW, H, W.LPCWSTR)


def installer_class():
    # A top-level STATIC is a label, not a frame. Let Windows own all
    # non-client input, including capture, dragging and caption buttons.
    wc = WindowClass()
    wc.name = 'CoruscantStoriesSetupFrame'
    wc.instance = C.windll.kernel32.GetModuleHandleW(None)
    wc.proc = C.cast(user.DefWindowProcW, H)
    wc.cursor = user.LoadCursorW(None, 32512)  # IDC_ARROW
    if not user.RegisterClassW(C.byref(wc)) and C.GetLastError() != 1410:
        raise C.WinError()
    return wc


class TitleBarInfo(C.Structure):
    _fields_ = [('size', W.DWORD), ('bar', W.RECT), ('state', W.DWORD * 6),
                ('buttons', W.RECT * 6)]


def frame_hit(hwnd, msg, wp, lp):
    hit = user.DefWindowProcW(hwnd, msg, wp, lp)
    if hit not in (2, 8, 9, 20) or not user.IsWindowVisible(hwnd):
        return hit
    # The themed caption buttons can be wider than the classic frame metrics.
    info = TitleBarInfo()
    info.size = C.sizeof(info)
    user.SendMessageW(hwnd, 0x33f, 0, C.addressof(info))  # WM_GETTITLEBARINFOEX
    x, y = C.c_short(lp).value, C.c_short(lp >> 16).value
    for index, code in ((2, 8), (3, 9), (5, 20)):
        rect = info.buttons[index]
        if rect.left <= x < rect.right and rect.top <= y < rect.bottom:
            return code
    return hit


class BrowseInfo(C.Structure):
    _fields_ = [('owner', H), ('root', H), ('display', H), ('title', W.LPCWSTR),
                ('flags', W.UINT), ('callback', H), ('param', W.LPARAM), ('image', I)]


class Monitor(C.Structure):
    _fields_ = [('size', W.DWORD), ('bounds', W.RECT), ('work', W.RECT), ('flags', W.DWORD)]


class Paint(C.Structure):
    _fields_ = [('dc', H), ('erase', I), ('rect', W.RECT), ('restore', I),
                ('update', I), ('reserved', C.c_byte * 32)]


class DrawItem(C.Structure):
    _fields_ = [('kind', W.UINT), ('id', W.UINT), ('item', W.UINT),
                ('action', W.UINT), ('state', W.UINT), ('hwnd', H),
                ('dc', H), ('rect', W.RECT), ('data', W.WPARAM)]


def rgb(code):
    return int.from_bytes(bytes.fromhex(code[1:]), 'little')


class Canvas:
    def __init__(self, panel, dc):
        self.panel, self.dc, self.s = panel, dc, panel.scale

    def rect(self, xywh):
        x,y,w,h = xywh
        return W.RECT(self.s(x),self.s(y),self.s(x)+self.s(w),self.s(y)+self.s(h))

    def fill(self, xywh, color, edge=None, radius=6):
        rect = self.rect(xywh)
        brush = gdi.GetStockObject(18)  # DC_BRUSH
        gdi.SetDCBrushColor(self.dc, rgb(color))
        if not edge:
            user.FillRect(self.dc, C.byref(rect), brush)
            return
        old = gdi.SelectObject(self.dc, brush)
        pen = gdi.SelectObject(self.dc, gdi.GetStockObject(19))
        gdi.SetDCPenColor(self.dc, rgb(edge))
        gdi.RoundRect(self.dc,rect.left,rect.top,rect.right,rect.bottom,
                      self.s(radius*2), self.s(radius*2))
        gdi.SelectObject(self.dc,pen)
        gdi.SelectObject(self.dc,old)

    def image(self, name, xywh):
        tile = self.panel.tiles.get(name)
        if tile is None:
            return False
        sx,sy,sw,sh = (v*S.ART_SCALE for v in tile)
        x,y,dw,dh = map(self.s,xywh)
        mem = gdi.CreateCompatibleDC(self.dc)
        if not mem:
            raise C.WinError()
        old = gdi.SelectObject(mem,self.panel.bmp)
        try:
            if not old:
                raise C.WinError()
            gdi.SetStretchBltMode(self.dc,4)  # HALFTONE
            gdi.SetBrushOrgEx(self.dc,0,0,None)
            if not gdi.StretchBlt(self.dc,x,y,dw,dh,mem,sx,sy,sw,sh,0xcc0020):
                raise C.WinError()
        finally:
            if old:
                gdi.SelectObject(mem,old)
            gdi.DeleteDC(mem)
        return True

    def text(self, value, xywh, size, bold=False, color=S.INK, center=False):
        face = self.panel.font(size, bold)
        old = gdi.SelectObject(self.dc,face)
        gdi.SetBkMode(self.dc,1)
        gdi.SetTextColor(self.dc,rgb(color))
        # DT_SINGLELINE | DT_VCENTER | DT_NOPREFIX | DT_PATH_ELLIPSIS | DT_END_ELLIPSIS
        user.DrawTextW(self.dc,value,-1,C.byref(self.rect(xywh)),0xc824 | int(center))
        gdi.SelectObject(self.dc,old)


class Control:
    def __init__(self, panel, role, caption='', *, kind='STATIC', rect=None,
                 style=0, size=15, visible=False):
        self.window, self.role, self.kind = panel, role, kind
        self.caption, self.font_size = caption, size
        self.heading, self.tone, self.state = '', 'info', 'idle'
        self.box = rect or S.RECT[role]
        self.visible = visible
        extra = 13 if kind == 'STATIC' else 0  # SS_OWNERDRAW
        self.h = user.CreateWindowExW(0,kind,caption,0x40000000 | extra | style,
                                      *map(panel.scale,self.box),panel.h,
                                      panel.new_id(),None,None)
        if not self.h:
            raise C.WinError()
        panel.widgets[self.h] = self
        user.SendMessageW(self.h,48,panel.font(size),0)
        if visible:
            self.show()

    def move(self, box):
        self.box = box
        user.MoveWindow(self.h,*map(self.window.scale,box),True)

    def text(self):
        if self.kind == 'STATIC':
            return self.caption
        buf = C.create_unicode_buffer(user.GetWindowTextLengthW(self.h)+1)
        user.GetWindowTextW(self.h,buf,len(buf))
        return buf.value

    def setText(self, text):
        self.caption = str(text).replace('\r\n','\n').replace('\n','\r\n')
        user.SetWindowTextW(self.h,self.caption)
        self.update()

    def describe(self, caption, tone):
        self.heading, self.tone = caption, tone
        self.update()

    def update(self):
        user.InvalidateRect(self.h,None,False)

    def show(self):
        self.visible = True
        user.ShowWindow(self.h,5)

    def hide(self):
        self.visible = False
        user.ShowWindow(self.h,0)

    def draw(self, dc, state=0):
        c = Canvas(self.window,dc)
        name = self.role
        label = self.text()
        _,_,w,h = self.box
        box = (0,0,w,h)
        if name=='title' and label==S.FOLDER_TITLE and self.box==S.HOME_TITLE:
            c.image('folder-label',box)
        elif name == 'status':
            c.image('status-'+self.tone,box)
            c.text(self.heading,STATUS_HEADING[:4],STATUS_HEADING[4],True)
            c.text(' '.join(label.splitlines()),STATUS_DETAIL[:4],STATUS_DETAIL[4],False,'#4b5664')
        elif name in ('platform','tips','brand'):
            c.image(name,box)
        elif name in ('normal','easy'):
            checked = user.SendMessageW(self.h,240,0,0)
            c.image(label+'-'+('checked' if checked else self.state),box)
        elif name in ('browse','action'):
            value = 'Browse' if name == 'browse' else label
            focus = state & 0x10 and not state & 0x200
            frame = ('off' if state & 4 else 'down' if state & 1 else
                     'focus' if focus else 'hot' if state & 0x40 else self.state)
            if not c.image(f'{value}-{w}-{frame}',box):
                c.fill(box,'#f0f5f8',S.BLUE)
                c.text(value,box,16,True,center=True)
        elif name == 'copy':
            c.fill(box,'#e2f2f7' if self.state=='hot' else '#f0f5f8','#d5e0e5')
            c.text(label,box,14,True,'#25536a',True)
        elif name in ('first','second'):
            title, _, line = label.partition('\r\n')
            c.fill(box,'#f5f7f9','#f5f7f9')
            c.fill((16,25,26,26),'#37495e','#37495e',13)
            c.text('1' if name=='first' else '2',(16,25,26,26),14,True,'#ffffff',True)
            c.text(title,(56,11,483,25),16,True)
            c.text(line,(56,37,483,25),15,False,S.MUTED)
        elif name == 'bar':
            c.fill(box,'#eeeeee')
            offset = int(time.monotonic()*300) % (w+96) - 96
            c.fill((offset,0,96,h),S.RED)
        else:
            c.fill(box,'#ffffff')
            size = {'title':FIELD_LABEL[2],'report_caption':14}.get(name,15)
            c.text(label,box,size,name!='mode_note',S.MUTED if name=='mode_note' else S.INK)
        if (self.kind == 'BUTTON' and name not in ('browse','action')
                and self.window.keyboard and user.GetFocus()==self.h):
            user.DrawFocusRect(dc,C.byref(c.rect((5,5,w-10,h-10))))


class Panel:
    def __init__(self, version):
        self.tiles = S.artwork()
        user.SetProcessDpiAwarenessContext(H(-4))  # per-monitor v2, as in RF
        self.ole_ready = ole.OleInitialize(None) >= 0
        self.widgets, self.actions, self.fonts, self.icons = {}, {}, {}, []
        self.view, self.keyboard, self.ident = None, False, 100
        self.previous_radio = {}
        self.dpi = user.GetDpiForSystem()
        self.test_scale = os.environ.get('CSCP_TEST_SCALE','')
        area = W.RECT(0,0,user.GetSystemMetrics(0),user.GetSystemMetrics(1))
        user.SystemParametersInfoW(48,0,C.byref(area),0)  # SPI_GETWORKAREA
        self.style = style = 0x02ca0000  # fixed caption + system menu + minimize + WS_CLIPCHILDREN
        rect = W.RECT()
        user.AdjustWindowRectExForDpi(C.byref(rect),style,False,0,self.dpi)
        dw,dh = rect.right-rect.left,rect.bottom-rect.top
        aw,ah = area.right-area.left,area.bottom-area.top
        self.factor = (int(self.test_scale)/100 if self.test_scale in ('100','125','150')
                       else S.fit_scale(self.dpi,aw-dw-4,ah-dh-4))
        w,h = self.scale(S.WIDTH)+dw,self.scale(S.HEIGHT)+dh
        self.bmp = user.LoadImageW(None,str(S.ASSETS/'panel.bmp'),0,0,0,0x2010)
        if not self.bmp:
            raise C.WinError()
        self.face = str(S.ASSETS/'Exo2-Variable.ttf')
        self.private_font = gdi.AddFontResourceExW(self.face,0x10,None)
        frame = installer_class()
        self.h = user.CreateWindowExW(0,frame.name,'Coruscant Stories · Installer '+version,
                                      style,area.left+max(0,(aw-w)//2),area.top+max(0,(ah-h)//2),
                                      w,h,None,None,frame.instance,None)
        if not self.h:
            raise C.WinError()
        self.callback = proc_type(self.dispatch)
        self.radio_callback = proc_type(self.radio_dispatch)
        self.previous = user.SetWindowLongPtrW(self.h,-4,self.callback)
        if not self.previous:
            raise C.WinError()
        for kind, size in enumerate((16,32)):
            icon = user.LoadImageW(None,str(S.ASSETS/'setup.ico'),1,self.scale(size),self.scale(size),16)
            if icon:
                self.icons.append(icon)
                user.SendMessageW(self.h,128,kind,icon)

    def scale(self, value):
        return round(value*self.factor)

    def relayout(self, dpi, suggested=None):
        """Use the suggested position and the same monitor work-area fit as RF."""
        if self.test_scale in ('100','125','150'):
            return
        monitor = Monitor()
        monitor.size = C.sizeof(monitor)
        target = (user.MonitorFromRect(C.byref(suggested),2) if suggested is not None
                  else user.MonitorFromWindow(self.h,2))
        if not user.GetMonitorInfoW(target,C.byref(monitor)):
            return
        area = monitor.work
        bounds = W.RECT()
        if suggested is not None:
            bounds = suggested
        elif not user.GetWindowRect(self.h,C.byref(bounds)):
            return
        frame = W.RECT()
        if not user.AdjustWindowRectExForDpi(C.byref(frame),self.style,False,0,dpi):
            return
        dw,dh = frame.right-frame.left,frame.bottom-frame.top
        self.dpi = dpi
        self.factor = S.fit_scale(dpi,area.right-area.left-dw-4,area.bottom-area.top-dh-4)
        width,height = self.scale(S.WIDTH)+dw,self.scale(S.HEIGHT)+dh
        x = max(area.left,min(bounds.left,area.right-width))
        y = max(area.top,min(bounds.top,area.bottom-height))
        user.SetWindowPos(self.h,None,x,y,width,height,4)
        old_fonts,self.fonts = self.fonts,{}
        for widget in self.widgets.values():
            user.SendMessageW(widget.h,48,self.font(widget.font_size),0)
            widget.move(widget.box)
            widget.update()
        for font in old_fonts.values():
            gdi.DeleteObject(font)
        user.InvalidateRect(self.h,None,False)

    def new_id(self):
        self.ident += 1
        return self.ident

    def font(self, size, bold=False):
        key = (size,bold)
        if key not in self.fonts:
            face = FACE if self.private_font else 'Segoe UI'
            self.fonts[key] = gdi.CreateFontW(-self.scale(size),0,0,0,BOLD if bold else REGULAR,
                                              0,0,0,1,0,0,5,0,face)
            if not self.fonts[key]:
                raise C.WinError()
        return self.fonts[key]

    def paint(self, dc):
        c = Canvas(self,dc)
        v = self.view
        home = v and v.path.visible
        c.image('home-panel' if home else 'panel', (0,0,S.WIDTH,S.HEIGHT))
        if not v:
            return
        focus = user.GetFocus()
        if home and focus == v.path.h:
            c.image('field-focus', S.RECT['input'])
        if v.notes.visible:
            c.fill((32,165,552,108 if v.copy.visible else 176),'#ffffff',
                   S.BLUE if focus==v.notes.h else '#dce1e7')

    def radio_dispatch(self, hwnd, msg, wp, lp):
        # Retain native BS_AUTORADIOBUTTON grouping, BM_CLICK and accessibility.
        try:
            if msg == 20:
                return 1
            if msg in (15,0x318):
                paint = Paint()
                dc = user.BeginPaint(hwnd,C.byref(paint)) if msg==15 else wp
                try:
                    if dc:
                        self.widgets[hwnd].draw(dc)
                finally:
                    if msg==15:
                        user.EndPaint(hwnd,C.byref(paint))
                return 0
            result = user.CallWindowProcW(self.previous_radio[hwnd],hwnd,msg,wp,lp)
            if msg in (7,8,241,243,513,514):
                user.InvalidateRect(hwnd,None,False)
            return result
        except Exception:
            sys.excepthook(*sys.exc_info())
            return 0

    def refresh(self):
        v = self.view
        pt, bounds = W.POINT(), W.RECT()
        user.GetCursorPos(C.byref(pt))
        for b in [v.picker,v.copy,*v.controls,*v.radios]:
            if not b.visible:
                continue
            user.GetWindowRect(b.h, C.byref(bounds))
            over = bounds.left<=pt.x<bounds.right and bounds.top<=pt.y<bounds.bottom
            active = over or (self.keyboard and user.GetFocus()==b.h)
            new = 'hot' if active else 'idle'
            if new!=b.state:
                b.state = new
                b.update()
        if v.bar.visible:
            v.bar.update()

    def dispatch(self, hwnd, msg, wp, lp):
        try:
            if msg == 0x84:  # WM_NCHITTEST
                return frame_hit(hwnd, msg, wp, lp)
            if msg == 20:
                return 1
            if msg == 15:
                paint = Paint()
                dc = user.BeginPaint(hwnd,C.byref(paint))
                try:
                    self.paint(dc)
                finally:
                    user.EndPaint(hwnd,C.byref(paint))
                return 0
            if msg == 0x201 and self.view and self.view.page=='home':
                x,y = (lp & 65535)/self.factor, ((lp>>16)&65535)/self.factor
                fx,fy,fw,fh = S.FIELD
                if fx<=x<fx+fw and fy<=y<fy+fh:
                    user.SetFocus(self.view.path.h)
                    return 0
            if msg == 0x2e0 and lp:  # WM_DPICHANGED
                self.relayout(wp & 0xffff,W.RECT.from_address(lp))
                return 0
            if msg == 0x7e and self.h:  # WM_DISPLAYCHANGE
                self.relayout(user.GetDpiForWindow(self.h))
                return 0
            if msg == 0x201 and self.view and self.view.page=='home':
                x,y = (lp & 0xffff)/self.factor, ((lp>>16)&0xffff)/self.factor
                fx,fy,fw,fh = S.FIELD
                if fx<=x<fx+fw and fy<=y<fy+fh:
                    user.SetFocus(self.view.path.h)
                    return 0
            if msg == 43 and lp:  # WM_DRAWITEM
                d = DrawItem.from_address(lp)
                if d.hwnd in self.widgets:
                    self.widgets[d.hwnd].draw(d.dc,d.state)
                    return 1
            if msg in (307,312):  # editable or read-only text
                gdi.SetTextColor(wp,rgb(S.MUTED if self.widgets.get(lp) and
                                         self.widgets[lp].role=='report' else S.INK))
                gdi.SetBkColor(wp,0xffffff)
                return gdi.GetStockObject(0)
            if msg == 273:
                code = wp>>16
                if code == 0 and lp in self.actions:
                    self.actions[lp]()
                    return 0
                if code in (0x100,0x200):
                    user.InvalidateRect(hwnd,None,False)
                if code == 0x300 and self.view and getattr(self.view,'path',None) and lp==self.view.path.h:
                    self.view.path_hint()
                return 0
            if msg == 275 and wp==1:
                self.view.poll()
                if self.h:
                    self.refresh()
                return 0
            if msg == 16:
                self.view.close()
                return 0
            if msg == 2:
                user.PostQuitMessage(0)
                return 0
            return user.CallWindowProcW(self.previous,hwnd,msg,wp,lp)
        except Exception:
            sys.excepthook(*sys.exc_info())
            return 0

    def close(self):
        if not self.h:
            return
        user.DestroyWindow(self.h)
        self.h = None
        gdi.DeleteObject(self.bmp)
        for font in self.fonts.values():
            gdi.DeleteObject(font)
        for icon in self.icons:
            user.DestroyIcon(icon)
        if self.private_font:
            gdi.RemoveFontResourceExW(self.face,0x10,None)
        if self.ole_ready:
            ole.OleUninitialize()

    def show(self):
        user.ShowWindow(self.h,5)
        user.SetTimer(self.h,1,80,None)
        user.SetFocus(self.view.path.h)

    def loop(self):
        msg = W.MSG()
        while user.GetMessageW(C.byref(msg),None,0,0)>0:
            if msg.message == 513:
                self.keyboard = False
            if msg.message == 256:
                self.keyboard = True
                focus = user.GetFocus()
                if msg.wParam == 27:
                    self.view.close()
                    continue
                if msg.wParam == 13:
                    if focus in self.actions:
                        user.SendMessageW(focus,245,0,0)
                    elif focus == self.view.path.h and self.view.page=='home':
                        user.SendMessageW(self.view.controls[0].h,245,0,0)
                    continue
                if (msg.wParam in (37,38,39,40) and self.view.page=='difficulty'
                        and focus in (self.view.radios[0].h,self.view.radios[1].h)):
                    target = self.view.radios[int(focus==self.view.radios[0].h)].h
                    user.SetFocus(target)
                    user.SendMessageW(target,245,0,0)
                    continue
                if msg.wParam == 9:
                    self.view.tab(focus,user.GetKeyState(16)<0)
                    continue
            if not user.IsDialogMessageW(self.h,C.byref(msg)):
                user.TranslateMessage(C.byref(msg))
                user.DispatchMessageW(C.byref(msg))
        return 0


class View:
    def __init__(self, window, path):
        self.window, self.page = window, ''
        window.view = self
        self.title = Control(window,'title',visible=True)
        self.status = Control(window,'status',visible=True)
        self.status.describe('Ready','info')
        self.path = Control(window,'path',path,kind='EDIT',style=0x10080)
        cue = C.create_unicode_buffer('Folder containing swkotor.exe')
        user.SendMessageW(self.path.h,0x1501,1,C.addressof(cue))  # EM_SETCUEBANNER
        self.picker = self.button('browse','&Browse…',self.browse)
        self.platform = Control(window,'platform','Steam EN   ·   Windows')
        self.tips = Control(window,'tips','Before you install\n'+'\n'.join(S.TIPS))
        self.notes = Control(window,'notes',kind='EDIT',rect=(43,174,530,158),style=0x210844)
        self.report_caption = Control(window,'report_caption','Local error report',rect=(32,279,552,23))
        self.report = Control(window,'report',kind='EDIT',rect=(32,310,429,22),style=0x10880,size=14)
        self.copy = self.button('copy','Copy path',self.copy_path)
        self.steps_ui = [Control(window,key) for key in ('first','second')]
        self.bar = Control(window,'bar','Working…')
        self.mode_note = Control(window,'mode_note')
        self.radios, self.controls = [], []
        for i,(name,_) in enumerate(S.MODES):
            radio = Control(window,name.lower(),name,kind='BUTTON',style=9 | (0 if i else 0x30000))
            self.radios.append(radio)
            window.actions[radio.h] = self.mode_hint
            old = user.SetWindowLongPtrW(radio.h,-4,window.radio_callback)
            if not old:
                raise C.WinError()
            window.previous_radio[radio.h] = old
        # The original link is invoked only by activating the UM mark.
        self.brand = self.button('brand','UM Ultimate · um-vr.ru',
                                 lambda: shell.ShellExecuteW(window.h,'open','https://um-vr.ru/',None,None,1))
        self.brand.show()
        self.detail_widgets = (self.notes,self.report_caption,self.report,self.copy)

    def button(self, role, label, action, rect=None):
        b = Control(self.window,role,label,kind='BUTTON',rect=rect,style=0x3000b)
        self.window.actions[b.h] = action
        return b

    def tab(self, focus, back):
        if self.page=='home':
            order = [self.path,self.picker]
        elif self.page=='difficulty':
            order = [self.radios[1 if self.easy() else 0]]
        else:
            order = [w for w in (self.notes,self.report,self.copy) if w.visible]
        order += [*reversed(self.controls),self.brand]
        handles = [w.h for w in order]
        i = handles.index(focus) if focus in handles else (-1 if not back else 0)
        user.SetFocus(handles[(i+(-1 if back else 1))%len(handles)])

    def browse(self):
        buf = C.create_unicode_buffer(32768)
        info = BrowseInfo(owner=self.window.h, display=C.addressof(buf),
                          title='Select KOTOR folder', flags=0x51)
        item = shell.SHBrowseForFolderW(C.byref(info))
        if item:
            try:
                if shell.SHGetPathFromIDListEx(item,buf,len(buf),0):
                    self.path.setText(buf.value)
            finally:
                ole.CoTaskMemFree(item)

    def layout(self, page):
        self.page = page
        self.title.move(S.HOME_TITLE if page=='home' else S.RECT['title'])
        for widget in (self.path,self.picker,self.platform,self.tips):
            widget.show() if page=='home' else widget.hide()
        for widget in (*self.radios,self.mode_note):
            widget.show() if page=='difficulty' else widget.hide()
        for widget in (*self.detail_widgets,*self.steps_ui,self.bar):
            widget.hide()
        self.notes.setText('')
        self.status.setText('')
        self.status.describe('Ready','info')
        user.InvalidateRect(self.window.h,None,False)

    def home_tips(self):
        self.path_hint()

    def path_hint(self):
        if self.page == 'home':
            self.status.describe('Choose a difficulty next' if self.path.text().strip()
                                 else 'Select your game folder','info')

    def difficulty(self, current):
        self.layout('difficulty')
        self.title.setText('Choose a difficulty for Coruscant Stories')
        self.mode_note.setText('Currently installed · '+current if current in ('Normal','Easy')
                               else 'This setting only affects the battle on Coruscant.')
        for i,radio in enumerate(self.radios):
            user.SendMessageW(radio.h,241,int(i==0),0)
        self.mode_hint()
        self.buttons(('Install',self.install_selected),('Back',self.home))
        user.SetFocus(self.radios[0].h)

    def easy(self):
        return bool(user.SendMessageW(self.radios[1].h,240,0,0))

    def mode_hint(self):
        if self.page == 'difficulty':
            self.status.describe(('Easy' if self.easy() else 'Normal')+' selected','info')
            self.status.setText('Setup will check compatibility and install the mod.')
            for radio in self.radios:
                radio.update()

    def install_selected(self):
        self.scan('install','Easy' if self.easy() else 'Normal')

    def buttons(self, *items):
        for old in self.controls:
            self.window.actions.pop(old.h)
            user.DestroyWindow(old.h)
            self.window.widgets.pop(old.h)
        self.controls = []
        for (caption,rect,_),(_,callback) in zip(S.actions([i[0] for i in items]),items):
            b = self.button('action',caption,callback,rect)
            self.controls.append(b)
            b.show()
        user.SetFocus(self.path.h if self.page=='home' else self.controls[-1].h)

    def copy_path(self):
        user.SendMessageW(self.report.h,0xb1,0,-1)
        user.SendMessageW(self.report.h,0x301,0,0)
        self.copy.setText('Copied')

    def show(self, text, root=''):
        message, path = S.split_report(text,root)
        for w in self.steps_ui:
            w.hide()
        for w in (self.copy,self.report,self.report_caption):
            w.show() if path else w.hide()
        self.copy.setText('Copy path')
        self.report.setText(path)
        self.notes.move((43,174,530,90 if path else 158))
        self.notes.setText(message)
        self.notes.show()
        user.InvalidateRect(self.window.h,None,False)

    def steps(self, *rows):
        for w in self.detail_widgets:
            w.hide()
        for w,(title,line) in zip(self.steps_ui,rows):
            w.setText(title+'\n'+line)
            w.show()
        user.InvalidateRect(self.window.h,None,False)

    def result_banner(self, result, root):
        if result == 'pending':
            self.status.describe('Recovery required','warning')
        elif result in ('installed','removed','restored','unchanged'):
            self.status.describe('Game folder','check')
        else:
            self.status.describe('Game folder','info')
        self.status.setText(root)

    def operation_error(self, message, root):
        self.status.describe('Setup needs your attention','error')
        self.show(message,root)

    def removal_warning(self):
        self.status.describe('After removal','warning')
        self.status.setText('Avoid saves that use Coruscant Stories areas or items.')
