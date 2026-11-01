"""Board model shared by the desktop interface and solver."""
from sudoku_solver import PUZZLES, conflicts


class SudokuBoard:
    def __init__(self):
        self.load('easy')

    def load(self, level):
        self.values = tuple(map(int, PUZZLES[level]))
        return self.values

    def update(self, values):
        values = tuple(values)
        if len(values) != 81 or any(type(x) is not int or not 0 <= x <= 9 for x in values):
            raise ValueError('Enter one digit from 1 to 9 per cell, or leave it blank.')
        if conflicts(values):
            raise ValueError('Repeated numbers found in a row, column, or 3 x 3 box.')
        self.values = values
