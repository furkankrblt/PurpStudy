import unittest
from datetime import date, timedelta

from purpstudy.core.models import EntryInput
from purpstudy.core.presets import ExamPreset
from purpstudy.core.service import StudyService
from purpstudy.data.database import Database

TODAY = date(2026, 12, 16)


class StudyServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.database = Database(":memory:")
        presets = [ExamPreset("demo", ("Math", "Physics"))]
        self.service = StudyService(self.database, presets, clock=lambda: TODAY)

    def tearDown(self) -> None:
        self.database.close()

    def subject_id(self, name: str) -> int:
        existing = {subject.name: subject.id for subject in self.service.subjects()}
        if name not in existing:
            self.service.add_subject(name)
            existing = {subject.name: subject.id for subject in self.service.subjects()}
        return existing[name]

    def add(self, name: str, count: int, days_ago: int = 0, correct=None, wrong=None, blank=None) -> None:
        entry = EntryInput(self.subject_id(name), count, correct, wrong, blank, TODAY - timedelta(days=days_ago))
        self.service.add_entry(entry)

    def test_summary_counts_today_week_and_total(self) -> None:
        self.add("Math", 20)
        self.add("Math", 15, days_ago=1)
        self.add("Physics", 40, days_ago=5)
        summary = self.service.summary()
        self.assertEqual(summary.today, 20)
        self.assertEqual(summary.week, 35)
        self.assertEqual(summary.total, 75)

    def test_streak_counts_consecutive_days(self) -> None:
        for days_ago in (0, 1, 2, 4):
            self.add("Math", 10, days_ago)
        self.assertEqual(self.service.streak(), 3)

    def test_streak_continues_from_yesterday(self) -> None:
        self.add("Math", 10, 1)
        self.add("Math", 10, 2)
        self.assertEqual(self.service.streak(), 2)

    def test_streak_breaks_after_missed_day(self) -> None:
        self.add("Math", 10, 2)
        self.assertEqual(self.service.streak(), 0)

    def test_duplicate_subject_rejected_case_insensitively(self) -> None:
        self.assertTrue(self.service.add_subject("Math"))
        self.assertFalse(self.service.add_subject("  math "))
        self.assertFalse(self.service.add_subject("   "))

    def test_apply_preset_adds_only_missing_subjects(self) -> None:
        self.service.add_subject("Math")
        self.assertEqual(self.service.apply_preset("demo"), 1)
        self.assertEqual(self.service.exam_mode(), "demo")
        self.assertEqual(self.service.apply_preset("demo"), 0)

    def test_deleting_subject_removes_its_entries(self) -> None:
        self.add("Math", 25)
        self.service.delete_subject(self.subject_id("Math"))
        self.assertEqual(self.service.summary().total, 0)

    def test_last_days_are_ordered_and_filled(self) -> None:
        self.add("Math", 12, 3)
        days = self.service.last_days(7)
        self.assertEqual(len(days), 7)
        self.assertEqual(days[-1].day, TODAY)
        self.assertEqual(days[3].total, 12)
        self.assertEqual(sum(day.total for day in days), 12)

    def test_accuracy_uses_only_detailed_entries(self) -> None:
        self.assertIsNone(self.service.accuracy())
        self.add("Math", 20, correct=15, wrong=3, blank=2)
        self.add("Math", 50)
        self.assertAlmostEqual(self.service.accuracy(), 0.75)

    def test_theme_defaults_to_dark_and_persists(self) -> None:
        self.assertEqual(self.service.theme(), "dark")
        self.service.set_theme("light")
        self.assertEqual(self.service.theme(), "light")
        self.service.set_theme("unknown")
        self.assertEqual(self.service.theme(), "light")

    def test_daily_goal_defaults_and_clamps(self) -> None:
        self.assertEqual(self.service.daily_goal(), 150)
        self.service.set_daily_goal(5)
        self.assertEqual(self.service.daily_goal(), 10)


if __name__ == "__main__":
    unittest.main()
