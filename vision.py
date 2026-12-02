"""Screenshot parser that extracts a Meowdoku color grid and RGB palette from an image."""

from __future__ import annotations

from os.path import join
from shutil import which
from subprocess import DEVNULL, run
from tempfile import TemporaryDirectory

from numpy import array, ndarray, ones
from PIL import Image
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.ndimage import binary_closing

from model import Grid, Palette, grid_valid

# Enable cross-platform HEIC/HEIF support via pillow-heif when installed
try:
    from pillow_heif import register_heif_opener

    register_heif_opener()
    HAS_PILLOW_HEIF = True
except ImportError:
    HAS_PILLOW_HEIF = False

# Image segmentation tuning constants
SATURATION_THRESHOLD = 25   # Minimum (max RGB - min RGB) to distinguish colored tiles from neutral background
MIN_TILE_RATIO = 0.5        # Fraction of colored pixels needed for a row/column to count as part of the grid
GAP_CLOSING_SIZE = 25       # Kernel width (px) to bridge white gaps between adjacent tiles
MIN_TILE_BAND_PX = 20       # Minimum band thickness (px) to ignore thin artifacts
SAMPLE_HALF_SIZE = 5        # Half-width of the central sampling patch (11x11 px)


def _compute_saturation(arr: ndarray) -> ndarray:
    """Compute a simple per-pixel color saturation map (max channel - min channel)."""
    return arr.max(axis=2).astype(int) - arr.min(axis=2).astype(int)


def load_image(path: str) -> Image.Image:
    """Load an image file (.png, .jpg, or .heic/.heif) as an RGB PIL Image.

    Uses `pillow-heif` for cross-platform HEIC/HEIF support, and falls back to
    macOS's built-in `sips` utility if `pillow-heif` is not installed.

    Args:
        path: Path to the screenshot file.

    Returns:
        Loaded image converted to RGB mode.

    Raises:
        RuntimeError: If a HEIC/HEIF file is provided without `pillow-heif` or `sips`.
    """
    is_heic = path.lower().endswith((".heic", ".heif"))

    if is_heic and not HAS_PILLOW_HEIF:
        if which("sips") is None:
            raise RuntimeError(
                "Cannot open HEIC/HEIF image: install 'pillow-heif' "
                "(pip install pillow-heif) or convert the image to PNG."
            )
        # Fallback on macOS when pillow-heif is not installed
        with TemporaryDirectory() as tmp_dir:
            tmp_png = join(tmp_dir, "converted.png")
            run(
                ["sips", "-s", "format", "png", path, "--out", tmp_png],
                stdout=DEVNULL,
                stderr=DEVNULL,
                check=True,
            )
            return Image.open(tmp_png).convert("RGB")

    return Image.open(path).convert("RGB")


def find_runs(mask: ndarray | list[bool]) -> list[tuple[int, int]]:
    """Find all contiguous True intervals (start, end) in a 1D boolean sequence.

    Args:
        mask: 1D boolean list or NumPy array.

    Returns:
        List of inclusive (start_index, end_index) tuples for each True run.
    """
    runs: list[tuple[int, int]] = []
    start: int | None = None

    for i, value in enumerate(mask):
        if value and start is None:
            start = i
        elif not value and start is not None:
            runs.append((start, i - 1))
            start = None

    # Close any run reaching the end of the sequence
    if start is not None:
        runs.append((start, len(mask) - 1))

    return runs


def detect_grid_box(image: Image.Image) -> tuple[int, int, int, int]:
    """Locate the bounding box (x0, y0, x1, y1) of the puzzle grid inside a screenshot.

    Uses color saturation and 1D morphological closing to isolate the main tile
    block while ignoring UI headers and bottom ad banners.

    Args:
        image: Full screenshot in RGB mode.

    Returns:
        Inclusive bounding box coordinates (x0, y0, x1, y1) in pixels.
    """
    sat = _compute_saturation(array(image))
    kernel = ones(GAP_CLOSING_SIZE)

    # Locate the largest contiguous vertical span of colored tiles
    row_mask = (sat > SATURATION_THRESHOLD).mean(axis=1) > MIN_TILE_RATIO
    row_closed = binary_closing(row_mask, structure=kernel)
    y0, y1 = max(find_runs(row_closed), key=lambda r: r[1] - r[0])

    # Restrict horizontal search to the detected grid height
    col_mask = (sat[y0 : y1 + 1, :] > SATURATION_THRESHOLD).mean(axis=0) > MIN_TILE_RATIO
    col_closed = binary_closing(col_mask, structure=kernel)
    x0, x1 = max(find_runs(col_closed), key=lambda r: r[1] - r[0])

    return x0, y0, x1, y1


