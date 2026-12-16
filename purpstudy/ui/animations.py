from PySide6.QtCore import Property, QEasingCurve, QObject, QPropertyAnimation
from PySide6.QtWidgets import QGraphicsOpacityEffect, QWidget


class FloatAnimator(QObject):
    def __init__(self, widget: QWidget, duration: int = 200, easing: QEasingCurve.Type = QEasingCurve.OutCubic):
        super().__init__(widget)
        self._widget = widget
        self._value = 0.0
        self._animation = QPropertyAnimation(self, b"value", self)
        self._animation.setDuration(duration)
        self._animation.setEasingCurve(easing)

    def _get_value(self) -> float:
        return self._value

    def _set_value(self, value: float) -> None:
        self._value = value
        self._widget.update()

    value = Property(float, _get_value, _set_value)

    def animate_to(self, target: float) -> None:
        self._animation.stop()
        self._animation.setStartValue(self._value)
        self._animation.setEndValue(float(target))
        self._animation.start()

    def jump_to(self, value: float) -> None:
        self._animation.stop()
        self._set_value(float(value))


def fade_in(widget: QWidget, duration: int = 340) -> None:
    previous = getattr(widget, "_fade_animation", None)
    if previous is not None:
        previous.stop()
        previous.deleteLater()
    effect = QGraphicsOpacityEffect(widget)
    effect.setOpacity(0.0)
    widget.setGraphicsEffect(effect)
    animation = QPropertyAnimation(effect, b"opacity", widget)
    animation.setDuration(duration)
    animation.setStartValue(0.0)
    animation.setEndValue(1.0)
    animation.setEasingCurve(QEasingCurve.OutCubic)
    animation.finished.connect(lambda: _clear_effect(widget, effect))
    widget._fade_animation = animation
    animation.start()


def _clear_effect(widget: QWidget, effect: QGraphicsOpacityEffect) -> None:
    if widget.graphicsEffect() is effect:
        widget.setGraphicsEffect(None)
    widget._fade_animation = None
