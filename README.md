# Artificial Intelligence

Coursework organized by assignment, with one folder per problem.

## Repository structure

```text
artificial-intelligence/
|-- .gitignore
|-- README.md
`-- detyra1/
    |-- README.md
    |-- social_golfers/
    |   |-- README.md
    |   `-- social_golfers.py
    `-- sudoku/
        |-- README.md
        |-- main.py
        |-- sudoku_board.py
        |-- sudoku_controller.py
        |-- sudoku_solver.py
        `-- sudoku_ui.py
```

## Requirements

Python 3.10 or newer. The Sudoku desktop interface also needs Tkinter,
which is included with standard Python installations on Windows.
No third-party Python packages or Docker setup are required.

## Run from the repository root

Sudoku desktop application:

```powershell
python detyra1/sudoku/main.py
```

Sudoku command-line solver:

```powershell
python detyra1/sudoku/sudoku_solver.py --level hard --method bfs
```

Social Golfers:

```powershell
python detyra1/social_golfers/social_golfers.py --groups 4 --size 3 --weeks 4 --method dfs
```

See [Assignment 1](detyra1/README.md) for the problem index and documentation.
