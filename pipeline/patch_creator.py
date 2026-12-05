"""
Patch Creator — generates unified diff patches from reference implementations.
"""

import os
import subprocess
import shutil
import tempfile
import typing as t

from .feature_generator import FeatureSpec
from .implementation import get_implementation


class PatchCreator:
    """Creates unified diff patches for feature implementations."""

    def __init__(self, repo_path: str, base_commit: str):
        self.repo_path = os.path.abspath(repo_path)
        self.base_commit = base_commit

    def create_patch(self, feature: FeatureSpec) -> str:
        """Generate a unified diff patch for a feature.

        Returns the patch as a string.
        """
        impl = get_implementation(feature.task_id)

        # Work on a temporary copy to avoid modifying the original repo
        with tempfile.TemporaryDirectory() as tmpdir:
            work_dir = os.path.join(tmpdir, "click")
            shutil.copytree(self.repo_path, work_dir)

            # Apply modifications
            self._apply_modifications(work_dir, impl)

            # Generate diff
            patch = self._generate_diff(work_dir)

        return patch

    def _apply_modifications(self, work_dir: str, impl: dict) -> None:
        """Apply file modifications to the working copy."""
        for filepath, modifications in impl.get("files_to_modify", {}).items():
            full_path = os.path.join(work_dir, filepath)

            if not os.path.exists(full_path):
                raise FileNotFoundError(f"File not found: {full_path}")

            with open(full_path, "r", encoding="utf-8") as f:
                content = f.read()

            for old_text, new_text in modifications:
                if old_text == "APPEND_END":
                    content = content + new_text
                else:
                    if old_text not in content:
                        raise ValueError(
                            f"Could not find text to replace in {filepath}:\n"
                            f"---\n{old_text[:200]}\n---"
                        )
                    content = content.replace(old_text, new_text, 1)

            with open(full_path, "w", encoding="utf-8") as f:
                f.write(content)

        for filepath, file_content in impl.get("files_to_create", {}).items():
            full_path = os.path.join(work_dir, filepath)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, "w", encoding="utf-8") as f:
                f.write(file_content)

    def _generate_diff(self, work_dir: str) -> str:
        """Generate a unified diff using git."""
        # Stage all changes
        subprocess.run(
            ["git", "add", "-A"],
            cwd=work_dir,
            check=True,
            capture_output=True,
        )

        # Generate diff against HEAD
        result = subprocess.run(
            ["git", "diff", "--cached"],
            cwd=work_dir,
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout

    def apply_patch(self, patch_content: str, target_dir: str) -> bool:
        """Apply a patch to verify it works."""
        patch_file = os.path.join(target_dir, "_temp_patch.diff")
        try:
            with open(patch_file, "w", encoding="utf-8") as f:
                f.write(patch_content)

            result = subprocess.run(
                ["git", "apply", "--check", patch_file],
                cwd=target_dir,
                capture_output=True,
                text=True,
            )
            return result.returncode == 0
        finally:
            if os.path.exists(patch_file):
                os.remove(patch_file)
