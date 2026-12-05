#!/bin/bash
set -u

mkdir -p /logs/verifier
cp /tests/test_command_aliases.py /workspace/click/tests/test_command_aliases.py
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
     "--ignore=tests/test_command_aliases.py"],
    capture_output=True,
    text=True,
)
print(reg_proc.stdout)
print(reg_proc.stderr)

if reg_proc.returncode != 0:
    with open("/logs/verifier/reward.txt", "w") as out:
        out.write("0.0\n")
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
    out.write(f"{reward:.4f}\n")
PYEOF
