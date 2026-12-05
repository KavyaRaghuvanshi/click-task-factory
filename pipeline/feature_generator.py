"""
Feature Generator — defines the 5 distinct feature-development tasks.

Each feature specification includes:
- Feature name and description
- Detailed requirements (prompt)
- Reference implementation (code changes)
- Test specifications (fail_to_pass tests)
- Files to modify / create
"""

import typing as t
from dataclasses import dataclass, field


@dataclass
class FeatureSpec:
    """Complete specification for a feature-development task."""
    task_id: str
    name: str
    title: str
    description: str
    prompt: str
    files_to_create: t.Dict[str, str] = field(default_factory=dict)
    files_to_modify: t.Dict[str, t.List[t.Tuple[str, str]]] = field(default_factory=dict)
    test_code: str = ""
    test_file_name: str = ""
    init_additions: t.List[str] = field(default_factory=list)


def get_all_features() -> t.List[FeatureSpec]:
    """Return all 5 feature specifications."""
    return [
        _feature_1_count_option(),
        _feature_2_json_help(),
        _feature_3_duration_type(),
        _feature_4_required_if(),
        _feature_5_command_aliases(),
    ]


def _feature_1_count_option() -> FeatureSpec:
    """Feature 1: @click.count_option decorator for verbosity-style counting."""
    return FeatureSpec(
        task_id="task_001",
        name="count_option_decorator",
        title="Add @click.count_option convenience decorator",
        description=(
            "Add a new convenience decorator `@click.count_option` that creates "
            "a counting option (like --verbose/-v) with a single call. It should "
            "support custom parameter name, short flag, help text, and expose the "
            "count value. This simplifies the common pattern of creating counting "
            "options without manually specifying count=True and default=0."
        ),
        prompt="""# Feature: `@click.count_option` Convenience Decorator

## Overview
Add a new convenience decorator `@click.count_option()` to Click that simplifies
the creation of counting options (e.g., verbosity flags like `-v`, `-vvv`).

## Requirements

1. **New decorator `count_option()`** in `click/decorators.py`:
   - Should accept `param_name` (default: `"verbose"`), which becomes the callback
     parameter name
   - Should accept `short` (default: `"-v"`), the short flag
   - Should accept `long` (default: auto-generated as `"--{param_name}"`), the long flag
   - Should accept `help` (default: `"Increase verbosity."`)
   - The option must use `count=True` and `default=0`
   - Must return a standard Click option decorator

2. **Export** `count_option` from `click/__init__.py`

3. **Behavior**:
   - `mycli -v` → count = 1
   - `mycli -vvv` → count = 3
   - `mycli --verbose --verbose` → count = 2
   - `mycli` (no flag) → count = 0
   - Custom names: `@click.count_option("debug", "-d")` should use `--debug`/`-d`

## Constraints
- Must not break any existing Click functionality
- Must follow Click's existing code style and patterns
- Must be compatible with Click's existing option system
""",
        test_code='''"""Tests for the count_option convenience decorator."""
import click
from click.testing import CliRunner


def test_count_option_default():
    """count_option with defaults creates a -v/--verbose counter."""
    @click.command()
    @click.count_option()
    def cli(verbose):
        click.echo(f"verbosity={verbose}")

    runner = CliRunner()

    result = runner.invoke(cli, [])
    assert result.exit_code == 0
    assert "verbosity=0" in result.output

    result = runner.invoke(cli, ["-v"])
    assert result.exit_code == 0
    assert "verbosity=1" in result.output

    result = runner.invoke(cli, ["-vvv"])
    assert result.exit_code == 0
    assert "verbosity=3" in result.output

    result = runner.invoke(cli, ["--verbose", "--verbose"])
    assert result.exit_code == 0
    assert "verbosity=2" in result.output


def test_count_option_custom_name():
    """count_option with custom param_name and short flag."""
    @click.command()
    @click.count_option("debug", "-d")
    def cli(debug):
        click.echo(f"debug={debug}")

    runner = CliRunner()

    result = runner.invoke(cli, ["-d"])
    assert result.exit_code == 0
    assert "debug=1" in result.output

    result = runner.invoke(cli, ["-ddd"])
    assert result.exit_code == 0
    assert "debug=3" in result.output

    result = runner.invoke(cli, ["--debug"])
    assert result.exit_code == 0
    assert "debug=1" in result.output


def test_count_option_custom_help():
    """count_option should support custom help text."""
    @click.command()
    @click.count_option("verbose", "-v", help="Set verbosity level.")
    def cli(verbose):
        click.echo(f"v={verbose}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Set verbosity level." in result.output


def test_count_option_with_other_options():
    """count_option should work alongside other options."""
    @click.command()
    @click.count_option()
    @click.option("--name", default="world")
    def cli(verbose, name):
        click.echo(f"v={verbose} name={name}")

    runner = CliRunner()
    result = runner.invoke(cli, ["-vv", "--name", "click"])
    assert result.exit_code == 0
    assert "v=2" in result.output
    assert "name=click" in result.output


def test_count_option_zero_default():
    """count_option should default to 0 when not provided."""
    @click.command()
    @click.count_option("level", "-l")
    def cli(level):
        click.echo(f"level={level}")

    runner = CliRunner()
    result = runner.invoke(cli, [])
    assert result.exit_code == 0
    assert "level=0" in result.output
''',
        test_file_name="test_count_option.py",
        init_additions=["from .decorators import count_option as count_option"],
    )


