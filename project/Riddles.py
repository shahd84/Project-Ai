"""Puzzle set used in the experiments.

Each puzzle is a grid: a number is an island clue, 0 is an empty cell.
"""

PUZZLES = {
    # Small: 5x5
    "5x5": [
        [1, 0, 1, 0, 1],
        [0, 0, 0, 0, 0],
        [1, 0, 0, 0, 0],
        [0, 0, 2, 0, 3],
        [0, 2, 0, 0, 0],
    ],
    # Medium: 6x6
    "6x6": [
        [0, 2, 0, 1, 0, 1],
        [0, 0, 0, 0, 0, 0],
        [2, 0, 0, 2, 0, 0],
        [0, 0, 0, 0, 0, 2],
        [0, 0, 0, 0, 0, 0],
        [2, 0, 2, 0, 2, 0],
    ],
    # Large: the puzzle from the course description (9 rows x 10 columns)
    "9x10": [
        [2, 0, 0, 0, 0, 0, 0, 0, 0, 2],
        [0, 0, 0, 0, 0, 0, 2, 0, 0, 0],
        [0, 2, 0, 0, 7, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 3, 0, 3, 0],
        [0, 0, 2, 0, 0, 0, 0, 3, 0, 0],
        [2, 0, 0, 4, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 1, 0, 0, 0, 0, 2, 0, 4, 0],
    ],
}


if __name__ == "__main__":
    for name, grid in PUZZLES.items():
        clues = [v for row in grid for v in row if v > 0]
        print(f"{name}: {len(grid)} rows x {len(grid[0])} cols, "
              f"{len(clues)} clues, land cells in solution = {sum(clues)}")
