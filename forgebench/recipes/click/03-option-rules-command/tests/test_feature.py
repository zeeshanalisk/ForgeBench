import click
import pytest
from click.testing import CliRunner
from click.contrib.options import OptionRulesCommand


def _cli():
    @click.command(cls=OptionRulesCommand, mutually_exclusive=[("json", "yaml")], required_one_of=[("user", "token")])
    @click.option("--json", is_flag=True)
    @click.option("--yaml", is_flag=True)
    @click.option("--user")
    @click.option("--token")
    def cli(json, yaml, user, token):
        click.echo("ok")
    return cli


def test_mutually_exclusive_options_reject_both_orders():
    runner = CliRunner()
    for args in (["--json", "--yaml", "--user", "a"], ["--yaml", "--json", "--user", "a"]):
        result = runner.invoke(_cli(), args)
        assert result.exit_code == 2
        assert "mutually exclusive" in result.output


def test_required_one_of_accepts_either_option():
    runner = CliRunner()
    assert runner.invoke(_cli(), ["--json", "--user", "a"]).exit_code == 0
    assert runner.invoke(_cli(), ["--yaml", "--token", "t"]).exit_code == 0


def test_required_one_of_rejects_missing_group():
    result = CliRunner().invoke(_cli(), [])
    assert result.exit_code == 2
    assert "at least one" in result.output


def test_zero_counts_as_a_supplied_value():
    @click.command(cls=OptionRulesCommand, required_one_of=[("count", "name")])
    @click.option("--count", type=int)
    @click.option("--name")
    def cli(count, name):
        click.echo(str(count))
    result = CliRunner().invoke(cli, ["--count", "0"])
    assert result.exit_code == 0
    assert result.output.strip() == "0"


def test_unknown_rule_parameter_is_rejected():
    with pytest.raises(ValueError, match="unknown parameter"):
        @click.command(cls=OptionRulesCommand, mutually_exclusive=[("alpha", "beta")])
        @click.option("--alpha")
        def cli(alpha):
            pass
