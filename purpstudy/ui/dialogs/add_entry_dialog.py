from PySide6.QtCore import QDate
from PySide6.QtWidgets import QAbstractSpinBox, QCheckBox, QComboBox, QDateEdit, QHBoxLayout, QSpinBox, QWidget

from purpstudy.core.models import EntryInput, Subject
from purpstudy.i18n import tr
from purpstudy.ui.dialogs.base import OverlayDialog, field
from purpstudy.ui.widgets.buttons import GradientButton
from purpstudy.ui.widgets.factory import label, styled_button

MAX_QUESTIONS = 2000
QUICK_COUNTS = (10, 20, 30, 40, 50)


def _spin_box(minimum: int, maximum: int, value: int) -> QSpinBox:
    box = QSpinBox()
    box.setRange(minimum, maximum)
    box.setValue(value)
    box.setButtonSymbols(QAbstractSpinBox.NoButtons)
    return box


class AddEntryDialog(OverlayDialog):
    def __init__(self, parent: QWidget, subjects: list[Subject], subject_id: int | None = None):
        super().__init__(parent, tr("dialog.add_entry_title"), 500)

        self._subject = QComboBox()
        for subject in subjects:
            self._subject.addItem(subject.name, subject.id)
        if subject_id is not None:
            self._subject.setCurrentIndex(max(0, self._subject.findData(subject_id)))
        self.body.addLayout(field(tr("dialog.subject"), self._subject))

        self._count = _spin_box(1, MAX_QUESTIONS, 20)
        self._date = QDateEdit(QDate.currentDate())
        self._date.setCalendarPopup(True)
        self._date.setMaximumDate(QDate.currentDate())
        self._date.setDisplayFormat("d MMMM yyyy")
        row = QHBoxLayout()
        row.setSpacing(14)
        row.addLayout(field(tr("dialog.count"), self._count), 1)
        row.addLayout(field(tr("dialog.date"), self._date), 1)
        self.body.addLayout(row)

        chips = QHBoxLayout()
        chips.setSpacing(8)
        for value in QUICK_COUNTS:
            chip = styled_button(str(value), "ChipButton")
            chip.clicked.connect(lambda _=False, amount=value: self._count.setValue(amount))
            chips.addWidget(chip)
        chips.addStretch()
        self.body.addLayout(chips)

        self._details = QCheckBox(tr("dialog.details"))
        self.body.addWidget(self._details)

        self._details_box = QWidget()
        details_row = QHBoxLayout(self._details_box)
        details_row.setContentsMargins(0, 0, 0, 0)
        details_row.setSpacing(12)
        self._correct = _spin_box(0, MAX_QUESTIONS, 0)
        self._wrong = _spin_box(0, MAX_QUESTIONS, 0)
        self._blank = _spin_box(0, MAX_QUESTIONS, 0)
        details_row.addLayout(field(tr("dialog.correct"), self._correct))
        details_row.addLayout(field(tr("dialog.wrong"), self._wrong))
        details_row.addLayout(field(tr("dialog.blank"), self._blank))
        self.body.addWidget(self._details_box)

        self._error = label(tr("dialog.sum_error"), "ErrorText", wrap=True)
        self.body.addWidget(self._error)

        self._save = GradientButton(tr("dialog.save"), "check")
        self._save.clicked.connect(self.accept)
        self.add_actions(self._save)

        self._details.toggled.connect(self._validate)
        for box in (self._count, self._correct, self._wrong, self._blank):
            box.valueChanged.connect(self._validate)
        self._validate()

    def _validate(self) -> None:
        detailed = self._details.isChecked()
        self._details_box.setVisible(detailed)
        total = self._correct.value() + self._wrong.value() + self._blank.value()
        invalid = detailed and total > self._count.value()
        self._error.setVisible(invalid)
        self._save.setEnabled(not invalid)

    def entry_input(self) -> EntryInput:
        detailed = self._details.isChecked()
        return EntryInput(
            subject_id=self._subject.currentData(),
            question_count=self._count.value(),
            correct=self._correct.value() if detailed else None,
            wrong=self._wrong.value() if detailed else None,
            blank=self._blank.value() if detailed else None,
            entry_date=self._date.date().toPython(),
        )
