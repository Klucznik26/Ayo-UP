import json
from pathlib import Path

from PySide6.QtCore import QByteArray, QEasingCurve, QPointF, QRectF, Qt, Signal, QVariantAnimation
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPalette, QPen, QRadialGradient
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import QDialog, QGridLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from core.up_theme_selector_logic import ThemeSelectorLogic
from gui.up_file_dialog_ui import FileDialogTitleBar, _color
from core.up_settings_logic import SettingsLogic
tr = SettingsLogic.tr


LANGUAGES = [
    ("pl", "Polski", "🇵🇱"),
    ("en", "English", "🇬🇧"),
    ("uk", "Українська", "🇺🇦"),
    ("uz", "Oʻzbekcha", "🇺🇿"),
    ("tr", "Türkçe", "🇹🇷"),
    ("tg", "Тоҷикӣ", "🇹🇯"),
    ("sw", "Kiswahili", "🇰🇪"),
    ("sv", "Svenska", "🇸🇪"),
    ("sr", "Српски", "🇷🇸"),
    ("sq", "Shqip", "🇦🇱"),
    ("sl", "Slovenščina", "🇸🇮"),
    ("sk", "Slovenčina", "🇸🇰"),
    ("ro", "Română", "🇷🇴"),
    ("pt", "Português", "🇵🇹"),
    ("no", "Norsk", "🇳🇴"),
    ("nl", "Nederlands", "🇳🇱"),
    ("mt", "Malti", "🇲🇹"),
    ("mo", "Moldovenească", "🇲🇩"),
    ("mk", "Македонски", "🇲🇰"),
    ("lv", "Latviešu", "🇱🇻"),
    ("lt", "Lietuvių", "🇱🇹"),
    ("it", "Italiano", "🇮🇹"),
    ("lb", "Lëtzebuergesch", "🇱🇺"),
    ("kk", "Қазақша", "🇰🇿"),
    ("ka", "ქართული", "🇬🇪"),
    ("ja", "日本語", "🇯🇵"),
    ("is", "Íslenska", "🇮🇸"),
    ("hy", "Հայերեն", "🇦🇲"),
    ("hu", "Magyar", "🇭🇺"),
    ("hr", "Hrvatski", "🇭🇷"),
    ("hi", "हिन्दी", "🇮🇳"),
    ("gl", "Galego", "🇪🇸"),
    ("ga", "Gaeilge", "🇮🇪"),
    ("fr", "Français", "🇫🇷"),
    ("fi", "Suomi", "🇫🇮"),
    ("eu", "Euskara", "🇪🇸"),
    ("et", "Eesti", "🇪🇪"),
    ("es", "Español", "🇪🇸"),
    ("el", "Ελληνικά", "🇬🇷"),
    ("de", "Deutsch", "🇩🇪"),
    ("da", "Dansk", "🇩🇰"),
    ("cs", "Čeština", "🇨🇿"),
    ("co", "Corsu", "🇫🇷"),
    ("cg", "Crnogorski", "🇲🇪"),
    ("ca", "Català", "🇦🇩"),
    ("bs", "Bosanski", "🇧🇦"),
    ("bg", "Български", "🇧🇬"),
    ("az", "Azərbaycan dili", "🇦🇿"),
    ("isv", "Medžuslovjansky", "🌍"),
]

ENGLISH_LANGUAGE_NAMES = {
    "pl": "Polish", "en": "English", "uk": "Ukrainian", "tr": "Turkish",
    "sw": "Swahili", "sv": "Swedish", "sr": "Serbian", "sq": "Albanian",
    "sl": "Slovenian", "sk": "Slovak", "ro": "Romanian", "pt": "Portuguese",
    "no": "Norwegian", "nl": "Dutch", "mt": "Maltese", "mk": "Macedonian",
    "lv": "Latvian", "lt": "Lithuanian", "it": "Italian", "lb": "Luxembourgish",
    "kk": "Kazakh", "ka": "Georgian", "ja": "Japanese", "is": "Icelandic",
    "hy": "Armenian", "hu": "Hungarian", "hr": "Croatian", "gl": "Galician",
    "ga": "Irish", "fr": "French", "fi": "Finnish", "eu": "Basque",
    "et": "Estonian", "es": "Spanish", "el": "Greek", "de": "German",
    "da": "Danish", "cs": "Czech", "co": "Corsican", "ca": "Catalan",
    "bs": "Bosnian", "bg": "Bulgarian", "az": "Azerbaijani",
    "uz": "Uzbek", "tg": "Tajik", "mo": "Moldovan", "hi": "Hindi", "cg": "Montenegrin", "isv": "Interslavic"
}

