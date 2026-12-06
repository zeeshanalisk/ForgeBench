from __future__ import annotations
import click


def _is_supplied(value):
    if value is None or value is False or value == "":
        return False
    if isinstance(value, (tuple, list, set, dict)) and not value:
        return False
    return True


class OptionRulesCommand(click.Command):
    """Validate cross-option groups after Click has parsed every parameter."""

    def __init__(self, *args, mutually_exclusive=(), required_one_of=(), **kwargs):
        self.mutually_exclusive = tuple(tuple(group) for group in mutually_exclusive)
        self.required_one_of = tuple(tuple(group) for group in required_one_of)
        for kind, groups in (("mutually_exclusive", self.mutually_exclusive), ("required_one_of", self.required_one_of)):
            for group in groups:
                if len(group) < 2 or any(not isinstance(name, str) or not name for name in group):
                    raise ValueError(f"each {kind} group must contain at least two parameter names")
        super().__init__(*args, **kwargs)
        known = {param.name for param in self.params}
        for group in self.mutually_exclusive + self.required_one_of:
            unknown = set(group) - known
            if unknown:
                raise ValueError("unknown parameter name(s): " + ", ".join(sorted(unknown)))

    def parse_args(self, ctx, args):
        remaining = super().parse_args(ctx, args)
        for group in self.mutually_exclusive:
            active = [name for name in group if _is_supplied(ctx.params.get(name))]
            if len(active) > 1:
                labels = ", ".join(f"--{name.replace('_', '-')}" for name in active)
                raise click.UsageError(f"options {labels} are mutually exclusive", ctx)
        for group in self.required_one_of:
            active = [name for name in group if _is_supplied(ctx.params.get(name))]
            if not active:
                labels = ", ".join(f"--{name.replace('_', '-')}" for name in group)
                raise click.UsageError(f"at least one of these options is required: {labels}", ctx)
        return remaining
