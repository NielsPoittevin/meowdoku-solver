"""CLI entry point for the Meowdoku solver."""

from __future__ import annotations

from sys import argv, exit

from display import display_solution
from loader import load_grid_from_text
from model import Palette
from solver import solve
from vision import load_grid_from_image


def main() -> None:
    """Load a puzzle from a text file or screenshot, solve it, and display the result."""
    if len(argv) < 2:
        print("Usage: python3 main.py <image_or_txt_path>")
        exit(1)

    path = argv[1]
    palette: Palette | None = None

    if path.lower().endswith(".txt"):
        with open(path, "r", encoding="utf-8") as file:
            grid = load_grid_from_text(file.read())
    else:
        grid, palette = load_grid_from_image(path)

    solution = solve(grid)
    display_solution(grid, solution, palette)


if __name__ == "__main__":
    main()
