"""Condition editing modal."""

from typing import Optional

from textual.app import ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Input, Label, Select

from ..config import CONDITION_OPERATORS
from ..models import ConditionEntry


class ConditionEditorScreen(ModalScreen[Optional[ConditionEntry]]):
    """Create or edit one IAM policy condition."""

    CSS_PATH = "../styles/condition_editor.tcss"

    def __init__(self, condition: Optional[ConditionEntry] = None) -> None:
        super().__init__()
        self.condition = condition

    def compose(self) -> ComposeResult:
        condition = self.condition or ConditionEntry("StringEquals", "", [])
        yield Container(
            Vertical(
                Label("Condition Editor"),
                Select(
                    [(item, item) for item in CONDITION_OPERATORS],
                    value=condition.operator,
                    id="operator",
                ),
                Input(value=condition.key, placeholder="Condition key, e.g. aws:SourceIp", id="key"),
                Input(
                    value=",".join(condition.values),
                    placeholder="Values, comma-separated",
                    id="values",
                ),
                Horizontal(
                    Button("Save", id="save", variant="success"),
                    Button("Cancel", id="cancel", variant="error"),
                    id="condition_buttons",
                ),
            ),
            id="condition_modal",
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "cancel":
            self.dismiss(None)
            return
        operator = self.query_one("#operator", Select).value
        key = self.query_one("#key", Input).value.strip()
        values = [
            value.strip()
            for value in self.query_one("#values", Input).value.split(",")
            if value.strip()
        ]
        if not operator or not key or not values:
            self.app.notify("Operator, key, and values are required", severity="warning")
            return
        self.dismiss(ConditionEntry(str(operator), key, values))
