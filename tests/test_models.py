import unittest

from s3_policy_generator.models import ConditionEntry, StatementModel, build_policy


class StatementModelTests(unittest.TestCase):
    def test_statement_serializes_single_values_and_conditions(self) -> None:
        statement = StatementModel(
            sid="ReadObjects",
            actions=["s3:GetObject"],
            resources=["arn:aws:s3:::example/*"],
            principal_value="arn:aws:iam::123456789012:role/reader",
            conditions=[
                ConditionEntry("StringEquals", "aws:PrincipalOrgID", ["o-example"]),
            ],
        )

        self.assertEqual(
            statement.to_policy(),
            {
                "Sid": "ReadObjects",
                "Effect": "Allow",
                "Action": "s3:GetObject",
                "Resource": "arn:aws:s3:::example/*",
                "Principal": {"AWS": "arn:aws:iam::123456789012:role/reader"},
                "Condition": {"StringEquals": {"aws:PrincipalOrgID": "o-example"}},
            },
        )

    def test_policy_keeps_multiple_actions_and_resources_as_lists(self) -> None:
        statement = StatementModel(
            actions=["s3:GetObject", "s3:PutObject"],
            resources=["arn:aws:s3:::example", "arn:aws:s3:::example/*"],
        )

        self.assertEqual(
            build_policy([statement]),
            {
                "Version": "2012-10-17",
                "Statement": [
                    {
                        "Effect": "Allow",
                        "Action": ["s3:GetObject", "s3:PutObject"],
                        "Resource": ["arn:aws:s3:::example", "arn:aws:s3:::example/*"],
                        "Principal": "*",
                    }
                ],
            },
        )
