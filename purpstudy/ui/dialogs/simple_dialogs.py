from PySide6.QtWidgets import QLineEdit, QWidget

from purpstudy.i18n import tr
from purpstudy.ui.dialogs.base import OverlayDialog, field
from purpstudy.ui.widgets.buttons import GradientButton
from purpstudy.ui.widgets.factory import label, styled_button


class ConfirmDialog(OverlayDialog):
    def __init__(self, parent: QWidget, title: str, message: str, confirm_text: str):
        super().__init__(parent, title, 440)
        self.body.addWidget(label(message, "DialogMessage", wrap=True))
        confirm = styled_button(confirm_text, "DangerButton")
        confirm.clicked.connect(self.accept)
        self.add_actions(confirm)


class TextInputDialog(OverlayDialog):
    def __init__(self, parent: QWidget, title: str, caption: str, placeholder: str, max_length: int = 40):
        super().__init__(parent, title, 440)
        self._input = QLineEdit()
        self._input.setPlaceholderText(placeholder)
        self._input.setMaxLength(max_length)
        self.body.addLayout(field(caption, self._input))
        self._save = GradientButton(tr("dialog.save"), "check")
        self._save.clicked.connect(self.accept)
        self.add_actions(self._save)
        self._input.textChanged.connect(self._validate)
        self._input.returnPressed.connect(self._submit)
        self._validate()
        self._input.setFocus()

    def _validate(self) -> None:
        self._save.setEnabled(bool(self.value()))

    def _submit(self) -> None:
        if self.value():
            self.accept()

    def value(self) -> str:
        return self._input.text().strip()
