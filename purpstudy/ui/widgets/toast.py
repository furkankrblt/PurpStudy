from PySide6.QtCore import QEasingCurve, QEvent, QParallelAnimationGroup, QPoint, QPropertyAnimation, Qt, QTimer
from PySide6.QtWidgets import QFrame, QGraphicsOpacityEffect, QHBoxLayout, QWidget

from purpstudy.ui import icons
from purpstudy.ui.theme import hex_color
from purpstudy.ui.widgets.factory import label

KINDS = {
    "success": ("check-circle", "success"),
    "warning": ("alert", "warning"),
    "danger": ("alert", "danger"),
}
MARGIN = 28
DISPLAY_MS = 2800


class Toast(QFrame):
    def __init__(self, host: QWidget):
        super().__init__(host)
        self._host = host
        self._showing = False
        self.setObjectName("Toast")
        self.setAttribute(Qt.WA_TransparentForMouseEvents)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 20, 12)
        layout.setSpacing(12)
        self._icon = label()
        self._icon.setFixedSize(22, 22)
        self._text = label(name="ToastText")
        layout.addWidget(self._icon)
        layout.addWidget(self._text)

        self._effect = QGraphicsOpacityEffect(self)
        self._effect.setOpacity(0.0)
        self.setGraphicsEffect(self._effect)

        self._opacity = QPropertyAnimation(self._effect, b"opacity", self)
        self._slide = QPropertyAnimation(self, b"pos", self)
        self._group = QParallelAnimationGroup(self)
        for animation in (self._opacity, self._slide):
            animation.setDuration(300)
            animation.setEasingCurve(QEasingCurve.OutCubic)
            self._group.addAnimation(animation)
        self._group.finished.connect(self._on_finished)

        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._dismiss)

        self.hide()
        host.installEventFilter(self)

    def show_message(self, text: str, kind: str = "success") -> None:
        icon_name, color_key = KINDS.get(kind, KINDS["success"])
        self._icon.setPixmap(icons.pixmap(icon_name, hex_color(color_key), 22))
        self._text.setText(text)
        self.adjustSize()
        target = self._target_position()
        if not self.isVisible():
            self.move(target + QPoint(0, 24))
        self._showing = True
        self.show()
        self.raise_()
        self._run(target, 1.0)
        self._timer.start(DISPLAY_MS)

    def _dismiss(self) -> None:
        self._showing = False
        self._run(self.pos() + QPoint(0, 16), 0.0)

    def _run(self, target: QPoint, opacity: float) -> None:
        self._group.stop()
        self._slide.setStartValue(self.pos())
        self._slide.setEndValue(target)
        self._opacity.setStartValue(self._effect.opacity())
        self._opacity.setEndValue(opacity)
        self._group.start()

    def _on_finished(self) -> None:
        if not self._showing:
            self.hide()

    def _target_position(self) -> QPoint:
        return QPoint(self._host.width() - self.width() - MARGIN, self._host.height() - self.height() - MARGIN)

    def eventFilter(self, watched, event) -> bool:
        if watched is self._host and event.type() == QEvent.Resize and self._showing:
            self._group.stop()
            self.move(self._target_position())
        return False
