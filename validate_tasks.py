#!/usr/bin/env python3
"""
Local Validation & Mutation Testing Runner for Click Task Factory.

Executes the Harbor Validation Matrix (nop + oracle) and Mutation Testing
across all generated task packages in isolated temporary repository copies,
saving detailed logs and metrics to validation/.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import typing as t


MUTATIONS: t.Dict[str, t.Tuple[str, str, str]] = {
    "task_001": (
        "src/click/decorators.py",
        "count=True, default=0",
        "count=False, default=0",
    ),
    "task_002": (
        "src/click/decorators.py",
        "echo(_json.dumps(info, indent=2, default=str))",
        'echo("not-json-output")',
    ),
    "task_003": (
        "src/click/types.py",
        "total += int(num_str) * self._units[unit]",
        "total += int(num_str)",
    ),
    "task_004": (
        "src/click/core.py",
        "if other_value is not None and str(other_value) == str(expected_value):",
        "if False:",
    ),
    "task_005": (
        "src/click/core.py",
        "if cmd_name in self._aliases:",
        "if False:",
    ),
}


def run_pytest(work_dir: str, args: t.List[str]) -> t.Tuple[int, str]:
    """Run pytest inside an isolated work_dir with PYTHONPATH=src."""
    env = os.environ.copy()
    env["PYTHONPATH"] = os.path.join(work_dir, "src")
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", *args],
        cwd=work_dir,
        env=env,
        capture_output=True,
        text=True,
    )
    return proc.returncode, proc.stdout + proc.stderr


def copy_feature_test(task_dir: str, work_dir: str) -> str:
    """Copy the task's new feature test file into work_dir/tests/."""
    tests_dir = os.path.join(task_dir, "tests")
    for fname in os.listdir(tests_dir):
        if fname.startswith("test_") and fname.endswith(".py"):
            src = os.path.join(tests_dir, fname)
            dst = os.path.join(work_dir, "tests", fname)
            shutil.copy2(src, dst)
            return fname
    raise FileNotFoundError(f"No test_*.py found in {tests_dir}")


def evaluate_pass(
    task_dir: str,
    repo_dir: str,
    mode: str,
    task_id: str,
) -> dict:
    """Run one validation pass ('nop', 'oracle', or 'mutation') in an isolated copy."""
    with tempfile.TemporaryDirectory() as tmpdir:
        work_dir = os.path.join(tmpdir, "click")
        shutil.copytree(repo_dir, work_dir)

        test_fname = copy_feature_test(task_dir, work_dir)
        patch_path = os.path.join(task_dir, "solution", "implementation.patch")

        if mode in ("oracle", "mutation"):
            res = subprocess.run(
                ["git", "apply", patch_path],
                cwd=work_dir,
                capture_output=True,
                text=True,
            )
            if res.returncode != 0:
                return {
                    "mode": mode,
                    "reward": None,
                    "error": f"git apply failed: {res.stderr}",
                }

        if mode == "mutation":
            rel_file, old_s, new_s = MUTATIONS[task_id]
            target_file = os.path.join(work_dir, rel_file)
            with open(target_file, "r", encoding="utf-8") as f:
                content = f.read()
            if old_s not in content:
                return {
                    "mode": mode,
                    "reward": None,
                    "error": f"Mutation target not found in {rel_file}",
                }
            content = content.replace(old_s, new_s, 1)
            with open(target_file, "w", encoding="utf-8") as f:
                f.write(content)

        # 1. Regression tests (pass_to_pass)
        reg_rc, reg_out = run_pytest(
            work_dir,
            [
                "-q",
                "--tb=short",
                "--ignore=tests/test_utils.py",
                f"--ignore=tests/{test_fname}",
            ],
        )

        # 2. Feature tests (fail_to_pass)
        with open(os.path.join(task_dir, "tests", "fail_to_pass.json"), "r") as f:
            fail_to_pass = json.load(f)

        feat_passed = 0
        feat_details = []
        for tid in fail_to_pass:
            rc, out = run_pytest(work_dir, ["-q", "--tb=short", tid])
            passed = rc == 0
            if passed:
                feat_passed += 1
            feat_details.append({"test_id": tid, "passed": passed})

        total_feat = len(fail_to_pass)
        if reg_rc != 0:
            reward = 0.0
        elif feat_passed == total_feat:
            reward = 1.0
        else:
            reward = round(feat_passed / total_feat, 4) if total_feat > 0 else 0.0

        return {
            "mode": mode,
            "regression_passed": reg_rc == 0,
            "feature_passed": feat_passed,
            "feature_total": total_feat,
            "reward": reward,
            "feature_details": feat_details,
        }


def main() -> None:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    repo_dir = os.path.abspath(os.path.join(base_dir, "..", "click"))
    output_dir = os.path.join(base_dir, "output")
    val_dir = os.path.join(base_dir, "validation")
    os.makedirs(val_dir, exist_ok=True)

    task_ids = sorted(
        d for d in os.listdir(output_dir)
        if os.path.isdir(os.path.join(output_dir, d)) and d.startswith("task_")
    )

    print("=" * 64)
    print("Harbor Validation Matrix & Mutation Testing")
    print("=" * 64)

    all_results = {}
    all_ok = True
    start = time.time()

    for tid in task_ids:
        task_dir = os.path.join(output_dir, tid)
        print(f"\n[{tid}]")
        nop_res = evaluate_pass(task_dir, repo_dir, "nop", tid)
        oracle_res = evaluate_pass(task_dir, repo_dir, "oracle", tid)
        mut_res = evaluate_pass(task_dir, repo_dir, "mutation", tid)

        nop_ok = nop_res.get("reward") == 0.0 and nop_res.get("regression_passed", False)
        oracle_ok = oracle_res.get("reward") == 1.0 and oracle_res.get("regression_passed", False)
        mut_ok = mut_res.get("reward") is not None and mut_res["reward"] < 1.0

        print(
            f"  nop:      reward={nop_res.get('reward')} "
            f"(reg={'PASS' if nop_res.get('regression_passed') else 'FAIL'}, "
            f"feat={nop_res.get('feature_passed')}/{nop_res.get('feature_total')}) "
            f"{'[OK]' if nop_ok else '[FAIL]'}"
        )
        print(
            f"  oracle:   reward={oracle_res.get('reward')} "
            f"(reg={'PASS' if oracle_res.get('regression_passed') else 'FAIL'}, "
            f"feat={oracle_res.get('feature_passed')}/{oracle_res.get('feature_total')}) "
            f"{'[OK]' if oracle_ok else '[FAIL]'}"
        )
        print(
            f"  mutation: reward={mut_res.get('reward')} "
            f"(feat={mut_res.get('feature_passed')}/{mut_res.get('feature_total')}) "
            f"{'[KILLED]' if mut_ok else '[SURVIVED]'}"
        )

        if not (nop_ok and oracle_ok and mut_ok):
            all_ok = False

        all_results[tid] = {
            "nop": nop_res,
            "oracle": oracle_res,
            "mutation": mut_res,
            "passed_all_checks": nop_ok and oracle_ok and mut_ok,
        }

    elapsed = round(time.time() - start, 2)
    report_path = os.path.join(val_dir, "validation_report.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "elapsed_sec": elapsed,
                "all_passed": all_ok,
                "tasks": all_results,
            },
            f,
            indent=2,
        )

    print("\n" + "=" * 64)
    print(f"Summary: {'ALL 5 TASKS PASSED' if all_ok else 'SOME CHECKS FAILED'} ({elapsed}s)")
    print(f"Report saved to: {report_path}")
    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
