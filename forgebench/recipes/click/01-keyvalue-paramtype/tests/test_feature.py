import click
import pytest
from click.testing import CliRunner
from click.contrib.types import KeyValueType


def test_first_equals_is_the_only_split():
    assert KeyValueType().convert("TOKEN=a=b=c", None, None) == ("TOKEN", "a=b=c")


def test_value_uses_click_type_conversion():
    assert KeyValueType(click.INT).convert("RETRIES=7", None, None) == ("RETRIES", 7)


def test_lowercase_keys_is_opt_in():
    assert KeyValueType(lowercase_keys=True).convert("ApiKey=secret", None, None) == ("apikey", "secret")
    assert KeyValueType().convert("ApiKey=secret", None, None) == ("ApiKey", "secret")


def test_empty_value_policy():
    assert KeyValueType().convert("EMPTY=", None, None) == ("EMPTY", "")
    with pytest.raises(click.BadParameter):
        KeyValueType(allow_empty_value=False).convert("EMPTY=", None, None)


def test_key_and_delimiter_are_validated():
    with pytest.raises(click.BadParameter):
        KeyValueType().convert("missing-delimiter", None, None)
    with pytest.raises(click.BadParameter):
        KeyValueType().convert("bad key=value", None, None)


def test_type_works_as_a_real_click_option():
    @click.command()
    @click.option("--define", multiple=True, type=KeyValueType(click.INT))
    def cli(define):
        click.echo(repr(define))
    result = CliRunner().invoke(cli, ["--define", "PORT=8080", "--define", "WORKERS=4"])
    assert result.exit_code == 0, result.output
    assert "('PORT', 8080)" in result.output
    assert "('WORKERS', 4)" in result.output
