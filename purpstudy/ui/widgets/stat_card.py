from typing import Callable

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget

from purpstudy.ui import icons
from purpstudy.ui.formatting import number
from purpstudy.ui.theme import hex_color, themes
from purpstudy.ui.widgets.card import Card
from purpstudy.ui.widgets.count_label import CountLabel
from purpstudy.ui.widgets.factory import label


class StatCard(Card):
    def __init__(self, title: str, icon_name: str, unit: str, formatter: Callable[[float], str] = number,
                 parent: QWidget | None = None):
        super().__init__(parent, hoverable=True)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(14)

        header = QHBoxLayout()
        header.setSpacing(12)
        badge = label(name="IconBadge")
        badge.setFixedSize(40, 40)
        badge.setAlignment(Qt.AlignCenter)
        self._badge = badge
        self._icon_name = icon_name
        self._load_icon()
        themes.changed.connect(self._load_icon)
        header.addWidget(badge)
        header.addWidget(label(title, "StatTitle"), 1)

        values = QHBoxLayout()
        values.setSpacing(8)
        self.value_label = CountLabel("StatValue", formatter)
        self._unit = label(unit, "StatUnit")
        values.addWidget(self.value_label, 0, Qt.AlignBottom)
        values.addWidget(self._unit, 0, Qt.AlignBottom)
        values.addStretch()

        layout.addLayout(header)
        layout.addLayout(values)

    def _load_icon(self, *_) -> None:
        self._badge.setPixmap(icons.pixmap(self._icon_name, hex_color("accent_soft"), 20))

    def set_value(self, value: float, replay: bool = False) -> None:
        self.value_label.set_value(value, from_zero=replay)

    def set_placeholder(self, text: str) -> None:
        self.value_label.set_placeholder(text)
