#!/usr/bin/env python3
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import (
    Button,
    Checkbox,
    Footer,
    Header,
    Input,
    Label,
    ListItem,
    ListView,
    Select,
    Static,
    TextArea,
)

S3_ACTIONS = [
    "s3:AbortMultipartUpload",
    "s3:DeleteObject",
    "s3:GetBucketAcl",
    "s3:GetBucketLocation",
    "s3:GetBucketPolicy",
    "s3:GetBucketVersioning",
    "s3:GetLifecycleConfiguration",
    "s3:GetObject",
    "s3:GetObjectAcl",
    "s3:GetObjectVersion",
    "s3:ListBucket",
    "s3:ListBucketMultipartUploads",
    "s3:PutBucketAcl",
    "s3:PutBucketPolicy",
    "s3:PutBucketVersioning",
    "s3:PutLifecycleConfiguration",
    "s3:PutObject",
    "s3:PutObjectAcl",
]

CONDITION_OPERATORS = [
    "StringEquals",
    "StringNotEquals",
    "StringLike",
    "StringNotLike",
    "Bool",
    "ArnLike",
    "ArnEquals",
    "IpAddress",
    "NotIpAddress",
    "NumericEquals",
    "DateEquals",
]

PRINCIPAL_TYPES = [
    ("AWS", "AWS"),
    ("Service", "Service"),
    ("CanonicalUser", "CanonicalUser"),
]

PRINCIPAL_PRESETS = [
    ("*", "*"),
    ("AWS Account Root", "arn:aws:iam::123456789012:root"),
    ("IAM Role", "arn:aws:iam::123456789012:role/example-role"),
    ("IAM User", "arn:aws:iam::123456789012:user/example-user"),
    ("CloudFront Service", "cloudfront.amazonaws.com"),
]


@dataclass
class ConditionEntry:
    operator: str
    key: str
    values: List[str]

    def as_display(self) -> str:
        return f"{self.operator} | {self.key} | {', '.join(self.values)}"


@dataclass
class StatementModel:
    sid: str = ""
    effect: str = "Allow"
    actions: List[str] = field(default_factory=list)
    resources: List[str] = field(default_factory=list)
    principal_type: str = "AWS"
    principal_value: str = "*"
    conditions: List[ConditionEntry] = field(default_factory=list)

    def to_policy(self) -> Dict[str, Any]:
        stmt: Dict[str, Any] = {
            "Effect": self.effect,
            "Action": self.actions if len(self.actions) != 1 else self.actions[0],
            "Resource": (
                self.resources if len(self.resources) != 1 else self.resources[0]
            ),
        }
        if self.sid.strip():
            stmt["Sid"] = self.sid.strip()

        if self.principal_value.strip():
            if self.principal_value.strip() == "*":
                stmt["Principal"] = "*"
            else:
                stmt["Principal"] = {
                    self.principal_type: self.principal_value.strip(),
                }

        if self.conditions:
            condition_obj: Dict[str, Dict[str, Any]] = {}
            for condition in self.conditions:
                condition_obj.setdefault(condition.operator, {})
                condition_obj[condition.operator][condition.key] = (
                    condition.values
                    if len(condition.values) > 1
                    else condition.values[0]
                )
            stmt["Condition"] = condition_obj

        return stmt


class ActionPickerScreen(ModalScreen[list[str]]):
    CSS = """
    #picker {
        width: 80%;
        height: 85%;
        border: round cyan;
        background: $surface;
        padding: 1 2;
    }
    #action_list {
        height: 1fr;
        overflow-y: auto;
        border: round $primary;
        padding: 1;
    }
    #picker_buttons {
        height: auto;
        margin-top: 1;
    }
    """

    def __init__(self, selected: Optional[List[str]] = None):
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
        container = self.query_one("#action_list", Vertical)
        container.remove_children()

        for action in S3_ACTIONS:
            if query and query not in action.lower():
                continue

            checkbox = Checkbox(
                action,
                value=action in self.selected,
            )
            checkbox.action_name = action
            container.mount(checkbox)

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
        if event.button.id == "save":
            self.dismiss(sorted(self.selected))
        else:
            self.dismiss(None)


