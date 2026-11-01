# Sudoku Solver

Uses Python and Tkinter only; no Docker or third-party packages are needed.

Run from the project directory:

```powershell
python detyra1/sudoku/main.py
```

Select Easy, Medium or Hard, edit the grid if desired, select BFS or
Backtracking, and click Solve. Clear allows custom puzzles. Input clues
are dark and newly solved cells are blue. Searches run in a background
thread so the window remains responsive. The GUI stops after 100,000
visited states and reports an unknown result rather than no solution.

The command-line interface remains available:

```powershell
python detyra1/sudoku/sudoku_solver.py --level hard --method bfs
```

## Structure

- `sudoku_board.py`: board model and input validation.
- `sudoku_solver.py`: BFS, backtracking, objective and landscape calculations.
- `sudoku_controller.py`: loading puzzles and coordinating background searches.
- `sudoku_ui.py`: editable Tkinter grid and controls.
- `main.py`: desktop entry point.

## Assignment model

81 variables X[row,column], with domains 1..9 and fixed singleton domains
for clues. Rows, columns and 3x3 boxes must each contain distinct values.
States are tuples of 81 integers, with zero representing an empty cell.
Each action fills the first empty cell with a legal number.

The objective is empty cells plus conflicting pairs within each unit.
A complete board preserving the clues is solved when the objective is zero.
For k empty cells, the raw completion count is 9**k; the search tree bound
is (9**(k+1)-1)/8. The product of initial candidate counts gives a tighter
completion bound. These are bounds, not counts of valid solutions.

BFS explores a FIFO queue level by level. Backtracking explores recursively
in depth-first order. Both use fixed ordering without heuristics. The
reference also contains a hybrid; it is excluded following your earlier
request. Difficulty labels identify sample boards, not automatic ratings.
