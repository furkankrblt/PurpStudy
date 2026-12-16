from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QScrollArea, QVBoxLayout, QWidget

from purpstudy.ui.widgets.factory import label


class Page(QWidget):
    def __init__(self, title: str, subtitle: str, parent: QWidget | None = None):
        super().__init__(parent)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setObjectName("PageScroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        container = QWidget()
        container.setObjectName("PageContainer")
        self.content = QVBoxLayout(container)
        self.content.setContentsMargins(40, 34, 40, 36)
        self.content.setSpacing(24)

        header = QHBoxLayout()
        titles = QVBoxLayout()
        titles.setSpacing(4)
        titles.addWidget(label(title, "PageTitle"))
        titles.addWidget(label(subtitle, "PageSubtitle"))
        header.addLayout(titles)
        header.addStretch()
        self._actions = QHBoxLayout()
        self._actions.setSpacing(10)
        header.addLayout(self._actions)
        self.content.addLayout(header)

        scroll.setWidget(container)
        outer.addWidget(scroll)

    def add_header_action(self, widget: QWidget) -> None:
        self._actions.addWidget(widget, 0, Qt.AlignVCenter)

    def refresh(self, replay: bool = False) -> None:
        pass

    def on_shown(self) -> None:
        self.refresh(replay=True)
