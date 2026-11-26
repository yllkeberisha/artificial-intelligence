"""Synthetic benchmark for the ESA SpOC3 torso-decomposition objective.

Run from this folder: python torso_demo.py

The graph is synthetic (20 vertices). A chromosome is a vertex ordering and a
cutoff t. Eliminating a vertex makes its current neighbors a clique (fill-in),
then removes the vertex. Fitness is (maximum degree among elimination steps
step >= t, t), with both objectives minimized by the official evaluator.
"""

from itertools import combinations
import random


def evaluate(graph, order, t, verbose=False):
    """Evaluate one ordering and return (max_degree_after_t, t)."""
    torso = [set(neighbors) for neighbors in graph]
    largest_degree = 0

    if verbose:
        print(f"\nRenditja={order}, t={t}")
        print("Hapi | nyja hiqet | fqinjte aktuale | fill edges | degree | max pas t")

    for step, vertex in enumerate(order):
        neighbors = sorted(torso[vertex])
        degree = len(neighbors)
        fill_edges = []

        # Make the current neighbors of the eliminated vertex a clique.
        for u, v in combinations(neighbors, 2):
            if v not in torso[u]:
                torso[u].add(v)
                torso[v].add(u)
                fill_edges.append((u, v))

        if step >= t:
            largest_degree = max(largest_degree, degree)

        if verbose:
            print(f"{step:>4} | {vertex:>10} | {str(neighbors):>20} | "
                  f"{str(fill_edges):>10} | {degree:>6} | {largest_degree:>10}")

        # Delete the eliminated vertex after adding fill edges.
        for u in neighbors:
            torso[u].discard(vertex)
        torso[vertex].clear()

    return largest_degree, t


def hypervolume_2d_min(points, reference):
    """Exact dominated hypervolume for 2D minimization points."""
    # Discard points outside the reference box and dominated points.
    valid = [(x, y) for x, y in points
             if x <= reference[0] and y <= reference[1]]
    front = [p for p in set(valid) if not any(
        q != p and q[0] <= p[0] and q[1] <= p[1] for q in valid
    )]
    # Sort left-to-right. Each point contributes a non-overlapping rectangle
    # up to the next point's x coordinate (or the reference boundary).
    front.sort()
    area = 0
    for i, (x, y) in enumerate(front):
        next_x = front[i + 1][0] if i + 1 < len(front) else reference[0]
        area += max(0, next_x - x) * max(0, reference[1] - y)
    return area, front


def dominates(a, b):
    """Whether objective pair a Pareto-dominates pair b (minimization)."""
    return a[0] <= b[0] and a[1] <= b[1] and a != b


def hill_climbing(graph, start_order, start_t, seed=7, max_restarts=12):
    """Multi-start Pareto hill climbing using swap and cutoff neighbors."""
    rng = random.Random(seed)
    n = len(graph)
    archive = {}  # score pair -> one ordering achieving it
    print("\n=== HILL CLIMBING: LOG I KERKIMIT ===")

    for restart in range(max_restarts):
        if restart == 0:
            order = list(start_order)
            t = start_t
        else:
            order = list(range(n))
            rng.shuffle(order)
            t = rng.randrange(n)

        current = (evaluate(graph, order, t), tuple(order))
        start_fitness = current[0]

        while True:
            candidate_states = []
            # Neighborhood operators: swap any two vertices; increment/decrement t.
            for i, j in combinations(range(n), 2):
                neighbor_order = order.copy()
                neighbor_order[i], neighbor_order[j] = neighbor_order[j], neighbor_order[i]
                neighbor_score = evaluate(graph, neighbor_order, t)
                candidate_states.append((neighbor_score, tuple(neighbor_order), f"swap {i}<->{j}"))
            for new_t in (t - 1, t + 1):
                if 0 <= new_t < n:
                    candidate_states.append((evaluate(graph, order, new_t), tuple(order), f"t={new_t}"))

            # Keep nondominated candidates that improve the current state.
            improving = [c for c in candidate_states
                         if dominates(c[0], current[0])]
            if not improving:
                archive.setdefault(current[0], current[1])
                break

            # Deterministic tie-break: choose the candidate with best sum,
            # then degree, then t. The archive still preserves Pareto points.
            chosen = min(improving, key=lambda c: (sum(c[0]), c[0][0], c[0][1]))
            archive.setdefault(current[0], current[1])
            order = list(chosen[1])
            t = chosen[0][1]
            current = (chosen[0], chosen[1])
            archive.setdefault(current[0], current[1])

        print(f"Nisja {restart + 1:>2}: fitness {start_fitness} -> {current[0]}")

    # Return only the nondominated solutions found by the search.
    front = {score: order for score, order in archive.items()
             if not any(dominates(other, score) for other in archive)}
    return front


