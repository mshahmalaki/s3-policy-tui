"""Action selection modal."""

from typing import Optional

from textual.app import ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Checkbox, Input, Label

from ..config import S3_ACTIONS


class ActionPickerScreen(ModalScreen[Optional[list[str]]]):
    """Allow the user to filter and select S3 actions."""

    CSS_PATH = "../styles/action_picker.tcss"

    def __init__(self, selected: Optional[list[str]] = None) -> None:
        super().__init__()
        self.selected = set(selected or [])

    def compose(self) -> ComposeResult:
        yield Container(
            Vertical(
                Label("Select S3 Actions"),
                Input(placeholder="Search actions...", id="search"),
                Vertical(id="action_list"),
                Horizontal(
                    Button("Save", id="save", variant="success"),
                    Button("Cancel", id="cancel", variant="error"),
                    id="picker_buttons",
                ),
            ),
            id="picker",
        )

    def on_mount(self) -> None:
        self._render_actions("")

    def _render_actions(self, query: str) -> None:
        action_list = self.query_one("#action_list", Vertical)
        action_list.remove_children()
        normalized_query = query.lower()
        for action in S3_ACTIONS:
            if normalized_query and normalized_query not in action.lower():
                continue
            checkbox = Checkbox(action, value=action in self.selected)
            checkbox.action_name = action
            action_list.mount(checkbox)

    def on_checkbox_changed(self, event: Checkbox.Changed) -> None:
        action = getattr(event.checkbox, "action_name", event.checkbox.label.plain)
        if event.value:
            self.selected.add(action)
        else:
            self.selected.discard(action)

    def on_input_changed(self, event: Input.Changed) -> None:
        if event.input.id == "search":
            self._render_actions(event.value)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        self.dismiss(sorted(self.selected) if event.button.id == "save" else None)
