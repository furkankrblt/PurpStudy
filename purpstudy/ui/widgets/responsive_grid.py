from PySide6.QtWidgets import QGridLayout, QWidget


class ResponsiveGrid(QWidget):
    def __init__(self, min_column_width: int = 250, spacing: int = 18, parent: QWidget | None = None):
        super().__init__(parent)
        self._min_column_width = min_column_width
        self._spacing = spacing
        self._grid = QGridLayout(self)
        self._grid.setContentsMargins(0, 0, 0, 0)
        self._grid.setSpacing(spacing)
        self._items: list[QWidget] = []
        self._fillers: list[QWidget] = []
        self._columns = 0

    def set_widgets(self, widgets: list[QWidget]) -> None:
        for widget in self._items + self._fillers:
            self._grid.removeWidget(widget)
            widget.deleteLater()
        self._items = list(widgets)
        self._fillers = []
        self._columns = 0
        self._relayout()

    def _column_count(self) -> int:
        return max(1, (self.width() + self._spacing) // (self._min_column_width + self._spacing))

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if self._column_count() != self._columns:
            self._relayout()

    def _relayout(self) -> None:
        columns = self._column_count()
        self._columns = columns
        for widget in self._items + self._fillers:
            self._grid.removeWidget(widget)
        for filler in self._fillers:
            filler.deleteLater()
        self._fillers = []
        for index, widget in enumerate(self._items):
            self._grid.addWidget(widget, index // columns, index % columns)
        for column in range(len(self._items), columns):
            filler = QWidget(self)
            self._fillers.append(filler)
            self._grid.addWidget(filler, 0, column)
        for column in range(max(columns, self._grid.columnCount())):
            self._grid.setColumnStretch(column, 1 if column < columns else 0)
