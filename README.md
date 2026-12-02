# Meowdoku Solver

A Python solver for the logic puzzle **Meowdoku** (a variant of *Queens* / *Star Battle*).

Given an `N × N` grid divided into `N` colored regions (from a text file or directly from a game screenshot), the program automatically finds the exact position of every cat.

---

## Demo

<img width="1200" height="780" alt="demo" src="https://github.com/user-attachments/assets/18f2a129-44fa-4734-8965-3c0a2fd15f4d" />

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
├── model.py          # Core types (Position, Grid) and grid validation (grid_valid)
├── loader.py         # Parse a text grid into a color matrix (load_grid_from_text)
├── vision.py         # Extract a color grid from a screenshot (.png, .jpg, .heic)
├── solver.py         # Backtracking solver with MRV heuristic (solve)
├── display.py        # Terminal visualization of the solved grid (display_solution)
├── main.py           # CLI entry point (image or text file -> solved grid)
├── requirements.txt  # Python dependencies for screenshot parsing
├── assets/
│   └── demo.webp     # Usage demo animation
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

- **Python 3.9+** (works on **Windows, Linux, and macOS**)
- **Pillow**, **pillow-heif**, **NumPy**, and **SciPy** (for screenshot parsing in `vision.py`; `solver.py` itself has zero external dependencies)

```bash
pip install -r requirements.txt
```

---

## Usage

```bash
python3 main.py path/to/screenshot.heic
# or from a text grid:
python3 main.py path/to/grid.txt
```
