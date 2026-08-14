"""Statement list widget."""

from collections.abc import Sequence

from textual.widgets import ListItem, ListView, Static

from ..models import StatementModel


class StatementList(ListView):
    """List view responsible for rendering statement summaries."""

    def show_statements(self, statements: Sequence[StatementModel]) -> None:
        self.clear()
        for index, statement in enumerate(statements, start=1):
            sid = statement.sid or "(no Sid)"
            label = f"{index}. {sid} | {statement.effect} | {len(statement.actions)} action(s)"
            self.append(ListItem(Static(label)))
