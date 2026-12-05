"""
Repository Analyzer — examines the Click codebase to identify extension points.
"""

import os
import subprocess
import json
import typing as t


class RepoAnalyzer:
    """Analyzes the pallets/click repository structure at a given commit."""

    def __init__(self, repo_path: str, base_commit: str):
        self.repo_path = os.path.abspath(repo_path)
        self.base_commit = base_commit
        self._info: t.Optional[dict] = None

    def checkout(self) -> None:
        """Checkout the repository at the base commit."""
        subprocess.run(
            ["git", "checkout", self.base_commit],
            cwd=self.repo_path,
            check=True,
            capture_output=True,
        )

    def get_commit_hash(self) -> str:
        """Get the full 40-character commit hash."""
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=self.repo_path,
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout.strip()

    def analyze(self) -> dict:
        """Perform full analysis of the repository."""
        if self._info is not None:
            return self._info

        self.checkout()

        self._info = {
            "repo_path": self.repo_path,
            "base_commit": self.get_commit_hash(),
            "repository": "pallets/click",
            "language": "python",
            "test_runner": "pytest",
            "license": "BSD-3-Clause",
            "source_modules": self._list_source_modules(),
            "test_files": self._list_test_files(),
            "existing_types": self._find_existing_types(),
            "existing_decorators": self._find_existing_decorators(),
            "public_api": self._find_public_api(),
        }
        return self._info

    def _list_source_modules(self) -> t.List[str]:
        """List all Python source modules in src/click/."""
        src_dir = os.path.join(self.repo_path, "src", "click")
        modules = []
        for f in sorted(os.listdir(src_dir)):
            if f.endswith(".py") and not f.startswith("__"):
                modules.append(f)
        return modules

    def _list_test_files(self) -> t.List[str]:
        """List all test files."""
        test_dir = os.path.join(self.repo_path, "tests")
        tests = []
        for f in sorted(os.listdir(test_dir)):
            if f.startswith("test_") and f.endswith(".py"):
                tests.append(f)
        return tests

    def _find_existing_types(self) -> t.List[str]:
        """Find all existing ParamType subclasses."""
        types_file = os.path.join(self.repo_path, "src", "click", "types.py")
        types_found = []
        with open(types_file, "r", encoding="utf-8") as f:
            for line in f:
                if "class " in line and "ParamType" in line:
                    name = line.split("class ")[1].split("(")[0].strip()
                    types_found.append(name)
        return types_found

    def _find_existing_decorators(self) -> t.List[str]:
        """Find all existing decorator functions in decorators.py."""
        dec_file = os.path.join(self.repo_path, "src", "click", "decorators.py")
        decorators = []
        with open(dec_file, "r", encoding="utf-8") as f:
            for line in f:
                if line.startswith("def ") and not line.startswith("def _"):
                    name = line.split("def ")[1].split("(")[0].strip()
                    decorators.append(name)
        return decorators

    def _find_public_api(self) -> t.List[str]:
        """Find all public API exports from __init__.py."""
        init_file = os.path.join(self.repo_path, "src", "click", "__init__.py")
        exports = []
        with open(init_file, "r", encoding="utf-8") as f:
            for line in f:
                if "from ." in line and " import " in line:
                    parts = line.split(" import ")
                    if len(parts) == 2:
                        name = parts[1].split(" as ")[0].strip()
                        exports.append(name)
        return exports

    def run_existing_tests(self) -> t.Tuple[int, int, t.List[str]]:
        """Run existing test suite and return (passed, failed, test_ids)."""
        result = subprocess.run(
            ["python", "-m", "pytest", "tests/", "-q", "--tb=no",
             "--ignore=tests/test_utils.py"],
            cwd=self.repo_path,
            capture_output=True,
            text=True,
        )
        # Parse output for counts
        output = result.stdout + result.stderr
        passed = 0
        failed = 0
        for line in output.split("\n"):
            if "passed" in line:
                parts = line.split()
                for i, p in enumerate(parts):
                    if p == "passed" or p.startswith("passed"):
                        passed = int(parts[i - 1])
                    if p == "failed" or p.startswith("failed"):
                        failed = int(parts[i - 1])

        # Collect all test IDs for pass_to_pass
        result2 = subprocess.run(
            ["python", "-m", "pytest", "tests/", "--collect-only", "-q",
             "--ignore=tests/test_utils.py"],
            cwd=self.repo_path,
            capture_output=True,
            text=True,
        )
        test_ids = []
        for line in result2.stdout.split("\n"):
            line = line.strip()
            if "::" in line and not line.startswith("<"):
                test_ids.append(line)

        return passed, failed, test_ids
