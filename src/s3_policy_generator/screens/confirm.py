"""Confirmation modal."""

from textual.app import ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Label


class ConfirmScreen(ModalScreen[bool]):
    """Ask the user to confirm statement deletion."""

    CSS_PATH = "../styles/confirm.tcss"

    def compose(self) -> ComposeResult:
        yield Container(
            Vertical(
                Label("Delete selected statement?"),
                Horizontal(
                    Button("Yes", id="yes", variant="error"),
                    Button("No", id="no", variant="primary"),
                ),
            ),
            id="confirm_modal",
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        self.dismiss(event.button.id == "yes")
