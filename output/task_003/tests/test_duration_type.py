"""Tests for DurationParamType."""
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
