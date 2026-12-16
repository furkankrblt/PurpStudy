from PySide6.QtCore import QPointF, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QFont, QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import QWidget

from purpstudy.ui import icons
from purpstudy.ui.animations import FloatAnimator
from purpstudy.ui.theme import color, hex_color, mix, themes

OPTIONS = ("dark", "light")
OPTION_ICONS = {"dark": "moon", "light": "sun"}
ICON_SIZE = 16
PADDING = 4.0


class ThemeSwitch(QWidget):
    theme_selected = Signal(str)

    def __init__(self, labels: dict[str, str], parent: QWidget | None = None):
        super().__init__(parent)
        self.setFixedHeight(42)
        self.setCursor(Qt.PointingHandCursor)
        self._labels = labels
        self._current = themes.name
        self._position = FloatAnimator(self, 340)
        self._position.jump_to(OPTIONS.index(self._current))
        self._hover = FloatAnimator(self, 180)
        self._pixmaps: dict[str, tuple] = {}
        self._load_icons()
        themes.changed.connect(self._on_theme_changed)

    def sizeHint(self) -> QSize:
        return QSize(200, 42)

    def _load_icons(self) -> None:
        self._pixmaps = {
            name: (
                icons.pixmap(OPTION_ICONS[name], hex_color("text_muted"), ICON_SIZE),
                icons.pixmap(OPTION_ICONS[name], hex_color("on_accent"), ICON_SIZE),
            )
            for name in OPTIONS
        }

    def set_theme(self, name: str, animate: bool = True) -> None:
        self._current = name
        target = float(OPTIONS.index(name))
        if animate:
            self._position.animate_to(target)
        else:
            self._position.jump_to(target)

    def _on_theme_changed(self, name: str) -> None:
        self._load_icons()
        if name != self._current:
            self.set_theme(name)
        self.update()

    def enterEvent(self, event) -> None:
        self._hover.animate_to(1.0)
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._hover.animate_to(0.0)
        super().leaveEvent(event)

    def mousePressEvent(self, event) -> None:
        if event.button() != Qt.LeftButton:
            return
        index = 0 if event.position().x() < self.width() / 2 else 1
        name = OPTIONS[index]
        if name == self._current:
            name = OPTIONS[1 - index]
        self.set_theme(name)
        self.theme_selected.emit(name)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        radius = rect.height() / 2

        painter.setPen(QPen(mix(color("border"), color("border_strong"), self._hover.value), 1))
        painter.setBrush(color("bg_alt"))
        painter.drawRoundedRect(rect, radius, radius)

        half = (rect.width() - PADDING * 2) / 2
        position = self._position.value
        knob = QRectF(rect.left() + PADDING + half * position, rect.top() + PADDING, half,
                      rect.height() - PADDING * 2)
        gradient = QLinearGradient(knob.topLeft(), knob.topRight())
        gradient.setColorAt(0.0, color("accent"))
        gradient.setColorAt(1.0, color("accent_light"))
        painter.setPen(Qt.NoPen)
        painter.setBrush(gradient)
        knob_radius = knob.height() / 2
        painter.drawRoundedRect(knob, knob_radius, knob_radius)

        font = QFont(self.font())
        font.setPixelSize(13)
        font.setBold(True)
        painter.setFont(font)
        metrics = painter.fontMetrics()
        for index, name in enumerate(OPTIONS):
            selected = max(0.0, 1.0 - abs(position - index))
            slot = QRectF(rect.left() + PADDING + half * index, rect.top(), half, rect.height())
            text = self._labels[name]
            content_width = ICON_SIZE + 7 + metrics.horizontalAdvance(text)
            x = slot.center().x() - content_width / 2
            icon_point = QPointF(x, slot.center().y() - ICON_SIZE / 2)
            muted, active = self._pixmaps[name]
            painter.setOpacity(1.0 - selected)
            painter.drawPixmap(icon_point, muted)
            painter.setOpacity(selected)
            painter.drawPixmap(icon_point, active)
            painter.setOpacity(1.0)
            painter.setPen(mix(color("text_muted"), color("on_accent"), selected))
            painter.drawText(QRectF(x + ICON_SIZE + 7, slot.top(), slot.width(), slot.height()),
                             Qt.AlignLeft | Qt.AlignVCenter, text)
