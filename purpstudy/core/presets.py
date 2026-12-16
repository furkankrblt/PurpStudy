import json
from dataclasses import dataclass

from purpstudy.paths import PRESETS_FILE


@dataclass(frozen=True)
class ExamPreset:
    key: str
    subjects: tuple[str, ...]


def load_presets() -> list[ExamPreset]:
    data = json.loads(PRESETS_FILE.read_text(encoding="utf-8"))
    return [ExamPreset(item["key"], tuple(item["subjects"])) for item in data["presets"]]
