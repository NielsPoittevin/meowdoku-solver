from __future__ import annotations
from model import Grid, Position


def display_solution(grid: Grid, cats: list[Position] | None) -> None:
    if cats is None:
        print("No solution found.")
        return
    cat_set = set(cats)
    n = len(grid)
    header = "     " + " ".join(f"{c + 1:2d}" for c in range(n))
    print(header)
    print("     " + "-" * (n * 3))
    for row in range(n):
        cells = []
        for column in range(n):
            if (row, column) in cat_set:
                cells.append("🐱")
            else:
                cells.append(" .")
        print(f"{row + 1:2d} | " + " ".join(cells))
    print("\nCats (row, column):", [(r + 1, c +1) for r, c in sorted(cats)])