def simulated_annealing(graph, start_order, start_t, seed=19,
                        iterations=250, initial_temp=2.0, cooling=0.985):
    """Simulated annealing for a scalarized (degree, t) objective.

    The scalar objective is degree + t. The official hypervolume is then
    computed from the nondominated candidates visited during the run.
    """
    rng = random.Random(seed)
    n = len(graph)
    order = list(start_order)
    t = start_t
    current = evaluate(graph, order, t)
    best = current
    visited = {current: tuple(order)}
    temperature = initial_temp

    print("\n=== SIMULATED ANNEALING: LOG I KERKIMIT ===")
    print(f"Nisja: order={tuple(order)}, t={t}, fitness={current}, score scalar={sum(current)}")

    for step in range(1, iterations + 1):
        candidate_order = order.copy()
        candidate_t = t
        if rng.random() < 0.85:
            i, j = rng.sample(range(n), 2)
            candidate_order[i], candidate_order[j] = candidate_order[j], candidate_order[i]
            operator = f"swap {i}<->{j}"
        else:
            candidate_t = max(0, min(n - 1, t + rng.choice((-1, 1))))
            operator = f"t -> {candidate_t}"

        candidate = evaluate(graph, candidate_order, candidate_t)
        delta = sum(candidate) - sum(current)
        accepted = delta <= 0 or rng.random() < pow(2.718281828, -delta / temperature)
        if accepted:
            order, t, current = candidate_order, candidate_t, candidate
        visited.setdefault(candidate, tuple(candidate_order))
        if sum(current) < sum(best) or (sum(current) == sum(best) and current < best):
            best = current

        if step <= 8 or step % 50 == 0 or step == iterations:
            print(f"iter={step:>3} T={temperature:.3f} {operator:<10} "
                  f"cand={candidate} delta={delta:+d} "
                  f"{'pranohet' if accepted else 'refuzohet'} current={current} best={best}")
        temperature *= cooling

    # Keep the best known ordering for each objective pair, then its Pareto set.
    front = {score_pair: order_value for score_pair, order_value in visited.items()
             if not any(dominates(other, score_pair) for other in visited)}
    return front


