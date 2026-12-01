from sys import argv
from loader import load_grid_from_text
from vision import load_grid_from_image
from solver import solve
from display import display_solution

if len(argv) < 2:
    print("Usage: Python3 main.py <image_or_txt_path>")
    exit(1)
path = argv[1]
if path.lower().endswith(".txt"):
    with open(path, "r") as file:
        grid = load_grid_from_text(file.read())
else:
    grid = load_grid_from_image(path)
solution = solve(grid)
display_solution(grid, solution)
