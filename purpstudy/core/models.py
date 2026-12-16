from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Subject:
    id: int
    name: str
    total: int = 0


@dataclass(frozen=True)
class Entry:
    id: int
    subject_id: int
    subject_name: str
    question_count: int
    correct: int | None
    wrong: int | None
    blank: int | None
    entry_date: date

    @property
    def has_breakdown(self) -> bool:
        return self.correct is not None


@dataclass(frozen=True)
class EntryInput:
    subject_id: int
    question_count: int
    correct: int | None
    wrong: int | None
    blank: int | None
    entry_date: date


@dataclass(frozen=True)
class DashboardSummary:
    today: int
    week: int
    total: int
    streak: int
    daily_goal: int


@dataclass(frozen=True)
class DayTotal:
    day: date
    total: int
