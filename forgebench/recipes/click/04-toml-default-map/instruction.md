# Add a TOML loader for Click Context default maps

Implement `click.contrib.config.load_toml_defaults(path, *, section=None, missing_ok=False)` and a `ConfigError` exception that subclasses `click.ClickException`.

Load TOML using the Python standard library parser and return a dictionary suitable for passing to `click.Context(default_map=...)`. When `section` is provided, support a dot-separated nested section path and return only that table. Preserve TOML scalar, list, and nested-table values without silently coercing them.

If the file does not exist, raise `ConfigError` unless `missing_ok=True`, in which case return an empty dictionary. Convert file-access and TOML-syntax failures into `ConfigError` with a useful path-specific message. Reject a non-table root or a requested section that is missing or not a table. Do not modify the file, environment, or Click context.

The public API must be importable from `click.contrib.config`. Use `tomllib` and the repository's supported Python version; no external package may be added.
