"""Qt presentation only. All game operations live in engine.Plan."""
from math import radians, tan
from pathlib import Path

from PySide6.QtCore import (QByteArray, QEasingCurve, QEvent, QPointF, QRectF,
                            Qt, QTimer, QUrl, QVariantAnimation)
from PySide6.QtGui import (QColor, QDesktopServices, QFont, QFontDatabase, QIcon,
                           QLinearGradient, QPainter, QPainterPath, QPen, QPixmap,
                           QPolygonF, QTransform)
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (QAbstractButton, QApplication, QDialog, QDialogButtonBox,
                               QFileDialog, QHBoxLayout, QLabel, QLineEdit, QPlainTextEdit,
                               QProgressBar, QPushButton, QRadioButton, QVBoxLayout, QWidget)

ASSETS = Path(__file__).parent / "assets"
INK = "#141922"
MUTED = "#475669"
BLUE = "#189cc7"
RED = "#e41c22"
WHITE = "#ffffff"
WIDTH, HEIGHT, PAD = 616, 514, 32
INNER = WIDTH - 2 * PAD
STATUS_Y = 358


def font(size, bold=False, title=False):
    f = QFont("Russo One" if title else "Exo 2")
    f.setPixelSize(size)
    f.setBold(bold)
    f.setHintingPreference(QFont.PreferNoHinting)
    return f


def blend(first, second, amount):
    a, b = QColor(first), QColor(second)
    return QColor(*(round(x + (y - x) * amount)
                    for x, y in zip(a.getRgb(), b.getRgb())))


class UMButton(QPushButton):
    """Fixed hit area. Only colors change during hover or keyboard focus."""

    def __init__(self, caption, parent=None, *, primary=False, browse=False):
        super().__init__(caption, parent)
        self.primary = primary
        self.browse = browse
        self.setFixedSize(122 if browse else 126, 42 if browse else 46)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        font = QFont("Exo 2")
        font.setPixelSize(17 if primary else 16)
        font.setWeight(QFont.Weight.Bold)
        self.setFont(font)
        self._level = 0.0
        self._anim = QVariantAnimation(self)
        self._anim.setDuration(160)
        self._anim.setEasingCurve(QEasingCurve.Type.OutQuad)
        self._anim.valueChanged.connect(self._set_level)

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            self.click()
        else:
            super().keyPressEvent(event)

    def _set_level(self, value):
        self._level = float(value)
        self.update()

    def event(self, event):
        handled = super().event(event)
        if hasattr(self, "_anim") and event.type() in (
            QEvent.Type.Enter, QEvent.Type.Leave, QEvent.Type.FocusIn,
            QEvent.Type.FocusOut, QEvent.Type.EnabledChange, QEvent.Type.Show
        ):
            keyboard_focus = self.hasFocus() and self.window().testAttribute(
                Qt.WidgetAttribute.WA_KeyboardFocusChange)
            active = self.isEnabled() and (self.underMouse() or keyboard_focus)
            self._anim.stop()
            self._anim.setStartValue(self._level)
            self._anim.setEndValue(1.0 if active else 0.0)
            self._anim.start()
        return handled

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        w, h = self.width(), self.height()
        outline = QPainterPath(QPointF(8.5, 0.5))
        outline.lineTo(w - 0.5, 0.5)
        outline.lineTo(w - 8.5, h - 0.5)
        outline.lineTo(0.5, h - 0.5)
        outline.closeSubpath()
        level = self._level if self.isEnabled() else 0.0
        pressed = self.isDown() and self.isEnabled()
        text = QColor("#101012" if self.primary else "#2c262a")
        accent = QColor(RED if self.primary else BLUE)
        if not self.isEnabled():
            text = QColor("#878787")
            accent = QColor("#b4b4b4")
        if pressed:
            p.fillPath(outline, QColor("#151517"))
            p.strokePath(outline, QPen(QColor(RED), 1.0))
            text = QColor(WHITE)
        else:
            # The open corners meet at the upper right and the lower left.
            p.save()
            if self.primary:
                p.setOpacity(1.0 - level)
            elif level:
                p.fillPath(outline, blend(WHITE, "#eaf7fc", level))
            self._open_edges(p, w, h, accent)
            p.restore()
            if self.primary and level:
                p.save()
                p.setOpacity(level)
                p.fillPath(outline, QColor("#252525"))
                p.strokePath(outline, QPen(QColor(RED), 1.0))
                p.restore()
                if level > 0.46:
                    text = QColor(WHITE)
        if self.hasFocus() and self.window().testAttribute(Qt.WidgetAttribute.WA_KeyboardFocusChange):
            p.save()
            p.translate(w / 2, h / 2)
            p.scale((w - 8) / w, (h - 8) / h)
            p.translate(-w / 2, -h / 2)
            p.strokePath(outline, QPen(text, 1, Qt.PenStyle.DotLine))
            p.restore()
        label = QPainterPath()
        label.addText(0, 0, self.font(), "Browse" if self.browse else self.text())
        label = QTransform().shear(-tan(radians(10)), 0).map(label)
        label.setFillRule(Qt.FillRule.WindingFill)
        with_symbol = self.primary or self.browse
        shift = 12 if with_symbol else 0
        if with_symbol:
            left = (w - label.boundingRect().width() - 24) / 2
            symbol(p, "folder" if self.browse else "next", left, h / 2 - 9, text)
        p.translate(QPointF(w / 2 + shift, h / 2) - label.boundingRect().center())
        if self.primary and not pressed and self.isEnabled():
            # Paint a centered halo only around the lettering, never the entire button.
            for radius, alpha in enumerate((32, 32, 26, 19, 13, 9, 6, 4, 3, 2, 1, 1), 1):
                pen = QPen(QColor(228, 28, 34, round(alpha * (0.35 + 0.26 * level))), radius * 2.0)
                pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
                p.strokePath(label, pen)
        p.fillPath(label, text)
        p.end()

    def _open_edges(self, p, w, h, color):
        pen = QPen(color, 1.0)
        pen.setCapStyle(Qt.PenCapStyle.FlatCap)
        p.setPen(pen)
        p.drawLine(QPointF(8, h * 0.05), QPointF(0.5, h - 0.5))
        p.drawLine(QPointF(w - 0.5, 0.5), QPointF(w - 7.7, h * 0.90))
        clear = QColor(color)
        clear.setAlpha(0)
        # Different lengths match the unequal corner strokes of the UM site.
        top = QLinearGradient(8, 0, w - 0.5, 0)
        top.setColorAt(0.58 if self.primary else 0.48, clear)
        top.setColorAt(1, color)
        bottom = QLinearGradient(0.5, 0, w - 8, 0)
        bottom.setColorAt(0, color)
        bottom.setColorAt(0.23 if self.primary else 0.35, clear)
        p.fillRect(QRectF(0.5, h - 1, w - 8.5, 1), bottom)
        p.fillRect(QRectF(8, 0, w - 8.5, 1), top)


