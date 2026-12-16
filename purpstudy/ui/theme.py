from PySide6.QtCore import QObject, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import QApplication

from purpstudy.paths import ICONS_DIR, STYLES_DIR

DARK = {
    "bg": "#13111C",
    "bg_alt": "#1A1625",
    "panel": "#1A1625",
    "sidebar": "#16131F",
    "card": "#241E38",
    "card_hover": "#2B2443",
    "hero_start": "#2E2152",
    "hero_end": "#1E1832",
    "hero_glow": "#55A855F7",
    "border": "#2E2747",
    "border_strong": "#45366F",
    "accent": "#7C3AED",
    "accent_light": "#A855F7",
    "accent_glow": "#C084FC",
    "accent_soft": "#C4B5FD",
    "on_accent": "#F3F0FF",
    "text": "#F3F0FF",
    "text_muted": "#A799C9",
    "text_dim": "#6F6492",
    "track": "#0F0C17",
    "backdrop": "#B008060E",
    "nav_active_start": "#787C3AED",
    "nav_active_end": "#16A855F7",
    "nav_active_text": "#F3F0FF",
    "success": "#34D399",
    "warning": "#FBBF24",
    "danger": "#F87171",
    "danger_hover": "#FCA5A5",
}

LIGHT = {
    "bg": "#F6F4FF",
    "bg_alt": "#F6F3FF",
    "panel": "#FFFFFF",
    "sidebar": "#EFEAFF",
    "card": "#FFFFFF",
    "card_hover": "#FCFAFF",
    "hero_start": "#E7DBFF",
    "hero_end": "#FFFFFF",
    "hero_glow": "#309333EA",
    "border": "#E4DCFA",
    "border_strong": "#CDBBF5",
    "accent": "#7C3AED",
    "accent_light": "#9333EA",
    "accent_glow": "#A855F7",
    "accent_soft": "#6D28D9",
    "on_accent": "#FFFFFF",
    "text": "#1E1633",
    "text_muted": "#6B5B8E",
    "text_dim": "#9C90BA",
    "track": "#E9E2FB",
    "backdrop": "#731E1633",
    "nav_active_start": "#FF7C3AED",
    "nav_active_end": "#FF9333EA",
    "nav_active_text": "#FFFFFF",
    "success": "#059669",
    "warning": "#D97706",
    "danger": "#DC2626",
    "danger_hover": "#EF4444",
}

THEMES = {"dark": DARK, "light": LIGHT}
DEFAULT_THEME = "dark"


def load_stylesheet(name: str) -> str:
    sheet = (STYLES_DIR / f"{name}.qss").read_text(encoding="utf-8")
    return sheet.replace("@icons", ICONS_DIR.as_posix())


class ThemeManager(QObject):
    changed = Signal(str)

    def __init__(self):
        super().__init__()
        self._name = DEFAULT_THEME

    @property
    def name(self) -> str:
        return self._name

    @property
    def palette(self) -> dict[str, str]:
        return THEMES[self._name]

    def apply(self, name: str) -> None:
        self._name = name if name in THEMES else DEFAULT_THEME
        app = QApplication.instance()
        if app is not None:
            app.setStyleSheet(load_stylesheet(self._name))
            for widget in app.allWidgets():
                widget.update()
        self.changed.emit(self._name)


themes = ThemeManager()


def hex_color(key: str) -> str:
    return themes.palette[key]


def color(key: str, alpha: int | None = None) -> QColor:
    value = QColor(themes.palette[key])
    if alpha is not None:
        value.setAlpha(max(0, min(255, int(alpha))))
    return value


def mix(first: QColor, second: QColor, ratio: float) -> QColor:
    ratio = max(0.0, min(1.0, ratio))
    return QColor.fromRgbF(
        first.redF() + (second.redF() - first.redF()) * ratio,
        first.greenF() + (second.greenF() - first.greenF()) * ratio,
        first.blueF() + (second.blueF() - first.blueF()) * ratio,
        first.alphaF() + (second.alphaF() - first.alphaF()) * ratio,
    )