def grasp(graph, iterations=30, seed=31, alpha=0.5):
    """GRASP: randomized greedy elimination followed by swap local search."""
    rng = random.Random(seed)
    n = len(graph)
    archive = {}
    print("\n=== GRASP: LOG I KERKIMIT ===")

    for iteration in range(1, iterations + 1):
        torso = [set(neighbors) for neighbors in graph]
        remaining = set(range(n))
        order = []

        # Greedily eliminate a low-degree vertex, choosing randomly from the
        # restricted candidate list of vertices close to the current minimum.
        while remaining:
            degrees = {v: len(torso[v] & remaining) for v in remaining}
            low, high = min(degrees.values()), max(degrees.values())
            cutoff = low + alpha * (high - low)
            rcl = [v for v in remaining if degrees[v] <= cutoff]
            vertex = rng.choice(rcl)
            neighbors = sorted(torso[vertex] & remaining)
            for u, v in combinations(neighbors, 2):
                torso[u].add(v)
                torso[v].add(u)
            order.append(vertex)
            remaining.remove(vertex)

        t = rng.randrange(n)
        current = evaluate(graph, order, t)
        # Local improvement: best strict Pareto-dominating swap or t change.
        moves = 0
        while True:
            candidates = []
            for i, j in combinations(range(n), 2):
                candidate_order = order.copy()
                candidate_order[i], candidate_order[j] = candidate_order[j], candidate_order[i]
                candidate_score = evaluate(graph, candidate_order, t)
                if dominates(candidate_score, current):
                    candidates.append((candidate_score, candidate_order, f"swap {i}<->{j}"))
            for candidate_t in (t - 1, t + 1):
                if 0 <= candidate_t < n:
                    candidate_score = evaluate(graph, order, candidate_t)
                    if dominates(candidate_score, current):
                        candidates.append((candidate_score, order.copy(), f"t={candidate_t}"))
            if not candidates:
                break
            next_score, order, operator = min(candidates, key=lambda c: (sum(c[0]), c[0]))
            current, t = next_score, next_score[1]
            moves += 1

        archive.setdefault(current, tuple(order))
        if iteration <= 5 or iteration % 10 == 0 or iteration == iterations:
            print(f"Prova {iteration:>2}: fitness final={current}; permiresime lokale={moves}")

    front = {pair: candidate_order for pair, candidate_order in archive.items()
             if not any(dominates(other, pair) for other in archive)}
    return front


def variable_neighborhood_search(graph, iterations=300, seed=43, max_k=4):
    """VNS with increasingly large random swap neighborhoods and local descent."""
    rng = random.Random(seed)
    n = len(graph)
    archive = {}
    best_scalar = float("inf")
    best_pair = None
    best_order = None
    print("\n=== VARIABLE NEIGHBORHOOD SEARCH: LOG I KERKIMIT ===")

    for iteration in range(1, iterations + 1):
        # Restart from a fresh permutation to diversify the search.
        order = list(range(n))
        rng.shuffle(order)
        t = rng.randrange(n)
        current = evaluate(graph, order, t)
        archive.setdefault(current, tuple(order))
        k = 1

        while k <= max_k:
            # Shake: apply k random swaps to jump into another neighborhood.
            shaken = order.copy()
            for _ in range(k):
                i, j = rng.sample(range(n), 2)
                shaken[i], shaken[j] = shaken[j], shaken[i]
            shaken_t = max(0, min(n - 1, t + rng.choice((-1, 0, 1))))
            shaken_score = evaluate(graph, shaken, shaken_t)
            archive.setdefault(shaken_score, tuple(shaken))

            # Local descent on a simple scalarization; archive keeps all Pareto
            # tradeoffs encountered, so the official score remains multiobjective.
            local_order, local_t, local_score = shaken, shaken_t, shaken_score
            changed = True
            while changed:
                changed = False
                best_move = None
                for i, j in combinations(range(n), 2):
                    candidate_order = local_order.copy()
                    candidate_order[i], candidate_order[j] = candidate_order[j], candidate_order[i]
                    candidate_score = evaluate(graph, candidate_order, local_t)
                    archive.setdefault(candidate_score, tuple(candidate_order))
                    if sum(candidate_score) < sum(local_score):
                        if best_move is None or sum(candidate_score) < sum(best_move[0]):
                            best_move = (candidate_score, candidate_order, local_t)
                for candidate_t in (local_t - 1, local_t + 1):
                    if 0 <= candidate_t < n:
                        candidate_score = evaluate(graph, local_order, candidate_t)
                        archive.setdefault(candidate_score, tuple(local_order))
                        if sum(candidate_score) < sum(local_score):
                            if best_move is None or sum(candidate_score) < sum(best_move[0]):
                                best_move = (candidate_score, local_order.copy(), candidate_t)
                if best_move:
                    local_score, local_order, local_t = best_move
                    changed = True

            archive.setdefault(local_score, tuple(local_order))
            if sum(local_score) < sum(current):
                order, t, current = local_order, local_t, local_score
                k = 1
            else:
                k += 1

        if sum(current) < best_scalar:
            best_scalar, best_pair, best_order = sum(current), current, tuple(order)
        if iteration <= 5 or iteration % 50 == 0 or iteration == iterations:
            print(f"Prova {iteration:>3}/{iterations}: fitness final={current}; "
                  f"me i miri scalar deri tani={best_pair} (shuma={best_scalar})")

    front = {pair: candidate_order for pair, candidate_order in archive.items()
             if not any(dominates(other, pair) for other in archive)}
    return front