def _feature_2_json_help() -> FeatureSpec:
    """Feature 2: JSON-formatted help output."""
    return FeatureSpec(
        task_id="task_002",
        name="json_help_output",
        title="Add JSON-formatted help output support",
        description=(
            "Add the ability for Click commands to output their help text as "
            "structured JSON when invoked with --help-json. This enables programmatic "
            "consumption of CLI help information by tools, documentation generators, "
            "and IDE integrations."
        ),
        prompt="""# Feature: JSON-Formatted Help Output

## Overview
Add a `--help-json` option to Click commands that outputs the command's help
information as structured JSON instead of plain text.

## Requirements

1. **New decorator `help_json_option()`** in `click/decorators.py`:
   - Adds a `--help-json` flag to any command
   - When invoked, prints JSON to stdout and exits with code 0
   - The JSON must include: `name`, `help` (description), `params` (list of
     parameters with their `name`, `type`, `required`, `default`, `help` fields),
     and `subcommands` (list of subcommand names, if the command is a Group)

2. **Export** `help_json_option` from `click/__init__.py`

3. **JSON Structure**:
   ```json
   {
     "name": "mycli",
     "help": "My CLI tool description.",
     "params": [
       {
         "name": "name",
         "type": "STRING",
         "required": false,
         "default": "world",
         "help": "Your name."
       }
     ],
     "subcommands": []
   }
   ```

## Constraints
- Must not interfere with the existing --help flag
- JSON output must be valid, parseable JSON
- Must work with both commands and groups
""",
        test_code='''"""Tests for JSON-formatted help output."""
import json
import click
from click.testing import CliRunner


def test_help_json_basic():
    """--help-json outputs valid JSON with command info."""
    @click.command()
    @click.help_json_option()
    @click.option("--name", default="world", help="Your name.")
    def cli(name):
        """A simple greeting CLI."""
        click.echo(f"Hello {name}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--help-json"])
    assert result.exit_code == 0

    data = json.loads(result.output)
    assert data["name"] == "cli"
    assert "simple greeting" in data["help"]
    assert isinstance(data["params"], list)

    # Find the --name param
    name_param = None
    for p in data["params"]:
        if p["name"] == "name":
            name_param = p
            break
    assert name_param is not None
    assert name_param["type"] == "STRING"
    assert name_param["default"] == "world"


def test_help_json_does_not_interfere_with_help():
    """--help still works normally when help_json_option is added."""
    @click.command()
    @click.help_json_option()
    def cli():
        """Test command."""
        pass

    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "Test command." in result.output
    # Should NOT be JSON
    try:
        json.loads(result.output)
        assert False, "Help output should not be JSON"
    except json.JSONDecodeError:
        pass


def test_help_json_with_group():
    """--help-json on a group includes subcommand names."""
    @click.group()
    @click.help_json_option()
    def cli():
        """My CLI group."""
        pass

    @cli.command()
    def sub1():
        """Subcommand one."""
        pass

    @cli.command()
    def sub2():
        """Subcommand two."""
        pass

    runner = CliRunner()
    result = runner.invoke(cli, ["--help-json"])
    assert result.exit_code == 0

    data = json.loads(result.output)
    assert "sub1" in data["subcommands"]
    assert "sub2" in data["subcommands"]


def test_help_json_required_param():
    """--help-json correctly reports required parameters."""
    @click.command()
    @click.help_json_option()
    @click.option("--output", required=True, help="Output path.")
    def cli(output):
        """Writes output."""
        pass

    runner = CliRunner()
    result = runner.invoke(cli, ["--help-json"])
    assert result.exit_code == 0

    data = json.loads(result.output)
    output_param = None
    for p in data["params"]:
        if p["name"] == "output":
            output_param = p
            break
    assert output_param is not None
    assert output_param["required"] is True


def test_help_json_valid_json():
    """The output must be valid parseable JSON."""
    @click.command()
    @click.help_json_option()
    @click.option("--count", type=int, default=1)
    @click.argument("filename")
    def cli(count, filename):
        """Process a file."""
        pass

    runner = CliRunner()
    result = runner.invoke(cli, ["--help-json"])
    assert result.exit_code == 0
    # Must not raise
    data = json.loads(result.output)
    assert "name" in data
    assert "params" in data
''',
        test_file_name="test_help_json.py",
        init_additions=["from .decorators import help_json_option as help_json_option"],
    )