class UMBrand(QAbstractButton):
    """UM wordmark and keyboard-accessible link."""

    def __init__(self, wordmark: QPixmap, sign_svg: bytes, parent=None):
        super().__init__(parent)
        self._wordmark = wordmark
        self._sign = QSvgRenderer(QByteArray(sign_svg), self)
        if wordmark.isNull() or not self._sign.isValid():
            raise ValueError("Check umblack.webp and UM-Detail.svg")
        self.setFixedSize(124, 48)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip("um-vr.ru")
        self.setAccessibleName("UM Ultimate · um-vr.ru")
        self._cache = None
        self.clicked.connect(lambda: QDesktopServices.openUrl(QUrl("https://um-vr.ru/")))

    def paintEvent(self, event):
        dpr = self.devicePixelRatioF()
        if self._cache is None or self._cache[0] != dpr:
            # Supersample the stripes at this screen's actual device ratio.
            w, h = round(18 * dpr), round(14 * dpr)
            sign = QPixmap(w * 4, h * 4)
            sign.fill(Qt.GlobalColor.transparent)
            layer = QPainter(sign)
            layer.setRenderHint(QPainter.RenderHint.Antialiasing)
            self._sign.render(layer, QRectF(0, 0, w * 4, h * 4))
            layer.end()
            smooth = Qt.TransformationMode.SmoothTransformation
            sign = sign.scaled(w, h, Qt.AspectRatioMode.IgnoreAspectRatio, smooth)
            wordmark = self._wordmark.scaledToWidth(round(99 * dpr), smooth)
            wordmark.setDevicePixelRatio(dpr)
            sign.setDevicePixelRatio(dpr)
            self._cache = dpr, wordmark, sign
        _, wordmark, sign = self._cache
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)
        # The compact UM mark has its own full-height keyboard target.
        p.drawPixmap(QPointF(2, 8), wordmark)
        p.drawPixmap(QPointF(103, 8), sign)
        if self.hasFocus() and self.window().testAttribute(Qt.WidgetAttribute.WA_KeyboardFocusChange):
            p.setPen(QPen(QColor(BLUE), 1, Qt.PenStyle.DotLine))
            p.drawRect(self.rect().adjusted(0, 0, -1, -1))
        p.end()


