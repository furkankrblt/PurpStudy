from PySide6.QtCore import QPointF, QRectF, QSize, Qt
from PySide6.QtGui import QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import QPushButton, QWidget

from purpstudy.ui import icons
from purpstudy.ui.animations import FloatAnimator
from purpstudy.ui.theme import color, hex_color, mix, themes

ICON_SIZE = 18
ICON_GAP = 8
HORIZONTAL_PADDING = 22
HEIGHT = 42


class GradientButton(QPushButton):
    def __init__(self, text: str = "", icon_name: str | None = None, parent: QWidget | None = None):
        super().__init__(text, parent)
        self.setObjectName("GradientButton")
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(HEIGHT)
        self._icon_name = icon_name
        self._icon_pixmap = None
        self._hover = FloatAnimator(self, 220)
        self._load_icon()
        themes.changed.connect(self._load_icon)

    def _load_icon(self, *_) -> None:
        if self._icon_name:
            self._icon_pixmap = icons.pixmap(self._icon_name, hex_color("on_accent"), ICON_SIZE)
        self.update()

    def sizeHint(self) -> QSize:
        width = self.fontMetrics().horizontalAdvance(self.text()) + HORIZONTAL_PADDING * 2
        if self._icon_pixmap is not None:
            width += ICON_SIZE + ICON_GAP
        return QSize(width, HEIGHT)

    def minimumSizeHint(self) -> QSize:
        return self.sizeHint()

    def enterEvent(self, event) -> None:
        self._hover.animate_to(1.0)
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._hover.animate_to(0.0)
        super().leaveEvent(event)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        if self.isDown():
            rect.adjust(1.5, 1.5, -1.5, -1.5)
        hover = self._hover.value if self.isEnabled() else 0.0
        if not self.isEnabled():
            painter.setOpacity(0.4)

        gradient = QLinearGradient(rect.topLeft(), rect.topRight())
        gradient.setColorAt(0.0, mix(color("accent"), color("accent_light"), 0.3 * hover))
        gradient.setColorAt(1.0, mix(color("accent_light"), color("accent_glow"), 0.7 * hover))
        painter.setPen(Qt.NoPen)
        painter.setBrush(gradient)
        painter.drawRoundedRect(rect, 12, 12)

        if hover > 0.01:
            painter.setPen(QPen(color("accent_soft", 140 * hover), 1))
            painter.setBrush(Qt.NoBrush)
            painter.drawRoundedRect(rect.adjusted(0.5, 0.5, -0.5, -0.5), 12, 12)

        metrics = self.fontMetrics()
        text_width = metrics.horizontalAdvance(self.text())
        icon_width = ICON_SIZE + ICON_GAP if self._icon_pixmap is not None else 0
        x = rect.center().x() - (text_width + icon_width) / 2
        if self._icon_pixmap is not None:
            painter.drawPixmap(QPointF(x, rect.center().y() - ICON_SIZE / 2), self._icon_pixmap)
            x += icon_width
        painter.setPen(color("on_accent"))
        painter.drawText(QRectF(x, rect.top(), text_width + 4, rect.height()), Qt.AlignLeft | Qt.AlignVCenter,
                         self.text())
