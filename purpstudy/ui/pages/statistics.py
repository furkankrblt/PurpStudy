from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QVBoxLayout

from purpstudy.core.service import StudyService
from purpstudy.i18n import tr
from purpstudy.ui.formatting import number, percent
from purpstudy.ui.pages.base import Page
from purpstudy.ui.widgets.bar_chart import BarChart
from purpstudy.ui.widgets.card import Card
from purpstudy.ui.widgets.factory import clear_layout, label
from purpstudy.ui.widgets.progress_bar import GradientProgressBar
from purpstudy.ui.widgets.stat_card import StatCard

CHART_DAYS = 7


class StatisticsPage(Page):
    def __init__(self, service: StudyService, window):
        super().__init__(tr("statistics.title"), tr("statistics.subtitle"))
        self._service = service
        self._window = window

        row = QHBoxLayout()
        row.setSpacing(18)
        questions = tr("dashboard.unit_questions")
        self._last7_card = StatCard(tr("statistics.last7"), "chart", questions)
        self._average_card = StatCard(tr("statistics.average"), "gauge", questions)
        self._accuracy_card = StatCard(tr("statistics.accuracy"), "target", tr("statistics.accuracy_unit"),
                                       formatter=lambda value: percent(value / 100))
        for card in (self._last7_card, self._average_card, self._accuracy_card):
            row.addWidget(card, 1)
        self.content.addLayout(row)

        chart_card = Card(radius=18)
        chart_layout = QVBoxLayout(chart_card)
        chart_layout.setContentsMargins(24, 22, 24, 18)
        chart_layout.setSpacing(4)
        chart_layout.addWidget(label(tr("statistics.chart_title"), "SectionTitle"))
        chart_layout.addWidget(label(tr("statistics.chart_hint"), "SectionHint"))
        chart_layout.addSpacing(10)
        self._chart = BarChart()
        chart_layout.addWidget(self._chart)
        self.content.addWidget(chart_card)

        distribution_card = Card(radius=18)
        distribution_layout = QVBoxLayout(distribution_card)
        distribution_layout.setContentsMargins(24, 22, 24, 24)
        distribution_layout.setSpacing(4)
        distribution_layout.addWidget(label(tr("statistics.distribution_title"), "SectionTitle"))
        distribution_layout.addWidget(label(tr("statistics.distribution_hint"), "SectionHint"))
        distribution_layout.addSpacing(14)
        self._distribution = QGridLayout()
        self._distribution.setHorizontalSpacing(18)
        self._distribution.setVerticalSpacing(16)
        self._distribution.setColumnStretch(1, 1)
        distribution_layout.addLayout(self._distribution)
        self._distribution_empty = label(tr("statistics.distribution_empty"), "MutedText", wrap=True)
        distribution_layout.addWidget(self._distribution_empty)
        self.content.addWidget(distribution_card)
        self.content.addStretch()

    def refresh(self, replay: bool = False) -> None:
        days = self._service.last_days(CHART_DAYS)
        today = self._service.today()
        day_names = tr("dates.days_short")
        week_total = sum(day.total for day in days)

        self._last7_card.set_value(week_total, replay)
        self._average_card.set_value(week_total / CHART_DAYS, replay)
        accuracy = self._service.accuracy()
        if accuracy is None:
            self._accuracy_card.set_placeholder(tr("statistics.no_value"))
        else:
            self._accuracy_card.set_value(accuracy * 100, replay)

        items = [(day_names[day.day.weekday()], day.total, day.day == today) for day in days]
        self._chart.set_items(items, replay)
        self._render_distribution()

    def _render_distribution(self) -> None:
        clear_layout(self._distribution)
        subjects = sorted((s for s in self._service.subjects() if s.total > 0), key=lambda s: s.total, reverse=True)
        grand_total = sum(subject.total for subject in subjects)
        self._distribution_empty.setVisible(not subjects)
        for row, subject in enumerate(subjects):
            share = subject.total / grand_total
            name = label(subject.name, "DistributionName")
            name.setMinimumWidth(150)
            bar = GradientProgressBar(10)
            bar.set_ratio(share, replay=True)
            count = label(number(subject.total), "DistributionValue")
            share_label = label(percent(share), "DimText")
            share_label.setMinimumWidth(40)
            self._distribution.addWidget(name, row, 0)
            self._distribution.addWidget(bar, row, 1)
            self._distribution.addWidget(count, row, 2)
            self._distribution.addWidget(share_label, row, 3)
