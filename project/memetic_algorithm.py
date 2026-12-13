import random
import time

# The MA reuses the GA building blocks (representation, fitness, crossover, ...)
import genetic_algorithm as ga
from genetic_algorithm import (
    create_chromosome, get_components, fitness,
    tournament, crossover, mutation, display_solution, set_puzzle,
)

POPULATION_SIZE = 300
GENERATIONS = 3000
MUTATION_RATE = 0.02
STAGNATION_LIMIT = 100

LOCAL_SEARCH_RATE = 0.3   # fraction of children that receive local search
LOCAL_SEARCH_STEPS = 5    # max improvement passes per child


def create_population():
    return [create_chromosome() for _ in range(POPULATION_SIZE)]


def defect_cells(chromosome):
    """Cells that take part in a rule violation (the only ones worth flipping)."""
    rows, cols = ga.ROWS, ga.COLS
    clue, neighbors = ga.CLUE, ga.NEIGHBORS
    bad = set()

    # 2x2 pools of water
    for r in range(rows - 1):
        base = r * cols
        for c in range(cols - 1):
            i = base + c
            if (chromosome[i] and chromosome[i + 1]
                    and chromosome[i + cols] and chromosome[i + cols + 1]):
                bad.update((i, i + 1, i + cols, i + cols + 1))

    # Islands with no clue, several clues, or the wrong size
    for island in get_components(chromosome, 0):
        clues = [clue[i] for i in island if clue[i] > 0]
        if len(clues) != 1 or len(island) != clues[0]:
            for cell in island:
                bad.add(cell)
                bad.update(neighbors[cell])

    # Water that is cut off from the main water network
    water = get_components(chromosome, 1)
    if len(water) > 1:
        largest = max(water, key=len)
        for component in water:
            if component is largest:
                continue
            for cell in component:
                bad.add(cell)
                bad.update(neighbors[cell])

    return [i for i in bad if clue[i] == 0]


def local_search(chromosome, max_steps=None):
    """Deterministic repair: flip only cells involved in a violation and keep
    every flip that lowers the fitness (e.g. a 2x2 pool becomes land)."""
    if max_steps is None:
        max_steps = LOCAL_SEARCH_STEPS

    best = chromosome[:]
    best_score = fitness(best)

    for _ in range(max_steps):
        if best_score == 0:
            break

        improved = False
        for i in sorted(defect_cells(best)):
            best[i] ^= 1
            score = fitness(best)
            if score < best_score:
                best_score = score
                improved = True
                if score == 0:
                    break
            else:
                best[i] ^= 1          # undo, the flip did not help

        if not improved:
            break

    return best


def genetic_algorithm(verbose=True):
    """Memetic algorithm: GA + local search on the children."""
    population = [local_search(c) for c in create_population()]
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

        rate = 0.03 if stagnation >= STAGNATION_LIMIT else MUTATION_RATE

        if verbose and (generation % 50 == 0 or score == 0):
            print("Generation:", generation,
                  "| Fitness:", score,
                  "| Mutation:", rate)

        if score == 0 or generation == GENERATIONS:
            return best, score, generation

        new_population = [best[:]]
        new_scores = [score]

        if stagnation >= STAGNATION_LIMIT:
            for _ in range(POPULATION_SIZE // 10):
                chromosome = local_search(create_chromosome())
                new_population.append(chromosome)
                new_scores.append(fitness(chromosome))

        while len(new_population) < POPULATION_SIZE:
            parent1 = tournament(population, scores)
            parent2 = tournament(population, scores)
            child = mutation(crossover(parent1, parent2), rate)

            if random.random() < LOCAL_SEARCH_RATE:
                child = local_search(child)

            new_population.append(child)
            new_scores.append(fitness(child))

        population = new_population
        scores = new_scores


if __name__ == "__main__":
    print("Starting Memetic Algorithm...\n")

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
