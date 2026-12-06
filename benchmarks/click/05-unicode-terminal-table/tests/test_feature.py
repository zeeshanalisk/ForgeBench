import pytest
from click.contrib.table import display_width, render_table


def test_basic_table_and_alignment():
    rendered = render_table(["Name", "Count"], [["Mira", "12"], ["Long", "3"]], alignments=["left", "right"])
    lines = rendered.splitlines()
    assert lines[0] == "Name  Count"
    assert lines[1] == "----+-----"
    assert lines[2] == "Mira     12"
    assert lines[3] == "Long      3"


def test_ansi_codes_do_not_change_width_and_are_preserved():
    value = "\x1b[31mred\x1b[0m"
    assert display_width(value) == 3
    rendered = render_table(["Colour", "N"], [[value, "2"]], alignments=["left", "right"])
    assert value in rendered


def test_wide_and_combining_characters_use_terminal_cells():
    assert display_width("界") == 2
    assert display_width("e\u0301") == 1
    assert display_width("a\tb") == 5


def test_center_alignment_and_generator_rows():
    rows = ((x, "x") for x in ["a", "bbb"])
    rendered = render_table(["Item", "Mark"], rows, alignments=["center", "center"])
    assert " a " in rendered
    assert "bbb" in rendered


def test_invalid_shapes_and_alignment_are_rejected():
    with pytest.raises(ValueError, match="at least one header"):
        render_table([], [])
    with pytest.raises(ValueError, match="same number"):
        render_table(["A", "B"], [["only-a"]])
    with pytest.raises(ValueError, match="alignments"):
        render_table(["A"], [], alignments=["diagonal"])
