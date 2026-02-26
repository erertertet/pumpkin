import random
from evaluate import Grid, CellType, check_water_access, evaluate

N = 9
CENTER = (N // 2, N // 2)   # (4, 4) – always water
CELL_TYPES: list[CellType] = ['S', 'C', 'W', 'D']


# ── helpers ──────────────────────────────────────────────────────────────────

def random_grid() -> Grid:
    """Generate a random N×N grid with the center cell fixed to 'W'."""
    grid: Grid = [
        [random.choice(CELL_TYPES) for _ in range(N)]
        for _ in range(N)
    ]
    grid[CENTER[0]][CENTER[1]] = 'W'
    return grid


def copy_grid(grid: Grid) -> Grid:
    return [row[:] for row in grid]


def print_grid(grid: Grid) -> None:
    for row in grid:
        print(' '.join(row))
    print()


# ── phase 1 : brute-force a valid solution ───────────────────────────────────

def find_valid(max_attempts: int = 100_000) -> Grid:
    """
    Randomly sample grids until check_water_access passes.
    The center cell is pinned to 'W' so at least one water cell always exists.
    """
    for attempt in range(1, max_attempts + 1):
        grid = random_grid()
        if check_water_access(grid):
            print(f"Valid grid found after {attempt} attempt(s).")
            return grid
    raise RuntimeError(f"No valid grid found in {max_attempts} attempts.")


# ── phase 2 : single-block hill-climb ────────────────────────────────────────

def optimise(grid: Grid, max_passes: int = 1000) -> Grid:
    """
    Repeatedly scan every non-center cell and try every alternative cell type.
    Accept the change if it strictly increases evaluate().
    Stop when a full pass yields no improvement.
    """
    best = copy_grid(grid)
    best_score = evaluate(best, N)
    print(f"Starting optimisation  score = {best_score:.6f}")

    for pass_no in range(1, max_passes + 1):
        improved = False
        for i in range(N):
            for j in range(N):
                if (i, j) == CENTER:
                    continue                          # center is always water
                original: CellType = best[i][j]
                for candidate in CELL_TYPES:
                    if candidate == original:
                        continue
                    best[i][j] = candidate
                    if check_water_access(best):
                        score = evaluate(best, N)
                        if score > best_score:
                            best_score = score
                            original = candidate     # keep the improvement
                            improved = True
                            continue
                    # revert
                    best[i][j] = original

        print(f"  pass {pass_no:3d}  score = {best_score:.6f}"
              + ("  (improved)" if improved else "  (no change)"))
        if not improved:
            print("Converged – no further single-block improvement found.")
            break

    return best


# ── main ──────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    random.seed(42)

    # record and only note the best one:

    best_score = 0.0
    best_grid: Grid = []

    for i in range(100):
        random.seed(i)
        print("=== Phase 1: finding a valid grid ===")
        valid = find_valid()
        print_grid(valid)

        print("=== Phase 2: single-block optimisation ===")
        optimised = optimise(valid)
        print()
        print("Final grid:")
        print_grid(optimised)
        score = evaluate(optimised, N)
        print(f"Final score: {score:.6f}")
        if score > best_score:
            best_score = score
            best_grid = copy_grid(optimised)
    print()
    print("Best grid found:")
    print_grid(best_grid)
    print(f"Best score: {best_score:.6f}")
