"""Tests for required_if option constraint."""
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
