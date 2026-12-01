# 🐱 Meowdoku Solver

A pure Python solver for the logic puzzle **Meowdoku** (a variant of *Queens* / *Star Battle*).

Given an `N × N` grid divided into `N` colored regions, the program automatically finds the exact position of every cat.

---

## Game Rules

On an `N × N` grid with `N` distinct colors:

1. **1 cat per color**: each colored region contains exactly one cat.
2. **1 cat per row and column**: each row and each column contains exactly one cat.
3. **No touching cats**: no two cats can be adjacent, **including diagonally** (all 8 neighboring cells around a cat must be empty).

---

## Project Structure

```text
meowdoku-solver/
├── model.py    # Core types (Position, Grid) and grid validation (grid_valid)
├── loader.py   # Parse a text grid into a color matrix (load_grid_from_text)
├── solver.py   # Backtracking solver with MRV heuristic (solve)
└── README.md
```

---

## How the Solver Works

`solver.py` uses **backtracking** combined with constraint propagation:

- `extract_regions(grid)`: groups all `(row, column)` coordinates by color.
- `choose_mrv_color(candidates)`: applies the **MRV (Minimum Remaining Values)** heuristic by always picking the remaining color with the fewest available cells, drastically pruning the search tree.
- `eliminate_conflicts(candidates, cat_pos, cat_color)`: removes all incompatible cells (same row, same column, and all 8 adjacent cells) after placing a cat.
- `solve(grid)`: recursively searches for a valid placement and returns the list of `N` `(row, column)` positions, or `None` if no solution exists.

A `10 × 10` grid is solved in under a millisecond with zero external dependencies.

---

## Requirements

- **Python 3.9+** (no external libraries required for this first version).

---

## Usage Example

```python
from loader import load_grid_from_text
from solver import solve

text = """
AABB
ACCB
CCDB
DDDD
"""

grid = load_grid_from_text(text)
solution = solve(grid)

if solution is not None:
    print("Cat positions:", sorted(solution))
else:
    print("No solution found.")
```

Expected output:

```text
Cat positions: [(0, 1), (1, 3), (2, 0), (3, 2)]
```

---

## Roadmap

- [x] Grid data model and validation (`model.py`)
- [x] Text grid loader (`loader.py`)
- [x] Backtracking solver with MRV heuristic (`solver.py`)
- [ ] Independent solution verifier and test suite (`tests.py`)
- [ ] Terminal visualization of the solved grid (`display.py`)
- [ ] Automatic grid extraction from screenshots (`vision.py`)
- [ ] Overlay solution markers on the original screenshot (`main.py`)
