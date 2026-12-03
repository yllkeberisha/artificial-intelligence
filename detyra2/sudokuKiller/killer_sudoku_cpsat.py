"""
Killer Sudoku me Google OR-Tools CP-SAT (Constraint Programming me solver te gatshem).

E njejta model CSP si ne killer_sudoku_csp.py, por kerkimi dhe propagimi
behen nga solveri CP-SAT. Sherben per krahasim dhe per verifikim.

Instalimi:  pip install ortools
Perdorimi:  python killer_sudoku_cpsat.py [puzzle.json]
"""

import sys
import time

from ortools.sat.python import cp_model

from killer_sudoku_csp import EXAMPLE_CAGES, format_grid, load_puzzle


def solve_cpsat(cages, grid=None, check_unique=True):
    model = cp_model.CpModel()

    # Variablat dhe domainet
    x = {(r, c): model.NewIntVar(1, 9, f"x{r}{c}") for r in range(9) for c in range(9)}

    # Rreshtat, kolonat, kutite: AllDifferent
    for i in range(9):
        model.AddAllDifferent([x[(i, c)] for c in range(9)])
        model.AddAllDifferent([x[(r, i)] for r in range(9)])
    for br in (0, 3, 6):
        for bc in (0, 3, 6):
            model.AddAllDifferent([x[(br + i, bc + j)] for i in range(3) for j in range(3)])

    # Kafazet: AllDifferent + shuma
    for total, cells in cages:
        vars_ = [x[tuple(c)] for c in cells]
        model.AddAllDifferent(vars_)
        model.Add(sum(vars_) == total)

    # Shifrat e dhena (opsionale)
    if grid:
        for r in range(9):
            for c in range(9):
                if grid[r][c]:
                    model.Add(x[(r, c)] == grid[r][c])

    solver = cp_model.CpSolver()
    status = solver.Solve(model)
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return None, None

    solution = [[solver.Value(x[(r, c)]) for c in range(9)] for r in range(9)]

    unique = None
    if check_unique:
        # Ndalo zgjidhjen e gjetur dhe shiko nese ekziston nje tjeter
        diffs = []
        for (r, c), var in x.items():
            b = model.NewBoolVar(f"d{r}{c}")
            model.Add(var != solution[r][c]).OnlyEnforceIf(b)
            diffs.append(b)
        model.AddBoolOr(diffs)
        unique = cp_model.CpSolver().Solve(model) == cp_model.INFEASIBLE

    return solution, unique


if __name__ == "__main__":
    if len(sys.argv) > 1:
        cages, grid = load_puzzle(sys.argv[1])
    else:
        cages, grid = EXAMPLE_CAGES, None

    start = time.perf_counter()
    sol, unique = solve_cpsat(cages, grid)
    elapsed = time.perf_counter() - start

    if sol is None:
        print("Nuk ekziston zgjidhje.")
    else:
        print(format_grid(sol))
        print(f"\nKoha (CP-SAT, me kontroll uniciteti): {elapsed * 1000:.1f} ms")
        print("Zgjidhje unike:", "PO" if unique else "JO")
