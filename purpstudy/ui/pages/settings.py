from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QAbstractSpinBox, QHBoxLayout, QSpinBox, QVBoxLayout

from purpstudy.core.presets import ExamPreset
from purpstudy.core.service import MAX_DAILY_GOAL, MIN_DAILY_GOAL, StudyService
from purpstudy.i18n import tr
from purpstudy.paths import database_path
from purpstudy.ui.formatting import number
from purpstudy.ui.pages.base import Page
from purpstudy.ui.widgets.buttons import GradientButton
from purpstudy.ui.widgets.card import Card
from purpstudy.ui.widgets.factory import label, styled_button

QUICK_GOALS = (50, 100, 150, 200, 300)


class PresetCard(Card):
    load_requested = Signal(str)

    def __init__(self, preset: ExamPreset):
        super().__init__(hoverable=True, radius=18)
        self._key = preset.key
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(8)

        header = QHBoxLayout()
        header.addWidget(label(tr(f"presets.{preset.key}.title"), "PresetTitle"))
        header.addStretch()
        self._badge = label(tr("settings.active"), "Badge")
        header.addWidget(self._badge)
        layout.addLayout(header)

        layout.addWidget(label(tr(f"presets.{preset.key}.description"), "MutedText"))
        layout.addWidget(label(tr("settings.subject_count", count=len(preset.subjects)), "DimText"))
        layout.addSpacing(4)
        layout.addWidget(label(" · ".join(preset.subjects), "PresetSubjects", wrap=True))
        layout.addStretch()
        layout.addSpacing(6)

        button = GradientButton(tr("settings.load"), "layers")
        button.clicked.connect(lambda: self.load_requested.emit(self._key))
        layout.addWidget(button)

    def set_active(self, active: bool) -> None:
        self._badge.setVisible(active)


class SettingsPage(Page):
    def __init__(self, service: StudyService, window):
        super().__init__(tr("settings.title"), tr("settings.subtitle"))
        self._service = service
        self._window = window
        self._preset_cards: dict[str, PresetCard] = {}

        self.content.addLayout(self._section(tr("settings.exam_title"), tr("settings.exam_hint")))
        presets = QHBoxLayout()
        presets.setSpacing(18)
        for preset in service.presets:
            card = PresetCard(preset)
            card.load_requested.connect(self._apply_preset)
            self._preset_cards[preset.key] = card
            presets.addWidget(card, 1)
        self.content.addLayout(presets)

        self.content.addWidget(self._build_goal_card())
        self.content.addWidget(self._build_data_card())
        self.content.addStretch()

    def _section(self, title: str, hint: str) -> QVBoxLayout:
        layout = QVBoxLayout()
        layout.setSpacing(4)
        layout.addWidget(label(title, "SectionTitle"))
        layout.addWidget(label(hint, "SectionHint"))
        return layout

    def _build_goal_card(self) -> Card:
        card = Card(radius=18)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(24, 22, 24, 24)
        layout.setSpacing(16)
        layout.addLayout(self._section(tr("settings.goal_title"), tr("settings.goal_hint")))

        row = QHBoxLayout()
        row.setSpacing(10)
        self._goal = QSpinBox()
        self._goal.setRange(MIN_DAILY_GOAL, MAX_DAILY_GOAL)
        self._goal.setSingleStep(10)
        self._goal.setButtonSymbols(QAbstractSpinBox.NoButtons)
        self._goal.setFixedWidth(130)
        self._goal.setAlignment(Qt.AlignCenter)
        row.addWidget(self._goal)
        for value in QUICK_GOALS:
            chip = styled_button(str(value), "ChipButton")
            chip.clicked.connect(lambda _=False, amount=value: self._goal.setValue(amount))
            row.addWidget(chip)
        row.addStretch()
        save = GradientButton(tr("settings.save"), "check")
        save.clicked.connect(self._save_goal)
        row.addWidget(save)
        layout.addLayout(row)
        return card

    def _build_data_card(self) -> Card:
        card = Card(radius=18)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(24, 22, 24, 24)
        layout.setSpacing(12)
        layout.addLayout(self._section(tr("settings.data_title"), tr("settings.data_hint")))
        path = label(str(database_path()), "PathLabel", wrap=True)
        path.setTextInteractionFlags(Qt.TextSelectableByMouse)
        layout.addWidget(path)
        return card

    def refresh(self, replay: bool = False) -> None:
        mode = self._service.exam_mode()
        for key, card in self._preset_cards.items():
            card.set_active(key == mode)
        self._goal.setValue(self._service.daily_goal())

    def _apply_preset(self, key: str) -> None:
        added = self._service.apply_preset(key)
        title = tr(f"presets.{key}.title")
        if added:
            self._window.notify(tr("toast.preset_loaded", title=title, count=added))
        else:
            self._window.notify(tr("toast.preset_unchanged", title=title))

    def _save_goal(self) -> None:
        self._service.set_daily_goal(self._goal.value())
        self._window.notify(tr("toast.goal_saved", goal=number(self._service.daily_goal())))
