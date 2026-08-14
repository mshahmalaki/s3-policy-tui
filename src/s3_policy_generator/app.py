"""Application composition and UI orchestration."""

from pathlib import Path
from typing import Optional

from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import Button, Footer, Header, Label, Static

from .models import StatementModel, build_policy
from .screens import ConfirmScreen, StatementEditorScreen
from .services import save_policy
from .widgets import PolicyPreview, StatementList


class S3PolicyGeneratorApp(App):
    """Interactive editor for AWS S3 bucket policy statements."""

    CSS_PATH = Path(__file__).parent / "styles" / "app.tcss"
    BINDINGS = [
        ("a", "add_statement", "Add"),
        ("e", "edit_statement", "Edit"),
        ("d", "delete_statement", "Delete"),
        ("r", "refresh_json", "Refresh"),
        ("s", "save_json", "Save"),
        ("q", "quit", "Quit"),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.statements: list[StatementModel] = []

    def compose(self) -> ComposeResult:
        yield Header()
        yield Container(
            Vertical(
                Static("S3 Bucket Policy Generator", id="title"),
                Horizontal(
                    Vertical(
                        Label("Statements"),
                        StatementList(id="statement_list"),
                        Horizontal(
                            Button("Add", id="add", variant="success"),
                            Button("Edit", id="edit", variant="primary"),
                            Button("Delete", id="delete", variant="error"),
                            classes="row_buttons",
                        ),
                        id="left_panel",
                    ),
                    Vertical(
                        Label("Generated Policy JSON"),
                        PolicyPreview(id="json_output"),
                        Horizontal(
                            Button("Refresh JSON", id="refresh"),
                            Button("Save JSON", id="save"),
                            Button("Clear All", id="clear"),
                            classes="row_buttons",
                        ),
                        id="right_panel",
                    ),
                ),
            ),
            id="main",
        )
        yield Footer()

    def on_mount(self) -> None:
        self._refresh_ui()

    def action_add_statement(self) -> None:
        self.push_screen(StatementEditorScreen(), self._handle_add_result)

    def action_edit_statement(self) -> None:
        index = self._selected_statement_index()
        if index is None:
            self.notify("Select a statement first", severity="warning")
            return
        self.push_screen(
            StatementEditorScreen(self.statements[index]),
            lambda result: self._handle_edit_result(index, result),
        )

    def action_delete_statement(self) -> None:
        index = self._selected_statement_index()
        if index is None:
            self.notify("Select a statement first", severity="warning")
            return
        self.push_screen(ConfirmScreen(), lambda confirmed: self._handle_delete_result(index, confirmed))

    def action_refresh_json(self) -> None:
        self._refresh_preview()

    def action_save_json(self) -> None:
        save_policy(Path("policy.json"), self._policy_document())
        self.notify("Saved to policy.json", severity="information")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        actions = {
            "add": self.action_add_statement,
            "edit": self.action_edit_statement,
            "delete": self.action_delete_statement,
            "refresh": self.action_refresh_json,
            "save": self.action_save_json,
            "clear": self._clear_statements,
        }
        action = actions.get(event.button.id)
        if action:
            action()

    def _selected_statement_index(self) -> Optional[int]:
        return self.query_one(StatementList).index

    def _policy_document(self) -> dict:
        return build_policy(self.statements)

    def _refresh_ui(self) -> None:
        self.query_one(StatementList).show_statements(self.statements)
        self._refresh_preview()

    def _refresh_preview(self) -> None:
        self.query_one(PolicyPreview).show_policy(self._policy_document())

    def _clear_statements(self) -> None:
        self.statements.clear()
        self._refresh_ui()

    def _handle_add_result(self, result: Optional[StatementModel]) -> None:
        if result is not None:
            self.statements.append(result)
            self._refresh_ui()

    def _handle_edit_result(self, index: int, result: Optional[StatementModel]) -> None:
        if result is not None:
            self.statements[index] = result
            self._refresh_ui()

    def _handle_delete_result(self, index: int, confirmed: bool) -> None:
        if confirmed:
            del self.statements[index]
            self._refresh_ui()