def evolutionary_algorithm(graph, population_size=36, generations=60, seed=59,
                           seed_solutions=None):
    """Permutation EA with OX crossover, mutation, elitism, and optional seeding."""
    rng = random.Random(seed)
    n = len(graph)
    archive = {}

    def individual(order, t):
        order = tuple(order)
        fitness = evaluate(graph, order, t)
        archive.setdefault(fitness, order)
        return fitness, order, t

    def tournament(population):
        group = rng.sample(population, min(3, len(population)))
        return min(group, key=lambda ind: (sum(ind[0]), ind[0][0], ind[0][1]))

    def order_crossover(a, b):
        left, right = sorted(rng.sample(range(n), 2))
        child = [None] * n
        child[left:right + 1] = a[left:right + 1]
        remaining = [gene for gene in b if gene not in child]
        positions = [i for i, gene in enumerate(child) if gene is None]
        for position, gene in zip(positions, remaining):
            child[position] = gene
        return child

    print("\n=== EVOLUTIONARY ALGORITHM: LOG I GJENERATAVE ===")
    population = []
    # Seed the population with strong solutions from earlier methods when given.
    for fitness, order in (seed_solutions or {}).items():
        if len(population) < population_size:
            population.append(individual(order, fitness[1]))
    for _ in range(population_size):
        if len(population) >= population_size:
            break
        candidate = list(range(n))
        rng.shuffle(candidate)
        population.append(individual(candidate, rng.randrange(n)))

    for generation in range(1, generations + 1):
        offspring = []
        while len(offspring) < population_size:
            parent_a, parent_b = tournament(population), tournament(population)
            child_order = order_crossover(parent_a[1], parent_b[1])
            child_t = parent_a[2] if rng.random() < 0.5 else parent_b[2]
            if rng.random() < 0.8:
                i, j = rng.sample(range(n), 2)
                child_order[i], child_order[j] = child_order[j], child_order[i]
            if rng.random() < 0.25:
                child_t = max(0, min(n - 1, child_t + rng.choice((-2, -1, 1, 2))))
            offspring.append(individual(child_order, child_t))

        # Elitist replacement keeps the best individuals from both generations.
        population = sorted(population + offspring,
                            key=lambda ind: (sum(ind[0]), ind[0][0], ind[0][1]))[:population_size]
        if generation == 1 or generation % 10 == 0 or generation == generations:
            best = min(population, key=lambda ind: (sum(ind[0]), ind[0][0], ind[0][1]))
            print(f"Gjenerata {generation:>3}/{generations}: fitness me i mire={best[0]}, "
                  f"shuma e objektivave={sum(best[0])}; zgjidhje ne arkiv={len(archive)}")

    return {pair: order for pair, order in archive.items()
            if not any(dominates(other, pair) for other in archive)}


