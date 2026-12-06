from __future__ import annotations
import re
import click


class KeyValueType(click.ParamType):
    """Parse one KEY=VALUE token and convert the value with another ParamType."""

    name = "KEY=VALUE"

    def __init__(self, value_type=None, *, key_pattern=r"[A-Za-z_][A-Za-z0-9_.-]*", allow_empty_value=True, lowercase_keys=False):
        self.value_type = value_type if value_type is not None else click.STRING
        if not isinstance(self.value_type, click.ParamType):
            raise TypeError("value_type must be a Click ParamType")
        try:
            self.key_pattern = re.compile(key_pattern)
        except re.error as exc:
            raise ValueError(f"invalid key_pattern: {exc}") from exc
        self.allow_empty_value = allow_empty_value
        self.lowercase_keys = lowercase_keys

    def convert(self, value, param, ctx):
        if not isinstance(value, str):
            self.fail("expected a string in KEY=VALUE form", param, ctx)
        key, delimiter, raw_value = value.partition("=")
        if not delimiter:
            self.fail("expected KEY=VALUE with an equals sign", param, ctx)
        if not key or self.key_pattern.fullmatch(key) is None:
            self.fail(f"invalid key {key!r}", param, ctx)
        if raw_value == "" and not self.allow_empty_value:
            self.fail("value must not be empty", param, ctx)
        if self.lowercase_keys:
            key = key.lower()
        converted = self.value_type.convert(raw_value, param, ctx)
        return key, converted
