from datetime import date, timedelta
from typing import Callable

from PySide6.QtCore import QObject, Signal

from purpstudy.core.models import DashboardSummary, DayTotal, Entry, EntryInput, Subject
from purpstudy.core.presets import ExamPreset
from purpstudy.data.database import Database

DEFAULT_DAILY_GOAL = 150
MIN_DAILY_GOAL = 10
MAX_DAILY_GOAL = 2000
SUPPORTED_THEMES = ("dark", "light")


class StudyService(QObject):
    data_changed = Signal()
    settings_changed = Signal()

    def __init__(self, database: Database, presets: list[ExamPreset], clock: Callable[[], date] = date.today):
        super().__init__()
        self._database = database
        self._presets = {preset.key: preset for preset in presets}
        self._clock = clock

    def today(self) -> date:
        return self._clock()

    @property
    def presets(self) -> list[ExamPreset]:
        return list(self._presets.values())

    def subjects(self) -> list[Subject]:
        return self._database.list_subjects()

    def add_subject(self, name: str) -> bool:
        cleaned = " ".join(name.split())
        if not cleaned:
            return False
        if any(subject.name.casefold() == cleaned.casefold() for subject in self.subjects()):
            return False
        if self._database.add_subject(cleaned) is None:
            return False
        self.data_changed.emit()
        return True

    def delete_subject(self, subject_id: int) -> None:
        self._database.delete_subject(subject_id)
        self.data_changed.emit()

    def add_entry(self, entry: EntryInput) -> None:
        self._database.add_entry(
            entry.subject_id, entry.question_count, entry.correct, entry.wrong, entry.blank, entry.entry_date
        )
        self.data_changed.emit()

    def delete_entry(self, entry_id: int) -> None:
        self._database.delete_entry(entry_id)
        self.data_changed.emit()

    def apply_preset(self, key: str) -> int:
        preset = self._presets[key]
        added = self._database.add_subjects(preset.subjects)
        self._database.set_setting("exam_mode", key)
        self.settings_changed.emit()
        self.data_changed.emit()
        return added

    def exam_mode(self) -> str | None:
        return self._database.get_setting("exam_mode")

    def daily_goal(self) -> int:
        value = self._database.get_setting("daily_goal")
        return int(value) if value else DEFAULT_DAILY_GOAL

    def set_daily_goal(self, goal: int) -> None:
        goal = max(MIN_DAILY_GOAL, min(MAX_DAILY_GOAL, int(goal)))
        self._database.set_setting("daily_goal", goal)
        self.settings_changed.emit()

    def theme(self) -> str:
        value = self._database.get_setting("theme")
        return value if value in SUPPORTED_THEMES else SUPPORTED_THEMES[0]

    def set_theme(self, name: str) -> None:
        if name in SUPPORTED_THEMES:
            self._database.set_setting("theme", name)

    def summary(self) -> DashboardSummary:
        today = self.today()
        week_start = today - timedelta(days=today.weekday())
        return DashboardSummary(
            today=self._database.total_between(today, today),
            week=self._database.total_between(week_start, today),
            total=self._database.total_all(),
            streak=self.streak(),
            daily_goal=self.daily_goal(),
        )

    def streak(self) -> int:
        active = set(self._database.active_dates())
        today = self.today()
        cursor = today if today in active else today - timedelta(days=1)
        count = 0
        while cursor in active:
            count += 1
            cursor -= timedelta(days=1)
        return count

    def last_days(self, count: int = 7) -> list[DayTotal]:
        today = self.today()
        start = today - timedelta(days=count - 1)
        totals = self._database.daily_totals(start, today)
        days = [start + timedelta(days=offset) for offset in range(count)]
        return [DayTotal(day, totals.get(day, 0)) for day in days]

    def recent_entries(self, limit: int = 6) -> list[Entry]:
        return self._database.recent_entries(limit)

    def accuracy(self) -> float | None:
        correct, wrong, blank = self._database.answer_totals()
        answered = correct + wrong + blank
        return correct / answered if answered else None