def main():
    # Reproducible synthetic graph: connected 20-node backbone plus random chords.
    n = 20
    graph_rng = random.Random(2026)
    edges = {(i, (i + 1) % n) for i in range(n)}
    for u in range(n):
        for v in range(u + 2, n):
            if (u, v) != (0, n - 1) and graph_rng.random() < 0.16:
                edges.add((u, v))
    edges = sorted(edges)
    graph = [set() for _ in range(n)]
    for u, v in edges:
        graph[u].add(v)
        graph[v].add(u)

    print("=== PROBLEMI TORSO: INSTANCE SINTETIKE ===")
    print(f"Nyje: {n} | Brinje: {len(edges)} | Graf i lidhur: po")
    print("Gjenerimi: cikel baze + brinje te rastesishem; seed=2026")
    print("Qellimi: minimizo (degree maksimal pas t, t); score gara = -hypervolume.")

    # Demonstrate one candidate step by step.
    order = tuple(range(n))
    t = 0
    score = evaluate(graph, order, t)
    print(f"\nNisja bazë (renditja natyrore, t=0): fitness={score}")

    # Run a genuine metaheuristic instead of exhaustive enumeration.
    found_front = hill_climbing(graph, order, t, seed=7, max_restarts=8)

    # Continue with simulated annealing from the same simple initial solution.
    sa_front = simulated_annealing(graph, order, t, seed=19, iterations=500)

    # Add GRASP: randomized greedy construction plus local improvement.
    grasp_front = grasp(graph, iterations=25, seed=31, alpha=0.5)

    # VNS explores progressively larger swap neighborhoods.
    vns_front = variable_neighborhood_search(graph, iterations=120, seed=43, max_k=4)

    # Evolutionary search combines promising orderings and explores mutations.
    ea_front = evolutionary_algorithm(graph, population_size=48, generations=100,
                                      seed=59, seed_solutions=vns_front)

    # Competition score: negative hypervolume, with reference point [N, N].
    # This evaluator minimizes the returned value, so a more negative number
    # means a larger dominated area and a better Pareto set.
    reference = (n, n)
    hc_points = list(found_front)
    hv_hc, actual_front = hypervolume_2d_min(hc_points, reference)
    official_score_hc = -hv_hc
    sa_points = list(sa_front)
    hv_sa, sa_pareto = hypervolume_2d_min(sa_points, reference)
    official_score_sa = -hv_sa
    grasp_points = list(grasp_front)
    hv_grasp, grasp_pareto = hypervolume_2d_min(grasp_points, reference)
    official_score_grasp = -hv_grasp
    vns_points = list(vns_front)
    hv_vns, vns_pareto = hypervolume_2d_min(vns_points, reference)
    official_score_vns = -hv_vns
    ea_points = list(ea_front)
    hv_ea, ea_pareto = hypervolume_2d_min(ea_points, reference)
    official_score_ea = -hv_ea
    combined_points = hc_points + sa_points + grasp_points + vns_points + ea_points
    hv_combined, combined_pareto = hypervolume_2d_min(combined_points, reference)
    official_score_combined = -hv_combined
    hv_example, _ = hypervolume_2d_min([score], reference)
    official_score_example = -hv_example

    print("\n=== REZULTATI FINAL: SCORE SIPAS FORMULES SE GARES ===")
    print(f"Pika reference e perbashket: {reference}")
    print("Score individuale (me negativ = me mire):")
    print(f"  Hill Climbing          {official_score_hc:>5} | fronti {actual_front}")
    print(f"  Simulated Annealing    {official_score_sa:>5} | fronti {sa_pareto}")
    print(f"  GRASP                  {official_score_grasp:>5} | fronti {grasp_pareto}")
    print(f"  VNS                    {official_score_vns:>5} | fronti {vns_pareto}")
    print(f"  Evolutionary Algorithm {official_score_ea:>5} | fronti {ea_pareto}")
    print(f"  Bashkimi i metodave    {official_score_combined:>5} | fronti {combined_pareto}")
    improvement = official_score_hc - official_score_combined
    print(f"\nPermiresimi nga HC te bashkimi: {improvement} pike hypervolume.")
    print("Kjo eshte zgjidhja me e mire e gjetur; optimumi global nuk eshte provuar.")


if __name__ == "__main__":
    main()
