from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QHBoxLayout, QVBoxLayout, QWidget

from purpstudy.core.models import Subject
from purpstudy.core.service import StudyService
from purpstudy.i18n import tr
from purpstudy.ui.formatting import initial
from purpstudy.ui.pages.base import Page
from purpstudy.ui.widgets.buttons import GradientButton
from purpstudy.ui.widgets.card import Card
from purpstudy.ui.widgets.count_label import CountLabel
from purpstudy.ui.widgets.factory import icon_button, label, styled_button
from purpstudy.ui.widgets.progress_bar import GradientProgressBar
from purpstudy.ui.widgets.responsive_grid import ResponsiveGrid

SETTINGS_PAGE = 3


class SubjectCard(Card):
    add_requested = Signal(int)
    delete_requested = Signal(object)

    def __init__(self, subject: Subject, share: float, replay: bool):
        super().__init__(hoverable=True, radius=18)
        self._subject = subject
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        top = QHBoxLayout()
        top.setSpacing(12)
        avatar = label(initial(subject.name), "SubjectAvatar")
        avatar.setFixedSize(44, 44)
        avatar.setAlignment(Qt.AlignCenter)
        top.addWidget(avatar)
        names = QVBoxLayout()
        names.setSpacing(2)
        names.addWidget(label(subject.name, "SubjectName"))
        names.addWidget(label(tr("subjects.share", percent=round(share * 100)), "DimText"))
        top.addLayout(names, 1)
        delete = icon_button("trash", tr("subjects.delete_tooltip"))
        delete.clicked.connect(lambda: self.delete_requested.emit(self._subject))
        top.addWidget(delete, 0, Qt.AlignTop)
        layout.addLayout(top)

        totals = QHBoxLayout()
        totals.setSpacing(8)
        value = CountLabel("SubjectTotal")
        value.set_value(subject.total, from_zero=True)
        totals.addWidget(value, 0, Qt.AlignBottom)
        unit = label(tr("subjects.total_unit"), "StatUnit")
        totals.addWidget(unit, 0, Qt.AlignBottom)
        totals.addStretch()
        layout.addLayout(totals)

        bar = GradientProgressBar(8)
        bar.set_ratio(share, replay=True)
        layout.addWidget(bar)

        add = styled_button(tr("subjects.add_question"), "SoftButton", "plus")
        add.clicked.connect(lambda: self.add_requested.emit(self._subject.id))
        layout.addWidget(add)


class SubjectsPage(Page):
    def __init__(self, service: StudyService, window):
        super().__init__(tr("subjects.title"), tr("subjects.subtitle"))
        self._service = service
        self._window = window

        new_button = GradientButton(tr("subjects.new"), "plus")
        new_button.clicked.connect(self._add_subject)
        self.add_header_action(new_button)

        self._grid = ResponsiveGrid(250)
        self.content.addWidget(self._grid)
        self._empty = self._build_empty_state()
        self.content.addWidget(self._empty)
        self.content.addStretch()

    def _build_empty_state(self) -> Card:
        card = Card(radius=18)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(10)
        title = label(tr("subjects.empty_title"), "EmptyTitle")
        title.setAlignment(Qt.AlignCenter)
        hint = label(tr("subjects.empty_hint"), "MutedText", wrap=True)
        hint.setAlignment(Qt.AlignCenter)
        button = styled_button(tr("subjects.go_settings"), "SoftButton", "settings")
        button.clicked.connect(lambda: self._window.show_page(SETTINGS_PAGE))
        button_row = QHBoxLayout()
        button_row.addStretch()
        button_row.addWidget(button)
        button_row.addStretch()
        layout.addWidget(title)
        layout.addWidget(hint)
        layout.addSpacing(10)
        layout.addLayout(button_row)
        return card

    def refresh(self, replay: bool = False) -> None:
        subjects = self._service.subjects()
        grand_total = sum(subject.total for subject in subjects)
        cards = []
        for subject in subjects:
            share = subject.total / grand_total if grand_total else 0.0
            card = SubjectCard(subject, share, replay)
            card.add_requested.connect(self._window.open_add_entry)
            card.delete_requested.connect(self._delete_subject)
            cards.append(card)
        self._grid.set_widgets(cards)
        self._grid.setVisible(bool(subjects))
        self._empty.setVisible(not subjects)

    def _add_subject(self) -> None:
        name = self._window.ask_text(tr("subjects.new_title"), tr("subjects.new_label"),
                                     tr("subjects.new_placeholder"))
        if not name:
            return
        if self._service.add_subject(name):
            self._window.notify(tr("toast.subject_added", name=" ".join(name.split())))
        else:
            self._window.notify(tr("toast.subject_exists"), "warning")

    def _delete_subject(self, subject: Subject) -> None:
        message = tr("subjects.delete_message", name=subject.name)
        if self._window.confirm(tr("subjects.delete_title"), message, tr("dialog.delete")):
            self._service.delete_subject(subject.id)
            self._window.notify(tr("toast.subject_deleted", name=subject.name))
