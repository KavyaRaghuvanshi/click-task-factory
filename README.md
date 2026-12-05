# Click Task Factory — Innodata AI Hackathon (Track 1)

An automated pipeline that generates realistic feature-development task packages
for evaluating AI coding systems, targeting the **pallets/click** repository.

## Quick Start

```bash
# 1. Clone this project
cd click-task-factory

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the pipeline (generates 5 task packages)
python run_pipeline.py --repo ../click --commit 8.1.8

# 4. Run local validation matrix & mutation testing
python validate_tasks.py

# 5. Validate with Harbor in Docker (requires Docker & Harbor CLI on Python 3.12+)
harbor run -p output/task_001 -a nop -k 1 -o validation/nop_001 --no-delete -y
harbor run -p output/task_001 -a oracle -k 1 -o validation/oracle_001 --no-delete -y
```

## Project Structure

```
click-task-factory/
├── run_pipeline.py              # Main entry point
├── validate_tasks.py            # Local validation matrix & mutation testing runner
├── pipeline/
│   ├── __init__.py
│   ├── analyzer.py              # Repository analysis
│   ├── feature_generator.py     # Feature idea generation
│   ├── implementation.py        # Reference implementation builder
│   ├── test_generator.py        # Test suite generator
│   ├── patch_creator.py         # Unified diff patch creator
│   └── packager.py              # Harbor-compliant package assembler
├── templates/
│   ├── Dockerfile.j2            # Dockerfile template
│   ├── task_toml.j2             # task.toml template
│   ├── prompt.j2                # instruction.md template
│   └── test_sh.j2               # tests/test.sh verifier template
├── output/                      # Generated task packages (task_001 .. task_005)
├── validation/                  # Local & Harbor Docker validation results
├── docs/
│   ├── architecture.md          # System architecture & Harbor v0.25+ spec
│   ├── tasks.md                 # Task catalog & test specifications
│   └── validation.md            # Validation matrix, mutation & Harbor results
└── requirements.txt
```

## Architecture

The pipeline follows a staged approach:
1. **Analyze** the repository structure at the base commit
2. **Generate** novel feature ideas based on the codebase analysis
3. **Implement** reference solutions as code patches
4. **Test** — create fail-to-pass and pass-to-pass test sets
5. **Package** into Harbor-compliant task directories
6. **Validate** using Harbor's nop/oracle checks

## Repository

- **Target:** `pallets/click` (Python CLI toolkit)
- **Base Commit:** `d4ecb8a89a52ad3faacf3f1c65065d08c1d11c14` (tag 8.1.8)
- **Test Runner:** pytest
- **License:** BSD-3-Clause

## Team

- Innodata AI Hackathon 2026, Track 1
