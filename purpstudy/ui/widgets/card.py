from PySide6.QtCore import QPointF, QRectF
from PySide6.QtGui import QLinearGradient, QPainter, QPainterPath, QPen, QRadialGradient
from PySide6.QtWidgets import QFrame, QWidget

from purpstudy.ui.animations import FloatAnimator
from purpstudy.ui.theme import color, mix


class Card(QFrame):
    def __init__(self, parent: QWidget | None = None, hoverable: bool = False, variant: str = "default",
                 radius: float = 16.0):
        super().__init__(parent)
        self._hoverable = hoverable
        self._variant = variant
        self._radius = radius
        self._hover = FloatAnimator(self, 220)

    def enterEvent(self, event) -> None:
        if self._hoverable:
            self._hover.animate_to(1.0)
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        if self._hoverable:
            self._hover.animate_to(0.0)
        super().leaveEvent(event)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        hover = self._hover.value
        path = QPainterPath()
        path.addRoundedRect(rect, self._radius, self._radius)

        if self._variant == "hero":
            gradient = QLinearGradient(rect.topLeft(), rect.bottomRight())
            gradient.setColorAt(0.0, color("hero_start"))
            gradient.setColorAt(1.0, color("hero_end"))
            painter.fillPath(path, gradient)
            glow = QRadialGradient(QPointF(rect.right() - rect.width() * 0.12, rect.top()), rect.height() * 1.1)
            glow_color = color("hero_glow")
            glow.setColorAt(0.0, glow_color)
            glow_color.setAlpha(0)
            glow.setColorAt(1.0, glow_color)
            painter.fillPath(path, glow)
            border = color("border_strong")
        else:
            painter.fillPath(path, mix(color("card"), color("card_hover"), hover))
            border = mix(color("border"), color("accent_light", 150), hover)

        painter.setPen(QPen(border, 1))
        painter.drawPath(path)