class ConditionEditorScreen(ModalScreen[Optional[ConditionEntry]]):
    CSS = """
    #condition_modal {
        width: 70%;
        height: auto;
        border: round green;
        background: $surface;
        padding: 1 2;
    }
    #condition_buttons {
        margin-top: 1;
    }
    """

    def __init__(self, condition: Optional[ConditionEntry] = None):
        super().__init__()
        self.condition = condition

    def compose(self) -> ComposeResult:
        condition = self.condition or ConditionEntry("StringEquals", "", [])
        yield Container(
            Vertical(
                Label("Condition Editor"),
                Select(
                    options=[(item, item) for item in CONDITION_OPERATORS],
                    value=condition.operator,
                    id="operator",
                ),
                Input(
                    value=condition.key,
                    placeholder="Condition key, e.g. aws:SourceIp",
                    id="key",
                ),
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
        values_raw = self.query_one("#values", Input).value.strip()
        values = [item.strip() for item in values_raw.split(",") if item.strip()]

        if not operator or not key or not values:
            self.app.notify(
                "Operator, key, and values are required", severity="warning"
            )
            return

        self.dismiss(ConditionEntry(str(operator), key, values))


class StatementEditorScreen(ModalScreen[Optional[StatementModel]]):
    CSS = """
    #statement_modal {
        width: 88%;
        height: 95%;
        border: round yellow;
        background: $surface;
        padding: 1 2;
    }

    #statement_buttons {
        margin-top: 1;
    }

    #actions_row {
        height: 3;
        align: left middle;
    }

    #actions_display {
        width: 1fr;
        height: 2;
        border: none;
        background: $surface-lighten-1;
        color: $text;
        padding: 0 1;
    }

    #pick_actions {
        height: 3;
        min-width: 15;
        margin-left: 1;
    }

    #resources_row {
        height: 3;
        margin: 1 0 1 0;
    }   

    #resources {
        width: 1fr;
    }

    .template-btn {
        min-width: 8;
        height: 3;
        margin-left: 1;
    }

    #conditions_list {
        height: 5;
        border: solid $primary;
        margin: 0;
        padding: 0;
        border: round $accent;
    }

    #condition_ops_row Button {
        min-width: 12;
        height: 3;
    }
    """

    def __init__(self, statement: Optional[StatementModel] = None):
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
                Select(
                    options=[("Allow", "Allow"), ("Deny", "Deny")],
                    value=self.statement.effect,
                    id="effect",
                ),
                Horizontal(
                    Static(
                        ", ".join(self.selected_actions) or "No actions selected",
                        id="actions_display",
                    ),
                    Button("Pick Actions", id="pick_actions"),
                    id="actions_row",
                ),
                Horizontal(
                    Input(
                        value=", ".join(self.statement.resources),
                        placeholder="Resource ARNs, comma-separated",
                        id="resources",
                    ),
                    # Input(id="resources", placeholder="Resource ARN"),
                    Button("Bucket", id="tpl_bucket", classes="template-btn"),
                    Button("Object", id="tpl_object", classes="template-btn"),
                    Button("Prefix", id="tpl_prefix", classes="template-btn"),
                    id="resources_row",
                ),
                Select(
                    options=PRINCIPAL_TYPES,
                    value=self.statement.principal_type,
                    id="principal_type",
                ),
                Select(
                    options=PRINCIPAL_PRESETS,
                    value=self.statement.principal_value,
                    id="principal_value",
                ),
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
        view = self.query_one("#conditions_list", ListView)
        return view.index

    def on_button_pressed(self, event: Button.Pressed) -> None:
        button_id = event.button.id

        if button_id == "cancel":
            self.dismiss(None)
            return

        if button_id == "pick_actions":
            self.app.push_screen(
                ActionPickerScreen(self.selected_actions),
                self._handle_actions_picked,
            )
            return

        if button_id == "tpl_bucket":
            self.query_one("#resources", Input).value = "arn:aws:s3:::my-bucket"
            return

        if button_id == "tpl_object":
            self.query_one("#resources", Input).value = "arn:aws:s3:::my-bucket/*"
            return

        if button_id == "tpl_prefix":
            self.query_one("#resources", Input).value = (
                "arn:aws:s3:::my-bucket/my-prefix/*"
            )
            return

        if button_id == "add_condition":
            self.app.push_screen(ConditionEditorScreen(), self._handle_condition_add)
            return

        if button_id == "edit_condition":
            idx = self._selected_condition_index()
            if idx is None:
                self.app.notify("Select a condition first", severity="warning")
                return
            self.app.push_screen(
                ConditionEditorScreen(self.conditions[idx]),
                lambda result: self._handle_condition_edit(idx, result),
            )
            return

        if button_id == "delete_condition":
            idx = self._selected_condition_index()
            if idx is None:
                self.app.notify("Select a condition first", severity="warning")
                return
            del self.conditions[idx]
            self._refresh_conditions()
            return

        if button_id == "save":
            sid = self.query_one("#sid", Input).value.strip()
            effect = self.query_one("#effect", Select).value or "Allow"
            resources_raw = self.query_one("#resources", Input).value.strip()
            principal_type = self.query_one("#principal_type", Select).value or "AWS"
            principal_value = self.query_one("#principal_value", Select).value or "*"

            resources = [
                item.strip() for item in resources_raw.split(",") if item.strip()
            ]
            actions = [item.strip() for item in self.selected_actions if item.strip()]

            if not actions:
                self.app.notify("At least one action is required", severity="warning")
                return
            if not resources:
                self.app.notify("At least one resource is required", severity="warning")
                return

            self.dismiss(
                StatementModel(
                    sid=sid,
                    effect=str(effect),
                    actions=actions,
                    resources=resources,
                    principal_type=str(principal_type),
                    principal_value=str(principal_value),
                    conditions=list(self.conditions),
                )
            )

    def _handle_actions_picked(self, result: Optional[List[str]]) -> None:
        if result is None:
            return
        self.selected_actions = result
        actions_display = self.query_one("#actions_display", Static)
        actions_display.update(", ".join(result))

    def _handle_condition_add(self, result: Optional[ConditionEntry]) -> None:
        if result is None:
            return
        self.conditions.append(result)
        self._refresh_conditions()

    def _handle_condition_edit(
        self, idx: int, result: Optional[ConditionEntry]
    ) -> None:
        if result is None:
            return
        self.conditions[idx] = result
        self._refresh_conditions()


class ConfirmScreen(ModalScreen[bool]):
    CSS = """
    #confirm_modal {
        width: 40%;
        height: auto;
        border: round red;
        background: $surface;
        padding: 1 2;
    }
    """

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


class S3PolicyGeneratorApp(App):
    CSS = """
    Screen {
        align: center middle;
    }

    #main {
        width: 95%;
        height: 95%;
        border: round $success;
        padding: 1 2;
    }

    #title {
        height: 3;
        content-align: center middle;
        text-style: bold;
    }

    #left_panel {
        width: 38%;
        border: round $primary;
        padding: 1;
    }

    #right_panel {
        width: 62%;
        border: round $secondary;
        padding: 1;
    }

    #statement_list {
        height: 1fr;
    }

    #json_output {
        height: 1fr;
    }

    .row_buttons {
        margin-top: 1;
        height: auto;
    }
    """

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
        self.statements: List[StatementModel] = []

    def compose(self) -> ComposeResult:
        yield Header()
        yield Container(
            Vertical(
                Static("S3 Bucket Policy Generator", id="title"),
                Horizontal(
                    Vertical(
                        Label("Statements"),
                        ListView(id="statement_list"),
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
                        TextArea(id="json_output"),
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
        self._refresh_statement_list()
        self._refresh_json()

    def action_add_statement(self) -> None:
        self.push_screen(StatementEditorScreen(), self._handle_add_result)

    def action_edit_statement(self) -> None:
        idx = self._selected_statement_index()
        if idx is None:
            self.notify("Select a statement first", severity="warning")
            return
        self.push_screen(
            StatementEditorScreen(self.statements[idx]),
            lambda result: self._handle_edit_result(idx, result),
        )

    def action_delete_statement(self) -> None:
        idx = self._selected_statement_index()
        if idx is None:
            self.notify("Select a statement first", severity="warning")
            return
        self.push_screen(
            ConfirmScreen(), lambda ok: self._handle_delete_result(idx, ok)
        )

    def action_refresh_json(self) -> None:
        self._refresh_json()

    def action_save_json(self) -> None:
        policy = self._policy_document()
        with open("policy.json", "w", encoding="utf-8") as handle:
            json.dump(policy, handle, indent=2)
            handle.write("\n")
        self.notify("Saved to policy.json", severity="information")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        button_id = event.button.id
        if button_id == "add":
            self.action_add_statement()
        elif button_id == "edit":
            self.action_edit_statement()
        elif button_id == "delete":
            self.action_delete_statement()
        elif button_id == "refresh":
            self.action_refresh_json()
        elif button_id == "save":
            self.action_save_json()
        elif button_id == "clear":
            self.statements.clear()
            self._refresh_statement_list()
            self._refresh_json()

    def _selected_statement_index(self) -> Optional[int]:
        view = self.query_one("#statement_list", ListView)
        return view.index

    def _statement_label(self, stmt: StatementModel, index: int) -> str:
        sid = stmt.sid if stmt.sid else "(no Sid)"
        return f"{index + 1}. {sid} | {stmt.effect} | {len(stmt.actions)} action(s)"

    def _refresh_statement_list(self) -> None:
        view = self.query_one("#statement_list", ListView)
        view.clear()
        for index, stmt in enumerate(self.statements):
            view.append(ListItem(Static(self._statement_label(stmt, index))))

    def _policy_document(self) -> Dict[str, Any]:
        return {
            "Version": "2012-10-17",
            "Statement": [stmt.to_policy() for stmt in self.statements],
        }

    def _refresh_json(self) -> None:
        policy = self._policy_document()
        self.query_one("#json_output", TextArea).text = json.dumps(policy, indent=2)

    def _handle_add_result(self, result: Optional[StatementModel]) -> None:
        if result is None:
            return
        self.statements.append(result)
        self._refresh_statement_list()
        self._refresh_json()

    def _handle_edit_result(self, idx: int, result: Optional[StatementModel]) -> None:
        if result is None:
            return
        self.statements[idx] = result
        self._refresh_statement_list()
        self._refresh_json()

    def _handle_delete_result(self, idx: int, ok: bool) -> None:
        if not ok:
            return
        del self.statements[idx]
        self._refresh_statement_list()
        self._refresh_json()


if __name__ == "__main__":
    S3PolicyGeneratorApp().run()
