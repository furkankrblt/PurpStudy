from PySide6.QtCore import QEasingCurve, QPropertyAnimation, Qt
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import QDialog, QFrame, QHBoxLayout, QLayout, QPushButton, QVBoxLayout, QWidget

from purpstudy.i18n import tr
from purpstudy.ui.theme import color
from purpstudy.ui.widgets.factory import icon_button, label, styled_button


def field(caption: str, widget: QWidget | QLayout) -> QVBoxLayout:
    layout = QVBoxLayout()
    layout.setSpacing(6)
    layout.addWidget(label(caption, "FieldLabel"))
    if isinstance(widget, QLayout):
        layout.addLayout(widget)
    else:
        layout.addWidget(widget)
    return layout


class OverlayDialog(QDialog):
    def __init__(self, parent: QWidget, title: str, width: int = 460):
        super().__init__(parent)
        self.setWindowFlags(Qt.Dialog | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setModal(True)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(24, 24, 24, 24)
        self.panel = QFrame()
        self.panel.setObjectName("DialogPanel")
        self.panel.setFixedWidth(width)
        row = QHBoxLayout()
        row.addStretch()
        row.addWidget(self.panel)
        row.addStretch()
        outer.addStretch()
        outer.addLayout(row)
        outer.addStretch()

        self.body = QVBoxLayout(self.panel)
        self.body.setContentsMargins(28, 24, 28, 26)
        self.body.setSpacing(18)

        header = QHBoxLayout()
        header.addWidget(label(title, "DialogTitle"))
        header.addStretch()
        close = icon_button("x", color_key="text_muted", name="CloseButton")
        close.clicked.connect(self.reject)
        header.addWidget(close)
        self.body.addLayout(header)

        self._fade = QPropertyAnimation(self, b"windowOpacity", self)
        self._fade.setDuration(220)
        self._fade.setEasingCurve(QEasingCurve.OutCubic)

    def add_actions(self, primary: QPushButton) -> None:
        row = QHBoxLayout()
        row.setSpacing(10)
        row.addStretch()
        cancel = styled_button(tr("dialog.cancel"), "GhostButton")
        cancel.clicked.connect(self.reject)
        row.addWidget(cancel)
        row.addWidget(primary)
        self.body.addSpacing(4)
        self.body.addLayout(row)

    def showEvent(self, event) -> None:
        parent = self.parentWidget()
        if parent is not None:
            self.setGeometry(parent.window().geometry())
        self.setWindowOpacity(0.0)
        super().showEvent(event)
        self._fade.stop()
        self._fade.setStartValue(0.0)
        self._fade.setEndValue(1.0)
        self._fade.start()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.fillRect(self.rect(), color("backdrop"))

    def mousePressEvent(self, event) -> None:
        if not self.panel.geometry().contains(event.position().toPoint()):
            self.reject()
            return
        super().mousePressEvent(event)
