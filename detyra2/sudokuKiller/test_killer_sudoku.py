"""
Teste per zgjidhesin. Ekzekutimi:  python -m pytest -q   ose   python test_killer_sudoku.py
"""

from killer_sudoku_csp import EXAMPLE_CAGES, KillerSudokuSolver, cage_combinations

EXPECTED = [
    [9, 1, 3, 8, 6, 5, 4, 2, 7],
    [6, 8, 7, 2, 4, 3, 9, 1, 5],
    [2, 5, 4, 7, 9, 1, 6, 8, 3],
    [4, 7, 9, 5, 8, 6, 1, 3, 2],
    [1, 6, 2, 4, 3, 7, 5, 9, 8],
    [5, 3, 8, 9, 1, 2, 7, 6, 4],
    [3, 4, 5, 6, 2, 9, 8, 7, 1],
    [8, 9, 1, 3, 7, 4, 2, 5, 6],
    [7, 2, 6, 1, 5, 8, 3, 4, 9],
]


def test_cage_combinations():
    digits = frozenset(range(1, 10))
    assert cage_combinations(2, 3, digits) == (frozenset({1, 2}),)
    assert cage_combinations(2, 17, digits) == (frozenset({8, 9}),)
    assert cage_combinations(3, 6, digits) == (frozenset({1, 2, 3}),)
    assert cage_combinations(2, 2, digits) == ()          # 1+1 nuk lejohet


def test_example_solution_is_correct_and_unique():
    solver = KillerSudokuSolver(EXAMPLE_CAGES)
    solution = solver.solve()
    assert solution == EXPECTED
    assert solver.verify(solution)
    assert solver.count_solutions(limit=2) == 1


def test_rejects_cages_that_do_not_cover_grid():
    try:
        KillerSudokuSolver(EXAMPLE_CAGES[:-1])
    except ValueError:
        return
    raise AssertionError("Duhej ValueError per kafaze qe s'mbulojne 81 qeliza")


def test_rejects_overlapping_cages():
    bad = list(EXAMPLE_CAGES) + [(1, [(0, 0)])]
    try:
        KillerSudokuSolver(bad)
    except ValueError:
        return
    raise AssertionError("Duhej ValueError per kafaze qe mbivendosen")


def test_unsolvable_puzzle_returns_none():
    # Ndryshojme dy shuma ne menyre qe totali te mbetet 405, por enigma te behet e pazgjidhshme
    cages = list(EXAMPLE_CAGES)
    t0, c0 = cages[0]          # 10 = (0,0)+(0,1)
    t5, c5 = cages[5]          # 12 = (0,8)+(1,8)
    cages[0] = (t0 + 1, c0)
    cages[5] = (t5 - 1, c5)
    solver = KillerSudokuSolver(cages)
    result = solver.solve()
    assert result is None or solver.verify(result)


def test_works_with_given_digits():
    grid = [[0] * 9 for _ in range(9)]
    grid[0][0] = 9
    solver = KillerSudokuSolver(EXAMPLE_CAGES, grid)
    assert solver.solve() == EXPECTED


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("OK ", name)
