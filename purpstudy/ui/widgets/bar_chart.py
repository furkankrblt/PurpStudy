import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QFont, QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import QWidget

from purpstudy.ui.animations import FloatAnimator
from purpstudy.ui.formatting import number
from purpstudy.ui.theme import color

GRID_LINES = 4
LEFT_AXIS = 44
TOP_SPACE = 28
BOTTOM_SPACE = 34


def nice_step(raw: float) -> int:
    raw = max(raw, 1.0)
    exponent = 10 ** math.floor(math.log10(raw))
    for multiplier in (1, 2, 5, 10):
        if raw <= multiplier * exponent:
            return int(multiplier * exponent)
    return int(10 * exponent)


class BarChart(QWidget):
    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self.setMinimumHeight(270)
        self.setMouseTracking(True)
        self._labels: list[str] = []
        self._highlights: list[bool] = []
        self._start_values: list[float] = []
        self._target_values: list[float] = []
        self._growth = FloatAnimator(self, 950)
        self._hover_index = -1

    def set_items(self, items: list[tuple[str, int, bool]], replay: bool = False) -> None:
        if replay or len(items) != len(self._target_values):
            start = [0.0] * len(items)
        else:
            start = [self._value_at(index) for index in range(len(items))]
        self._labels = [item[0] for item in items]
        self._target_values = [float(item[1]) for item in items]
        self._highlights = [item[2] for item in items]
        self._start_values = start
        self._growth.jump_to(0.0)
        self._growth.animate_to(1.0)

    def _value_at(self, index: int) -> float:
        start = self._start_values[index]
        return start + (self._target_values[index] - start) * self._growth.value

    def _plot_rect(self) -> QRectF:
        return QRectF(LEFT_AXIS, TOP_SPACE, self.width() - LEFT_AXIS - 8, self.height() - TOP_SPACE - BOTTOM_SPACE)

    def mouseMoveEvent(self, event) -> None:
        index = -1
        if self._labels:
            plot = self._plot_rect()
            slot = plot.width() / len(self._labels)
            x = event.position().x() - plot.left()
            if 0 <= x < plot.width():
                index = int(x // slot)
        if index != self._hover_index:
            self._hover_index = index
            self.update()

    def leaveEvent(self, event) -> None:
        self._hover_index = -1
        self.update()
        super().leaveEvent(event)

    def paintEvent(self, event) -> None:
        if not self._labels:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        plot = self._plot_rect()
        step = nice_step(max(self._target_values) / GRID_LINES)
        scale_max = step * GRID_LINES

        small = QFont(self.font())
        small.setPixelSize(11)
        bold = QFont(self.font())
        bold.setPixelSize(12)
        bold.setBold(True)
        days = QFont(self.font())
        days.setPixelSize(12)

        painter.setFont(small)
        for line in range(GRID_LINES + 1):
            y = plot.bottom() - plot.height() * line / GRID_LINES
            painter.setPen(QPen(color("border", 200), 1, Qt.DashLine))
            painter.drawLine(QPointF(plot.left(), y), QPointF(plot.right(), y))
            painter.setPen(color("text_dim"))
            painter.drawText(QRectF(0, y - 8, LEFT_AXIS - 12, 16), Qt.AlignRight | Qt.AlignVCenter,
                             number(step * line))

        slot = plot.width() / len(self._labels)
        bar_width = min(46.0, slot * 0.5)
        for index, text in enumerate(self._labels):
            center_x = plot.left() + slot * (index + 0.5)
            value = self._value_at(index)
            hovered = index == self._hover_index
            highlighted = self._highlights[index]

            track = QRectF(center_x - bar_width / 2, plot.top(), bar_width, plot.height())
            painter.setPen(Qt.NoPen)
            painter.setBrush(color("bg_alt", 220 if hovered else 150))
            painter.drawRoundedRect(track, 10, 10)

            height = plot.height() * min(value / scale_max, 1.0)
            if height > 0.5:
                bar = QRectF(center_x - bar_width / 2, plot.bottom() - height, bar_width, height)
                gradient = QLinearGradient(bar.topLeft(), bar.bottomLeft())
                gradient.setColorAt(0.0, color("accent_glow") if hovered or highlighted else color("accent_light"))
                gradient.setColorAt(1.0, color("accent"))
                dimmed = self._hover_index >= 0 and not hovered
                painter.setOpacity(0.55 if dimmed else 1.0)
                painter.setBrush(gradient)
                radius = min(10.0, bar_width / 2, height / 2)
                painter.drawRoundedRect(bar, radius, radius)
                painter.setOpacity(1.0)

            if self._target_values[index] > 0:
                painter.setFont(bold)
                painter.setPen(color("text") if hovered or highlighted else color("text_muted"))
                painter.drawText(QRectF(center_x - 40, plot.bottom() - height - 22, 80, 18), Qt.AlignCenter,
                                 number(value))

            painter.setFont(days)
            painter.setPen(color("accent_soft") if highlighted else color("text_muted"))
            painter.drawText(QRectF(center_x - slot / 2, plot.bottom() + 10, slot, 20), Qt.AlignCenter, text)