def draw_panel_edge(painter, width, left, right, direction):
    """Fade the shadow into the form: +1 below the header, -1 above the footer."""
    start = QPointF(0, left)
    end = QPointF(width, right)
    depth = 8 * direction
    offset = QPointF(0, depth)
    shadow = QLinearGradient(start, start + QPointF((left-right)/width, 1) * depth)
    shadow.setColorAt(0, QColor(0, 0, 0, 42))
    shadow.setColorAt(1, QColor(0, 0, 0, 0))
    painter.save()
    painter.setRenderHint(QPainter.Antialiasing)
    painter.setPen(Qt.NoPen)
    painter.setBrush(shadow)
    painter.drawPolygon(QPolygonF([start, end, end + offset, start + offset]))
    painter.setPen(QPen(QColor(RED), 2))
    painter.drawLine(start, end)
    painter.restore()


def symbol(p, kind, x, y, color):
    """18 dp vector glyphs, with no system font or external icon dependencies."""
    p.save()
    p.setRenderHint(QPainter.Antialiasing)
    p.translate(x, y)
    pen = QPen(QColor(color), 1.55)
    pen.setCapStyle(Qt.RoundCap)
    pen.setJoinStyle(Qt.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.NoBrush)

    def line(*points):
        p.drawPolyline(QPolygonF([QPointF(*point) for point in points]))

    if kind == "folder":
        line((1,15),(1,3),(7,3),(9,5),(17,5),(17,15),(1,15))
        line((1,7.5),(17,7.5))
    elif kind == "next":
        line((3,9),(15,9))
        line((10,4),(15,9),(10,14))
    elif kind == "window":
        p.drawRoundedRect(QRectF(1,2.5,16,13), 1.8, 1.8)
        line((1,6.5),(17,6.5))
    elif kind == "save":
        line((2,2),(12,2),(16,6),(16,16),(2,16),(2,2))
        line((5,2),(5,7),(11,7),(11,2))
        line((5,16),(5,11),(13,11),(13,16))
    elif kind == "check":
        line((4,9),(7.5,12.5),(14,5.5))
    elif kind == "error":
        line((5.5,5.5),(12.5,12.5))
        line((5.5,12.5),(12.5,5.5))
    elif kind in ("warning", "info"):
        a, b = (5, 10) if kind == "warning" else (8, 13)
        line((9,a),(9,b))
        p.drawPoint(QPointF(9,13 if kind == "warning" else 5))
    p.restore()


class Glyph(QWidget):
    def __init__(self, kind, parent, x, y):
        super().__init__(parent)
        self.kind = kind
        self.setGeometry(x,y,18,18)

    def paintEvent(self, event):
        p = QPainter(self)
        symbol(p, self.kind, 0, 0, MUTED)
        p.end()


def label(parent, text, rect, face, color=INK):
    item = QLabel(text,parent)
    item.setTextFormat(Qt.PlainText)
    item.setGeometry(*rect)
    item.setFont(face)
    item.setStyleSheet("background:transparent;color:"+color)
    return item


