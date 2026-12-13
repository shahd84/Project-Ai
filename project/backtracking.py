import time

row = 9
column = 10
symbols = {-2: " B ", -1: " W ", 0: " . "}
calls = 10000
def create_board(rows, cols):
    return [[0 for _ in range(cols)] for _ in range(rows)]

def visualize_board(board, title="Nurikabe", step_num=None):
    rows = len(board)
    cols = len(board[0]) if board else 0

    if step_num is not None:
        print(f"\n{'=' * 20} {title} - Step {step_num} {'=' * 20}")
    else:
        print(f"\n{'=' * 20} {title} {'=' * 20}")

    print("   ", end="")
    for j in range(cols):
        print(f" {j + 1} ", end="")
    print()
    print("  +" + "---" * cols + "+")

    for i in range(rows):
        print(f"{i + 1} |", end="")
        for j in range(cols):
            value = board[i][j]
            symbol = f" {value} " if value > 0 else symbols.get(value, " X ")
            print(symbol, end="")
        print("|")

    print("  +" + "---" * cols + "+")

def enter_puzzle(rows=row, cols=column):
    board = create_board(rows, cols)

    while True:
        raw_row = input("\nPlease enter the row or 'ok' to finish: ").strip().lower()
        if raw_row == "ok":
            return board

        try:
            r = int(raw_row)
        except ValueError:
            print("Invalid row. Enter a number or 'ok'.")
            continue

        if not 1 <= r <= rows:
            print("Invalid row. Please try again.")
            continue

        try:
            c = int(input("Please enter the column: "))
            if not 1 <= c <= cols:
                print("Invalid column. Please try again.")
                continue

            value = int(input("Please enter the island clue value: "))
            if value < 1:
                print("Clue must be a positive integer.")
                continue
        except ValueError:
            print("Please enter valid integer values.")
            continue

        if board[r - 1][c - 1] != 0:
            print("That cell already contains a clue.")
            continue

        board[r - 1][c - 1] = value
        visualize_board(board)
BLACK = -2
WHITE = -1
EMPTY = 0

def _dimensions(board):
    if not board or not board[0]:
        raise ValueError("Board must be a non-empty grid")
    cols = len(board[0])
    if any(len(r) != cols for r in board):
        raise ValueError("Board must be rectangular")
    return len(board), cols

def get_neighbors(board, i, j):
    rows, cols = _dimensions(board)
    neighbors = []
    for di, dj in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        ni, nj = i + di, j + dj
        if 0 <= ni < rows and 0 <= nj < cols:
            neighbors.append((ni, nj))
    return neighbors

def _is_white(value):
    return value == WHITE or value > 0

def _white_components(board):
    rows, cols = _dimensions(board)
    visited = set()
    components = []

    for i in range(rows):
        for j in range(cols):
            if not _is_white(board[i][j]) or (i, j) in visited:
                continue

            stack = [(i, j)]
            visited.add((i, j))
            component = []

            while stack:
                x, y = stack.pop()
                component.append((x, y))
                for nx, ny in get_neighbors(board, x, y):
                    if (nx, ny) not in visited and _is_white(board[nx][ny]):
                        visited.add((nx, ny))
                        stack.append((nx, ny))

            components.append(component)

    return components

def _check_partial_islands(board):
    for component in _white_components(board):
        clues = [board[i][j] for i, j in component if board[i][j] > 0]
        if len(clues) > 1:
            return False
        if len(clues) == 1 and len(component) > clues[0]:
            return False
    return True

def _check_no_black_2x2(board):
    rows, cols = _dimensions(board)
    for i in range(rows - 1):
        for j in range(cols - 1):
            if (board[i][j] == BLACK and
                    board[i + 1][j] == BLACK and
                    board[i][j + 1] == BLACK and
                    board[i + 1][j + 1] == BLACK):
                return False
    return True

