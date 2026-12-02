"""Text-based grid loader for Meowdoku puzzles."""

from __future__ import annotations

from model import Grid, grid_valid


def load_grid_from_text(text: str) -> Grid:
    """Parse a multi-line text representation into a validated color Grid.

    Each distinct non-whitespace character is mapped sequentially to an
    integer color ID starting at 0. Spaces within lines and blank lines are
    ignored.

    Args:
        text: Multi-line string where each character represents a cell color.

    Returns:
        A validated N x N Grid of integer color IDs.
    """
    grid: Grid = []
    symbol_to_id: dict[str, int] = {}

    for raw_line in text.strip().splitlines():
        line = raw_line.strip().replace(" ", "")
        if not line:
            continue

        row: list[int] = []
        for symbol in line:
            # Assign the next available integer ID the first time a symbol is seen
            if symbol not in symbol_to_id:
                symbol_to_id[symbol] = len(symbol_to_id)
            row.append(symbol_to_id[symbol])

        grid.append(row)

    grid_valid(grid)
    return grid