def _feature_3_duration_type() -> FeatureSpec:
    """Feature 3: DurationParamType for parsing human-readable durations."""
    return FeatureSpec(
        task_id="task_003",
        name="duration_param_type",
        title="Add DurationParamType for human-readable durations",
        description=(
            "Add a new parameter type `Duration` that parses human-readable "
            "duration strings like '2h30m', '1d12h', '45s' into total seconds "
            "as an integer. This is useful for timeout, interval, and TTL options."
        ),
        prompt="""# Feature: `Duration` Parameter Type

## Overview
Add a new `DurationParamType` (exposed as `click.Duration` and `click.DURATION`)
that parses human-readable duration strings into total seconds.

## Requirements

1. **New class `DurationParamType`** in `click/types.py`:
   - `name = "DURATION"`
   - Parses strings with optional unit suffixes: `d` (days=86400s), `h` (hours=3600s),
     `m` (minutes=60s), `s` (seconds=1)
   - Multiple units can be combined: `"1h30m"` → 5400
   - Plain integers are treated as seconds: `"120"` → 120
   - Invalid formats should raise `click.BadParameter`
   - The converted value is always an `int` (total seconds)

2. **Convenience instances**: `Duration = DurationParamType()` and `DURATION = Duration`

3. **Export** `Duration` and `DURATION` from `click/__init__.py`

4. **Supported formats**:
   - `"30s"` → 30
   - `"5m"` → 300
   - `"2h"` → 7200
   - `"1d"` → 86400
   - `"1h30m"` → 5400
   - `"1d12h30m15s"` → 131415
   - `"120"` → 120 (plain integer = seconds)

## Constraints
- Must follow Click's ParamType interface
- Must produce clear error messages for invalid input
- Must work with @click.option and @click.argument
""",
        test_code='''"""Tests for DurationParamType."""
import click
from click.testing import CliRunner


def test_duration_seconds():
    """Duration type parses seconds."""
    @click.command()
    @click.option("--timeout", type=click.Duration)
    def cli(timeout):
        click.echo(f"timeout={timeout}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--timeout", "30s"])
    assert result.exit_code == 0
    assert "timeout=30" in result.output


def test_duration_minutes():
    """Duration type parses minutes."""
    @click.command()
    @click.option("--wait", type=click.DURATION)
    def cli(wait):
        click.echo(f"wait={wait}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--wait", "5m"])
    assert result.exit_code == 0
    assert "wait=300" in result.output


def test_duration_hours():
    """Duration type parses hours."""
    @click.command()
    @click.option("--ttl", type=click.Duration)
    def cli(ttl):
        click.echo(f"ttl={ttl}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--ttl", "2h"])
    assert result.exit_code == 0
    assert "ttl=7200" in result.output


def test_duration_days():
    """Duration type parses days."""
    @click.command()
    @click.option("--expire", type=click.Duration)
    def cli(expire):
        click.echo(f"expire={expire}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--expire", "1d"])
    assert result.exit_code == 0
    assert "expire=86400" in result.output


def test_duration_combined():
    """Duration type parses combined units like 1h30m."""
    @click.command()
    @click.option("--duration", type=click.Duration)
    def cli(duration):
        click.echo(f"duration={duration}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--duration", "1h30m"])
    assert result.exit_code == 0
    assert "duration=5400" in result.output


def test_duration_full_combined():
    """Duration type parses full combined format 1d12h30m15s."""
    @click.command()
    @click.option("--d", "dur", type=click.Duration)
    def cli(dur):
        click.echo(f"dur={dur}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--d", "1d12h30m15s"])
    assert result.exit_code == 0
    assert "dur=131415" in result.output


def test_duration_plain_integer():
    """Plain integer is treated as seconds."""
    @click.command()
    @click.option("--timeout", type=click.Duration)
    def cli(timeout):
        click.echo(f"timeout={timeout}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--timeout", "120"])
    assert result.exit_code == 0
    assert "timeout=120" in result.output


def test_duration_invalid():
    """Invalid duration string produces an error."""
    @click.command()
    @click.option("--timeout", type=click.Duration)
    def cli(timeout):
        click.echo(f"timeout={timeout}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--timeout", "abc"])
    assert result.exit_code != 0
    assert "Invalid" in result.output or "invalid" in result.output


def test_duration_as_argument():
    """Duration works as a click.argument too."""
    @click.command()
    @click.argument("interval", type=click.Duration)
    def cli(interval):
        click.echo(f"interval={interval}")

    runner = CliRunner()
    result = runner.invoke(cli, ["10m"])
    assert result.exit_code == 0
    assert "interval=600" in result.output
''',
        test_file_name="test_duration_type.py",
        init_additions=[
            "from .types import Duration as Duration",
            "from .types import DURATION as DURATION",
        ],
    )


