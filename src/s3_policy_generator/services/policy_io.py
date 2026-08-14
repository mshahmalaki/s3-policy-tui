"""Policy document persistence."""

import json
from pathlib import Path
from typing import Any, Mapping


def save_policy(path: Path, policy: Mapping[str, Any]) -> None:
    """Write a policy document as indented JSON ending with a newline."""
    path.write_text(
        json.dumps(policy, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
