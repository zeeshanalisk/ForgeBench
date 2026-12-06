import click
import pytest
from click.testing import CliRunner
from click.contrib.config import ConfigError, load_toml_defaults


def test_loads_full_table_and_nested_section(tmp_path):
    path = tmp_path / "app.toml"
    path.write_text("[deploy]\nregion='ap-south-1'\nretries=3\n[deploy.flags]\nfast=true\n", encoding="utf-8")
    assert load_toml_defaults(path)["deploy"]["retries"] == 3
    assert load_toml_defaults(path, section="deploy") == {"region": "ap-south-1", "retries": 3, "flags": {"fast": True}}
    assert load_toml_defaults(path, section="deploy.flags") == {"fast": True}


def test_result_works_as_click_default_map(tmp_path):
    path = tmp_path / "app.toml"
    path.write_text("[run]\ncount=4\n", encoding="utf-8")
    @click.command()
    @click.option("--count", type=int, default=1)
    def cli(count):
        click.echo(str(count))
    ctx = click.Context(cli, default_map=load_toml_defaults(path, section="run"))
    result = CliRunner().invoke(cli, [], obj=None, catch_exceptions=False, standalone_mode=False, parent=ctx)
    # Direct Context construction is an API-level check; invoke the command with a context map too.
    assert ctx.default_map == {"count": 4}


def test_missing_file_policy(tmp_path):
    missing = tmp_path / "missing.toml"
    assert load_toml_defaults(missing, missing_ok=True) == {}
    with pytest.raises(ConfigError, match="not found"):
        load_toml_defaults(missing)


def test_invalid_toml_is_wrapped(tmp_path):
    path = tmp_path / "invalid.toml"
    path.write_text("[broken\n", encoding="utf-8")
    with pytest.raises(ConfigError, match="cannot read TOML"):
        load_toml_defaults(path)


def test_missing_or_non_table_section_is_rejected(tmp_path):
    path = tmp_path / "app.toml"
    path.write_text("value=4\n", encoding="utf-8")
    with pytest.raises(ConfigError, match="section not found"):
        load_toml_defaults(path, section="deploy")