def _feature_4_required_if() -> FeatureSpec:
    """Feature 4: required_if option constraint."""
    return FeatureSpec(
        task_id="task_004",
        name="required_if_constraint",
        title="Add required_if option constraint",
        description=(
            "Add a `required_if` parameter to `@click.option` that makes an option "
            "required only when another specified option has a certain value. This "
            "enables conditional validation logic like: --format is required only "
            "when --output is 'file'."
        ),
        prompt="""# Feature: `required_if` Option Constraint

## Overview
Add support for conditional requirement constraints on Click options. An option
can be marked as required only when another option has a specific value.

## Requirements

1. **New `required_if` parameter** on `click.Option.__init__`:
   - Accepts a tuple of `(other_option_name, expected_value)`
   - When the other option equals the expected value, this option becomes required
   - When the other option has any other value, this option remains optional

2. **Validation**: The check runs during `Option.resolve_envvar_value` or via
   a callback/post-processing hook after all params are resolved.

3. **Implementation approach**: Override `Option.handle_parse_result` to check
   sibling option values via the context.

4. **Error message**: When the constraint is violated, raise `click.UsageError`
   with a clear message like:
   `"Error: --format is required when --output is 'file'."`

5. **Decorator support**: `@click.option("--format", required_if=("output", "file"))`

## Examples
```python
@click.command()
@click.option("--output", type=click.Choice(["stdout", "file"]), default="stdout")
@click.option("--format", required_if=("output", "file"))
def cli(output, format):
    ...
```
- `mycli --output stdout` → OK (--format not required)
- `mycli --output file --format csv` → OK
- `mycli --output file` → Error: --format is required when --output is 'file'.

## Constraints
- Must work with Click's existing option system
- Must not break any existing option behavior
- Must produce clear, helpful error messages
""",
        test_code='''"""Tests for required_if option constraint."""
import click
from click.testing import CliRunner


def test_required_if_satisfied():
    """Option is provided when condition is met — should pass."""
    @click.command()
    @click.option("--output", type=click.Choice(["stdout", "file"]), default="stdout")
    @click.option("--format", required_if=("output", "file"))
    def cli(output, format):
        click.echo(f"output={output} format={format}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--output", "file", "--format", "csv"])
    assert result.exit_code == 0
    assert "output=file" in result.output
    assert "format=csv" in result.output


def test_required_if_not_triggered():
    """When condition option has different value, constrained option is optional."""
    @click.command()
    @click.option("--output", type=click.Choice(["stdout", "file"]), default="stdout")
    @click.option("--format", required_if=("output", "file"))
    def cli(output, format):
        click.echo(f"output={output} format={format}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--output", "stdout"])
    assert result.exit_code == 0
    assert "output=stdout" in result.output


def test_required_if_violated():
    """When condition is met but option missing, should produce an error."""
    @click.command()
    @click.option("--output", type=click.Choice(["stdout", "file"]), default="stdout")
    @click.option("--format", required_if=("output", "file"))
    def cli(output, format):
        click.echo(f"output={output} format={format}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--output", "file"])
    assert result.exit_code != 0
    assert "required" in result.output.lower() or "required" in (result.output + str(result.exception)).lower()


def test_required_if_default_not_triggered():
    """With default value not matching, option stays optional."""
    @click.command()
    @click.option("--mode", default="fast")
    @click.option("--config", required_if=("mode", "custom"))
    def cli(mode, config):
        click.echo(f"mode={mode} config={config}")

    runner = CliRunner()
    result = runner.invoke(cli, [])
    assert result.exit_code == 0
    assert "mode=fast" in result.output


def test_required_if_triggered_by_explicit_value():
    """required_if triggers when the condition option is explicitly set."""
    @click.command()
    @click.option("--mode", default="fast")
    @click.option("--config", required_if=("mode", "custom"))
    def cli(mode, config):
        click.echo(f"mode={mode} config={config}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--mode", "custom"])
    assert result.exit_code != 0


def test_required_if_with_provided_value():
    """required_if constraint satisfied when both options provided."""
    @click.command()
    @click.option("--mode", default="fast")
    @click.option("--config", required_if=("mode", "custom"))
    def cli(mode, config):
        click.echo(f"mode={mode} config={config}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--mode", "custom", "--config", "myconfig.yaml"])
    assert result.exit_code == 0
    assert "config=myconfig.yaml" in result.output
''',
        test_file_name="test_required_if.py",
        init_additions=[],  # No new exports needed — extends existing Option class
    )