POLISH_LANGUAGE_NAMES = {
    "pl": "polski", "en": "angielski", "uk": "ukraiński", "tr": "turecki",
    "sw": "suahili", "sv": "szwedzki", "sr": "serbski", "sq": "albański",
    "sl": "słoweński", "sk": "słowacki", "ro": "rumuński", "pt": "portugalski",
    "no": "norweski", "nl": "niderlandzki", "mt": "maltański", "mk": "macedoński",
    "lv": "łotewski", "lt": "litewski", "it": "włoski", "lb": "luksemburski",
    "kk": "kazachski", "ka": "gruziński", "ja": "japoński", "is": "islandzki",
    "hy": "ormiański", "hu": "węgierski", "hr": "chorwacki", "gl": "galisyjski",
    "ga": "irlandzki", "fr": "francuski", "fi": "fiński", "eu": "baskijski",
    "et": "estoński", "es": "hiszpański", "el": "grecki", "de": "niemiecki",
    "da": "duński", "cs": "czeski", "co": "korsykański", "ca": "kataloński",
    "bs": "bośniacki", "bg": "bułgarski", "az": "azerski",
    "uz": "uzbecki", "tg": "tadżycki", "mo": "mołdawski", "hi": "hindi", "cg": "czarnogórski", "isv": "międzysłowiański"
}

SAFE_NATIVE_LABELS = {
    "hi": "Hindi",
}


def _load_flag_svgs():
    """Load bundled vector art, never a system font or a network resource."""
    directory = Path(__file__).resolve().parents[1] / "assets" / "icons"
    flags = {}
    for path in sorted(directory.glob("language_flags_[0-9]*.json")):
        try:
            flags.update(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, ValueError) as exc:
            print(f"[AyoUP] Cannot load flags {path.name}: {exc}")
    return flags


def _flag_country(symbol):
    # Preserve the existing country assignments without rendering emoji.
    return "".join(chr(ord(c) - 0x1F1E6 + ord("a"))
                   for c in symbol if 0x1F1E6 <= ord(c) <= 0x1F1FF)


