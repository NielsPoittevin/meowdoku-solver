"""Colored terminal visualization for solved Meowdoku grids."""

from __future__ import annotations

import os

from model import Grid, Palette, Position, RGBColor

RESET = "\033[0m"

# Enable ANSI escape sequences in legacy Windows cmd.exe consoles
if os.name == "nt":
    os.system("")

# Fallback pastel palette used when solving from a text grid (no screenshot RGB available)
DEFAULT_PALETTE: list[RGBColor] = [
    (232, 155, 96),
    (154, 217, 234),
    (239, 179, 206),
    (162, 211, 114),
    (105, 191, 160),
    (157, 119, 214),
    (237, 207, 102),
    (109, 169, 224),
    (209, 126, 117),
    (233, 138, 187),
]


def display_solution(
    grid: Grid,
    cats: list[Position] | None,
    palette: Palette | None = None,
) -> None:
    """Print the solved Meowdoku grid with colored tiles and cat markers in the terminal.

    Args:
        grid: N x N matrix of color IDs.
        cats: List of (row, column) cat positions, or None if unsolvable.
        palette: Optional mapping from color ID to true RGB color; falls back to
            DEFAULT_PALETTE when omitted.
    """
    if cats is None:
        print("No solution found.")
        return

    cat_set = set(cats)
    n = len(grid)

    # Column header (1-indexed for easy reading while playing)
    header = "     " + " ".join(f"{col + 1:2d}" for col in range(n))
    print(header)
    print("     " + "-" * (n * 3))

    for row in range(n):
        cells: list[str] = []
        for col in range(n):
            color_id = grid[row][col]
            if palette is not None:
                r, g, b = palette[color_id]
            else:
                r, g, b = DEFAULT_PALETTE[color_id % len(DEFAULT_PALETTE)]

            # Use 24-bit ANSI TrueColor background; cat emoji and "  " are both 2 cells wide
            bg = f"\033[48;2;{r};{g};{b}m"
            symbol = "🐱" if (row, col) in cat_set else "  "
            cells.append(f"{bg}{symbol}{RESET}")

        print(f"{row + 1:2d} | " + " ".join(cells))

    # Print 1-indexed (row, column) coordinates sorted top to bottom
    coords_1based = [(r + 1, c + 1) for r, c in sorted(cats)]
    print("\nCats (row, column):", coords_1based)
