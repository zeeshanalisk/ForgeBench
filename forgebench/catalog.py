from dataclasses import dataclass
from pathlib import Path

BASE_COMMIT = "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"
REPOSITORY = "https://github.com/pallets/click.git"
LICENSE = "BSD-3-Clause"

@dataclass(frozen=True)
class Recipe:
    slug: str
    title: str
    family: str
    signature: str
    anchors: tuple[str, ...]
    module_file: str

RECIPES = (
    Recipe("01-keyvalue-paramtype", "Typed KEY=VALUE parameter", "parameter-parsing", "paramtype:key-value:first-delimiter:typed-value", ("src/click/types.py", "src/click/core.py"), "types.py"),
    Recipe("02-command-alias-group", "Command aliases with canonical help", "command-routing", "group:aliases:canonical-help:collision-validation", ("src/click/core.py", "src/click/decorators.py"), "aliases.py"),
    Recipe("03-option-rules-command", "Cross-option constraints after parsing", "argument-interaction", "command:post-parse:exclusive-and-required-groups", ("src/click/core.py", "src/click/parser.py"), "options.py"),
    Recipe("04-toml-default-map", "TOML-backed Context default maps", "configuration", "context:toml:section-path:default-map", ("src/click/core.py", "src/click/types.py"), "config.py"),
    Recipe("05-unicode-terminal-table", "ANSI- and Unicode-aware table rendering", "terminal-output", "presentation:ansi-width:east-asian-alignment", ("src/click/termui.py", "src/click/formatting.py"), "table.py"),
)


def recipe_root() -> Path:
    return Path(__file__).resolve().parent / "recipes" / "click"