def detect_cell_centers(
    image: Image.Image,
    box: tuple[int, int, int, int],
) -> list[list[tuple[int, int]]]:
    """Detect grid size N and compute the pixel center (cx, cy) of every cell.

    Args:
        image: Full screenshot in RGB mode.
        box: Bounding box (x0, y0, x1, y1) of the puzzle grid.

    Returns:
        N x N matrix of (cx, cy) pixel centers in full-image coordinates.
    """
    x0, y0, x1, y1 = box
    sub = array(image)[y0 : y1 + 1, x0 : x1 + 1]
    sat = _compute_saturation(sub)

    # White gaps between rounded tiles naturally separate each row and column band
    row_bands = [
        band
        for band in find_runs((sat > SATURATION_THRESHOLD).mean(axis=1) > MIN_TILE_RATIO)
        if band[1] - band[0] > MIN_TILE_BAND_PX
    ]
    col_bands = [
        band
        for band in find_runs((sat > SATURATION_THRESHOLD).mean(axis=0) > MIN_TILE_RATIO)
        if band[1] - band[0] > MIN_TILE_BAND_PX
    ]

    centers: list[list[tuple[int, int]]] = []
    for r0, r1 in row_bands:
        cy = y0 + (r0 + r1) // 2
        row_centers = [(x0 + (c0 + c1) // 2, cy) for c0, c1 in col_bands]
        centers.append(row_centers)

    return centers


def sample_colors(
    image: Image.Image,
    centers: list[list[tuple[int, int]]],
) -> list[list[tuple[float, float, float]]]:
    """Sample the average RGB color of a small central patch in each cell.

    Averaging a small central square avoids rounded tile corners and compression noise.

    Args:
        image: Full screenshot in RGB mode.
        centers: N x N matrix of (cx, cy) pixel centers.

    Returns:
        N x N matrix of average (r, g, b) float triplets.
    """
    arr = array(image)
    rgb_grid: list[list[tuple[float, float, float]]] = []

    for row in centers:
        rgb_row: list[tuple[float, float, float]] = []
        for cx, cy in row:
            patch = arr[
                cy - SAMPLE_HALF_SIZE : cy + SAMPLE_HALF_SIZE + 1,
                cx - SAMPLE_HALF_SIZE : cx + SAMPLE_HALF_SIZE + 1,
            ]
            r, g, b = patch.mean(axis=(0, 1))
            rgb_row.append((float(r), float(g), float(b)))
        rgb_grid.append(rgb_row)

    return rgb_grid


def cluster_colors(
    rgb_grid: list[list[tuple[float, float, float]]],
) -> tuple[Grid, Palette]:
    """Cluster N x N sampled RGB values into exactly N distinct color IDs.

    Args:
        rgb_grid: N x N matrix of sampled (r, g, b) colors.

    Returns:
        Tuple of (validated Grid of color IDs 0..N-1, Palette mapping each ID to its mean RGB).
    """
    n = len(rgb_grid)
    flat = array(rgb_grid).reshape(-1, 3)

    # Hierarchical clustering reliably separates close pastel hues into exactly N clusters
    linkage_matrix = linkage(flat, method="average")
    labels = fcluster(linkage_matrix, t=n, criterion="maxclust") - 1

    grid: Grid = labels.reshape(n, n).tolist()
    grid_valid(grid)

    palette: Palette = {}
    for color_id in range(n):
        mean_rgb = flat[labels == color_id].mean(axis=0)
        palette[color_id] = (int(mean_rgb[0]), int(mean_rgb[1]), int(mean_rgb[2]))

    return grid, palette


def load_grid_from_image(path: str) -> tuple[Grid, Palette]:
    """Run the full vision pipeline to extract a validated Grid and RGB Palette from a screenshot.

    Args:
        path: Path to a Meowdoku screenshot (.png, .jpg, or .heic).

    Returns:
        Tuple of (Grid, Palette).
    """
    image = load_image(path)
    box = detect_grid_box(image)
    centers = detect_cell_centers(image, box)
    rgb_grid = sample_colors(image, centers)
    return cluster_colors(rgb_grid)
