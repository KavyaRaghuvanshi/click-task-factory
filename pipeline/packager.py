"""
Harbor-Compliant Package Assembler — creates the final task package directories
conforming to Harbor v0.25.x specifications.
"""

import os
import typing as t

from .feature_generator import FeatureSpec
from .patch_creator import PatchCreator
from .test_generator import TestGenerator


class Packager:
    """Assembles Harbor-compliant task packages (v0.25.x)."""

    def __init__(
        self,
        repo_path: str,
        base_commit: str,
        output_dir: str,
        existing_test_ids: t.List[str],
    ):
        self.repo_path = os.path.abspath(repo_path)
        self.base_commit = base_commit
        self.output_dir = os.path.abspath(output_dir)
        self.patch_creator = PatchCreator(repo_path, base_commit)
        self.test_generator = TestGenerator(existing_test_ids)

        templates_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "templates")
        if os.path.isdir(templates_dir):
            try:
                import jinja2
                self.jinja_env = jinja2.Environment(
                    loader=jinja2.FileSystemLoader(templates_dir),
                    autoescape=False,
                    trim_blocks=True,
                    lstrip_blocks=True,
                )
            except ImportError:
                self.jinja_env = None
        else:
            self.jinja_env = None

    def package_task(self, feature: FeatureSpec) -> str:
        """Create a complete Harbor task package for a feature.

        Returns the path to the task package directory.
        """
        task_dir = os.path.join(self.output_dir, feature.task_id)
        os.makedirs(task_dir, exist_ok=True)

        # 1. Generate and write task.toml
        self._write_task_toml(task_dir, feature)

        # 2. Generate and write instruction.md (Harbor v0.25.x requirement doc)
        self._write_instruction(task_dir, feature)

        # 3. Generate patch and write solution/implementation.patch + solve.sh
        self._write_solution(task_dir, feature)

        # 4. Generate and write tests/ (fail_to_pass.json, pass_to_pass.json, test_*.py, test.sh)
        self.test_generator.write_test_files(task_dir, feature)
        self._write_test_runner(task_dir, feature)

        # 5. Generate and write environment/Dockerfile
        self._write_dockerfile(task_dir)

        print(f"  [OK] Packaged: {feature.task_id} -- {feature.title}")
        return task_dir

    def _write_task_toml(self, task_dir: str, feature: FeatureSpec) -> None:
        """Write the task.toml metadata file."""
        if self.jinja_env:
            template = self.jinja_env.get_template("task_toml.j2")
            content = template.render(feature=feature, base_commit=self.base_commit)
        else:
            content = f'''version = "1.0"

[metadata]
name = "{feature.name}"
description = "{feature.title}"
repository = "pallets/click"
base_commit = "{self.base_commit}"
license = "BSD-3-Clause"
difficulty = "medium"
category = "feature-development"

[verifier]
timeout_sec = 300.0

[agent]
timeout_sec = 600.0

[environment]
build_timeout_sec = 300.0
cpus = 2
memory_mb = 4096
storage_mb = 10240
python_version = "3.11"
test_runner = "pytest"
'''
        with open(os.path.join(task_dir, "task.toml"), "w", encoding="utf-8") as f:
            f.write(content.strip() + "\n")

    def _write_instruction(self, task_dir: str, feature: FeatureSpec) -> None:
        """Write the instruction.md requirements document."""
        if self.jinja_env:
            template = self.jinja_env.get_template("prompt.j2")
            content = template.render(feature=feature)
        else:
            content = feature.prompt
        with open(os.path.join(task_dir, "instruction.md"), "w", encoding="utf-8") as f:
            f.write(content.strip() + "\n")

    def _write_solution(self, task_dir: str, feature: FeatureSpec) -> None:
        """Generate and write the reference implementation patch and solve.sh."""
        solution_dir = os.path.join(task_dir, "solution")
        os.makedirs(solution_dir, exist_ok=True)

        patch = self.patch_creator.create_patch(feature)

        with open(os.path.join(solution_dir, "implementation.patch"), "w", encoding="utf-8", newline="\n") as f:
            f.write(patch)

        solve_sh = '''#!/bin/bash
set -euo pipefail
cd /workspace/click
git apply /solution/implementation.patch
'''
        with open(os.path.join(solution_dir, "solve.sh"), "w", encoding="utf-8", newline="\n") as f:
            f.write(solve_sh)

    def _write_test_runner(self, task_dir: str, feature: FeatureSpec) -> None:
        """Write Harbor-compatible tests/test.sh verifier script."""
        tests_dir = os.path.join(task_dir, "tests")
        os.makedirs(tests_dir, exist_ok=True)

        if self.jinja_env:
            template = self.jinja_env.get_template("test_sh.j2")
            test_sh = template.render(feature=feature)
        else:
            test_sh = f'''#!/bin/bash
set -u

mkdir -p /logs/verifier
cp /tests/{feature.test_file_name} /workspace/click/tests/{feature.test_file_name}
cd /workspace/click

python - <<'PYEOF'
import json
import subprocess

with open("/tests/pass_to_pass.json", "r", encoding="utf-8") as f:
    pass_to_pass = json.load(f)

with open("/tests/fail_to_pass.json", "r", encoding="utf-8") as f:
    fail_to_pass = json.load(f)

# 1. Run regression tests (pass_to_pass)
reg_proc = subprocess.run(
    ["python", "-m", "pytest", "-q", "--tb=short", "--ignore=tests/test_utils.py",
     "--ignore=tests/{feature.test_file_name}"],
    capture_output=True,
    text=True,
)
print(reg_proc.stdout)
print(reg_proc.stderr)

if reg_proc.returncode != 0:
    with open("/logs/verifier/reward.txt", "w") as out:
        out.write("0.0\\n")
    raise SystemExit(0)

# 2. Run new feature tests (fail_to_pass)
passed = 0
for test_id in fail_to_pass:
    res = subprocess.run(
        ["python", "-m", "pytest", "-q", "--tb=short", test_id],
        capture_output=True,
        text=True,
    )
    print(res.stdout)
    if res.returncode == 0:
        passed += 1

total = len(fail_to_pass)
reward = (passed / total) if total > 0 else 0.0
with open("/logs/verifier/reward.txt", "w") as out:
    out.write(f"{{reward:.4f}}\\n")
PYEOF
'''
        with open(os.path.join(tests_dir, "test.sh"), "w", encoding="utf-8", newline="\n") as f:
            f.write(test_sh.strip() + "\n")

    def _write_dockerfile(self, task_dir: str) -> None:
        """Write the environment Dockerfile."""
        env_dir = os.path.join(task_dir, "environment")
        os.makedirs(env_dir, exist_ok=True)

        if self.jinja_env:
            template = self.jinja_env.get_template("Dockerfile.j2")
            dockerfile = template.render(base_commit=self.base_commit)
        else:
            dockerfile = f'''FROM python:3.11-slim

RUN apt-get update && apt-get install -y git && rm -rf /var/lib/apt/lists/*

RUN git clone https://github.com/pallets/click.git /workspace/click
WORKDIR /workspace/click
RUN git checkout {self.base_commit}

RUN pip install --no-cache-dir -e . "pytest>=8.0,<9.0"

WORKDIR /workspace/click
'''
        with open(os.path.join(env_dir, "Dockerfile"), "w", encoding="utf-8", newline="\n") as f:
            f.write(dockerfile.strip() + "\n")
