from model import Grid, Position, grid_valid

def load_grid_from_text(text: str) -> Grid:
    lines = text.strip().splitlines()
    grid = []
    symbol_to_id = {}

    for line in lines:
        line = line.strip().replace(" ", "")
        row = []

        for symbol in line:
            if symbol not in symbol_to_id:
                symbol_to_id[symbol] = len(symbol_to_id)

            row.append(symbol_to_id[symbol])

        grid.append(row)

    grid_valid(grid)
    
    return grid
        