class Status(QWidget):
    tones = {"info":("#f1f5f8","#305878"), "check":("#f1f6f5","#087b5b"),
             "error":("#fff1f0","#bc302d"), "warning":("#fff6e8","#996018")}

    def __init__(self, parent):
        super().__init__(parent)
        self.setGeometry(PAD,STATUS_Y,INNER,64)
        self.heading = label(self, "", (47,7,489,24), font(16,True))
        self.detail = label(self, "", (47,30,489,24), font(14), MUTED)
        self.detail.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.detail.setAccessibleName("Status")
        self.describe("Ready", "info")

    def describe(self, heading, tone):
        self.heading.setText(heading)
        self.tone = tone
        self.update()

    def setText(self, text):
        text = str(text)
        self.detail.setToolTip(text)
        self.detail.setAccessibleDescription(text)
        shown = self.detail.fontMetrics().elidedText(" ".join(text.splitlines()),
                                                     Qt.ElideMiddle,self.detail.width()-3)
        self.detail.setText(shown)

    def paintEvent(self, event):
        background,ink = self.tones[self.tone]
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(background))
        p.drawRoundedRect(QRectF(self.rect()),7,7)
        p.setBrush(QColor(ink))
        p.drawEllipse(QRectF(16.5,21.5,21,21))
        symbol(p, self.tone,18,23,WHITE)
        p.end()


class Panel(QWidget):
    controller = None

    def __init__(self, version):
        super().__init__()
        for name in ("RussoOne-Regular.ttf","Exo2-Variable.ttf","Exo2-Italic-Variable.ttf"):
            if QFontDatabase.addApplicationFont(str(ASSETS/name)) < 0:
                raise RuntimeError("Missing font: "+name)
        self.version = version
        self.setWindowIcon(QIcon(str(ASSETS/"setup.ico")))
        self.setWindowTitle("Coruscant Stories · Installer "+version)
        self.setFixedSize(WIDTH,HEIGHT)
        self.setFont(font(16))
        label(self,"CORUSCANT STORIES",(PAD,20,INNER,44),font(32,title=True),WHITE)
        label(self,"Knights of the Old Republic   /   Installer",
              (PAD+1,63,INNER,24),font(15),"#ededed")
        self.footer = QWidget(self)
        self.footer.setGeometry(0,445,WIDTH,49)
        row = QHBoxLayout(self.footer)
        row.setContentsMargins(PAD-2,0,PAD,0)
        row.setSpacing(0)
        self.brand = UMBrand(QPixmap(str(ASSETS/"umblack.webp")),
                             (ASSETS/"UM-Detail.svg").read_bytes(), self.footer)
        row.addWidget(self.brand)
        row.addStretch()
        self.actions = QHBoxLayout()
        self.actions.setSpacing(12)
        row.addLayout(self.actions)

    def closeEvent(self,event):
        if self.controller and self.controller.busy:
            event.ignore()
            self.controller.close()

    def paintEvent(self,event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(),QColor(WHITE))
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#f7f7f7"))
        p.drawPolygon(QPolygonF([QPointF(0,445),QPointF(WIDTH,428),
                                 QPointF(WIDTH,HEIGHT),QPointF(0,HEIGHT)]))
        p.setBrush(Qt.black)
        p.drawPolygon(QPolygonF([QPointF(0,0),QPointF(WIDTH,0),
                                 QPointF(WIDTH,98),QPointF(0,115)]))
        draw_panel_edge(p,WIDTH,115,98,1)
        draw_panel_edge(p,WIDTH,445,428,-1)
        p.end()

    def actions_for(self, items):
        while self.actions.count():
            old = self.actions.takeAt(0).widget()
            old.hide()
            old.deleteLater()
        buttons = []
        for i,(text,callback) in enumerate(items):
            primary = i == 0 and text not in ("Cancel","Back")
            button = UMButton(text,self.footer,primary=primary)
            button.setAutoDefault(False)
            if len(items) == 3:
                button.setFixedWidth((144,148,80)[i])
            else:
                button.setFixedWidth(180 if text=="Select Folder" else 174 if primary else 128)
            button.clicked.connect(lambda checked=False, fn=callback: fn())
            self.actions.insertWidget(0,button)
            buttons.append(button)
        return buttons


class CopyPath(QPushButton):
    def __init__(self, parent):
        super().__init__("Copy path",parent)
        self.setAccessibleName("Copy full report path")
        self.setFixedSize(110,32)
        self.setFont(font(14,True))
        self.setCursor(Qt.PointingHandCursor)
        self.setStyleSheet(
            "QPushButton{background:#f0f5f8;color:#25536a;border:1px solid #d5e0e5;border-radius:5px}"
            "QPushButton:hover{background:#e2f2f7} QPushButton:focus{border:2px solid #189cc7}")
        self.clicked.connect(self.copy_path)

    def copy_path(self):
        QApplication.clipboard().setText(self.path)
        self.setText("Copied")


