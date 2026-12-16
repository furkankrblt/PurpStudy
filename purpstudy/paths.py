import os
from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = PACKAGE_DIR.parent
ASSETS_DIR = PROJECT_DIR / "assets"
STYLES_DIR = ASSETS_DIR / "styles"
ICONS_DIR = ASSETS_DIR / "icons"
I18N_DIR = ASSETS_DIR / "i18n"
PRESETS_FILE = ASSETS_DIR / "presets" / "exams.json"


def database_path() -> Path:
    override = os.environ.get("PURPSTUDY_DB")
    return Path(override) if override else PROJECT_DIR / "purpstudy.db"
