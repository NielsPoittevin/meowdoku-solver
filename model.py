"""Core data types and validation rules for Meowdoku grids."""

from __future__ import annotations

Position = tuple[int, int]          # (row, column) coordinates (0-indexed)
Grid = list[list[int]]              # N x N matrix of color IDs in 0..N-1
RGBColor = tuple[int, int, int]     # (red, green, blue) values in 0..255
Palette = dict[int, RGBColor]       # Maps each color ID to its RGB color


def grid_valid(grid: Grid) -> int:
    """Validate that a Meowdoku grid is well-formed and return its size N.

    Checks that the grid is non-empty, square (N x N), contains only integer
    color IDs in [0, N - 1], and uses all N distinct colors.

    Args:
        grid: 2D list of color IDs.

    Returns:
        The grid dimension N.

    Raises:
        ValueError: If any structural or color constraint is violated.
    """
    if not grid:
        raise ValueError("grid cannot be empty")

    n = len(grid)
    colors: set[int] = set()

    for row in grid:
        if len(row) != n:
            raise ValueError("grid must be a square matrix")

        for color in row:
            if color < 0 or color >= n:
                raise ValueError("grid values must be between 0 and N-1")
            colors.add(color)

    # Ensure every color ID from 0 to N-1 actually appears in the grid
    if len(colors) != n:
        raise ValueError("number of colors must match grid size")

    return n