class Details(QWidget):
    """Keep long messages scrollable and the full report path available on demand."""
    def __init__(self, parent):
        super().__init__(parent)
        self.setGeometry(PAD,165,INNER,176)
        self.notes = QPlainTextEdit(self)
        self.notes.setReadOnly(True)
        self.notes.setFont(font(15))
        self.notes.setAccessibleName("Details")
        self.notes.setTabChangesFocus(True)
        self.notes.setStyleSheet(
            "QPlainTextEdit{border:1px solid #dce1e7;border-radius:6px;"
            "padding:8px 10px;background:white;color:#263347;selection-background-color:#246387;"
            "selection-color:white} QPlainTextEdit:focus{border-color:#189cc7}")
        self.caption = label(self,"Local error report",(0,114,INNER,23),font(14,True))
        self.report = label(self,"",(0,139,INNER-123,32),font(14),MUTED)
        self.copy = CopyPath(self)
        self.copy.move(INNER-self.copy.width(),139)
        self.present("")

    def present(self, text, root=""):
        message, sep, path = text.rpartition("\n\nLocal error report\n")
        has_path = bool(sep and path.strip() and "\n" not in path.strip())
        for item in (self.caption,self.report,self.copy):
            item.setVisible(has_path)
        self.notes.setGeometry(0,0,INNER,108 if has_path else self.height())
        self.notes.setPlainText((message if has_path else text) + ("\n\n"+root if root else ""))
        self.copy.path = path.strip() if has_path else ""
        self.copy.setText("Copy path")
        self.report.setText(self.report.fontMetrics().elidedText(
            self.copy.path,Qt.ElideMiddle,self.report.width()-4))
        self.report.setToolTip(self.copy.path)
        self.report.setAccessibleDescription(self.copy.path)


class Message(QDialog):
    def __init__(self,parent,version,text):
        super().__init__(parent)
        body = Panel(version)
        self.setWindowTitle(body.windowTitle())
        self.setWindowIcon(body.windowIcon())
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0,0,0,0)
        layout.addWidget(body)
        self.setFixedSize(body.size())
        label(body,"Operation stopped",(PAD,128,INNER,28),font(18,True))
        self.details = Details(body)
        self.details.present(text)
        banner = Status(body)
        banner.describe("Setup needs your attention", "error")
        banner.setText("Check the details and try again.")
        body.actions_for([("OK",self.accept)])


class Folder(QDialog):
    def __init__(self,parent,initial):
        super().__init__(parent)
        body = Panel(parent.version)
        self.setWindowTitle("Folder containing swkotor.exe")
        self.setWindowIcon(body.windowIcon())
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0,0,0,0)
        layout.addWidget(body)
        self.setFixedSize(body.size())
        label(body,self.windowTitle(),(PAD,126,INNER,26),font(17,True))
        self.picker = QFileDialog(body,self.windowTitle(),initial)
        self.picker.setOption(QFileDialog.DontUseNativeDialog)
        self.picker.setFileMode(QFileDialog.Directory)
        self.picker.setOption(QFileDialog.ShowDirsOnly)
        self.picker.setWindowFlags(Qt.Widget)
        self.picker.setMinimumSize(0,0)
        self.picker.setGeometry(PAD-8,151,INNER+16,203)
        self.picker.setFont(font(14))
        self.picker.setStyleSheet(
            "QWidget{background:white;color:#212a39}"
            "QLineEdit,QComboBox,QAbstractItemView{border:1px solid #c8cfd8;border-radius:4px;"
            "selection-background-color:#286987;selection-color:white}"
            "QToolButton:hover{background:#e7f2f6} QToolButton:focus{border:1px solid #189cc7}")
        box = self.picker.findChild(QDialogButtonBox)
        if box:
            box.hide()
        self.picker.accepted.connect(self.accept)
        self.picker.rejected.connect(self.reject)
        self.picker.show()
        location = Status(body)
        location.describe("Current folder", "info")
        self.picker.directoryEntered.connect(location.setText)
        location.setText(self.picker.directory().absolutePath())
        body.actions_for([("Select Folder",self.picker.accept),("Cancel",self.reject)])


