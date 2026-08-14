"""Models for IAM policy conditions."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ConditionEntry:
    """One IAM condition key and its values."""

    operator: str
    key: str
    values: list[str]

    def as_display(self) -> str:
        """Return a concise label for the editor."""
        return f"{self.operator} | {self.key} | {', '.join(self.values)}"
