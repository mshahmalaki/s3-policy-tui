"""Read-only JSON preview widget."""

import json
from typing import Any, Mapping

from textual.widgets import TextArea


class PolicyPreview(TextArea):
    """Text area that renders a policy document as formatted JSON."""

    def show_policy(self, policy: Mapping[str, Any]) -> None:
        self.text = json.dumps(policy, indent=2, ensure_ascii=False)
