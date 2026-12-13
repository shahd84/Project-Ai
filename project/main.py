"""Integration: runs Backtracking, GA and MA through ONE common interface.

Every algorithm is wrapped by a function that takes a puzzle and returns the
same result dictionary, so timing, success and logging are done in one place.
Run:  python main.py
"""
import copy
import csv
import time

import backtracking as bt
import genetic_algorithm as ga
import memetic_algorithm as ma
from Riddles import PUZZLES

# ----------------------------- Settings ------------------------------------
PUZZLES_TO_RUN = ["5x5", "6x6", "9x10"]            # keys of PUZZLES
ALGORITHMS_TO_RUN = ["Backtracking", "GA", "MA"]   # any subset

RUNS = 5              # runs for GA and MA (they are random). Backtracking runs once
GENERATIONS = 500      # max generations for GA / MA
POPULATION = 100       # population size for GA / MA
BT_MAX_CALLS = 10000   # search limit for Backtracking
SAVE_CSV = "results.csv"
# ---------------------------------------------------------------------------

for module in (ga, ma):
    module.GENERATIONS = GENERATIONS
    module.POPULATION_SIZE = POPULATION


# ---------- Common board format (same as the Backtracking board) ----------
# number = island clue, -1 = land (white), -2 = water (black), 0 = empty
def chromosome_to_board(chromosome, puzzle):
    cols = len(puzzle[0])
    board = []
    for r in range(len(puzzle)):
        row = []
        for c in range(cols):
            clue = puzzle[r][c]
            if clue > 0:
                row.append(clue)
            else:
                row.append(-2 if chromosome[r * cols + c] == 1 else -1)
        board.append(row)
    return board


def show_board(board, title):
    cols = len(board[0])
    print(f"\n{title}")
    print("   " + "".join(f"{c + 1:^3}" for c in range(cols)))
    print("  +" + "---" * cols + "+")
    for r, row in enumerate(board):
        cells = ""
        for v in row:
            if v > 0:
                cells += f" {v} "
            elif v == -2:
                cells += " # "
            elif v == -1:
                cells += " . "
            else:
                cells += " ? "
        print(f"{r + 1} |{cells}|")
    print("  +" + "---" * cols + "+")
    print("  # = water, . = land, number = island clue")


# ---------- One wrapper per algorithm, all return the same dictionary -----
def run_backtracking(puzzle):
    board = copy.deepcopy(puzzle)
    start = time.perf_counter()
    solved_board, success, stats = bt.solve_nurikabe_dfs(board, max_calls=BT_MAX_CALLS)
    elapsed = time.perf_counter() - start
    return {"board": solved_board if success else None, "time": elapsed,
            "fitness": None, "iterations": stats["recursive_calls"]}


def _run_evolutionary(module, puzzle):
    module.set_puzzle(puzzle)
    start = time.perf_counter()
    chromosome, score, generation = module.genetic_algorithm(verbose=False)
    elapsed = time.perf_counter() - start
    board = chromosome_to_board(chromosome, puzzle) if score == 0 else None
    return {"board": board, "time": elapsed,
            "fitness": score, "iterations": generation}


def run_ga(puzzle):
    return _run_evolutionary(ga, puzzle)


def run_ma(puzzle):
    return _run_evolutionary(ma, puzzle)


ALGORITHMS = {"Backtracking": run_backtracking, "GA": run_ga, "MA": run_ma}


def solve(algorithm, puzzle):
    """Run one algorithm once and check its answer with the same checker."""
    result = ALGORITHMS[algorithm](puzzle)
    # Independent check of the 3 Nurikabe rules (from the Backtracking file)
    result["solved"] = (result["board"] is not None
                        and bt.is_the_solve_correct(result["board"]))
    return result


# ------------------------------- Experiment --------------------------------
rows = []          # one row per run, saved to CSV
best_boards = {}   # (puzzle, algorithm) -> a solved board

for puzzleName in PUZZLES_TO_RUN:
    puzzle = PUZZLES[puzzleName]
    print(f"\n\n********************* Puzzle {puzzleName} *************************\n\n")

    for algorithm in ALGORITHMS_TO_RUN:
        n_runs = 1 if algorithm == "Backtracking" else RUNS
        for run in range(1, n_runs + 1):
            result = solve(algorithm, puzzle)
            rows.append({
                "puzzle": puzzleName, "algorithm": algorithm, "run": run,
                "solved": result["solved"], "time_s": round(result["time"], 3),
                "fitness": result["fitness"], "iterations": result["iterations"],
            })
            if result["solved"]:
                best_boards.setdefault((puzzleName, algorithm), result["board"])
            print(f"  {algorithm:<13} run {run}/{n_runs}: "
                  f"{'solved' if result['solved'] else 'NOT solved'}, "
                  f"{result['time']:.2f}s")

# ------------------------------ Summary table ------------------------------
print("\n" + "*" * 70)
print(f"{'Puzzle':<8}{'Algorithm':<14}{'Success':<10}{'Avg time (s)':<14}"
      f"{'Avg iterations':<16}")
print("_" * 70)
for puzzleName in PUZZLES_TO_RUN:
    for algorithm in ALGORITHMS_TO_RUN:
        group = [r for r in rows if r["puzzle"] == puzzleName and r["algorithm"] == algorithm]
        wins = sum(r["solved"] for r in group)
        avg_time = sum(r["time_s"] for r in group) / len(group)
        avg_iter = sum(r["iterations"] for r in group) / len(group)
        print(f"{puzzleName:<8}{algorithm:<14}{f'{wins}/{len(group)}':<10}"
              f"{avg_time:<14.2f}{avg_iter:<16.0f}")
    print("-" * 70)
print("*" * 70)
print("Iterations = recursive calls (Backtracking) or generations (GA / MA)")

# ------------------------------ Save + show --------------------------------
with open(SAVE_CSV, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    writer.writeheader()
    writer.writerows(rows)
print(f"\nAll runs saved to {SAVE_CSV}")

largest = PUZZLES_TO_RUN[-1]
for algorithm in ALGORITHMS_TO_RUN:
    board = best_boards.get((largest, algorithm))
    if board is not None:
        show_board(board, f"{algorithm} solution for {largest}")
    else:
        print(f"\n{algorithm}: no solution found for {largest}")