def _check_black_connected(board):
    rows, cols = _dimensions(board)
    black_cells = [
        (i, j)
        for i in range(rows)
        for j in range(cols)
        if board[i][j] == BLACK
    ]
    if len(black_cells) <= 1:
        return True

    visited = {black_cells[0]}
    stack = [black_cells[0]]
    while stack:
        i, j = stack.pop()
        for ni, nj in get_neighbors(board, i, j):
            if board[ni][nj] == BLACK and (ni, nj) not in visited:
                visited.add((ni, nj))
                stack.append((ni, nj))
    return len(visited) == len(black_cells)

def is_safe(board, i, j, value, verbose=False):
    try:
        rows, cols = _dimensions(board)
    except (TypeError, ValueError):
        return False

    if not (0 <= i < rows and 0 <= j < cols):
        return False
    if board[i][j] != EMPTY or value not in (WHITE, BLACK):
        return False

    board[i][j] = value
    try:
        safe = _check_partial_islands(board) and _check_no_black_2x2(board)
    finally:
        board[i][j] = EMPTY

    if verbose:
        status = "SAFE" if safe else "REJECTED"
        print(f"{status}: ({i + 1}, {j + 1}) = {value}")
    return safe

def is_the_solve_correct(board):
    try:
        rows, cols = _dimensions(board)
        for i in range(rows):
            for j in range(cols):
                value = board[i][j]
                if value == EMPTY or value < BLACK:
                    return False
        for component in _white_components(board):
            clues = [board[i][j] for i, j in component if board[i][j] > 0]
            if len(clues) != 1 or len(component) != clues[0]:
                return False
        return _check_no_black_2x2(board) and _check_black_connected(board)
    except (TypeError, ValueError, IndexError):
        return False
def solve_nurikabe_dfs(board, verbose=False, show_steps=False, max_calls=calls):
    rows, cols = _dimensions(board)
    stats = {
        "recursive_calls": 0,
        "backtracks": 0,
        "safe_checks": 0,
        "start_time": time.time(),
    }

    original_board = [r[:] for r in board]

    if verbose:
        print(f"\nStarting Nurikabe DFS Solver for {rows}x{cols} board")
        print("Strategy: Depth-First Search with Backtracking")
        print("=" * 60)

    def solve_recursive(current_board):
        stats["recursive_calls"] += 1

        if stats["recursive_calls"] > max_calls:
            return False

        if verbose:
            print(f"\n--- Recursive Call #{stats['recursive_calls']} ---")
        for i in range(rows):
            for j in range(cols):
                if current_board[i][j] != EMPTY:
                    continue

                if verbose:
                    print(f"Attempting ({i + 1}, {j + 1})...")

                for value in (WHITE, BLACK):
                    stats["safe_checks"] += 1

                    if not is_safe(current_board, i, j, value, verbose=False):
                        if verbose:
                            print(f"Rejected {value} at ({i + 1}, {j + 1})")
                        continue

                    current_board[i][j] = value

                    if show_steps:
                        visualize_board(
                            current_board,
                            f"Step {stats['recursive_calls']}",
                            stats["recursive_calls"],
                        )

                    if solve_recursive(current_board):
                        return True

                    current_board[i][j] = EMPTY
                    stats["backtracks"] += 1

                    if show_steps:
                        print(f"Backtracked from ({i + 1}, {j + 1})")
                return False
        return is_the_solve_correct(current_board)

    success = solve_recursive(board)
    if not success:
        for i in range(rows):
            board[i][:] = original_board[i]

    stats["end_time"] = time.time()
    stats["total_time"] = stats["end_time"] - stats["start_time"]

    if verbose:
        print("\nSOLUTION STATISTICS:")
        print(f"Solution found: {success}")
        print(f"Recursive calls: {stats['recursive_calls']}")
        print(f"Backtracks: {stats['backtracks']}")
        print(f"Safety checks: {stats['safe_checks']}")
        print(f"Total time: {stats['total_time']:.4f} seconds")

    return board, success, stats
if __name__ == "__main__":
    puzzle = enter_puzzle(row, column)
    visualize_board(puzzle, "Initial Puzzle")

    solved_board, success, statistics = solve_nurikabe_dfs(
        puzzle,
        verbose=True,
        show_steps=False,
        max_calls=calls,
    )

    if success:
        visualize_board(solved_board, "Solved Nurikabe")
    else:
        print("No solution found within the search limit.")
