from typing import Callable

from PySide6.QtCore import QEasingCurve, QVariantAnimation
from PySide6.QtWidgets import QLabel, QWidget

from purpstudy.ui.formatting import number


class CountLabel(QLabel):
    def __init__(self, name: str, formatter: Callable[[float], str] = number, parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName(name)
        self._formatter = formatter
        self._value = 0.0
        self._animation = QVariantAnimation(self)
        self._animation.setDuration(850)
        self._animation.setEasingCurve(QEasingCurve.OutCubic)
        self._animation.valueChanged.connect(self._render)
        self._render(0.0)

    def _render(self, value) -> None:
        self.setText(self._formatter(float(value)))

    def set_value(self, value: float, from_zero: bool = False) -> None:
        start = 0.0 if from_zero else self._value
        self._value = float(value)
        self._animation.stop()
        if start == self._value:
            self._render(self._value)
            return
        self._animation.setStartValue(start)
        self._animation.setEndValue(self._value)
        self._animation.start()

    def set_placeholder(self, text: str) -> None:
        self._animation.stop()
        self._value = 0.0
        self.setText(text)
