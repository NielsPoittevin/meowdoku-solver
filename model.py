Position = tuple[int, int] # (row, column)
Grid = list[list[int]] # N*N matrix of integers (0, N-1) for each color

def grid_valid(grid: Grid) -> int:
    n = len(grid)
    colors = set()

    if not grid:
        raise ValueError("grid cannot be empty")
    
    for row in range(n):
        if len(grid[row]) != n:
            raise ValueError("grid must be a square matrix")  
        
        for column in range(n):
            if grid[row][column] < 0 or grid[row][column] >= n:
                raise ValueError("grid values must be between 0 and N-1") 
            
            colors.add(grid[row][column])

    if len(colors) != n:
        raise ValueError("number of colors must match grid size") 
          
    return n

