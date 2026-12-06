# Add command aliases to Click groups

Implement `click.contrib.aliases.AliasedGroup`, a subclass of `click.Group` that lets applications register alternative names for existing commands without duplicating command objects.

Accept an `aliases` mapping from canonical command names to either one alias string or a sequence of alias strings. An alias invocation must resolve to the same command object and behavior as its canonical command. The mapping must reject empty aliases, aliases assigned more than once, an alias equal to its canonical name, aliases that collide with a registered canonical command, and targets that do not exist when a static command mapping is supplied.

Help and command listing must show each canonical command once; aliases are invocation shortcuts, not extra help entries. Preserve ordinary Click command resolution, context handling, command callbacks, and the default unknown-command behavior. Do not alter the command mapping or mutate command objects while resolving an alias.

The new public class must be importable from `click.contrib.aliases`. Keep the implementation independent of third-party packages and avoid changes to existing behavior for groups that do not use aliases.
