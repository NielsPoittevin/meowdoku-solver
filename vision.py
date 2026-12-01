from __future__ import annotations
from os.path import join          
from subprocess import run, DEVNULL  
from tempfile import TemporaryDirectory
from PIL import Image
from numpy import array, ones
from scipy.ndimage import binary_closing 
from scipy.cluster.hierarchy import linkage, fcluster
from model import Grid, grid_valid


def load_image(path: str) -> Image.Image:
    if path.lower().endswith((".heic", ".heif")):
        with TemporaryDirectory() as tmp_dir:
            tmp_png = join(tmp_dir, "converted.png")
            run(["sips", "-s", "format", "png", path, "--out",tmp_png], stdout=DEVNULL, stderr=DEVNULL, check=True)
            return Image.open(tmp_png).convert("RGB")   
    else:
        return Image.open(path).convert("RGB")


def find_runs(mask: list[bool]) -> list[tuple[int, int]]:
    runs = []
    start = None
    for i in range(len(mask)):
        if mask[i] and start is None:
            start = i
        if not mask[i] and start is not None:
            runs.append((start, i - 1))
            start = None
    if start is not None:
        runs.append((start, len(mask) - 1))
    return runs


def detect_grid_box(image: Image.Image) -> tuple[int, int, int, int]:
    arr = array(image)
    sat = arr.max(axis=2).astype(int) - arr.min(axis=2).astype(int)
    row_mask = (sat > 25).mean(axis=1) > 0.5
    row_closed = binary_closing(row_mask, structure=ones(25))
    y0, y1 = max(find_runs(row_closed), key=lambda r: r[1] - r[0])
    column_mask = (sat[y0 : y1 + 1 ,] > 25).mean(axis=0) > 0.5
    column_closed = binary_closing(column_mask, structure=ones(25))
    x0, x1 = max(find_runs(column_closed), key=lambda r: r[1] - r[0])
    return x0, y0, x1, y1


def detect_cell_centers(image: Image.Image, box: tuple[int, int, int, int]) -> list[list[tuple[int, int]]]:
    x0, y0, x1, y1 = box
    arr = array(image)
    sub = arr[y0 : y1 + 1, x0 : x1 + 1]
    sat = sub.max(axis=2).astype(int) - sub.min(axis=2).astype(int)
    row_bands = [b for b in find_runs((sat > 25).mean(axis=1) > 0.5) if b[1] - b[0] > 20]
    column_bands = [b for b in find_runs((sat > 25).mean(axis=0) > 0.5) if b[1] - b[0] > 20]
    centers = []

    for (r0, r1) in row_bands:
        cy = y0 + (r0 + r1) // 2
        row_centers = []
        for (c0, c1) in column_bands:
            cx = x0 + (c0 + c1) // 2
            row_centers.append((cx, cy))
        centers.append(row_centers)
    return centers


def  sample_colors(image: Image.Image, centers: list[list[tuple[int, int]]]) -> list[list[tuple[float, float,float]]]:
    arr = array(image)
    rgb_grid = []
    for row in centers :
        rgb_row = []
        for (cx, cy) in row:
            patch = arr[cy - 5 : cy + 6, cx - 5 : cx + 6]
            r, g, b = patch.mean(axis=(0, 1))
            rgb_row.append((float(r), float(g), float(b)))
        rgb_grid.append(rgb_row)
    return rgb_grid


def cluster_colors(rgb_grid: list[list[tuple[float, float, float]]]) -> Grid:
    n = len(rgb_grid)
    flat = array(rgb_grid).reshape(-1, 3)
    Z = linkage(flat, method="average")
    labels = fcluster(Z, t=n, criterion="maxclust") - 1
    grid = labels.reshape(n, n).tolist()
    grid_valid(grid)
    return grid


def load_grid_from_image(path: str) -> Grid:                                                                     
        image = load_image(path)                                                                                     
        box = detect_grid_box(image)                                                                                 
        centers = detect_cell_centers(image, box)                                                                    
        rgb_grid = sample_colors(image, centers)                                                                     
        return cluster_colors(rgb_grid)
    