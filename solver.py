"""Backtracking solver with MRV heuristic for Meowdoku puzzles."""

from __future__ import annotations

from model import Grid, Position, grid_valid


def extract_regions(grid: Grid) -> dict[int, list[Position]]:
    """Group all grid coordinates by their color ID.

    Args:
        grid: Validated N x N color grid.

    Returns:
        Dictionary mapping each color ID to its list of (row, column) cells.
    """
    regions: dict[int, list[Position]] = {}

    for row_idx, row in enumerate(grid):
        for col_idx, color in enumerate(row):
            regions.setdefault(color, []).append((row_idx, col_idx))

    return regions


def eliminate_conflicts(
    candidates: dict[int, list[Position]],
    cat_pos: Position,
    cat_color: int,
) -> dict[int, list[Position]]:
    """Return a new candidates dictionary with all cells conflicting with a placed cat removed.

    A cell conflicts with a cat if it shares the same row, shares the same
    column, or is adjacent (including diagonally).

    Args:
        candidates: Remaining colors mapped to their still-valid positions.
        cat_pos: (row, column) position where a cat is being placed.
        cat_color: Color ID of the placed cat.

    Returns:
        Filtered copy of `candidates` without `cat_color` or any conflicting cell.
    """
    cat_row, cat_col = cat_pos
    new_candidates: dict[int, list[Position]] = {}

    for color, positions in candidates.items():
        if color == cat_color:
            continue  # This region now has its cat

        valid_positions: list[Position] = []
        for row, col in positions:
            same_row_or_col = row == cat_row or col == cat_col
            is_adjacent = abs(row - cat_row) <= 1 and abs(col - cat_col) <= 1
            if same_row_or_col or is_adjacent:
                continue
            valid_positions.append((row, col))

        # Keep even empty lists so backtracking immediately detects dead ends
        new_candidates[color] = valid_positions

    return new_candidates


def choose_mrv_color(candidates: dict[int, list[Position]]) -> int:
    """Select the remaining color with the fewest available positions (MRV heuristic).

    Choosing the most constrained region first dramatically prunes the search tree.

    Args:
        candidates: Non-empty dictionary of remaining colors and valid positions.

    Returns:
        Color ID with the smallest number of candidate positions.
    """
    return min(candidates, key=lambda color: len(candidates[color]))


def solve(grid: Grid) -> list[Position] | None:
    """Solve a Meowdoku grid and return the positions of all N cats.

    Args:
        grid: N x N matrix of color IDs.

    Returns:
        List of N (row, column) cat positions if a solution exists, otherwise None.
    """
    grid_valid(grid)

    def backtrack(
        candidates: dict[int, list[Position]],
        placed: list[Position],
    ) -> list[Position] | None:
        # Base case: every color region has a placed cat
        if not candidates:
            return placed

        color = choose_mrv_color(candidates)
        if not candidates[color]:
            return None  # Dead end: this color has no valid cells left

        for pos in candidates[color]:
            next_candidates = eliminate_conflicts(candidates, pos, color)
            result = backtrack(next_candidates, placed + [pos])
            if result is not None:
                return result

        return None

    return backtrack(extract_regions(grid), [])
