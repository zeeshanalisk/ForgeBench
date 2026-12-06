from __future__ import annotations
from pathlib import Path
import tomllib
import click


class ConfigError(click.ClickException):
    """Raised when a TOML file cannot provide a valid Click default map."""


def load_toml_defaults(path, *, section=None, missing_ok=False):
    """Load a TOML mapping suitable for Context(default_map=...)."""
    config_path = Path(path).expanduser()
    try:
        with config_path.open("rb") as stream:
            data = tomllib.load(stream)
    except FileNotFoundError as exc:
        if missing_ok:
            return {}
        raise ConfigError(f"configuration file not found: {config_path}") from exc
    except (OSError, tomllib.TOMLDecodeError) as exc:
        raise ConfigError(f"cannot read TOML configuration {config_path}: {exc}") from exc
    if not isinstance(data, dict):
        raise ConfigError("TOML root must be a table")
    if section:
        names = section.split(".") if isinstance(section, str) else list(section)
        for name in names:
            if not isinstance(data, dict) or name not in data:
                raise ConfigError(f"configuration section not found: {section}")
            data = data[name]
    if not isinstance(data, dict):
        raise ConfigError(f"configuration section {section!r} must be a table")
    return data
