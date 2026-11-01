"""Launch the Sudoku desktop application: python detyra1/sudoku/main.py."""
import tkinter as tk
from sudoku_ui import SudokuUI
from sudoku_controller import SudokuController


def main():
    root = tk.Tk()
    ui = SudokuUI(root)
    ui.controller = SudokuController(ui)
    root.mainloop()


if __name__ == '__main__':
    main()