_GLOBE_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48">
<circle cx="24" cy="24" r="20" fill="#2879a5" stroke="#d2ecec" stroke-width="2"/>
<path d="M5 24h38M9 14h30M9 34h30" fill="none" stroke="#d2ecec" stroke-width="1.5"/>
<ellipse cx="24" cy="24" rx="9" ry="20" fill="none" stroke="#d2ecec" stroke-width="1.5"/>
</svg>"""


class SettingsLanguageOptionUI(QPushButton):
    """A polished glass cabochon with vector flag beneath the dome."""
    hovered = Signal(str, str, str)
    left = Signal()

    def __init__(self, flag, native_name, code, parent=None, flag_svg=None,
                 accent=None, selected=False):
        super().__init__("", parent)
        self.flag = flag
        self.native_name = native_name
        self.code = code
        self._flag_renderer = QSvgRenderer(QByteArray((flag_svg or '').encode('utf-8')), self)
        self._accent = QColor(accent or "#04D9A0")
        self._selected = selected
        self._hovered = False
        self._progress = 0.0
        self._light = QPointF(-0.38, -0.50)
        self.setAccessibleName(native_name)
        self.setToolTip(native_name)
        self.setFixedSize(72, 72)
        self.setFlat(True)
        self.setStyleSheet("background: transparent; border: none;")
        self.setCursor(Qt.PointingHandCursor)
        self.setMouseTracking(True)
        self._animation = QVariantAnimation(self)
        self._animation.setDuration(150)
        self._animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._animation.valueChanged.connect(self._animate)

    def _animate(self, value):
        self._progress = float(value)
        self.update()

    def _animate_to(self, end):
        self._animation.stop()
        self._animation.setStartValue(self._progress)
        self._animation.setEndValue(float(end))
        self._animation.start()

    def enterEvent(self, event):
        self._hovered = True
        self._animate_to(1.0)
        self.hovered.emit(self.flag, self.native_name, self.code)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        self._light = QPointF(-0.38, -0.50)
        self._animate_to(0.0)
        self.left.emit()
        super().leaveEvent(event)

    def mouseMoveEvent(self, event):
        p = event.position()
        self._light = QPointF(
            max(-0.75, min(0.75, (p.x() - self.width()/2) / 30)),
            max(-0.75, min(0.75, (p.y() - self.height()/2) / 30)),
        )
        self.update()
        super().mouseMoveEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        try:
            painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
            t = self._progress
            r = 26.0 + 5.0*t - (1.0 if self.isDown() else 0.0)
            center = QPointF(self.width()/2, self.height()/2 - t*1.7)
            x, y = center.x(), center.y()
            dome = QRectF(x-r, y-r, 2*r, 2*r)

            # Dark seat and a restrained illuminated rim, outside the glass.
            shadow = QRadialGradient(QPointF(x, y+2), r+5)
            shadow.setColorAt(0.0, QColor(0,0,0,0))
            shadow.setColorAt(0.78, QColor(0,0,0,125))
            shadow.setColorAt(1.0, QColor(0,0,0,0))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(shadow)
            painter.drawEllipse(QPointF(x,y+2), r+5, r+5)

            rim = QLinearGradient(x-r,y-r,x+r,y+r)
            rim.setColorAt(0.0, QColor("#c1cbd0"))
            rim.setColorAt(0.4, QColor("#576262"))
            rim.setColorAt(0.73, QColor("#26302f"))
            rim.setColorAt(1.0, QColor("#84908d"))
            painter.setBrush(rim)
            painter.drawEllipse(center, r+2.0, r+2.0)

            # Clip flag to the circular face. SVG is drawn directly at display
            # resolution; no emoji, scaling of raster flags, or GPU context.
            painter.save()
            clip = QPainterPath()
            clip.addEllipse(dome)
            painter.setClipPath(clip)
            painter.fillRect(dome, QColor("#182423"))
            if self._flag_renderer.isValid():
                aspect = 1.0 if self.code == "isv" else 4.0/3.0
                width = 2*r*aspect
                self._flag_renderer.render(painter, QRectF(x-width/2, y-r, width, 2*r))
            else:
                font = QFont(self.font())
                font.setPixelSize(18)
                font.setBold(True)
                painter.setFont(font)
                painter.setPen(QColor("#F2F4F3"))
                painter.drawText(dome, Qt.AlignmentFlag.AlignCenter, self.code.upper())

            # Transparent curved lens: graduated shading on the perimeter,
            # a broad moving reflection and a narrow soft upper highlight.
            edge = QRadialGradient(center, r)
            edge.setColorAt(0.0, QColor(0,0,0,0))
            edge.setColorAt(0.57, QColor(0,0,0,0))
            edge.setColorAt(0.84, QColor(0,0,0,38))
            edge.setColorAt(1.0, QColor(0,0,0,158))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(edge)
            painter.drawEllipse(dome)

            shade = QLinearGradient(x,y-r,x,y+r)
            shade.setColorAt(0.0, QColor(255,255,255,43))
            shade.setColorAt(0.38, QColor(255,255,255,8))
            shade.setColorAt(0.62, QColor(0,0,0,0))
            shade.setColorAt(1.0, QColor(0,0,0,92))
            painter.setBrush(shade)
            painter.drawEllipse(dome)

            light = QPointF(x + self._light.x()*r, y + self._light.y()*r)
            reflect = QRadialGradient(light, r*0.9)
            reflect.setColorAt(0.0, QColor(255,255,255,int(90+38*t)))
            reflect.setColorAt(0.34, QColor(255,255,255,38))
            reflect.setColorAt(1.0, QColor(255,255,255,0))
            painter.setBrush(reflect)
            painter.drawEllipse(dome)

            painter.save()
            painter.translate(light)
            painter.rotate(-23)
            glint_rect = QRectF(-r*0.38, -r*0.13, r*0.76, r*0.26)
            glint = QLinearGradient(0, glint_rect.top(), 0, glint_rect.bottom())
            glint.setColorAt(0.0, QColor(255,255,255,120))
            glint.setColorAt(1.0, QColor(255,255,255,0))
            painter.setBrush(glint)
            painter.drawEllipse(glint_rect)
            painter.restore()
            painter.restore()

            painter.setBrush(Qt.BrushStyle.NoBrush)
            ring = QColor(self._accent)
            if self._selected or self.hasFocus() or t > 0.01:
                ring.setAlpha(int(205 if self._selected or self.hasFocus() else 200*t))
                painter.setPen(QPen(ring, 1.9))
            else:
                painter.setPen(QPen(QColor(210,225,222,70), 0.8))
            painter.drawEllipse(center, r+2.1, r+2.1)
        finally:
            painter.end()


class SettingsLanguageUI(QDialog):
    language_selected = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.setWindowTitle(tr('select_language_title').rstrip(':'))
        self.setModal(True)
        self.setMinimumSize(645, 650)
        self.setObjectName("ayoLanguageDialog")

        theme = ThemeSelectorLogic.get_theme()
        palette = self.palette()
        normal = _color(theme['icon_color'], palette, QPalette.ColorRole.WindowText)
        if theme['name'] == 'emerald':
            normal = QColor("#B7BEC4")
        active = _color(theme['title'], palette, QPalette.ColorRole.WindowText)
        selected = _color(theme['selection_text'], palette, QPalette.ColorRole.HighlightedText)
        disabled = _color(theme['text_muted'], palette, QPalette.ColorRole.Mid)
        accent = _color(theme['accent'], palette, QPalette.ColorRole.Highlight)

        self.setStyleSheet(
            f"QDialog#ayoLanguageDialog {{ background: {theme['bg_main']};"
            f" border: 1px solid {theme['border']}; }}"
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(1, 1, 1, 1)
        layout.setSpacing(0)
        layout.addWidget(FileDialogTitleBar(
            self, theme, normal, active, selected, disabled,
            emblem_shape='<circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/>',
        ))

        self.main_container = QWidget(self)
        self.main_container.setObjectName('languageSelectorRoot')
        self.main_container.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.main_container.setStyleSheet(
            f"QWidget#languageSelectorRoot {{ background: {theme['bg_main']}; border: none; }}"
        )
        layout.addWidget(self.main_container)
        container_layout = QVBoxLayout(self.main_container)
        container_layout.setContentsMargins(16, 12, 16, 16)
        container_layout.setSpacing(8)

        self.info_label = QLabel(" ")
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.info_label.setMinimumHeight(44)
        self.info_label.setStyleSheet(
            f"font-size: 16px; font-weight: 500; color: {theme['text']}; "
            f"background: {theme['field_alt_bg']}; border: 1px solid {theme['border']}; "
            "border-radius: 9px; padding: 6px 12px;"
        )
        container_layout.addWidget(self.info_label)
        self._current_code = SettingsLogic.get_language()
        self._current_label = next(
            ((flag, native_name, code) for code, native_name, flag in LANGUAGES
             if code == self._current_code), None
        )

        grid_widget = QWidget()
        grid_layout = QGridLayout(grid_widget)
        grid_layout.setSpacing(8)

        flag_svgs = _load_flag_svgs()
        columns = 7
        for i, (code, native_name, flag) in enumerate(LANGUAGES):
            row = i // columns
            col = i % columns
            svg = _GLOBE_SVG if code == 'isv' else flag_svgs.get(_flag_country(flag))
            btn = SettingsLanguageOptionUI(flag, native_name, code, flag_svg=svg,
                                           accent=accent, selected=(code == self._current_code))
            btn.clicked.connect(lambda _checked=False, c=code: (self.language_selected.emit(c), self.accept()))
            btn.hovered.connect(self.on_hover)
            btn.left.connect(self.on_leave)
            grid_layout.addWidget(btn, row, col)

        container_layout.addWidget(grid_widget)
        self.on_leave()

    def on_hover(self, _flag, native_name, _code):
        code = _code
        key = f"lang_{code}"
        localized_name = tr(key)
        safe_native_name = SAFE_NATIVE_LABELS.get(code, native_name)

        if localized_name == key:
            current_lang = SettingsLogic.get_language()
            if current_lang == "pl":
                localized_name = POLISH_LANGUAGE_NAMES.get(code, safe_native_name)
            else:
                localized_name = ENGLISH_LANGUAGE_NAMES.get(code, safe_native_name)

        if localized_name == safe_native_name:
            self.info_label.setText(safe_native_name)
        else:
            self.info_label.setText(f"{safe_native_name} — {localized_name}")

    def on_leave(self):
        if self._current_label:
            self.on_hover(*self._current_label)
        else:
            self.info_label.setText(" ")
