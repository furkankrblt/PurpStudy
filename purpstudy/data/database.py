import sqlite3
from datetime import date, datetime
from pathlib import Path

from purpstudy.core.models import Entry, Subject

SCHEMA = """
CREATE TABLE IF NOT EXISTS subjects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL COLLATE NOCASE UNIQUE,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_id INTEGER NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
    question_count INTEGER NOT NULL CHECK (question_count > 0),
    correct INTEGER,
    wrong INTEGER,
    blank INTEGER,
    entry_date TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_entries_date ON entries(entry_date);
CREATE INDEX IF NOT EXISTS idx_entries_subject ON entries(subject_id);
CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


class Database:
    def __init__(self, path: Path | str):
        if str(path) != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._connection = sqlite3.connect(str(path))
        self._connection.row_factory = sqlite3.Row
        self._connection.execute("PRAGMA foreign_keys = ON")
        self._connection.executescript(SCHEMA)
        self._connection.commit()

    def close(self) -> None:
        self._connection.close()

    def get_setting(self, key: str, default: str | None = None) -> str | None:
        row = self._connection.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
        return row["value"] if row else default

    def set_setting(self, key: str, value) -> None:
        with self._connection:
            self._connection.execute(
                "INSERT INTO settings (key, value) VALUES (?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                (key, str(value)),
            )

    def list_subjects(self) -> list[Subject]:
        rows = self._connection.execute(
            "SELECT s.id, s.name, COALESCE(SUM(e.question_count), 0) AS total "
            "FROM subjects s LEFT JOIN entries e ON e.subject_id = s.id "
            "GROUP BY s.id ORDER BY s.id"
        ).fetchall()
        return [Subject(row["id"], row["name"], row["total"]) for row in rows]

    def add_subject(self, name: str) -> int | None:
        try:
            with self._connection:
                cursor = self._connection.execute(
                    "INSERT INTO subjects (name, created_at) VALUES (?, ?)", (name, _now())
                )
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            return None

    def add_subjects(self, names) -> int:
        added = 0
        with self._connection:
            for name in names:
                cursor = self._connection.execute(
                    "INSERT OR IGNORE INTO subjects (name, created_at) VALUES (?, ?)", (name, _now())
                )
                added += cursor.rowcount
        return added

    def delete_subject(self, subject_id: int) -> None:
        with self._connection:
            self._connection.execute("DELETE FROM subjects WHERE id = ?", (subject_id,))

    def add_entry(self, subject_id: int, question_count: int, correct: int | None, wrong: int | None,
                  blank: int | None, entry_date: date) -> int:
        with self._connection:
            cursor = self._connection.execute(
                "INSERT INTO entries (subject_id, question_count, correct, wrong, blank, entry_date, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (subject_id, question_count, correct, wrong, blank, entry_date.isoformat(), _now()),
            )
        return cursor.lastrowid

    def delete_entry(self, entry_id: int) -> None:
        with self._connection:
            self._connection.execute("DELETE FROM entries WHERE id = ?", (entry_id,))

    def total_between(self, start: date, end: date) -> int:
        row = self._connection.execute(
            "SELECT COALESCE(SUM(question_count), 0) FROM entries WHERE entry_date BETWEEN ? AND ?",
            (start.isoformat(), end.isoformat()),
        ).fetchone()
        return row[0]

    def total_all(self) -> int:
        return self._connection.execute("SELECT COALESCE(SUM(question_count), 0) FROM entries").fetchone()[0]

    def daily_totals(self, start: date, end: date) -> dict[date, int]:
        rows = self._connection.execute(
            "SELECT entry_date, SUM(question_count) FROM entries "
            "WHERE entry_date BETWEEN ? AND ? GROUP BY entry_date",
            (start.isoformat(), end.isoformat()),
        ).fetchall()
        return {date.fromisoformat(row[0]): row[1] for row in rows}

    def active_dates(self) -> list[date]:
        rows = self._connection.execute(
            "SELECT DISTINCT entry_date FROM entries ORDER BY entry_date DESC"
        ).fetchall()
        return [date.fromisoformat(row[0]) for row in rows]

    def recent_entries(self, limit: int) -> list[Entry]:
        rows = self._connection.execute(
            "SELECT e.id, e.subject_id, s.name, e.question_count, e.correct, e.wrong, e.blank, e.entry_date "
            "FROM entries e JOIN subjects s ON s.id = e.subject_id "
            "ORDER BY e.entry_date DESC, e.id DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [
            Entry(row[0], row[1], row[2], row[3], row[4], row[5], row[6], date.fromisoformat(row[7]))
            for row in rows
        ]

    def answer_totals(self) -> tuple[int, int, int]:
        row = self._connection.execute(
            "SELECT COALESCE(SUM(correct), 0), COALESCE(SUM(wrong), 0), COALESCE(SUM(blank), 0) "
            "FROM entries WHERE correct IS NOT NULL"
        ).fetchone()
        return row[0], row[1], row[2]
