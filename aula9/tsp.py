"""ILS e Simulated Annealing para as instâncias EUC_2D da TSPLIB."""
import argparse
import csv
from math import exp, hypot
from pathlib import Path
from time import process_time

import numpy as np
from numba import njit


def load_instance(path):
    """Matriz simétrica com arredondamento EUC_2D da TSPLIB."""
    header, section = Path(path).read_text().split("NODE_COORD_SECTION", 1)
    metadata = dict(line.split(":", 1) for line in header.splitlines() if ":" in line)
    metadata = {key.strip(): value.strip() for key, value in metadata.items()}
    if metadata.get("EDGE_WEIGHT_TYPE") != "EUC_2D":
        raise ValueError("A instância deve usar a métrica EUC_2D.")
    points = {}
    for line in section.split("EOF", 1)[0].splitlines():
        if line.strip():
            city, x, y = line.split()
            points[int(city)] = (float(x), float(y))
    n = int(metadata["DIMENSION"])
    if n < 4 or set(points) != set(range(1, n + 1)):
        raise ValueError("A instância deve conter pelo menos quatro cidades numeradas de 1 a n.")
    distances = np.zeros((n, n), dtype=np.int64)
    for i in range(n):
        x, y = points[i + 1]
        for j in range(i):
            u, v = points[j + 1]
            distances[i, j] = distances[j, i] = int(hypot(x-u, y-v) + 0.5)
    return metadata["NAME"], distances


@njit
def random_uint(state):
    """xorshift64*, com a mesma sequência da implementação do grupo em C."""
    value = state[0]
    value ^= value >> np.uint64(12)
    value ^= value << np.uint64(25)
    value ^= value >> np.uint64(27)
    state[0] = value
    return value * np.uint64(2685821657736338717)


@njit
def random_index(state, size):
    return int(random_uint(state) % np.uint64(size))


@njit
def random_unit(state):
    return (random_uint(state) >> np.uint64(11)) * (1.0 / 2**53)


@njit
def tour_cost(tour, distances):
    cost = 0
    for i in range(len(tour)):
        cost += distances[tour[i-1], tour[i]]
    return cost


@njit
def reverse_segment(tour, left, right):
    while left < right:
        tour[left], tour[right] = tour[right], tour[left]
        left += 1
        right -= 1


@njit
def two_opt_delta(tour, distances, i, j):
    a, b = tour[i], tour[i+1]
    c, d = tour[j], tour[(j+1) % len(tour)]
    return distances[a, c] + distances[b, d] - distances[a, b] - distances[c, d]


@njit
def relocate_segment(tour, distances):
    """Aplica a primeira melhoria Or-opt, inclusive segmentos que cruzam o fim."""
    n = len(tour)
    for size in range(1, min(3, n-3) + 1):
        for start in range(n):
            prev, first = tour[start-1], tour[start]
            last, after = tour[(start+size-1) % n], tour[(start+size) % n]
            saved = distances[prev, first] + distances[last, after] - distances[prev, after]
            for k in range(n):
                offset = (k-start+n) % n
                if offset < size or offset == n-1:
                    continue
                u, v = tour[k], tour[(k+1) % n]
                forward = distances[u, first] + distances[last, v] - distances[u, v]
                reverse = distances[u, last] + distances[first, v] - distances[u, v]
                if min(forward, reverse) >= saved:
                    continue
                reordered = np.empty_like(tour)
                i = 0
                for offset in range(n-size):
                    city = tour[(start+size+offset) % n]
                    reordered[i] = city
                    i += 1
                    if city == u:
                        for position in range(size):
                            step = size-1-position if reverse < forward else position
                            reordered[i] = tour[(start+step) % n]
                            i += 1
                tour[:] = reordered
                return True
    return False


@njit
def local_search(tour, distances):
    n = len(tour)
    while True:
        improved = False
        for i in range(n-1):
            for j in range(i+2, n):
                if i == 0 and j == n-1:
                    continue
                if two_opt_delta(tour, distances, i, j) < 0:
                    reverse_segment(tour, i+1, j)
                    improved = True
        if not relocate_segment(tour, distances) and not improved:
            return


@njit
def nearest_neighbor(distances, state):
    n = len(distances)
    tour = np.empty(n, dtype=np.int64)
    used = np.zeros(n, dtype=np.bool_)
    tour[0] = random_index(state, n)
    used[tour[0]] = True
    for i in range(1, n):
        current = tour[i-1]
        closest = -1
        for city in range(n):
            if not used[city] and (closest == -1 or distances[current, city] < distances[current, closest]):
                closest = city
        tour[i] = closest
        used[closest] = True
    return tour


