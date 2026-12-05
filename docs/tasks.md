# Task Catalog & Benchmark Specifications

Click Task Factory generates 5 realistic feature-development tasks for the `pallets/click` repository (Base Commit: `934813e4d421071a1b3db3973c02fe2721359a6e` / tag `8.1.8`).

---

## Task Summary Table

| Task ID | Task Name | Category | Difficulty | Target Files | New Tests (F2P) | Baseline Tests (P2P) |
|---|---|---|---|---|---|---|
| **task_001** | `@click.count_option` Convenience Decorator | Decorators / Options | Medium | `src/click/decorators.py`<br>`src/click/__init__.py` | 5 | 548 |
| **task_002** | JSON-Formatted Help Output (`--help-json`) | Output Formatting / Options | Medium | `src/click/decorators.py`<br>`src/click/__init__.py` | 5 | 548 |
| **task_003** | `DurationParamType` for Human-Readable Durations | Types / Parsing | Medium | `src/click/types.py`<br>`src/click/__init__.py` | 9 | 548 |
| **task_004** | `required_if` Conditional Option Constraint | Core / Parsing Logic | Hard | `src/click/core.py` | 6 | 548 |
| **task_005** | Command Aliases Support for Click Groups | Core / Routing | Medium | `src/click/core.py` | 5 | 548 |

---

## Detailed Task Breakdown

### Task 001: `@click.count_option` Convenience Decorator
- **Objective:** Add a new convenience decorator `@click.count_option()` simplifying the creation of counting options (e.g. `-v`, `-vvv`, `--verbose`) without manually configuring `count=True` and `default=0`.
- **Target Files:**
  - `src/click/decorators.py`
  - `src/click/__init__.py`
- **Key Features:**
  - Configurable `param_name` (default `"verbose"`), `short` (default `"-v"`), `long` (default `"--{param_name}"`), and `help`.
  - Exported at top-level `click.count_option`.
- **Fail-to-Pass Tests (5):**
  - `tests/test_count_option.py::test_count_option_default`
  - `tests/test_count_option.py::test_count_option_custom_name`
  - `tests/test_count_option.py::test_count_option_custom_help`
  - `tests/test_count_option.py::test_count_option_with_other_options`
  - `tests/test_count_option.py::test_count_option_zero_default`

---

### Task 002: JSON-Formatted Help Output (`--help-json`)
- **Objective:** Enable CLI commands and groups to emit their help text as structured JSON for consumption by IDEs, automated documentation tools, and programmatic consumers.
- **Target Files:**
  - `src/click/decorators.py`
  - `src/click/__init__.py`
- **Key Features:**
  - Subclasses `Option` into eager `_HelpJsonOption` that outputs structured JSON schema (`name`, `help`, `params` array with `name`, `type`, `required`, `default`, `help`, and `subcommands` array).
  - Handles Click parameter type name normalization (mapping `"text"` to `"STRING"`, etc.).
  - Preserves standard `--help` plain text formatting without interference.
- **Fail-to-Pass Tests (5):**
  - `tests/test_help_json.py::test_help_json_basic`
  - `tests/test_help_json.py::test_help_json_does_not_interfere_with_help`
  - `tests/test_help_json.py::test_help_json_with_group`
  - `tests/test_help_json.py::test_help_json_required_param`
  - `tests/test_help_json.py::test_help_json_valid_json`

---

### Task 003: `DurationParamType` for Human-Readable Durations
- **Objective:** Implement a specialized `ParamType` that converts strings like `"30s"`, `"5m"`, `"2h"`, `"1d"`, `"1h30m"`, `"1d12h30m15s"`, or raw integer seconds into total seconds (`int`).
- **Target Files:**
  - `src/click/types.py`
  - `src/click/__init__.py`
- **Key Features:**
  - Single and composite unit regex parsing with unit scaling (`s: 1`, `m: 60`, `h: 3600`, `d: 86400`).
  - Strict validation raising `click.BadParameter` on malformed or unrecognized formats.
  - Exported as `Duration` and uppercase alias `DURATION`.
- **Fail-to-Pass Tests (9):**
  - `tests/test_duration_type.py::test_duration_single_units`
  - `tests/test_duration_type.py::test_duration_composite`
  - `tests/test_duration_type.py::test_duration_plain_integer`
  - `tests/test_duration_type.py::test_duration_invalid_format`
  - `tests/test_duration_type.py::test_duration_empty_string`
  - `tests/test_duration_type.py::test_duration_in_command`
  - `tests/test_duration_type.py::test_duration_type_name`
  - `tests/test_duration_type.py::test_duration_zero`
  - `tests/test_duration_type.py::test_duration_large_value`

---

### Task 004: `required_if` Conditional Option Constraint
- **Objective:** Support conditional validation where an option becomes mandatory if and only if another option holds a specific value (e.g. `--format` is required only if `--output` is `'file'`).
- **Target Files:**
  - `src/click/core.py`
- **Key Features:**
  - `Option.__init__` accepts `required_if=(other_param, expected_val)` without polluting parent `Parameter` keyword arguments.
  - Overrides `Option.handle_parse_result` to inspect sibling parameters and default values from context.
  - Raises standard `click.UsageError` with descriptive message when the condition triggers but the option is absent.
- **Fail-to-Pass Tests (6):**
  - `tests/test_required_if.py::test_required_if_satisfied`
  - `tests/test_required_if.py::test_required_if_not_triggered`
  - `tests/test_required_if.py::test_required_if_violated`
  - `tests/test_required_if.py::test_required_if_default_not_triggered`
  - `tests/test_required_if.py::test_required_if_triggered_by_explicit_value`
  - `tests/test_required_if.py::test_required_if_with_provided_value`

---

### Task 005: Command Aliases Support for Click Groups
- **Objective:** Allow commands within a `click.Group` to be registered with multiple alternative invocation names (e.g. `rm` and `remove` invoking the same command callback).
- **Target Files:**
  - `src/click/core.py`
- **Key Features:**
  - `Group.add_command(cmd, name=None, aliases=[...])` records aliases in internal lookup table `_aliases`.
  - `Group.get_command(ctx, cmd_name)` resolves alias names to their canonical command objects.
  - `Group.list_commands(ctx)` preserves canonical command listing without duplicate clutter.
- **Fail-to-Pass Tests (5):**
  - `tests/test_command_aliases.py::test_alias_invokes_command`
  - `tests/test_command_aliases.py::test_multiple_aliases`
  - `tests/test_command_aliases.py::test_primary_name_still_works`
  - `tests/test_command_aliases.py::test_alias_does_not_duplicate_in_list`
  - `tests/test_command_aliases.py::test_alias_with_arguments`
