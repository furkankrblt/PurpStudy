from PySide6.QtCore import QEasingCurve, QPoint, QPointF, QPropertyAnimation, QRectF, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QLinearGradient, QPainter
from PySide6.QtWidgets import QAbstractButton, QButtonGroup, QFrame, QHBoxLayout, QVBoxLayout, QWidget

from purpstudy.i18n import tr
from purpstudy.ui import icons
from purpstudy.ui.animations import FloatAnimator
from purpstudy.ui.theme import color, hex_color, mix, themes
from purpstudy.ui.widgets.factory import label
from purpstudy.ui.widgets.theme_switch import ThemeSwitch

SIDEBAR_WIDTH = 248
INDICATOR_SIZE = QSize(4, 24)


class NavButton(QAbstractButton):
    def __init__(self, text: str, icon_name: str, parent: QWidget | None = None):
        super().__init__(parent)
        self.setText(text)
        self.setObjectName("NavButton")
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(46)
        self._icon_name = icon_name
        self._hover = FloatAnimator(self, 180)
        self._active = FloatAnimator(self, 280)
        self.toggled.connect(lambda checked: self._active.animate_to(1.0 if checked else 0.0))
        self._load_icons()
        themes.changed.connect(self._load_icons)

    def _load_icons(self, *_) -> None:
        self._pixmaps = (
            icons.pixmap(self._icon_name, hex_color("text_muted"), 20),
            icons.pixmap(self._icon_name, hex_color("text"), 20),
            icons.pixmap(self._icon_name, hex_color("nav_active_text"), 20),
        )
        self.update()

    def sizeHint(self) -> QSize:
        return QSize(SIDEBAR_WIDTH - 32, 46)

    def enterEvent(self, event) -> None:
        self._hover.animate_to(1.0)
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._hover.animate_to(0.0)
        super().leaveEvent(event)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = QRectF(self.rect())
        hover = self._hover.value
        active = self._active.value
        painter.setPen(Qt.NoPen)

        if hover > 0.01 and active < 0.99:
            painter.setBrush(color("card", 170 * hover * (1 - active)))
            painter.drawRoundedRect(rect, 12, 12)
        if active > 0.01:
            start = color("nav_active_start")
            end = color("nav_active_end")
            start.setAlphaF(start.alphaF() * active)
            end.setAlphaF(end.alphaF() * active)
            gradient = QLinearGradient(rect.topLeft(), rect.topRight())
            gradient.setColorAt(0.0, start)
            gradient.setColorAt(1.0, end)
            painter.setBrush(gradient)
            painter.drawRoundedRect(rect, 12, 12)

        hovered = hover * (1 - active)
        icon_point = QPointF(16, rect.center().y() - 10)
        normal, highlighted, selected = self._pixmaps
        for pixmap, opacity in ((normal, (1 - hovered) * (1 - active)), (highlighted, hovered), (selected, active)):
            if opacity > 0.01:
                painter.setOpacity(opacity)
                painter.drawPixmap(icon_point, pixmap)
        painter.setOpacity(1.0)

        text_color = mix(mix(color("text_muted"), color("text"), hover), color("nav_active_text"), active)
        painter.setPen(text_color)
        painter.drawText(rect.adjusted(50, 0, -8, 0), Qt.AlignVCenter | Qt.AlignLeft, self.text())


class Sidebar(QFrame):
    page_selected = Signal(int)
    theme_selected = Signal(str)

    def __init__(self, items: list[tuple[str, str]], parent: QWidget | None = None):
        super().__init__(parent)
        self.setObjectName("Sidebar")
        self.setFixedWidth(SIDEBAR_WIDTH)
        self._current = -1

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 26, 16, 20)
        layout.setSpacing(6)

        brand = QHBoxLayout()
        brand.setContentsMargins(6, 0, 0, 0)
        brand.setSpacing(12)
        logo = label()
        logo.setFixedSize(42, 42)
        logo.setPixmap(icons.asset_pixmap("logo", 42))
        names = QVBoxLayout()
        names.setSpacing(0)
        names.addWidget(label(tr("app.name"), "AppName"))
        names.addWidget(label(tr("app.tagline"), "AppTagline"))
        brand.addWidget(logo)
        brand.addLayout(names)
        brand.addStretch()
        layout.addLayout(brand)
        layout.addSpacing(30)
        layout.addWidget(label(tr("sidebar.menu"), "SidebarSection"))
        layout.addSpacing(4)

        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self._buttons: list[NavButton] = []
        for index, (text, icon_name) in enumerate(items):
            button = NavButton(text, icon_name)
            self._group.addButton(button, index)
            self._buttons.append(button)
            layout.addWidget(button)
        self._group.idClicked.connect(self._on_clicked)

        layout.addStretch()

        layout.addWidget(label(tr("theme.section"), "SidebarSection"))
        layout.addSpacing(4)
        self.theme_switch = ThemeSwitch({"dark": tr("theme.dark"), "light": tr("theme.light")})
        self.theme_switch.theme_selected.connect(self.theme_selected)
        layout.addWidget(self.theme_switch)
        layout.addSpacing(14)

        footer = QFrame()
        footer.setObjectName("SidebarFooter")
        footer_layout = QVBoxLayout(footer)
        footer_layout.setContentsMargins(16, 14, 16, 14)
        footer_layout.setSpacing(3)
        footer_layout.addWidget(label(tr("sidebar.exam_mode"), "FooterLabel"))
        self._exam_value = label(name="FooterValue")
        self._goal_value = label(name="FooterHint")
        footer_layout.addWidget(self._exam_value)
        footer_layout.addWidget(self._goal_value)
        layout.addWidget(footer)

        self._indicator = QFrame(self)
        self._indicator.setObjectName("NavIndicator")
        self._indicator.setFixedSize(INDICATOR_SIZE)
        self._indicator.hide()
        self._indicator_animation = QPropertyAnimation(self._indicator, b"pos", self)
        self._indicator_animation.setDuration(360)
        self._indicator_animation.setEasingCurve(QEasingCurve.OutCubic)

    def set_current(self, index: int, animate: bool = True) -> None:
        self._current = index
        self._buttons[index].setChecked(True)
        self._move_indicator(animate)

    def update_info(self, exam_title: str, goal_text: str) -> None:
        self._exam_value.setText(exam_title)
        self._goal_value.setText(goal_text)

    def _on_clicked(self, index: int) -> None:
        self.page_selected.emit(index)

    def _indicator_target(self) -> QPoint:
        button = self._buttons[self._current]
        top = button.mapTo(self, QPoint(0, 0)).y()
        return QPoint(4, top + (button.height() - INDICATOR_SIZE.height()) // 2)

    def _move_indicator(self, animate: bool) -> None:
        if self._current < 0:
            return
        target = self._indicator_target()
        self._indicator_animation.stop()
        if animate and self._indicator.isVisible():
            self._indicator_animation.setStartValue(self._indicator.pos())
            self._indicator_animation.setEndValue(target)
            self._indicator_animation.start()
        else:
            self._indicator.move(target)
            self._indicator.show()
        self._indicator.raise_()

    def showEvent(self, event) -> None:
        super().showEvent(event)
        QTimer.singleShot(0, lambda: self._move_indicator(False))

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._move_indicator(False)
