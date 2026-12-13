import random
import time

ROWS = 9
COLS = 10

puzzle = [
    [2, 0, 0, 0, 0, 0, 0, 0, 0, 2],
    [0, 0, 0, 0, 0, 0, 2, 0, 0, 0],
    [0, 2, 0, 0, 7, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 3, 0, 3, 0],
    [0, 0, 2, 0, 0, 0, 0, 3, 0, 0],
    [2, 0, 0, 4, 0, 0, 0, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    [0, 1, 0, 0, 0, 0, 2, 0, 4, 0]
]

POPULATION_SIZE = 300
GENERATIONS = 3000
MUTATION_RATE = 0.02
STAGNATION_LIMIT = 100

# ---------------------------------------------------------------------------
# Puzzle data (rebuilt by set_puzzle, so the same code works for any grid size)
# ---------------------------------------------------------------------------
N = CLUE = FREE_CELLS = NEIGHBORS = WATER_PROB = None


def set_puzzle(new_puzzle):
    """Load a puzzle and pre-compute everything the fitness function needs."""
    global puzzle, ROWS, COLS, N, CLUE, FREE_CELLS, NEIGHBORS, WATER_PROB

    puzzle = [row[:] for row in new_puzzle]
    ROWS = len(puzzle)
    COLS = len(puzzle[0])
    N = ROWS * COLS

    CLUE = [puzzle[i // COLS][i % COLS] for i in range(N)]     # clue value or 0
    FREE_CELLS = [i for i in range(N) if CLUE[i] == 0]         # cells we may change

    NEIGHBORS = []
    for i in range(N):
        r, c = divmod(i, COLS)
        around = []
        if r > 0:
            around.append(i - COLS)
        if r < ROWS - 1:
            around.append(i + COLS)
        if c > 0:
            around.append(i - 1)
        if c < COLS - 1:
            around.append(i + 1)
        NEIGHBORS.append(around)

    # A solution has exactly sum(clues) land cells, so we know how much water to expect
    land_free = sum(CLUE) - sum(1 for v in CLUE if v > 0)
    WATER_PROB = 1 - land_free / len(FREE_CELLS) if FREE_CELLS else 0.0


set_puzzle(puzzle)


# 1 = water, 0 = land. Clue cells are always land (0).
def create_chromosome():
    """Random chromosome whose water density matches the expected solution."""
    chromosome = [0] * N
    for i in FREE_CELLS:
        if random.random() < WATER_PROB:
            chromosome[i] = 1
    return chromosome


def create_population():
    return [create_chromosome() for _ in range(POPULATION_SIZE)]


def get_components(chromosome, value):
    """Connected groups of cells that hold `value` (4-neighbourhood)."""
    seen = [False] * N
    components = []
    for start in range(N):
        if chromosome[start] != value or seen[start]:
            continue
        seen[start] = True
        stack = [start]
        component = []
        while stack:
            cell = stack.pop()
            component.append(cell)
            for j in NEIGHBORS[cell]:
                if chromosome[j] == value and not seen[j]:
                    seen[j] = True
                    stack.append(j)
        components.append(component)
    return components


def fitness(chromosome):
    """Number of rule violations (0 means a valid Nurikabe solution)."""
    penalty = 0

    # White islands: each must hold exactly one clue and match its size
    
    for island in get_components(chromosome, 0):
        clues = [CLUE[i] for i in island if CLUE[i] > 0]
        if not clues:
            penalty += len(island)
        else:
            penalty += 5 * (len(clues) - 1)
            penalty += abs(len(island) - sum(clues))

    # Water must form one connected network
    water = get_components(chromosome, 1)
    if not water:
        penalty += 1
    else:
        penalty += sum(map(len, water)) - max(map(len, water))

    # No 2x2 pools of water
    for r in range(ROWS - 1):
        base = r * COLS
        for c in range(COLS - 1):
            i = base + c
            if (chromosome[i] and chromosome[i + 1]
                    and chromosome[i + COLS] and chromosome[i + COLS + 1]):
                penalty += 3

    return penalty


def tournament(population, scores, k=3):
    """Tournament selection: return the best of k random individuals."""
    best_index = min(random.sample(range(len(population)), k),
                     key=scores.__getitem__)
    return population[best_index]


def crossover(parent1, parent2):
    """One-point crossover."""
    point = random.randint(1, N - 1)
    return parent1[:point] + parent2[point:]


def mutation(chromosome, rate=MUTATION_RATE):
    """Flip each free cell with probability `rate`."""
    child = chromosome[:]
    for i in FREE_CELLS:
        if random.random() < rate:
            child[i] ^= 1
    return child


def genetic_algorithm(verbose=True):
    population = create_population()
    scores = [fitness(c) for c in population]

    best_score = float("inf")
    stagnation = 0

    for generation in range(GENERATIONS + 1):
        best_index = min(range(len(population)), key=scores.__getitem__)
        best = population[best_index]
        score = scores[best_index]

        if score < best_score:
            best_score = score
            stagnation = 0
        else:
            stagnation += 1

        # Adaptive mutation rate
        rate = 0.03 if stagnation >= STAGNATION_LIMIT else MUTATION_RATE

        if verbose and (generation % 50 == 0 or score == 0):
            print("Generation:", generation,
                  "| Fitness:", score,
                  "| Mutation:", rate)

        if score == 0 or generation == GENERATIONS:
            return best, score, generation

        # Elitism: the best individual always survives
        new_population = [best[:]]
        new_scores = [score]

        # More diversity while the search is stuck
        if stagnation >= STAGNATION_LIMIT:
            for _ in range(POPULATION_SIZE // 10):
                chromosome = create_chromosome()
                new_population.append(chromosome)
                new_scores.append(fitness(chromosome))

        while len(new_population) < POPULATION_SIZE:
            parent1 = tournament(population, scores)
            parent2 = tournament(population, scores)
            child = mutation(crossover(parent1, parent2), rate)
            new_population.append(child)
            new_scores.append(fitness(child))

        population = new_population
        scores = new_scores


# Kept so older code that calls selection() still works
def selection(population, evaluate=fitness):
    candidates = random.sample(population, 3)
    return min(candidates, key=evaluate)


def display_solution(chromosome, title=None):
    """Print the grid with a frame and column numbers."""
    if title:
        print(f"\n{title}")
    print("   " + "".join(f"{c + 1:^3}" for c in range(COLS)))
    print("  +" + "---" * COLS + "+")
    for r in range(ROWS):
        row = ""
        for c in range(COLS):
            i = r * COLS + c
            if CLUE[i] > 0:
                row += f" {CLUE[i]} "
            elif chromosome[i] == 1:
                row += " # "
            else:
                row += " . "
        print(f"{r + 1} |{row}|")
    print("  +" + "---" * COLS + "+")
    print("  # = water, . = land, number = island clue")


if __name__ == "__main__":
    print("Starting Genetic Algorithm...\n")

    start_time = time.perf_counter()
    solution, score, generation = genetic_algorithm()
    end_time = time.perf_counter()

    print("\nFinal Results")
    print("------------------------")
    if score == 0:
        print("Solution found successfully!")
    else:
        print("No perfect solution found.")
    print("Final Fitness:", score)
    print("Generations:", generation)
    print("Execution Time:", round(end_time - start_time, 4), "seconds")

    print("\nBest Grid:")
    display_solution(solution)
