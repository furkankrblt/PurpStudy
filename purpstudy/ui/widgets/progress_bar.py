from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QLinearGradient, QPainter, QPainterPath, QRadialGradient
from PySide6.QtWidgets import QWidget

from purpstudy.ui.animations import FloatAnimator
from purpstudy.ui.theme import color


class GradientProgressBar(QWidget):
    def __init__(self, height: int = 14, duration: int = 1200, parent: QWidget | None = None):
        super().__init__(parent)
        self.setFixedHeight(height)
        self._progress = FloatAnimator(self, duration)

    def set_ratio(self, ratio: float, replay: bool = False) -> None:
        ratio = max(0.0, min(1.0, ratio))
        if replay:
            self._progress.jump_to(0.0)
        self._progress.animate_to(ratio)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = QRectF(self.rect())
        radius = rect.height() / 2
        painter.setPen(Qt.NoPen)
        painter.setBrush(color("track"))
        painter.drawRoundedRect(rect, radius, radius)

        progress = self._progress.value
        if progress <= 0.001:
            return
        width = max(rect.height(), rect.width() * progress)
        fill = QRectF(rect.left(), rect.top(), width, rect.height())
        gradient = QLinearGradient(fill.topLeft(), fill.topRight())
        gradient.setColorAt(0.0, color("accent"))
        gradient.setColorAt(1.0, color("accent_glow"))
        painter.setBrush(gradient)
        painter.drawRoundedRect(fill, radius, radius)

        shine = QLinearGradient(fill.topLeft(), fill.bottomLeft())
        shine.setColorAt(0.0, color("on_accent", 60))
        shine.setColorAt(0.6, color("on_accent", 0))
        painter.setBrush(shine)
        painter.drawRoundedRect(fill, radius, radius)

        path = QPainterPath()
        path.addRoundedRect(fill, radius, radius)
        tip = QPointF(fill.right() - radius, fill.center().y())
        glow = QRadialGradient(tip, rect.height() * 2.0)
        glow.setColorAt(0.0, color("accent_soft", 130))
        glow.setColorAt(1.0, color("accent_soft", 0))
        painter.fillPath(path, glow)
