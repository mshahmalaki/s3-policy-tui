"""Models for individual S3 policy statements."""

from dataclasses import dataclass, field
from typing import Any

from .condition import ConditionEntry


@dataclass
class StatementModel:
    """Editable representation of a single IAM policy statement."""

    sid: str = ""
    effect: str = "Allow"
    actions: list[str] = field(default_factory=list)
    resources: list[str] = field(default_factory=list)
    principal_type: str = "AWS"
    principal_value: str = "*"
    conditions: list[ConditionEntry] = field(default_factory=list)

    def to_policy(self) -> dict[str, Any]:
        """Convert this model into the AWS IAM policy representation."""
        statement: dict[str, Any] = {
            "Effect": self.effect,
            "Action": _scalar_or_list(self.actions),
            "Resource": _scalar_or_list(self.resources),
        }
        if self.sid.strip():
            statement["Sid"] = self.sid.strip()
        if self.principal_value.strip():
            principal = self.principal_value.strip()
            statement["Principal"] = (
                "*" if principal == "*" else {self.principal_type: principal}
            )
        if self.conditions:
            statement["Condition"] = _conditions_to_policy(self.conditions)
        return statement


def _scalar_or_list(values: list[str]) -> str | list[str]:
    return values[0] if len(values) == 1 else values


def _conditions_to_policy(
    conditions: list[ConditionEntry],
) -> dict[str, dict[str, str | list[str]]]:
    result: dict[str, dict[str, str | list[str]]] = {}
    for condition in conditions:
        operator_conditions = result.setdefault(condition.operator, {})
        operator_conditions[condition.key] = _scalar_or_list(condition.values)
    return result
