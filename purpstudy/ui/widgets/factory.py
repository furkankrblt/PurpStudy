from PySide6.QtCore import QObject, QSize, Qt
from PySide6.QtWidgets import QAbstractButton, QFrame, QLabel, QLayout, QPushButton

from purpstudy.ui import icons
from purpstudy.ui.theme import hex_color, themes


class ThemedIcon(QObject):
    def __init__(self, button: QAbstractButton, icon_name: str, color_key: str, size: int):
        super().__init__(button)
        self._button = button
        self._icon_name = icon_name
        self._color_key = color_key
        self._size = size
        button.setIconSize(QSize(size, size))
        themes.changed.connect(self.refresh)
        self.refresh()

    def refresh(self, *_) -> None:
        self._button.setIcon(icons.icon(self._icon_name, hex_color(self._color_key), self._size))


def label(text: str = "", name: str | None = None, wrap: bool = False) -> QLabel:
    widget = QLabel(text)
    if name:
        widget.setObjectName(name)
    widget.setWordWrap(wrap)
    return widget


def styled_button(text: str, name: str, icon_name: str | None = None, icon_color: str = "accent_soft") -> QPushButton:
    button = QPushButton(text)
    button.setObjectName(name)
    button.setCursor(Qt.PointingHandCursor)
    if icon_name:
        ThemedIcon(button, icon_name, icon_color, 16)
    return button


def icon_button(icon_name: str, tooltip: str = "", color_key: str = "text_dim", name: str = "IconButton") -> QPushButton:
    button = QPushButton()
    button.setObjectName(name)
    button.setCursor(Qt.PointingHandCursor)
    ThemedIcon(button, icon_name, color_key, 18)
    button.setFixedSize(34, 34)
    if tooltip:
        button.setToolTip(tooltip)
    return button


def separator() -> QFrame:
    line = QFrame()
    line.setObjectName("Separator")
    line.setFixedHeight(1)
    return line


def clear_layout(layout: QLayout) -> None:
    while layout.count():
        item = layout.takeAt(0)
        widget = item.widget()
        if widget is not None:
            widget.deleteLater()
        elif item.layout() is not None:
            clear_layout(item.layout())
