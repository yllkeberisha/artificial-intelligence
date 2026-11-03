"""Latin Square: row-wise backtracking and iterative deepening DFS (IDDFS)."""

import argparse
from itertools import permutations
from math import factorial
from time import perf_counter


def validate(square):
    """Check that every row and column contains exactly the symbols 1..n."""
    n = len(square)
    symbols = set(range(1, n + 1))
    return n > 0 and all(len(row) == n and set(row) == symbols for row in square) and all(
        {square[row][col] for row in range(n)} == symbols for col in range(n)
    )


def objective(square, n):
    """Empty cells plus equal-value pairs in rows and columns (target: zero)."""
    cells = [list(row) for row in square]
    if len(cells) > n or any(len(row) != n for row in cells):
        raise ValueError("The partial square must contain complete rows of length n.")
    missing = n * (n - len(cells))
    outside_domain = sum(type(value) is not int or not 1 <= value <= n
                         for row in cells for value in row)
    row_conflicts = sum(row[i] == row[j] for row in cells
                        for i in range(n) for j in range(i + 1, n))
    column_conflicts = sum(cells[i][col] == cells[j][col]
                           for col in range(n) for i in range(len(cells))
                           for j in range(i + 1, len(cells)))
    return missing + outside_domain + row_conflicts + column_conflicts


def landscape(n):
    """Upper bounds after fixing the first row by renaming symbols."""
    if n < 1:
        raise ValueError("n must be a positive integer.")
    branching = factorial(n)
    depth = n - 1
    return {
        "depth": depth,
        "branching": branching,
        "raw_completions": branching ** depth,
        "tree_upper_bound": sum(branching ** level for level in range(depth + 1)),
    }


def solve(n, method="backtracking", max_nodes=1_000_000):
    """Return (square or None, status, stats); a node cap means unknown."""
    if n < 1:
        raise ValueError("n must be a positive integer.")
    if method not in ("backtracking", "iddfs"):
        raise ValueError("Method must be 'backtracking' or 'iddfs'.")
    if max_nodes < 1:
        raise ValueError("max_nodes must be positive.")

    first_row = tuple(range(1, n + 1))
    square = [first_row]
    column_used = [{value} for value in first_row]
    stats = {"visited": 0, "generated": 0, "backtracks": 0, "iterations": 0}
    start = perf_counter()

    class NodeLimitReached(Exception):
        pass

    def search(remaining_depth):
        if stats["visited"] >= max_nodes:
            raise NodeLimitReached
        stats["visited"] += 1
        if len(square) == n:
            return True
        if remaining_depth == 0:
            return False

        for row in permutations(range(1, n + 1)):
            if any(value in column_used[col] for col, value in enumerate(row)):
                continue
            stats["generated"] += 1
            square.append(row)
            for col, value in enumerate(row):
                column_used[col].add(value)
            if search(remaining_depth - 1):
                return True
            square.pop()
            for col, value in enumerate(row):
                column_used[col].remove(value)
            stats["backtracks"] += 1
        return False

    result, status = None, "unsatisfiable"
    try:
        limits = range(n) if method == "iddfs" else (n - 1,)
        for limit in limits:
            stats["iterations"] += 1
            if search(limit):
                result, status = [list(row) for row in square], "solved"
                break
    except NodeLimitReached:
        status = "limit_reached (unknown)"
    stats["seconds"] = perf_counter() - start
    return result, status, stats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n", type=int, help="order of the Latin square")
    parser.add_argument("--method", choices=("iddfs", "backtracking"), default="backtracking")
    parser.add_argument("--max-nodes", type=int, default=1_000_000)
    args = parser.parse_args()
    if args.n < 1 or args.max_nodes < 1:
        parser.error("n and --max-nodes must be positive integers")

    space = landscape(args.n)
    print(f"Latin square: n={args.n}; method={args.method}")
    print(f"Landscape: depth={space['depth']}, branching <= {space['branching']}")
    print(f"Raw completions <= {space['raw_completions']}")
    print(f"Tree nodes <= {space['tree_upper_bound']}")
    result, status, stats = solve(args.n, args.method, args.max_nodes)
    print(f"Status: {status}")
    if result is not None:
        for row in result:
            print(" ".join(f"{value:>{len(str(args.n))}}" for value in row))
        print(f"Objective: {objective(result, args.n)}; valid: {validate(result)}")
    print(f"Visited: {stats['visited']}; generated: {stats['generated']}; "
          f"backtracks: {stats['backtracks']}; iterations: {stats['iterations']}; "
          f"seconds: {stats['seconds']:.4f}")


if __name__ == "__main__":
    main()
