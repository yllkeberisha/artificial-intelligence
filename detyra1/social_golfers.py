"""Social Golfers: DFS with backtracking and a nine-week construction."""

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


def dfs_schedule(g, p, w, max_nodes=1_000_000, timeout=30.0):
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
    used = [0] * n
    for group in first:
        for a, b in combinations(group, 2):
            used[a] |= 1 << b
            used[b] |= 1 << a
    nodes = 0
    stopped = False
    deadline = monotonic() + timeout if timeout is not None else None

    def search(week_index, remaining, current):
        nonlocal nodes, stopped
        if (max_nodes is not None and nodes >= max_nodes) or (deadline is not None and monotonic() >= deadline):
            stopped = True
            return False
        nodes += 1
        if not remaining:
            schedule.append(current.copy())
            if week_index + 1 == w or search(week_index + 1, tuple(range(n)), []):
                return True
            schedule.pop()
            return False
        anchor = remaining[0]
        eligible = [x for x in remaining[1:] if not (used[anchor] >> x) & 1]
        for others in combinations(eligible, p - 1):
            group = (anchor, *others)
            pairs = tuple(combinations(group, 2))
            if any((used[a] >> b) & 1 for a, b in pairs):
                continue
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
        return False

    found = search(1, tuple(range(n)), [])
    return (schedule if found else None), nodes, not stopped


def gf8_mul(a, b):
    """GF(8) multiplication modulo x^3+x+1."""
    product = 0
    while b:
        if b & 1:
            product ^= a
        b >>= 1
        a <<= 1
        if a & 8:
            a ^= 0b1011
    return product


def nine_week_schedule():
    # Players are (x,y), where x is in GF(8), y in {0,1,t,1+t}.
    subspaces = [tuple(4 * gf8_mul(a, y) + y for y in range(4)) for a in range(8)]
    subspaces.append((0, 4, 8, 12))
    schedule = []
    for subspace in subspaces:
        remaining = set(range(32))
        week = []
        while remaining:
            representative = min(remaining)
            group = tuple(sorted(representative ^ offset for offset in subspace))
            week.append(group)
            remaining.difference_update(group)
        schedule.append(week)
    assert validate(schedule, 8, 4)
    return schedule


def ten_week_schedule():
    """Aguado's published 8-4-10 schedule, independently checked by validate()."""
    rows = """
    0,1,2,3|4,5,22,23|6,7,20,21|8,25,26,27|9,10,11,24|12,13,15,30|14,28,29,31|16,17,18,19
    0,4,8,28|1,6,18,23|2,7,17,22|3,5,26,31|9,13,14,27|10,15,19,21|11,25,29,30|12,16,20,24
    0,11,14,21|1,7,10,28|2,15,20,25|3,13,22,24|4,9,18,31|5,16,27,30|6,8,19,29|12,17,23,26
    0,18,24,27|1,9,19,26|2,8,11,16|3,10,17,25|4,7,12,29|5,6,14,15|13,20,23,28|21,22,30,31
    0,6,13,26|1,4,11,15|2,9,21,28|3,8,14,23|5,12,18,25|7,19,24,30|10,16,22,29|17,20,27,31
    0,7,25,31|1,5,24,29|2,12,14,19|3,18,28,30|4,6,10,27|8,13,17,21|9,15,16,23|11,20,22,26
    0,5,19,20|1,14,22,25|2,23,27,29|3,4,16,21|6,9,17,30|7,11,13,18|8,10,12,31|15,24,26,28
    0,15,17,29|1,13,16,31|2,4,26,30|3,6,11,12|5,7,8,9|10,14,18,20|19,22,27,28|21,23,24,25
    0,9,12,22|1,8,20,30|2,5,10,13|3,7,15,27|4,14,17,24|6,16,25,28|11,19,23,31|18,21,26,29
    0,10,23,30|1,12,21,27|2,6,24,31|3,9,20,29|4,13,19,25|5,11,17,28|7,14,16,26|8,15,18,22
    """
    schedule = [[tuple(map(int, group.split(","))) for group in row.strip().split("|")]
                for row in rows.strip().splitlines()]
    assert validate(schedule, 8, 4)
    return schedule


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--groups", type=int, default=8)
    parser.add_argument("--size", type=int, default=4)
    parser.add_argument("--weeks", type=int, default=2)
    parser.add_argument("--method", choices=("dfs", "construction", "reference"), default="dfs")
    parser.add_argument("--max-nodes", type=int, default=1_000_000)
    parser.add_argument("--timeout", type=float, default=30.0)
    args = parser.parse_args()
    try:
        bound = upper_bound(args.groups, args.size)
        if args.weeks < 0 or args.weeks > bound:
            raise ValueError(f"weeks must be between 0 and {bound}")
        one, total = landscape(args.groups, args.size, args.weeks)
        print(f"n={args.groups * args.size}, g={args.groups}, p={args.size}, w={args.weeks}")
        print(f"Upper bound: {bound} weeks")
        print(f"Raw landscape: {one} partitions/week; {total} sequences")
        if args.method == "reference":
            if (args.groups, args.size) != (8, 4):
                raise ValueError("reference supports 8 groups of 4")
            schedule = ten_week_schedule()[:args.weeks]
            print("Method: verified published schedule")
        elif args.method == "construction":
            if (args.groups, args.size) != (8, 4) or args.weeks > 9:
                raise ValueError("construction supports 8 groups of 4 and up to 9 weeks")
            schedule = nine_week_schedule()[:args.weeks]
            print("Method: algebraic construction")
        else:
            schedule, nodes, exhausted = dfs_schedule(
                args.groups, args.size, args.weeks, args.max_nodes, args.timeout
            )
            print(f"Method: DFS with backtracking; visited nodes: {nodes}")
            if schedule is None:
                print("No schedule exists." if exhausted else "Search limit reached; result unknown.")
                return
        for i, week in enumerate(schedule, 1):
            print(f"Week {i}: " + " | ".join(",".join(map(str, group)) for group in week))
        print(f"Valid: {validate(schedule, args.groups, args.size)}")
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
