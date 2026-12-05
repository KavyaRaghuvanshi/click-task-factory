"""Tests for the count_option convenience decorator."""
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
