from datetime import datetime

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget

from purpstudy.core.models import Entry
from purpstudy.core.service import StudyService
from purpstudy.i18n import tr
from purpstudy.ui.formatting import daily_quote, greeting, initial, number, percent, relative_date
from purpstudy.ui.pages.base import Page
from purpstudy.ui.widgets.buttons import GradientButton
from purpstudy.ui.widgets.card import Card
from purpstudy.ui.widgets.factory import clear_layout, icon_button, label, separator
from purpstudy.ui.widgets.progress_bar import GradientProgressBar
from purpstudy.ui.widgets.stat_card import StatCard

RECENT_LIMIT = 6


class DashboardPage(Page):
    def __init__(self, service: StudyService, window):
        super().__init__(tr("dashboard.title"), tr("dashboard.subtitle"))
        self._service = service
        self._window = window

        add_button = GradientButton(tr("dashboard.add_question"), "plus")
        add_button.clicked.connect(lambda: self._window.open_add_entry())
        self.add_header_action(add_button)

        self.content.addWidget(self._build_hero())
        self.content.addLayout(self._build_stats())
        self.content.addWidget(self._build_recent())
        self.content.addStretch()

    def _build_hero(self) -> Card:
        hero = Card(variant="hero", radius=20)
        layout = QVBoxLayout(hero)
        layout.setContentsMargins(32, 28, 32, 26)
        layout.setSpacing(18)

        top = QHBoxLayout()
        texts = QVBoxLayout()
        texts.setSpacing(6)
        self._greeting = label(name="HeroGreeting")
        self._quote = label(name="HeroQuote", wrap=True)
        texts.addWidget(self._greeting)
        texts.addWidget(self._quote)
        top.addLayout(texts, 1)
        top.addSpacing(24)

        goal = QVBoxLayout()
        goal.setSpacing(2)
        caption = label(tr("dashboard.goal_label"), "HeroGoalLabel")
        caption.setAlignment(Qt.AlignRight)
        self._goal_value = label(name="HeroGoalValue")
        self._goal_value.setAlignment(Qt.AlignRight)
        goal.addWidget(caption)
        goal.addWidget(self._goal_value)
        top.addLayout(goal)
        layout.addLayout(top)

        self._progress = GradientProgressBar(16)
        layout.addWidget(self._progress)

        status = QHBoxLayout()
        self._status = label(name="HeroStatus")
        self._percent = label(name="HeroPercent")
        status.addWidget(self._status)
        status.addStretch()
        status.addWidget(self._percent)
        layout.addLayout(status)
        return hero

    def _build_stats(self) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setSpacing(18)
        questions = tr("dashboard.unit_questions")
        self._today_card = StatCard(tr("dashboard.today"), "calendar", questions)
        self._week_card = StatCard(tr("dashboard.week"), "trend", questions)
        self._total_card = StatCard(tr("dashboard.total"), "layers", questions)
        self._streak_card = StatCard(tr("dashboard.streak"), "flame", tr("dashboard.unit_days"))
        for card in (self._today_card, self._week_card, self._total_card, self._streak_card):
            row.addWidget(card, 1)
        return row

    def _build_recent(self) -> Card:
        card = Card(radius=18)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(24, 22, 24, 16)
        layout.setSpacing(10)
        layout.addWidget(label(tr("dashboard.recent"), "SectionTitle"))
        self._recent_list = QVBoxLayout()
        self._recent_list.setSpacing(0)
        layout.addLayout(self._recent_list)
        self._recent_empty = label(tr("dashboard.recent_empty"), "MutedText", wrap=True)
        self._recent_empty.setContentsMargins(0, 8, 0, 12)
        layout.addWidget(self._recent_empty)
        return card

    def refresh(self, replay: bool = False) -> None:
        summary = self._service.summary()
        today = self._service.today()

        self._greeting.setText(greeting(datetime.now().hour))
        self._quote.setText(daily_quote(today))
        self._goal_value.setText(tr("dashboard.goal_progress", done=number(summary.today),
                                    goal=number(summary.daily_goal)))
        ratio = summary.today / summary.daily_goal if summary.daily_goal else 0.0
        self._progress.set_ratio(ratio, replay)
        self._percent.setText(percent(ratio))
        remaining = summary.daily_goal - summary.today
        if remaining > 0:
            self._status.setText(tr("dashboard.goal_remaining", remaining=number(remaining)))
        else:
            self._status.setText(tr("dashboard.goal_done"))

        self._today_card.set_value(summary.today, replay)
        self._week_card.set_value(summary.week, replay)
        self._total_card.set_value(summary.total, replay)
        self._streak_card.set_value(summary.streak, replay)

        self._render_recent(self._service.recent_entries(RECENT_LIMIT), today)

    def _render_recent(self, entries: list[Entry], today) -> None:
        clear_layout(self._recent_list)
        self._recent_empty.setVisible(not entries)
        for index, entry in enumerate(entries):
            if index:
                self._recent_list.addWidget(separator())
            self._recent_list.addWidget(self._entry_row(entry, today))

    def _entry_row(self, entry: Entry, today) -> QWidget:
        row = QWidget()
        layout = QHBoxLayout(row)
        layout.setContentsMargins(0, 12, 0, 12)
        layout.setSpacing(14)

        avatar = label(initial(entry.subject_name), "EntryAvatar")
        avatar.setFixedSize(40, 40)
        avatar.setAlignment(Qt.AlignCenter)
        layout.addWidget(avatar)

        texts = QVBoxLayout()
        texts.setSpacing(2)
        texts.addWidget(label(entry.subject_name, "EntrySubject"))
        meta = relative_date(entry.entry_date, today)
        if entry.has_breakdown:
            breakdown = tr("entry.breakdown", correct=entry.correct, wrong=entry.wrong, blank=entry.blank)
            meta = f"{meta}  ·  {breakdown}"
        texts.addWidget(label(meta, "EntryMeta"))
        layout.addLayout(texts, 1)

        layout.addWidget(label(tr("entry.questions", count=number(entry.question_count)), "EntryCount"))
        delete = icon_button("trash", tr("entry.delete_tooltip"))
        delete.clicked.connect(lambda _=False, item=entry: self._delete_entry(item))
        layout.addWidget(delete)
        return row

    def _delete_entry(self, entry: Entry) -> None:
        message = tr("entry.delete_message", subject=entry.subject_name, count=entry.question_count)
        if self._window.confirm(tr("entry.delete_title"), message, tr("dialog.delete")):
            self._service.delete_entry(entry.id)
            self._window.notify(tr("toast.entry_deleted"))