class Mode(QRadioButton):
    """The full card remains a standard radio button for mouse and keyboard."""
    def __init__(self, caption, detail, parent, x):
        super().__init__(caption, parent)
        self.setGeometry(x,172,268,114)
        self.setFont(font(18,True))
        self.setAccessibleDescription(detail)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.StrongFocus)
        self.description = label(self,detail,(18,43,232,58),font(15),MUTED)
        self.description.setWordWrap(True)
        self.description.setAttribute(Qt.WA_TransparentForMouseEvents)

    def hitButton(self, pos):
        return self.rect().contains(pos)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        checked = self.isChecked()
        focused = self.hasFocus() and self.window().testAttribute(Qt.WA_KeyboardFocusChange)
        color = RED if checked else BLUE if self.underMouse() else "#c8cfd8"
        p.setBrush(QColor("#fff7f7" if checked else "#f7fbfd" if self.underMouse() else WHITE))
        p.setPen(QPen(QColor(color),1.5 if checked else 1))
        p.drawRoundedRect(QRectF(1,1,self.width()-2,self.height()-2),7,7)
        p.setPen(QPen(QColor(RED if checked else "#738397"),1.5))
        p.drawEllipse(QRectF(18.5,18.5,17,17))
        if checked:
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(RED))
            p.drawEllipse(QRectF(22,22,10,10))
        p.setPen(QColor(INK))
        p.drawText(QRectF(46,8,194,36),Qt.AlignVCenter|Qt.AlignLeft,self.text())
        if focused:
            p.setBrush(Qt.NoBrush)
            p.setPen(QPen(QColor(INK),1,Qt.DotLine))
            p.drawRoundedRect(QRectF(5,5,self.width()-10,self.height()-10),4,4)
        p.end()


