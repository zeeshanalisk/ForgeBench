import click
import pytest
from click.testing import CliRunner
from click.contrib.aliases import AliasedGroup


def _command():
    @click.command()
    def deploy():
        click.echo("deployed")
    return deploy


def test_alias_dispatches_to_same_command():
    command = _command()
    group = AliasedGroup("root", commands={"deploy": command}, aliases={"deploy": ["d", "ship"]})
    runner = CliRunner()
    canonical = runner.invoke(group, ["deploy"])
    alias = runner.invoke(group, ["ship"])
    assert canonical.exit_code == alias.exit_code == 0
    assert canonical.output == alias.output == "deployed\n"


def test_aliases_do_not_duplicate_help_entries():
    group = AliasedGroup("root", commands={"deploy": _command()}, aliases={"deploy": ["d", "ship"]})
    result = CliRunner().invoke(group, ["--help"])
    assert result.exit_code == 0
    assert result.output.count("deploy") == 1
    assert "ship" not in result.output


def test_alias_collision_is_rejected():
    with pytest.raises(ValueError, match="collides"):
        AliasedGroup("root", commands={"deploy": _command(), "ship": _command()}, aliases={"deploy": ["ship"]})


def test_duplicate_alias_is_rejected():
    with pytest.raises(ValueError, match="assigned more than once"):
        AliasedGroup("root", commands={"deploy": _command(), "remove": _command()}, aliases={"deploy": ["x"], "remove": ["x"]})


def test_unknown_command_keeps_click_error_behavior():
    group = AliasedGroup("root", commands={"deploy": _command()}, aliases={"deploy": ["d"]})
    result = CliRunner().invoke(group, ["missing"])
    assert result.exit_code == 2
    assert "No such command" in result.output
