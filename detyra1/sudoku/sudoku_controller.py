"""Run searches off the UI thread; deliver results through a queue."""
from queue import Queue, Empty
from threading import Thread
from sudoku_board import SudokuBoard
from sudoku_solver import solve, landscape


class SudokuController:
    def __init__(self, ui):
        self.ui = ui
        self.board = SudokuBoard()
        self.results = Queue()
        self.load('easy')

    def load(self, level):
        self.ui.select_level(level)
        self.ui.show_board(self.board.load(level))
        self.ui.status.set(f'{level.title()} puzzle loaded. Edit cells or choose Solve.')
        self.ui.details.set('Choose BFS, Backtracking or Hybrid (BFS depth 5).')

    def clear(self):
        self.ui.select_level(None)
        self.board.update([0] * 81)
        self.ui.show_board(self.board.values)
        self.ui.status.set('Enter a custom puzzle using digits 1 to 9.')
        self.ui.details.set('Blank cells are unknown values.')

    def solve(self):
        try:
            self.board.update(self.ui.read_board())
        except ValueError as error:
            self.ui.status.set(str(error))
            return
        board = self.board.values
        method = self.ui.method.get().lower()
        self.ui.set_busy(True)
        self.ui.status.set('Searching...')

        def worker():
            try:
                self.results.put((solve(board, method, max_nodes=100000), board))
            except Exception as error:
                self.results.put(error)

        Thread(target=worker, daemon=True).start()
        self.ui.root.after(50, self.poll)

    def poll(self):
        try:
            message = self.results.get_nowait()
        except Empty:
            self.ui.root.after(50, self.poll)
            return
        self.ui.set_busy(False)
        if isinstance(message, Exception):
            self.ui.status.set(f'Search failed: {message}')
            return
        (result, status, stats), original = message
        if result is not None:
            self.ui.show_board(result, original)
        self.ui.status.set({'solved': 'Solved successfully. Objective = 0.',
                            'unsatisfiable': 'This puzzle has no solution.',
                            'limit_reached (unknown)': '100,000-state limit reached. Solvability is unknown.'}[status])
        space = landscape(original)
        self.ui.details.set(
            f"Visited: {stats['visited']:,}    Generated: {stats['generated']:,}\n"
            f"Dead ends: {stats['dead_ends']:,}    Time: {stats['seconds']:.3f} s\n"
            f"Peak queue: {stats['peak_queue']:,}    Backtracks: {stats['backtracks']:,}\n\n"
            f"Empty cells / depth: {space['empty']}    Branching bound: 9\n"
            f"Raw assignments: {space['raw_completions']:.3e}\n"
            f"Tree upper bound: {space['tree_upper_bound']:.3e}\n"
            f"Domain product bound: {space['domain_product_bound']:.3e}")
