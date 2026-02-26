# evalutate a result
from math import floor
from typing import Literal

CellType = Literal['S', 'C', 'W', 'D']
Grid = list[list[CellType]]

def alpha(i, j, grid: Grid) -> int:
    dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)]
    n = len(grid)
    m = len(grid[0])
    _temp = 0
    for dx, dy in dirs:
        x, y = i + dx, j + dy
        if 0 <= x < n and 0 <= y < m and grid[x][y] == 'D':
            _temp += 1
    return _temp

def beta(i, j, grid: Grid) -> float:
    speed = 1.0
    n = len(grid)
    m = len(grid[0])

    # Check 3x3 grid below current position
    for xx in range(-1, 2):
        for zz in range(-1, 2):
            block_speed = 0.0
            x, y = i + xx, j + zz
            if 0 <= x < n and 0 <= y < m:
                if grid[x][y] in ['C', 'S']:
                    block_speed = 4.0

            if xx != 0 or zz != 0:
                block_speed /= 4.0

            speed += block_speed

    # Check horizontal and vertical neighbors
    horizontal = False
    vertical = False

    if 0 <= i < n and 0 <= j-1 < m and grid[i][j-1] == 'S':  # west
        horizontal = True
    if 0 <= i < n and 0 <= j+1 < m and grid[i][j+1] == 'S':  # east
        horizontal = True
    if 0 <= i-1 < n and 0 <= j < m and grid[i-1][j] == 'S':  # north
        vertical = True
    if 0 <= i+1 < n and 0 <= j < m and grid[i+1][j] == 'S':  # south
        vertical = True

    if horizontal and vertical:
        speed /= 2.0
    else:
        # Check diagonal neighbors
        diagonal = False
        if 0 <= i-1 < n and 0 <= j-1 < m and grid[i-1][j-1] == 'S':  # west.north
            diagonal = True
        if 0 <= i-1 < n and 0 <= j+1 < m and grid[i-1][j+1] == 'S':  # east.north
            diagonal = True
        if 0 <= i+1 < n and 0 <= j+1 < m and grid[i+1][j+1] == 'S':  # east.south
            diagonal = True
        if 0 <= i+1 < n and 0 <= j-1 < m and grid[i+1][j-1] == 'S':  # west.south
            diagonal = True

        if diagonal:
            speed /= 2.0

    return 1.0 / (floor(25.0/speed) + 1.0)


def check_water_access(grid: Grid) -> bool:
    """Return True if every 'S' and 'C' cell has a 'W' cell within
    Chebyshev distance 4 (i.e. max(|dx|, |dy|) <= 4), matching the
    Minecraft farmland-hydration rule used in main.py."""
    n = len(grid)
    m = len(grid[0])
    for i in range(n):
        for j in range(n):
            if grid[i][j] in ('S', 'C'):
                has_water = False
                for x in range(max(0, i - 4), min(n, i + 5)):
                    for y in range(max(0, j - 4), min(m, j + 5)):
                        if grid[x][y] == 'W':
                            has_water = True
                            break
                    if has_water:
                        break
                if not has_water:
                    return False
    return True


def evaluate(grid: Grid, n: int) -> float:
    if not check_water_access(grid):
        return 0.0
    total = 0
    for i in range(n):
        for j in range(n):
            if grid[i][j] == 'S':
                total += alpha(i, j, grid) * beta(i, j, grid)
    return total

# test grid:

grid = [
    ['C', 'D', 'C'],
    ['D', 'S', 'D'],
    ['C', 'D', 'C']
]

print(evaluate(grid, 3))