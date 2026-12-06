# Add Unicode- and ANSI-aware terminal table rendering

Implement `click.contrib.table.render_table(headers, rows, *, alignments=None, separator='  ')` and a public `display_width(value)` helper.

Render a deterministic plain-text table with a header row, a rule between the header and data, and one line per data row. Reject an empty header list, rows whose cell count differs from the header count, invalid alignment values, alignment lists with the wrong length, and multi-line separators. Support `left`, `right`, and `center` alignment for each column; default every column to left alignment.

Column widths must be measured in terminal cells, not Python code points: ignore ANSI CSI styling sequences, treat combining marks as zero width, treat East Asian full-width and wide characters as two cells, and expand tabs to the next four-cell stop. Preserve original cell text, including ANSI escapes, in the rendered output. The function must work with any iterable of rows and must not require a third-party terminal-width dependency.

The public API must be importable from `click.contrib.table`. Do not change Click's existing echo or formatting behavior.
