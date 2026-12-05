# Click Task Factory — Architecture & Technical Design

## 1. Executive Summary

Click Task Factory is an automated benchmarking task generation and evaluation pipeline designed for the **Innodata AI Hackathon (Track 1)**. It targets the widely used Python CLI library [`pallets/click`](https://github.com/pallets/click) (pinned to base commit `934813e4d421071a1b3db3973c02fe2721359a6e` / tag `8.1.8`), systematically producing realistic, Harbor-compliant (v0.25.x) benchmark packages for evaluating autonomous AI coding agents.

---

## 2. Pipeline Architecture

The factory implements a staged pipeline that analyzes the target codebase, synthesizes non-trivial features, builds reference patches and comprehensive test suites, and outputs structured evaluation packages validated through rigorous matrix and mutation testing.

```
+-------------------------------------------------------------------------------+
|                             Click Task Factory                                |
+-------------------------------------------------------------------------------+
                                        |
                   [1. Repository Analysis (analyzer.py)]
                   - AST parse source modules & decorators
                   - Verify baseline test suite (548 passed)
                   - Extract base commit and type hierarchies
                                        |
                                        v
                 [2. Feature Generation (feature_generator.py)]
                 - 5 realistic, idiomatic Click enhancements
                 - Formal markdown instruction specs
                 - Fail-to-pass test definitions
                                        |
                                        v
                [3. Reference Implementation (implementation.py)]
                - Exact AST/code patches for decorators, types, core
                - Follows Click's design patterns and naming conventions
                                        |
                                        v
                  [4. Patch Creation & Packaging (packager.py)]
                  - Git-based unified diff creation (patch_creator.py)
                  - Regression test partitioning (test_generator.py)
                  - Jinja2 template rendering (Dockerfile, task.toml, test.sh)
                                        |
                                        v
             [5. Verification Matrix & Mutation Testing (validate_tasks.py)]
             - Nop Evaluation: base repo + tests => Reward: 0.0, Reg: PASS
             - Oracle Evaluation: base repo + patch + tests => Reward: 1.0, Reg: PASS
             - Mutation Testing: introduce targeted bugs => Reward < 1.0 (KILLED)
```

---

## 3. Core Modules & Responsibilities

### `pipeline/analyzer.py`
- Inspects repository structure, identifies Python source files (`click/*.py`), and parses classes, methods, and decorators via AST.
- Runs Click's baseline test suite using `pytest` to establish the pass-to-pass regression baseline (548 existing tests).

### `pipeline/feature_generator.py`
- Defines the `FeatureSpec` data model: task ID, title, description, detailed prompt/instruction document, fail-to-pass test specifications, and module exports.
- Curates 5 distinct features spanning CLI decorators, types, options, command groups, and structured output formatting.

### `pipeline/implementation.py`
- Defines reference implementations for each feature.
- Implements code additions and modifications ensuring backward compatibility with existing Click APIs and zero regression failures.

### `pipeline/patch_creator.py`
- Operates inside an isolated working tree clone to apply reference changes and extract clean, unified diff patches (`git diff --cached`) compatible with `git apply`.

### `pipeline/test_generator.py`
- Generates `fail_to_pass.json` containing the list of new test IDs that fail before the patch and pass after.
- Generates `pass_to_pass.json` containing the full suite of existing tests that must continue passing without regression.

### `pipeline/packager.py`
- Assembles the complete Harbor task package directory structure according to Harbor benchmark specifications (v0.25.x).
- Uses Jinja2 templates (`templates/`) for reproducible container and task definitions.

### `validate_tasks.py`
- Standalone multi-pass test runner executing:
  1. **Nop Pass**: Verifies that new tests fail on untouched base commit while regressions pass.
  2. **Oracle Pass**: Verifies that reference solution achieves 1.0 reward and zero regressions.
  3. **Mutation Pass**: Injects syntactic/semantic faults into the patched code to ensure tests detect flawed implementations.

---

## 4. Harbor v0.25.x Specification Conformance

Each generated task package adheres strictly to the Harbor standard:

```
output/task_XXX/
├── task.toml                  # Metadata, resource limits, verifier/agent timeouts
├── instruction.md             # Natural language problem statement provided to the agent
├── environment/
│   └── Dockerfile             # Reproducible Docker container definition
├── solution/
│   ├── implementation.patch   # Golden reference unified diff patch
│   └── solve.sh               # Execution script applying reference patch
└── tests/
    ├── fail_to_pass.json      # Array of pytest test IDs for the new feature
    ├── pass_to_pass.json      # Array of pytest test IDs for existing regression tests
    ├── test_*.py              # Pytest test file containing fail_to_pass tests
    └── test.sh                # Verifier script computing reward [0.0 - 1.0] to /logs/verifier/reward.txt
```

---

## 5. Security & Isolation

- All pipeline operations run in isolated temporary working directories to prevent corruption of the base repository.
- Verification uses subprocessing with explicit environment sandboxing (`PYTHONPATH=src`), preventing cross-contamination between test passes.
- Docker containers build from pinned base images (`python:3.11-slim`) with shallow git checkouts at the designated commit.
