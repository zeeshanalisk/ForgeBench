from __future__ import annotations
import click


class AliasedGroup(click.Group):
    """A Click Group that dispatches aliases while listing canonical commands once."""

    def __init__(self, *args, aliases=None, **kwargs):
        commands = kwargs.get("commands")
        if commands is None and args:
            # Click's second positional argument is the command mapping.
            commands = args[1] if len(args) > 1 else None
        canonical_names = set(commands or {})
        alias_map = {}
        for canonical, names in (aliases or {}).items():
            if isinstance(names, str):
                names = (names,)
            if not isinstance(names, (tuple, list, set)):
                raise TypeError("each alias value must be a string or a sequence of strings")
            if canonical_names and canonical not in canonical_names:
                raise ValueError(f"alias target {canonical!r} is not a registered command")
            for alias in names:
                if not isinstance(alias, str) or not alias:
                    raise ValueError("aliases must be non-empty strings")
                if alias == canonical:
                    raise ValueError(f"alias {alias!r} duplicates its canonical command")
                if alias in canonical_names:
                    raise ValueError(f"alias {alias!r} collides with a canonical command")
                if alias in alias_map:
                    raise ValueError(f"alias {alias!r} is assigned more than once")
                alias_map[alias] = canonical
        self.aliases = alias_map
        super().__init__(*args, **kwargs)

    def get_command(self, ctx, cmd_name):
        canonical = self.aliases.get(cmd_name, cmd_name)
        return super().get_command(ctx, canonical)

    def list_commands(self, ctx):
        return sorted(super().list_commands(ctx))
