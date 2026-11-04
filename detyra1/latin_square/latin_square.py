"""Latin Square: backtracking and hybrid IDDFS with backtracking."""

import argparse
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
    missing = n * (n - len(cells)) + sum(value == 0 for row in cells for value in row)
    outside_domain = sum(type(value) is not int or not 0 <= value <= n
                         for row in cells for value in row)
    row_conflicts = sum(row[i] != 0 and row[i] == row[j] for row in cells
                        for i in range(n) for j in range(i + 1, n))
    column_conflicts = sum(cells[i][col] != 0 and cells[i][col] == cells[j][col]
                           for col in range(n) for i in range(len(cells))
                           for j in range(i + 1, len(cells)))
    return missing + outside_domain + row_conflicts + column_conflicts


def landscape(n):
    """Raw cell-assignment bounds after fixing the first row."""
    if n < 1:
        raise ValueError("n must be a positive integer.")
    depth = n * (n - 1)
    return {
        "depth": depth,
        "branching": n,
        "raw_completions": n ** depth,
        "tree_upper_bound": sum(n ** level for level in range(depth + 1)),
    }


def solve(n, method="backtracking", max_nodes=None,
          start_depth=None, depth_step=1):
    """Fixed-order cell search; hybrid uses configurable iterative limits."""
    if n < 1:
        raise ValueError("n must be a positive integer.")
    if method not in ("backtracking", "iddfs", "hybrid"):
        raise ValueError("Method must be 'backtracking', 'iddfs', or 'hybrid'.")
    if max_nodes is not None and max_nodes < 1:
        raise ValueError("max_nodes must be positive.")
    if (start_depth is not None and start_depth < 0) or depth_step < 1:
        raise ValueError("start_depth must be nonnegative and depth_step positive.")

    square = [list(range(1, n + 1))] + [[0] * n for _ in range(n - 1)]
    row_used = [set(range(1, n + 1))] + [set() for _ in range(n - 1)]
    column_used = [{value} for value in range(1, n + 1)]
    depth = n * (n - 1)
    stats = {"visited": 0, "generated": 0, "backtracks": 0, "iterations": 0}
    start = perf_counter()

    class NodeLimitReached(Exception):
        pass

    def search(position, remaining_depth):
        if max_nodes is not None and stats["visited"] >= max_nodes:
            raise NodeLimitReached
        stats["visited"] += 1
        if position == depth:
            return True
        if remaining_depth == 0:
            return False
        # Fixed row-major cell order and ascending values: no heuristics.
        row, col = divmod(n + position, n)
        for value in range(1, n + 1):
            if value in row_used[row] or value in column_used[col]:
                continue
            stats["generated"] += 1
            square[row][col] = value
            row_used[row].add(value)
            column_used[col].add(value)
            if search(position + 1, remaining_depth - 1):
                return True
            square[row][col] = 0
            row_used[row].remove(value)
            column_used[col].remove(value)
            stats["backtracks"] += 1
        return False

    def depth_limits():
        if method == "backtracking":
            yield depth
            return
        limit = min(depth if start_depth is None else start_depth, depth) if method == "hybrid" else 0
        step = depth_step if method == "hybrid" else 1
        while True:
            yield limit
            if limit == depth:
                return
            limit = min(limit + step, depth)

    result, status = None, "unsatisfiable"
    try:
        for limit in depth_limits():
            stats["iterations"] += 1
            if search(0, limit):
                result, status = [row.copy() for row in square], "solved"
                break
    except NodeLimitReached:
        status = "limit_reached (unknown)"
    stats["seconds"] = perf_counter() - start
    return result, status, stats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("n", type=int, help="order of the Latin square")
    parser.add_argument("--method", choices=("iddfs", "backtracking", "hybrid"), default="backtracking",
                        help="hybrid: backtracking with an automatic full-depth limit")
    parser.add_argument("--max-nodes", type=int, default=None,
                        help="Optional node limit (default: unlimited)")
    args = parser.parse_args()
    if args.n < 1 or (args.max_nodes is not None and args.max_nodes < 1):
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