def _feature_5_command_aliases() -> FeatureSpec:
    """Feature 5: Command aliases support for Click Groups."""
    return FeatureSpec(
        task_id="task_005",
        name="command_aliases",
        title="Add command aliases support for Click Groups",
        description=(
            "Add support for command aliases in Click. Commands can declare an "
            "`aliases` list (e.g. `@cli.command(aliases=['co', 'chk'])`), and "
            "parent Groups resolve any registered alias to the target command "
            "while displaying aliases in help output."
        ),
        prompt="""# Feature: Command Aliases for Click Groups

## Overview
Add first-class support for command aliases in Click so that a command can
be invoked by its primary name or any of its registered aliases.

## Requirements

1. **New `aliases` parameter on `click.Command.__init__`** in `click/core.py`:
   - Accepts `aliases: Optional[Sequence[str]] = None`
   - Stores `self.aliases: List[str] = list(aliases) if aliases else []`
   - Works with `@cli.command(aliases=["co", "chk"])` and `@cli.group(aliases=[...])`

2. **Alias resolution in `click.Group`**:
   - `Group.add_command(cmd, name=None)` registers all `cmd.aliases` in an
     internal mapping pointing to the primary command name.
   - `Group.get_command(ctx, cmd_name)` resolves both primary command names
     and registered aliases.
   - `Group.list_commands(ctx)` continues to return only primary command names
     (sorted), avoiding duplicate entries.

3. **Help output in `Group.format_commands`**:
   - Commands that have aliases should display them in the group help listing,
     e.g., `checkout (co, chk)`.

4. **Behavior**:
   - Invoking `mycli co` executes `checkout` with the exact same options/arguments.
   - `ctx.info_name` or help output still works cleanly.
   - Commands without aliases behave identically to before.

## Constraints
- Must be backward-compatible with all existing `Command` and `Group` behavior
- Must not break `list_commands()` or `to_info_dict()`
""",
        test_code='''"""Tests for command aliases support in Click Groups."""
import click
from click.testing import CliRunner


def test_command_alias_invocation():
    """A command can be invoked via its registered aliases."""
    @click.group()
    def cli():
        pass

    @cli.command(aliases=["co", "chk"])
    @click.argument("branch")
    def checkout(branch):
        """Switch branches."""
        click.echo(f"checked out {branch}")

    runner = CliRunner()

    res1 = runner.invoke(cli, ["checkout", "main"])
    assert res1.exit_code == 0
    assert "checked out main" in res1.output

    res2 = runner.invoke(cli, ["co", "dev"])
    assert res2.exit_code == 0
    assert "checked out dev" in res2.output

    res3 = runner.invoke(cli, ["chk", "feature"])
    assert res3.exit_code == 0
    assert "checked out feature" in res3.output


def test_command_alias_unknown():
    """Unknown alias still fails with NoSuchCommand / UsageError."""
    @click.group()
    def cli():
        pass

    @cli.command(aliases=["ls"])
    def list_items():
        click.echo("items")

    runner = CliRunner()
    result = runner.invoke(cli, ["unknown"])
    assert result.exit_code != 0


def test_command_alias_help_display():
    """Group help output displays registered aliases."""
    @click.group()
    def cli():
        pass

    @cli.command(aliases=["co", "chk"])
    def checkout():
        """Switch branches."""
        pass

    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "checkout" in result.output
    assert "co" in result.output
    assert "chk" in result.output


def test_command_alias_list_commands_no_duplicates():
    """list_commands returns only primary command names."""
    @click.group()
    def cli():
        pass

    @cli.command(aliases=["a1", "a2"])
    def alpha():
        pass

    with click.Context(cli) as ctx:
        cmds = cli.list_commands(ctx)
        assert cmds == ["alpha"]


def test_group_alias_nested():
    """Nested subgroups can also have aliases."""
    @click.group()
    def cli():
        pass

    @cli.group(aliases=["d"])
    def database():
        pass

    @database.command(aliases=["mig"])
    def migrate():
        click.echo("migrated")

    runner = CliRunner()
    result = runner.invoke(cli, ["d", "mig"])
    assert result.exit_code == 0
    assert "migrated" in result.output
''',
        test_file_name="test_command_aliases.py",
        init_additions=[],
    )
