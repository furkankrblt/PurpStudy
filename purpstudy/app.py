import sys

from PySide6.QtCore import QLocale, Qt
from PySide6.QtGui import QFont, QGuiApplication, QIcon
from PySide6.QtWidgets import QApplication

from purpstudy import i18n
from purpstudy.core.presets import load_presets
from purpstudy.core.service import StudyService
from purpstudy.data.database import Database
from purpstudy.paths import ICONS_DIR, database_path
from purpstudy.ui.main_window import MainWindow
from purpstudy.ui.theme import DEFAULT_THEME, themes

FONT_FAMILIES = ["Segoe UI", "Inter", "Helvetica Neue", "Arial"]


def create_application(argv: list[str], theme: str = DEFAULT_THEME) -> QApplication:
    QGuiApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    app = QApplication(argv)
    app.setApplicationName("PurpStudy")
    app.setWindowIcon(QIcon(str(ICONS_DIR / "logo.svg")))
    QLocale.setDefault(QLocale(QLocale.Language.Turkish, QLocale.Country.Turkey))
    i18n.load("tr")
    font = QFont()
    font.setFamilies(FONT_FAMILIES)
    font.setPointSize(10)
    app.setFont(font)
    app.setStyle("Fusion")
    themes.apply(theme)
    return app


def run() -> int:
    database = Database(database_path())
    service = StudyService(database, load_presets())
    app = create_application(sys.argv, service.theme())
    window = MainWindow(service)
    window.show()
    exit_code = app.exec()
    database.close()
    return exit_code
