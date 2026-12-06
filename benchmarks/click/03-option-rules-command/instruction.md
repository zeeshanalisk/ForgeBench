# Add declarative cross-option rules to Click commands

Implement `click.contrib.options.OptionRulesCommand`, a subclass of `click.Command` that checks relationships among option values after Click has parsed all command parameters.

Support two constructor arguments: `mutually_exclusive`, a sequence of groups in which no more than one named parameter may be supplied, and `required_one_of`, a sequence of groups in which at least one named parameter must be supplied. Each group must contain at least two parameter names. Reject rules that refer to names not present in the command's parameters.

Treat `None`, `False`, an empty string, and empty collection values as not supplied; numeric zero is a supplied value. Enforce rules after the complete parse so option order does not affect the result. On a violation, raise `click.UsageError` tied to the active context and identify the relevant option names in the message. A valid parse must return Click's normal remaining arguments unchanged.

The class must be importable as `click.contrib.options.OptionRulesCommand`. Preserve normal Click semantics for commands that do not opt into these rules.
