from PySide6.QtCore import QEasingCurve, QPropertyAnimation, QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (QDialog, QGraphicsOpacityEffect, QHBoxLayout, QLabel, QMainWindow, QStackedWidget,
                               QWidget)

from purpstudy.core.service import StudyService
from purpstudy.i18n import tr
from purpstudy.paths import ICONS_DIR
from purpstudy.ui.animations import fade_in
from purpstudy.ui.dialogs.add_entry_dialog import AddEntryDialog
from purpstudy.ui.dialogs.simple_dialogs import ConfirmDialog, TextInputDialog
from purpstudy.ui.formatting import number
from purpstudy.ui.pages.dashboard import DashboardPage
from purpstudy.ui.pages.settings import SettingsPage
from purpstudy.ui.pages.statistics import StatisticsPage
from purpstudy.ui.pages.subjects import SubjectsPage
from purpstudy.ui.theme import themes
from purpstudy.ui.widgets.sidebar import Sidebar
from purpstudy.ui.widgets.toast import Toast

DASHBOARD, SUBJECTS, STATISTICS, SETTINGS = range(4)
THEME_SWITCH_DELAY_MS = 150
THEME_FADE_MS = 450


class MainWindow(QMainWindow):
    def __init__(self, service: StudyService):
        super().__init__()
        self._service = service
        self.setWindowTitle(tr("app.name"))
        self.setWindowIcon(QIcon(str(ICONS_DIR / "logo.svg")))
        self.resize(1280, 820)
        self.setMinimumSize(1100, 700)

        root = QWidget()
        root.setObjectName("AppRoot")
        self.setCentralWidget(root)
        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self._sidebar = Sidebar([
            (tr("nav.dashboard"), "home"),
            (tr("nav.subjects"), "book"),
            (tr("nav.statistics"), "chart"),
            (tr("nav.settings"), "settings"),
        ])
        self._stack = QStackedWidget()
        self._stack.setObjectName("PageStack")
        self._pages = [
            DashboardPage(service, self),
            SubjectsPage(service, self),
            StatisticsPage(service, self),
            SettingsPage(service, self),
        ]
        for page in self._pages:
            self._stack.addWidget(page)
        layout.addWidget(self._sidebar)
        layout.addWidget(self._stack, 1)

        self._toast = Toast(root)

        self._sidebar.page_selected.connect(self.show_page)
        self._sidebar.theme_selected.connect(self._on_theme_selected)
        service.data_changed.connect(self._refresh_current)
        service.settings_changed.connect(self._on_settings_changed)

        self._update_sidebar_info()
        self._sidebar.set_current(DASHBOARD, animate=False)
        self._pages[DASHBOARD].on_shown()

    def show_page(self, index: int) -> None:
        self._sidebar.set_current(index)
        if index == self._stack.currentIndex():
            return
        self._stack.setCurrentIndex(index)
        page = self._pages[index]
        page.on_shown()
        fade_in(page)

    def _on_theme_selected(self, name: str) -> None:
        QTimer.singleShot(THEME_SWITCH_DELAY_MS, lambda: self._apply_theme(name))

    def _apply_theme(self, name: str) -> None:
        if name == themes.name:
            return
        root = self.centralWidget()
        snapshot = QLabel(root)
        snapshot.setPixmap(root.grab())
        snapshot.setGeometry(root.rect())
        snapshot.show()
        snapshot.raise_()

        themes.apply(name)
        self._service.set_theme(name)

        effect = QGraphicsOpacityEffect(snapshot)
        snapshot.setGraphicsEffect(effect)
        fade = QPropertyAnimation(effect, b"opacity", snapshot)
        fade.setDuration(THEME_FADE_MS)
        fade.setStartValue(1.0)
        fade.setEndValue(0.0)
        fade.setEasingCurve(QEasingCurve.InOutQuad)
        fade.finished.connect(snapshot.deleteLater)
        fade.start()

    def notify(self, text: str, kind: str = "success") -> None:
        self._toast.show_message(text, kind)

    def open_add_entry(self, subject_id: int | None = None) -> None:
        subjects = self._service.subjects()
        if not subjects:
            self.notify(tr("toast.no_subjects"), "warning")
            self.show_page(SETTINGS)
            return
        dialog = AddEntryDialog(self, subjects, subject_id)
        if dialog.exec() != QDialog.Accepted:
            return
        entry = dialog.entry_input()
        self._service.add_entry(entry)
        name = next(subject.name for subject in subjects if subject.id == entry.subject_id)
        self.notify(tr("toast.entry_added", subject=name, count=number(entry.question_count)))

    def confirm(self, title: str, message: str, confirm_text: str) -> bool:
        return ConfirmDialog(self, title, message, confirm_text).exec() == QDialog.Accepted

    def ask_text(self, title: str, caption: str, placeholder: str) -> str | None:
        dialog = TextInputDialog(self, title, caption, placeholder)
        if dialog.exec() == QDialog.Accepted:
            return dialog.value()
        return None

    def _refresh_current(self) -> None:
        self._stack.currentWidget().refresh()

    def _on_settings_changed(self) -> None:
        self._update_sidebar_info()
        self._refresh_current()

    def _update_sidebar_info(self) -> None:
        mode = self._service.exam_mode()
        title = tr(f"presets.{mode}.title") if mode else tr("sidebar.no_exam_mode")
        goal = tr("sidebar.daily_goal", goal=number(self._service.daily_goal()))
        self._sidebar.update_info(title, goal)
