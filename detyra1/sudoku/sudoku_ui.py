"""Tkinter interface for the Sudoku solver."""
import tkinter as tk
from tkinter import ttk


class SudokuUI:
    def __init__(self, root):
        self.root = root
        self.controller = None
        root.title('Sudoku Solver | Uninformed Search')
        root.configure(bg='#eef2f7')
        root.resizable(False, False)
        self.entries = []
        self.controls = []
        self.status = tk.StringVar()
        self.details = tk.StringVar()
        self.method = tk.StringVar(value='BFS')
        outer = tk.Frame(root, bg='#eef2f7', padx=28, pady=24)
        outer.pack()
        tk.Label(outer, text='Sudoku Solver', font=('Segoe UI', 24, 'bold'),
                 fg='#172b4d', bg='#eef2f7').pack(anchor='w')
        tk.Label(outer, text='Explore breadth-first search and backtracking',
                 font=('Segoe UI', 10), fg='#52637a', bg='#eef2f7').pack(anchor='w', pady=(0, 18))
        toolbar = tk.Frame(outer, bg='#eef2f7')
        toolbar.pack(fill='x', pady=(0, 14))
        for level in ('easy', 'medium', 'hard'):
            button = ttk.Button(toolbar, text=level.title(), command=lambda v=level: self.controller.load(v))
            button.pack(side='left', padx=(0, 8))
            self.controls.append(button)
        grid = tk.Frame(outer, bg='#172b4d', padx=3, pady=3)
        grid.pack()
        validator = (root.register(lambda value: value == '' or (len(value) == 1 and value in '123456789')), '%P')
        for r in range(9):
            for c in range(9):
                entry = tk.Entry(grid, width=2, justify='center', font=('Segoe UI', 21),
                                 relief='flat', bg='white', fg='#172b4d',
                                 validate='key', validatecommand=validator,
                                 highlightthickness=1, highlightbackground='#dbe2ec',
                                 highlightcolor='#2563eb', insertbackground='#2563eb')
                entry.grid(row=r, column=c, ipady=5,
                           padx=(0, 3 if c in (2, 5) else 0), pady=(0, 3 if r in (2, 5) else 0))
                self.entries.append(entry)
        tk.Label(outer, text='Dark numbers: input clues   |   Blue numbers: solution',
                 bg='#eef2f7', fg='#52637a', font=('Segoe UI', 9)).pack(pady=10)
        actions = tk.Frame(outer, bg='#eef2f7')
        actions.pack(fill='x')
        choice = ttk.Combobox(actions, textvariable=self.method, values=('BFS', 'Backtracking', 'Hybrid'),
                              state='readonly', width=16)
        choice.pack(side='left')
        self.controls.append(choice)
        for label, action in [('Solve', lambda: self.controller.solve()), ('Clear', lambda: self.controller.clear())]:
            button = ttk.Button(actions, text=label, command=action)
            button.pack(side='left', padx=(8, 0))
            self.controls.append(button)
        tk.Label(outer, textvariable=self.status, wraplength=430, justify='left',
                 bg='#eef2f7', fg='#172b4d', font=('Segoe UI', 10, 'bold')).pack(anchor='w', pady=(16, 8))
        tk.Label(outer, textvariable=self.details, justify='left', anchor='w',
                 bg='white', fg='#52637a', padx=12, pady=12,
                 font=('Consolas', 10)).pack(fill='x')

    def read_board(self):
        return tuple(int(entry.get()) if entry.get() else 0 for entry in self.entries)

    def show_board(self, values, clues=None):
        clues = values if clues is None else clues
        for i, (entry, value) in enumerate(zip(self.entries, values)):
            entry.delete(0, 'end')
            if value:
                entry.insert(0, str(value))
            entry.configure(fg='#172b4d' if clues[i] else '#2563eb')

    def set_busy(self, busy):
        for widget in self.controls:
            widget.configure(state='disabled' if busy else ('readonly' if isinstance(widget, ttk.Combobox) else 'normal'))
        for entry in self.entries:
            entry.configure(state='disabled' if busy else 'normal')
