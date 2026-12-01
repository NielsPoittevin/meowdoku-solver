from __future__ import annotations
from model import Grid, Position, grid_valid


def extract_regions(grid: Grid) -> dict[int, list[Position]]:
    regions = {}

    for row in range(len(grid)):
        for column in range(len(grid[row])):
            color = grid[row][column]

            if color not in regions:
                regions[color] = []

            regions[color].append((row, column))

    return regions


def eliminate_conflicts(candidates: dict[int, list[Position]], cat_pos: Position, cat_color: int) -> dict[int, list[Position]]:
    cat_row, cat_column = cat_pos
    new_candidates = {}

    for color, positions in candidates.items():
        if color == cat_color:
            continue  # Skip the cat's color

        valid_positions = []
        for row, column in positions:
            if row == cat_row or column == cat_column or (abs(row - cat_row) <= 1 and abs(column - cat_column) <= 1):
                continue # Skip the position if it is in conflict with the cat

            else :
                valid_positions.append((row, column))

        new_candidates[color] = valid_positions

    return new_candidates


def choose_mrv_color(candidates: dict[int, list[Position]]) -> int:
    return min(candidates, key=lambda c: len(candidates[c]))


def solve(grid: Grid) -> list[Position] | None:
    grid_valid(grid)


    def backtrack(candidates, placed):
        if not candidates:
            return placed # Every color has their cat
        
        color = choose_mrv_color(candidates)
        if not candidates[color]:
            return None # No valid positions for this color
        
        for pos in candidates[color]:
            next_candidates = eliminate_conflicts(candidates, pos, color)
            result = backtrack(next_candidates, placed + [pos])
            if result is not None:
                return result
            
        return None
    
    return backtrack(extract_regions(grid), [])