@njit
def ils(distances, state, iterations, curve, step):
    current = nearest_neighbor(distances, state)
    local_search(current, distances)
    cost = tour_cost(current, distances)
    best, best_cost = current.copy(), cost
    curve[0] = best_cost
    n = len(current)
    for iteration in range(1, iterations + 1):
        # Double-bridge: troca os dois blocos centrais.
        a = 1 + random_index(state, n-3)
        b = a + 1 + random_index(state, n-a-2)
        c = b + 1 + random_index(state, n-b-1)
        candidate = np.concatenate((current[:a], current[b:c], current[a:b], current[c:]))
        local_search(candidate, distances)
        candidate_cost = tour_cost(candidate, distances)
        if candidate_cost <= cost:
            current, cost = candidate, candidate_cost
            if cost < best_cost:
                best, best_cost = current.copy(), cost
        if iteration % step == 0:
            curve[iteration // step] = best_cost
    return best, best_cost


@njit
def initial_temperature(tour, distances, state, cost):
    n = len(tour)
    positive, count = 0, 0
    for _ in range(2000):
        i = random_index(state, n-1)
        j = i + 2 + random_index(state, n)
        if j < n and (i != 0 or j != n-1):
            delta = two_opt_delta(tour, distances, i, j)
            if delta > 0:
                positive += delta
                count += 1
    return positive / count if count else max(0.05, cost / n * 0.1)


@njit
def simulated_annealing(distances, state, iterations, curve, step):
    n = len(distances)
    current = np.arange(n, dtype=np.int64)
    for i in range(n-1, 0, -1):
        j = random_index(state, i+1)
        current[i], current[j] = current[j], current[i]
    cost = tour_cost(current, distances)
    best, best_cost = current.copy(), cost
    curve[0] = best_cost
    temperature = initial_temperature(current, distances, state, cost)
    cooling_rate = (0.05 / temperature) ** (1.0 / iterations)
    for iteration in range(1, iterations+1):
        i = random_index(state, n-1)
        j = i + 2 + random_index(state, n-i-1)
        if j < n and (i != 0 or j != n-1):
            delta = two_opt_delta(current, distances, i, j)
            if delta < 0 or random_unit(state) < exp(-delta / temperature):
                reverse_segment(current, i+1, j)
                cost += delta
                if cost < best_cost:
                    best, best_cost = current.copy(), cost
        temperature *= cooling_rate
        if iteration % step == 0:
            curve[iteration // step] = best_cost
    local_search(best, distances)
    return best, tour_cost(best, distances)


METHODS = {"ils": ils, "sa": simulated_annealing}


def solve(distances, method, seed, iterations):
    if iterations <= 0 or seed < 0:
        raise ValueError("Use semente não negativa e número positivo de iterações.")
    initial_state = (seed * 0x9E3779B97F4A7C15 + 88172645463325252) % 2**64
    state = np.array([initial_state or 1], dtype=np.uint64)
    for _ in range(10):
        random_uint(state)
    step = max(1, iterations // 100)
    curve = np.empty(iterations // step + 1, dtype=np.int64)
    start = process_time()
    tour, cost = METHODS[method](distances, state, iterations, curve, step)
    elapsed = process_time() - start
    if sorted(tour.tolist()) != list(range(len(distances))) or tour_cost(tour, distances) != cost:
        raise RuntimeError("Rota ou custo inconsistente.")
    history = [(i*step, value) for i, value in enumerate(curve) if i*step < iterations]
    history.append((iterations, cost))
    return cost, elapsed, " ".join(str(city+1) for city in tour), history


def warm_up():
    """Compila os dois métodos antes das medições de CPU."""
    distances = np.ones((4, 4), dtype=np.int64)
    for method in METHODS:
        solve(distances, method, 1, 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("instance", type=Path)
    parser.add_argument("method", choices=METHODS)
    parser.add_argument("seed", type=int)
    parser.add_argument("iterations", type=int)
    parser.add_argument("curve", type=Path, nargs="?")
    args = parser.parse_args()
    name, distances = load_instance(args.instance)
    warm_up()
    cost, elapsed, tour, history = solve(distances, args.method, args.seed, args.iterations)
    if args.curve:
        with args.curve.open("w", newline="") as target:
            writer = csv.writer(target)
            writer.writerow(["iter", "best"])
            writer.writerows(history)
    print(f"{name},{args.method},{args.seed},{cost},{elapsed:.3f},{tour}")


if __name__ == "__main__":
    main()
