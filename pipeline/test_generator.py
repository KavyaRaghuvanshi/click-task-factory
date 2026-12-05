"""
Test Generator — creates fail_to_pass and pass_to_pass test specifications.
"""

import json
import typing as t

from .feature_generator import FeatureSpec


class TestGenerator:
    """Generates test suites for Harbor task packages."""

    def __init__(self, existing_test_ids: t.List[str]):
        self.existing_test_ids = existing_test_ids

    def generate_fail_to_pass(self, feature: FeatureSpec) -> t.List[str]:
        """Generate fail_to_pass test IDs.

        These are the new feature tests that should FAIL on the base commit
        (without the patch) and PASS with the reference implementation applied.
        """
        test_ids = []
        # Parse test function names from the test code
        for line in feature.test_code.split("\n"):
            line = line.strip()
            if line.startswith("def test_"):
                func_name = line.split("(")[0].replace("def ", "")
                test_id = f"tests/{feature.test_file_name}::{func_name}"
                test_ids.append(test_id)
        return test_ids

    def generate_pass_to_pass(self) -> t.List[str]:
        """Generate pass_to_pass test IDs.

        These are existing tests that must continue to pass after
        the reference implementation is applied (regression tests).
        """
        # Filter out pager tests that fail on Windows
        filtered = [
            tid for tid in self.existing_test_ids
            if "test_echo_via_pager" not in tid
        ]
        return filtered

    def write_test_files(
        self,
        output_dir: str,
        feature: FeatureSpec,
    ) -> None:
        """Write all test-related files for a task package."""
        import os

        tests_dir = os.path.join(output_dir, "tests")
        os.makedirs(tests_dir, exist_ok=True)

        # Write the new test file
        test_file = os.path.join(tests_dir, feature.test_file_name)
        with open(test_file, "w", encoding="utf-8") as f:
            f.write(feature.test_code)

        # Write fail_to_pass.json
        fail_to_pass = self.generate_fail_to_pass(feature)
        with open(os.path.join(tests_dir, "fail_to_pass.json"), "w") as f:
            json.dump(fail_to_pass, f, indent=2)

        # Write pass_to_pass.json
        pass_to_pass = self.generate_pass_to_pass()
        with open(os.path.join(tests_dir, "pass_to_pass.json"), "w") as f:
            json.dump(pass_to_pass, f, indent=2)
