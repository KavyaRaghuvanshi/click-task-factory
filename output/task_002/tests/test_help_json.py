"""Tests for JSON-formatted help output."""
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
