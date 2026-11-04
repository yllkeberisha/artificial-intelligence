"""Social Golfers: DFS with backtracking across groups and weeks."""

import argparse
from itertools import combinations
from math import factorial
from time import monotonic


def upper_bound(g, p):
    if g < 1 or p < 2:
        raise ValueError("g must be positive and p must be at least 2")
    return (g * p - 1) // (p - 1)


def validate(schedule, g, p):
    n = g * p
    seen = set()
    for week in schedule:
        if len(week) != g or any(len(group) != p for group in week):
            return False
        if sorted(x for group in week for x in group) != list(range(n)):
            return False
        for group in week:
            for pair in combinations(sorted(group), 2):
                if pair in seen:
                    return False
                seen.add(pair)
    return True


def landscape(g, p, w):
    n = g * p
    one = factorial(n) // (factorial(p) ** g * factorial(g))
    return one, one ** w


def dfs_schedule(g, p, w, max_nodes=1_000_000, timeout=30.0, keep_best=False):
    """Return (schedule or None, nodes visited, search exhausted)."""
    limit = upper_bound(g, p)
    if not 0 <= w <= limit:
        raise ValueError(f"w must be between 0 and {limit}")
    if max_nodes is not None and max_nodes < 1:
        raise ValueError("max_nodes must be positive")
    if timeout is not None and timeout <= 0:
        raise ValueError("timeout must be positive")
    if w == 0:
        return [], 1, True
    n = g * p
    first = [tuple(range(i, i + p)) for i in range(0, n, p)]
    schedule = [first]
    if w == 1:
        return schedule, 1, True
    best = [first.copy()]
    used = [0] * n
    for group in first:
        for a, b in combinations(group, 2):
            used[a] |= 1 << b
            used[b] |= 1 << a
    nodes = 0
    stopped = False
    deadline = monotonic() + timeout if timeout is not None else None

    def search(week_index, remaining, current):
        nonlocal nodes, stopped, best
        if (max_nodes is not None and nodes >= max_nodes) or (deadline is not None and monotonic() >= deadline):
            stopped = True
            return False
        nodes += 1
        if not remaining:
            schedule.append(current.copy())
            if len(schedule) > len(best):
                best = [week.copy() for week in schedule]
            if week_index + 1 == w or search(week_index + 1, tuple(range(n)), []):
                return True
            schedule.pop()
            return False
        # Fixed selection order: uninformed DFS, without MRV or forward checking.
        anchor = remaining[0]
        eligible = [x for x in remaining[1:] if not (used[anchor] >> x) & 1]

        # Check pair validity while enumerating groups in fixed numerical order.
        def extend_group(chosen, candidates):
            needed = p - len(chosen)
            if needed == 0:
                yield tuple(chosen)
                return
            if len(candidates) < needed:
                return
            for i, player in enumerate(candidates):
                if deadline is not None and monotonic() >= deadline:
                    return
                following = [x for x in candidates[i + 1:]
                             if not (used[player] >> x) & 1]
                yield from extend_group(chosen + [player], following)

        for group in extend_group([anchor], eligible):
            pairs = tuple(combinations(group, 2))
            for a, b in pairs:
                used[a] |= 1 << b
                used[b] |= 1 << a
            current.append(group)
            chosen = set(group)
            rest = tuple(x for x in remaining if x not in chosen)
            if search(week_index, rest, current):
                return True
            current.pop()
            for a, b in pairs:
                used[a] &= ~(1 << b)
                used[b] &= ~(1 << a)
            if stopped:
                return False
        if deadline is not None and monotonic() >= deadline:
            stopped = True
        return False

    found = search(1, tuple(range(n)), [])
    return (schedule if found else (best if keep_best else None)), nodes, not stopped


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--groups", type=int, default=8)
    parser.add_argument("--size", type=int, default=4)
    parser.add_argument("--weeks", type=int, default=None,
                        help="Target weeks (default: theoretical upper bound)")
    parser.add_argument("--max-nodes", type=int, default=1_000_000)
    parser.add_argument("--timeout", type=float, default=30.0)
    args = parser.parse_args()
    try:
        bound = upper_bound(args.groups, args.size)
        if args.weeks is None:
            args.weeks = bound
        if args.weeks < 0 or args.weeks > bound:
            raise ValueError(f"weeks must be between 0 and {bound}")
        one, total = landscape(args.groups, args.size, args.weeks)
        print(f"n={args.groups * args.size}, g={args.groups}, p={args.size}, w={args.weeks}")
        print(f"Upper bound: {bound} weeks")
        print(f"Raw landscape: {one} partitions/week; {total} sequences")
        schedule, nodes, exhausted = dfs_schedule(
            args.groups, args.size, args.weeks, args.max_nodes, args.timeout, keep_best=True
        )
        print(f"Method: DFS with backtracking; visited nodes: {nodes}")
        print(f"Weeks found: {len(schedule)} / {args.weeks}")
        if len(schedule) == bound:
            print("Maximum proven: theoretical upper bound reached.")
        elif len(schedule) < args.weeks:
            print("Maximum proven by exhaustive DFS." if exhausted else
                  "Search limit reached; showing best found. Maximum not proven.")
        for i, week in enumerate(schedule, 1):
            print(f"Week {i}: " + " | ".join(",".join(map(str, group)) for group in week))
        print(f"Valid: {validate(schedule, args.groups, args.size)}")
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