class View:
    def __init__(self, window, initial):
        self.window = window
        window.controller = self
        self.title = label(window,"",(PAD,128,INNER,29),font(17,True))
        self.status = Status(window)
        self.path = QLineEdit(initial,window)
        self.path.setGeometry(PAD,164,418,42)
        self.path.setFont(font(15))
        self.path.setAccessibleName("Game folder")
        self.path.setPlaceholderText("Folder containing swkotor.exe")
        self.path.setToolTip(initial)
        self.path.textChanged.connect(self.path.setToolTip)
        self.path.setStyleSheet(
            "QLineEdit{background:white;color:#141922;border:1px solid #c8cfd8;"
            "border-radius:6px;padding:0 10px;selection-background-color:#246387;selection-color:white}"
            "QLineEdit:focus{border:1px solid #189cc7}")
        self.path.returnPressed.connect(lambda:self.scan("install"))
        self.browse_button = UMButton("Browse…",window,browse=True)
        self.browse_button.move(462,164)
        self.browse_button.clicked.connect(self.browse)
        self.platform = label(window,"Steam EN   ·   Windows",(379,128,205,29),font(13),MUTED)
        self.platform.setAlignment(Qt.AlignRight|Qt.AlignVCenter)
        self.platform.setToolTip("Supported edition · "+window.version)
        self.tips = QWidget(window)
        self.tips.setGeometry(PAD,217,INNER,124)
        self.help_title = label(self.tips,"Before you install",(0,0,INNER,27),font(16,True))
        self.tip_lines = []
        for i,kind in enumerate(("window","save","check")):
            y = 33 + i*30
            Glyph(kind,self.tips,0,y+3)
            self.tip_lines.append(label(self.tips,"",(28,y,INNER-28,24),font(15),MUTED))
        self.summary = QWidget(window)
        self.summary.setGeometry(PAD,169,INNER,175)
        self.summary_cards = []
        for i in range(2):
            box = QWidget(self.summary)
            box.setGeometry(0,i*86,INNER,76)
            box.setObjectName("step")
            box.setStyleSheet("#step{background:#f5f7f9;border-radius:6px}")
            num = label(box,str(i+1),(16,25,26,26),font(14,True),WHITE)
            num.setStyleSheet("background:#37495e;color:white;border-radius:13px")
            num.setAlignment(Qt.AlignCenter)
            head = label(box,"",(56,11,483,25),font(16,True))
            sub = label(box,"",(56,37,483,25),font(15),MUTED)
            self.summary_cards.append((head,sub))
        self.details = Details(window)
        self.notes = self.details.notes
        self.options = []
        for i,(name,desc) in enumerate((
            ("Normal","Experience the battle as the designer intended."),
            ("Easy","Face a slightly easier battle on Coruscant."))):
            radio = Mode(name,desc,window,PAD+i*284)
            self.options.append((radio,radio.description))
        self.mode_note = label(window,"",(PAD,300,INNER,31),font(15),MUTED)
        self.bar = QProgressBar(window)
        self.bar.setGeometry(PAD,346,INNER,4)
        self.bar.setRange(0,0)
        self.bar.setTextVisible(False)
        self.bar.setStyleSheet("QProgressBar{border:0;background:#eee}QProgressBar::chunk{background:#e41c22}")
        self.bar.hide()
        self.controls = []
        self.timer = QTimer(window)
        self.timer.timeout.connect(self.poll)
        self.timer.start(100)
        self.path.textChanged.connect(self.path_hint)
        self.options[0][0].toggled.connect(self.mode_hint)
        QWidget.setTabOrder(self.path,self.browse_button)

    def layout(self,page):
        self.page = page
        for widget in (self.path,self.browse_button,self.platform,self.tips):
            widget.setVisible(page=="home")
        for radio,_ in self.options:
            radio.setVisible(page=="difficulty")
        self.mode_note.setVisible(page=="difficulty")
        self.summary.hide()
        self.details.setVisible(page=="result")

    def buttons(self,*items):
        self.controls = self.window.actions_for(items)
        # Keep the visual order of the footer accessible from the keyboard.
        before = {"home": self.browse_button, "difficulty": self.options[0][0],
                  "result": self.details.copy if not self.details.copy.isHidden() else self.notes}
        last = before[self.page]
        for btn in reversed(self.controls):
            QWidget.setTabOrder(last,btn)
            last = btn
        QWidget.setTabOrder(last,self.window.brand)

    def show(self,text):
        self.summary.hide()
        self.details.show()
        self.details.present(text)

    def steps(self, first, second):
        self.details.hide()
        for (head,sub),(title,line) in zip(self.summary_cards,(first,second)):
            head.setText(title)
            sub.setText(line)
        self.summary.show()

    def operation_error(self,text,root):
        self.status.describe("Setup needs your attention", "error")
        self.summary.hide()
        self.details.show()
        self.details.present(text,root)

    def result_banner(self,result,root):
        if result == "pending":
            caption,tone = "Recovery required","warning"
        elif result in ("installed","removed","restored","unchanged"):
            caption,tone = "Game folder","check"
        else:
            caption,tone = "Game folder","info"
        self.status.describe(caption,tone)
        self.status.setText(root)

    def removal_warning(self):
        self.status.describe("After removal", "warning")
        self.status.setText("Avoid saves that use Coruscant Stories areas or items.")

    def path_hint(self,value):
        if self.page=="home":
            self.status.describe("Choose a difficulty next" if value.strip() else
                                 "Select your game folder", "info")

    def home_tips(self):
        for item, text in zip(self.tip_lines,(
                "Close KOTOR and select the folder containing swkotor.exe.",
                "Start a new game after installing. Keep your existing saves.",
                "Setup checks for conflicts before it changes any files.")):
            item.setText(text)
        self.path_hint(self.path.text())
        self.path.setFocus(Qt.OtherFocusReason)

    def browse(self):
        dialog = Folder(self.window,self.path.text())
        accepted = dialog.exec()
        files = dialog.picker.selectedFiles()
        dialog.deleteLater()
        if not accepted or not files:
            return
        path = files[0]
        if path:
            self.path.setText(str(Path(path)))

    def mode_hint(self,normal):
        if self.page=="difficulty":
            self.status.describe(("Normal" if normal else "Easy") + " selected","info")
            self.status.setText("Setup will check compatibility and install the mod.")

    def difficulty(self,current):
        self.layout("difficulty")
        self.title.setText("Choose a difficulty for Coruscant Stories")
        self.mode_note.setText("Currently installed · "+current if current in ("Easy","Normal")
                               else "This setting only affects the battle on Coruscant.")
        normal = self.options[0][0]
        normal.setChecked(True)
        normal.setFocus()
        self.mode_hint(True)
        self.buttons(("Install",lambda:self.scan("install","Normal" if normal.isChecked() else "Easy")),
                     ("Back",self.home))
