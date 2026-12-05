# Harbor Validation Matrix & Mutation Testing Methodology

## 1. Overview

To guarantee that generated benchmark tasks are sound, non-leaky, reproducible, and capable of discriminating between genuine implementations and trivial heuristics, Click Task Factory incorporates a rigorous multi-pass validation suite.

Every task package undergoes three distinct evaluation stages:
1. **Nop (Baseline) Verification:** Base repository with new test suite.
2. **Oracle (Reference) Verification:** Base repository with reference patch and new test suite.
3. **Mutation Testing:** Base repository with subtly perturbed reference implementation and new test suite.

---

## 2. Validation Criteria

### Nop Pass (No-Operation)
- **Objective:** Ensure no feature tests pass prematurely before the code is implemented, and confirm that existing repository functionality is completely unaffected.
- **Criteria:**
  - `reward == 0.0` (0% fail-to-pass tests pass)
  - `regression_passed == True` (100% of existing pass-to-pass tests pass)

### Oracle Pass (Reference Solution)
- **Objective:** Verify that the provided reference patch (`solution/implementation.patch`) represents a complete, clean, and bug-free implementation.
- **Criteria:**
  - `reward == 1.0` (100% fail-to-pass tests pass)
  - `regression_passed == True` (0 regressions introduced across the entire test suite)

### Mutation Testing (Mutant Killer Matrix)
- **Objective:** Guard against test suites that are excessively loose or trivially satisfied (e.g. returning constant values, mocking out checks, or ignoring edge cases).
- **Criteria:**
  - Mutated code is tested against the task's fail-to-pass test suite.
  - `reward < 1.0` (The mutant must cause test failures, indicating the mutant is **KILLED**).
  - Mutants that achieve 1.0 reward are considered **SURVIVED** and signal an inadequate test suite.

---

## 3. Mutation Design per Task

| Task ID | Mutated Target | Original Code | Mutated Code | Validation Intent |
|---|---|---|---|---|
| **task_001** | `src/click/decorators.py` | `count=True, default=0` | `count=False, default=0` | Verify test checks cumulative counting |
| **task_002** | `src/click/decorators.py` | `echo(_json.dumps(info...))` | `echo("not-json-output")` | Verify test asserts valid JSON schema |
| **task_003** | `src/click/types.py` | `total += int(num_str) * self._units[unit]` | `total += int(num_str)` | Verify test verifies time unit multipliers |
| **task_004** | `src/click/core.py` | `if other_value is not None and str(other_value) == str(expected_value):` | `if False:` | Verify test triggers conditional requirement logic |
| **task_005** | `src/click/core.py` | `if cmd_name in self._aliases:` | `if False:` | Verify test triggers alias resolution |

---

## 4. Empirical Validation Results

Below are the verified results from running `validate_tasks.py` across all 5 generated task packages:

```
================================================================
Harbor Validation Matrix & Mutation Testing Results
================================================================

[task_001: count_option_decorator]
  nop:      reward=0.0000 (reg=PASS, feat=0/5) [OK]
  oracle:   reward=1.0000 (reg=PASS, feat=5/5) [OK]
  mutation: reward=0.4000 (feat=2/5)           [KILLED]
  status:   PASSED ALL CHECKS

[task_002: json_help_output]
  nop:      reward=0.0000 (reg=PASS, feat=0/5) [OK]
  oracle:   reward=1.0000 (reg=PASS, feat=5/5) [OK]
  mutation: reward=0.2000 (feat=1/5)           [KILLED]
  status:   PASSED ALL CHECKS

[task_003: duration_param_type]
  nop:      reward=0.0000 (reg=PASS, feat=0/9) [OK]
  oracle:   reward=1.0000 (reg=PASS, feat=9/9) [OK]
  mutation: reward=0.3333 (feat=3/9)           [KILLED]
  status:   PASSED ALL CHECKS

[task_004: required_if_constraint]
  nop:      reward=0.0000 (reg=PASS, feat=0/6) [OK]
  oracle:   reward=1.0000 (reg=PASS, feat=6/6) [OK]
  mutation: reward=0.6667 (feat=4/6)           [KILLED]
  status:   PASSED ALL CHECKS

[task_005: command_aliases]
  nop:      reward=0.0000 (reg=PASS, feat=0/5) [OK]
  oracle:   reward=1.0000 (reg=PASS, feat=5/5) [OK]
  mutation: reward=0.6000 (feat=3/5)           [KILLED]
  status:   PASSED ALL CHECKS

================================================================
Overall Status: ALL 5 TASKS PASSED (all_passed = True)
================================================================
```

---

## 5. Docker & Harbor (`0.28.0`) Container Verification Results

All 5 task packages were built and executed inside isolated Docker containers (`python:3.11-slim`, Docker `29.10.1`) using **Harbor `0.28.0`**, with zero trial exceptions:

| Task ID | Task Name | `nop` Reward | `oracle` Reward | Exceptions | Output Directory |
|---|---|---|---|---|---|
| **task_001** | `count_option_decorator` | `0.0` | `1.0` | `0` | `validation/nop_001`, `validation/oracle_001` |
| **task_002** | `json_help_output` | `0.0` | `1.0` | `0` | `validation/nop_002`, `validation/oracle_002` |
| **task_003** | `duration_param_type` | `0.0` | `1.0` | `0` | `validation/nop_003`, `validation/oracle_003` |
| **task_004** | `required_if_constraint` | `0.0` | `1.0` | `0` | `validation/nop_004`, `validation/oracle_004` |
| **task_005** | `command_aliases` | `0.0` | `1.0` | `0` | `validation/nop_005`, `validation/oracle_005` |

---

## 6. Running Validation Locally & in Harbor

### Local Multi-Pass Validator
```bash
cd click-task-factory
python validate_tasks.py
```
This produces `validation/validation_report.json` with per-test details.

### Harbor Execution (Requires Python 3.12+ & Docker)
To evaluate tasks using the official Harbor CLI inside container environments:
```bash
# Nop evaluation (baseline check)
harbor run -p output/task_001 -a nop -k 1 -o validation/nop_001 --no-delete -y

# Oracle evaluation (reference check)
harbor run -p output/task_001 -a oracle -k 1 -o validation/oracle_001 --no-delete -y
```
