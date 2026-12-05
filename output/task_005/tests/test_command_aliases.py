"""Tests for command aliases support in Click Groups."""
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
