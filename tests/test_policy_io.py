import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from s3_policy_generator.services import save_policy


class PolicyIoTests(unittest.TestCase):
    def test_save_policy_writes_valid_json_with_newline(self) -> None:
        policy = {"Version": "2012-10-17", "Statement": []}
        with TemporaryDirectory() as directory:
            path = Path(directory) / "policy.json"

            save_policy(path, policy)

            contents = path.read_text(encoding="utf-8")
        self.assertEqual(json.loads(contents), policy)
        self.assertTrue(contents.endswith("\n"))
