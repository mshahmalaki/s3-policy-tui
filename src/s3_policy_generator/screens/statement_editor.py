"""Statement editing modal."""

from typing import Optional

from textual.app import ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Input, Label, ListItem, ListView, Select, Static

from ..config import PRINCIPAL_PRESETS, PRINCIPAL_TYPES
from ..models import ConditionEntry, StatementModel
from .action_picker import ActionPickerScreen
from .condition_editor import ConditionEditorScreen


class StatementEditorScreen(ModalScreen[Optional[StatementModel]]):
    """Create or edit one S3 policy statement."""

    CSS_PATH = "../styles/statement_editor.tcss"

    def __init__(self, statement: Optional[StatementModel] = None) -> None:
        super().__init__()
        self.statement = statement or StatementModel(
            actions=["s3:GetObject"],
            resources=["arn:aws:s3:::my-bucket/*"],
        )
        self.conditions = list(self.statement.conditions)
        self.selected_actions = list(self.statement.actions)

    def compose(self) -> ComposeResult:
        yield Container(
            Vertical(
                Label("Statement Editor"),
                Input(value=self.statement.sid, placeholder="Sid", id="sid"),
                Select([("Allow", "Allow"), ("Deny", "Deny")], value=self.statement.effect, id="effect"),
                Horizontal(
                    Static(", ".join(self.selected_actions) or "No actions selected", id="actions_display"),
                    Button("Pick Actions", id="pick_actions"),
                    id="actions_row",
                ),
                Horizontal(
                    Input(value=", ".join(self.statement.resources), placeholder="Resource ARNs, comma-separated", id="resources"),
                    Button("Bucket", id="tpl_bucket", classes="template-btn"),
                    Button("Object", id="tpl_object", classes="template-btn"),
                    Button("Prefix", id="tpl_prefix", classes="template-btn"),
                    id="resources_row",
                ),
                Select(PRINCIPAL_TYPES, value=self.statement.principal_type, id="principal_type"),
                Select(PRINCIPAL_PRESETS, value=self.statement.principal_value, id="principal_value"),
                Label("Conditions"),
                ListView(id="conditions_list"),
                Horizontal(
                    Button("Add Condition", id="add_condition"),
                    Button("Edit Condition", id="edit_condition"),
                    Button("Delete Condition", id="delete_condition"),
                    id="condition_ops_row",
                ),
                Horizontal(
                    Button("Save Statement", id="save", variant="success"),
                    Button("Cancel", id="cancel", variant="error"),
                    id="statement_buttons",
                ),
            ),
            id="statement_modal",
        )

    def on_mount(self) -> None:
        self._refresh_conditions()

    def _refresh_conditions(self) -> None:
        view = self.query_one("#conditions_list", ListView)
        view.clear()
        for condition in self.conditions:
            view.append(ListItem(Static(condition.as_display())))

    def _selected_condition_index(self) -> Optional[int]:
        return self.query_one("#conditions_list", ListView).index

    def on_button_pressed(self, event: Button.Pressed) -> None:
        button_id = event.button.id
        if button_id == "cancel":
            self.dismiss(None)
        elif button_id == "pick_actions":
            self.app.push_screen(ActionPickerScreen(self.selected_actions), self._handle_actions_picked)
        elif button_id.startswith("tpl_"):
            templates = {
                "tpl_bucket": "arn:aws:s3:::my-bucket",
                "tpl_object": "arn:aws:s3:::my-bucket/*",
                "tpl_prefix": "arn:aws:s3:::my-bucket/my-prefix/*",
            }
            self.query_one("#resources", Input).value = templates[button_id]
        elif button_id == "add_condition":
            self.app.push_screen(ConditionEditorScreen(), self._handle_condition_add)
        elif button_id == "edit_condition":
            self._edit_selected_condition()
        elif button_id == "delete_condition":
            self._delete_selected_condition()
        elif button_id == "save":
            self._save_statement()

    def _edit_selected_condition(self) -> None:
        index = self._selected_condition_index()
        if index is None:
            self.app.notify("Select a condition first", severity="warning")
            return
        self.app.push_screen(
            ConditionEditorScreen(self.conditions[index]),
            lambda result: self._handle_condition_edit(index, result),
        )

    def _delete_selected_condition(self) -> None:
        index = self._selected_condition_index()
        if index is None:
            self.app.notify("Select a condition first", severity="warning")
            return
        del self.conditions[index]
        self._refresh_conditions()

    def _save_statement(self) -> None:
        resources = _split_csv(self.query_one("#resources", Input).value)
        actions = _split_csv(",".join(self.selected_actions))
        if not actions or not resources:
            self.app.notify("At least one action and resource are required", severity="warning")
            return
        self.dismiss(
            StatementModel(
                sid=self.query_one("#sid", Input).value.strip(),
                effect=str(self.query_one("#effect", Select).value or "Allow"),
                actions=actions,
                resources=resources,
                principal_type=str(self.query_one("#principal_type", Select).value or "AWS"),
                principal_value=str(self.query_one("#principal_value", Select).value or "*"),
                conditions=list(self.conditions),
            )
        )

    def _handle_actions_picked(self, result: Optional[list[str]]) -> None:
        if result is not None:
            self.selected_actions = result
            self.query_one("#actions_display", Static).update(", ".join(result))

    def _handle_condition_add(self, result: Optional[ConditionEntry]) -> None:
        if result is not None:
            self.conditions.append(result)
            self._refresh_conditions()

    def _handle_condition_edit(self, index: int, result: Optional[ConditionEntry]) -> None:
        if result is not None:
            self.conditions[index] = result
            self._refresh_conditions()


def _split_csv(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]
