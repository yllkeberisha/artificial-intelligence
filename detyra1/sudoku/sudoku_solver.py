"""Assignment 2: Sudoku Solver -- standard library only.

MODEL AND REPRESENTATION
    A search problem with 81 variables X[row, column].
    Domains: 1..9 for empty cells; a singleton for each given clue.
    Every row, column and 3x3 box must contain distinct values.
    A state is an immutable tuple of 81 integers (0 means empty).
    An action fills the first empty cell with a legal value; clues stay fixed.

OBJECTIVE FUNCTION
    f(state) = empty cells + conflicts. A conflict is a pair of equal,
    nonzero values within a row, column or box. A pair can count in two
    units. For states preserving the clues, f=0 means a valid solution.
    The objective is reported, not used to order the search.

SEARCH LANDSCAPE
    Neighbors differ by one legal assignment. With k empty cells:
    - Maximum depth: k; maximum branching factor: 9.
    - Raw complete assignments: 9**k (before applying constraints).
    - Tree size upper bound: sum(9**d for d in range(k + 1)).
    - Product of initial domain sizes: a tighter completion upper bound,
      not the exact number of solutions.

BFS AND BACKTRACKING
    The assignment says "BFS with Backtracking". BFS is the default:
    FIFO expansion visits states level by level and prunes invalid choices.
    Classical backtracking explores depth first and is provided separately.
    Hybrid uses BFS to a fixed depth, then backtracking for each frontier state.
    All methods use fixed cell and value order without heuristics.
    BFS uses exponential memory. Reaching the node limit means unknown,
    not unsatisfiable. Difficulty labels refer to predefined examples.

EXAMPLES
    python sudoku_solver.py --level hard
    python sudoku_solver.py --level easy --method bfs
    python sudoku_solver.py --level medium --method backtracking
"""

import argparse
from collections import deque
from math import prod
from time import perf_counter

PUZZLES = {
    'easy': '530070000600195000098000060800060003400803001700020006060000280000419005000080079',
    'medium': '000260701680070090190004500820100040004602900050003028009300074040050036703018000',
    'hard': '000000907000420180000705026100904000050000040000507009920108000034059000507000000',
}
UNITS = ([tuple(r * 9 + c for c in range(9)) for r in range(9)]
         + [tuple(r * 9 + c for r in range(9)) for c in range(9)]
         + [tuple((r + dr) * 9 + c + dc for dr in range(3) for dc in range(3))
            for r in (0, 3, 6) for c in (0, 3, 6)])
PEERS = [set().union(*(set(u) for u in UNITS if i in u)) - {i} for i in range(81)]


def conflicts(board):
    return sum(sum(board[i] != 0 and board[i] == board[j]
                   for p, i in enumerate(unit) for j in unit[p + 1:])
               for unit in UNITS)


def objective(board):
    return board.count(0) + conflicts(board)


def candidates(board, i):
    return sorted(set(range(1, 10)) - {board[j] for j in PEERS[i]})


def landscape(board):
    k = board.count(0)
    return {'empty': k, 'raw_completions': 9 ** k,
            'tree_upper_bound': (9 ** (k + 1) - 1) // 8,
            'domain_product_bound': prod(len(candidates(board, i))
                                         for i, x in enumerate(board) if x == 0)}


def solve(board, method='bfs', max_nodes=1000000, max_depth=5):
    board = tuple(board)
    if len(board) != 81 or any(type(x) is not int or not 0 <= x <= 9 for x in board):
        raise ValueError('The board must contain 81 integers between 0 and 9.')
    if conflicts(board):
        raise ValueError('The initial clues contain conflicts.')
    if method not in ('bfs', 'backtracking', 'hybrid') or max_nodes < 1:
        raise ValueError('Choose a supported method and a positive node limit.')
    if type(max_depth) is not int or max_depth < 0:
        raise ValueError('max_depth must be a nonnegative integer.')
    stats = dict(visited=0, generated=0, dead_ends=0, backtracks=0, peak_queue=0)

    def visit():
        if stats['visited'] >= max_nodes:
            raise RuntimeError('Node limit reached; the result is unknown.')
        stats['visited'] += 1

    def children(state):
        i = state.index(0)
        values = candidates(state, i)
        if not values:
            stats['dead_ends'] += 1
        for value in values:
            stats['generated'] += 1
            yield state[:i] + (value,) + state[i + 1:]

    def backtrack(state):
        visit()
        if 0 not in state:
            return state
        for child in children(state):
            result = backtrack(child)
            if result is not None:
                return result
            stats['backtracks'] += 1
        return None

    start = perf_counter()
    result, status = None, 'unsatisfiable'
    try:
        if method == 'backtracking':
            result = backtrack(board)
        else:
            queue = deque([(board, 0)])
            stats['peak_queue'] = 1
            while queue:
                state, depth = queue.popleft()
                if method == 'hybrid' and depth >= max_depth:
                    result = backtrack(state)
                    if result is not None:
                        break
                    continue
                visit()
                if 0 not in state:
                    result = state
                else:
                    queue.extend((child, depth + 1) for child in children(state))
                    stats['peak_queue'] = max(stats['peak_queue'], len(queue))
                if result is not None:
                    break
        if result is not None:
            assert objective(result) == 0
            assert all(x == 0 or x == result[i] for i, x in enumerate(board))
            status = 'solved'
    except RuntimeError:
        status = 'limit_reached (unknown)'
    stats['seconds'] = perf_counter() - start
    return result, status, stats


