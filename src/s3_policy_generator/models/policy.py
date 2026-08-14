"""Policy document assembly."""

from typing import Any, Sequence

from .statement import StatementModel

POLICY_VERSION = "2012-10-17"


def build_policy(statements: Sequence[StatementModel]) -> dict[str, Any]:
    """Build a complete S3 bucket policy document."""
    return {
        "Version": POLICY_VERSION,
        "Statement": [statement.to_policy() for statement in statements],
    }
