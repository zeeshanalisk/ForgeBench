# Add a typed KEY=VALUE parameter type

Implement `click.contrib.types.KeyValueType`, a reusable Click `ParamType` for command-line options that accept a single `KEY=VALUE` token.

The public constructor must accept `value_type` (defaulting to `click.STRING`), `key_pattern` (a regular expression used with a full match), `allow_empty_value` (default `True`), and `lowercase_keys` (default `False`). Reject a non-`ParamType` value converter at construction time. During conversion, split on the first equals sign only, validate the key against the configured pattern, optionally reject an empty value, optionally lowercase the key, and convert the value through the configured Click type using the current parameter and context. Return a two-item tuple `(key, converted_value)`.

Invalid input must use Click's normal `ParamType.fail` behavior so callers receive a standard parameter error with parameter context. Preserve additional equals signs in the value, preserve case unless normalization is requested, and do not add a runtime dependency beyond Click and the Python standard library.

The new module must be importable as `click.contrib.types`. Keep the implementation self-contained, typed where useful, and compatible with the repository's supported Python version. Do not change existing Click behavior for applications that do not opt into the new type.