def display(board):
    """Print a portable ASCII grid with row/column labels and box borders."""
    print('      1 2 3   4 5 6   7 8 9')
    border = '    +-------+-------+-------+'
    for r in range(9):
        if r % 3 == 0:
            print(border)
        groups = [' '.join(str(x) if x else '.'
                           for x in board[r * 9 + c:r * 9 + c + 3])
                  for c in (0, 3, 6)]
        print(f'{r + 1:>2}  | ' + ' | '.join(groups) + ' |')
    print(border)


def section(title):
    print(f'\n  {title}\n  ' + '-' * 54)


def metric(label, value):
    print(f'  {label:<32} {value}')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--level', choices=PUZZLES, default='easy')
    parser.add_argument('--method', choices=('bfs', 'backtracking', 'hybrid'), default='bfs')
    parser.add_argument('--max-nodes', type=int, default=1000000)
    parser.add_argument('--max-depth', type=int, default=5,
                        help='Hybrid: BFS levels before backtracking (default: 5)')
    args = parser.parse_args()
    if args.max_depth < 0:
        parser.error('--max-depth must be nonnegative')
    if args.max_nodes < 1:
        parser.error('--max-nodes must be positive')
    board = tuple(map(int, PUZZLES[args.level]))
    print('\n  S U D O K U   S O L V E R')
    print('  ' + '=' * 54)
    metric('Difficulty', args.level.title())
    metric('Search method', 'Breadth-first search (BFS)' if args.method == 'bfs'
           else ('Hybrid BFS + backtracking' if args.method == 'hybrid' else 'Depth-first backtracking'))
    metric('Node limit', f'{args.max_nodes:,}')
    section('INITIAL PUZZLE  |  . = empty cell')
    display(board)

    section('SEARCH LANDSCAPE')
    space = landscape(board)
    metric('Given clues / empty cells', f"{81 - space['empty']} / {space['empty']}")
    metric('Maximum search depth', space['empty'])
    metric('Maximum branching factor', 9)
    for label, key in [('Raw complete assignments', 'raw_completions'),
                       ('Tree node upper bound', 'tree_upper_bound'),
                       ('Initial domain product bound', 'domain_product_bound')]:
        metric(label, f'{space[key]:.3e}')
    print('  Bounds are shown in scientific notation, not solution counts.')

    result, status, stats = solve(board, args.method, args.max_nodes, args.max_depth)
    section('RESULT')
    messages = {'solved': 'SOLVED', 'unsatisfiable': 'NO SOLUTION',
                'limit_reached (unknown)': 'NODE LIMIT REACHED -- result unknown'}
    metric('Status', messages[status])
    if result is not None:
        metric('Objective (target: 0)', objective(result))
        print()
        display(result)
    section('SEARCH STATISTICS')
    for label, key in [('Visited states', 'visited'), ('Generated states', 'generated'),
                       ('Dead ends', 'dead_ends')]:
        metric(label, f'{stats[key]:,}')
    if args.method in ('bfs', 'hybrid'):
        metric('Peak queue (states)', f"{stats['peak_queue']:,}")
    if args.method in ('backtracking', 'hybrid'):
        metric('Backtracks', f"{stats['backtracks']:,}")
    metric('Elapsed time', f"{stats['seconds']:.4f} seconds")
    print()


if __name__ == '__main__':
    main()
