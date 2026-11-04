"""Modern Tkinter desktop interface for the Sudoku solver."""
import tkinter as tk
from tkinter import ttk


class SudokuUI:
    BG = '#f4f6fa'
    INK = '#19243b'
    MUTED = '#758198'
    BLUE = '#4f60e8'

    def __init__(self, root):
        self.root = root
        self.controller = None
        self.entries = []
        self.controls = []
        self.level_buttons = {}
        self.active_cell = None
        self.busy = False
        self.status = tk.StringVar()
        self.details = tk.StringVar()
        self.method = tk.StringVar(value='BFS')
        self.puzzle_label = tk.StringVar(value='Easy puzzle')
        root.title('Sudoku Studio')
        root.configure(bg=self.BG)
        root.resizable(False, False)
        style = ttk.Style(root)
        style.theme_use('clam')
        style.configure('Studio.TCombobox', padding=9, foreground=self.INK,
                        fieldbackground='white', background='#e9edf5', borderwidth=0,
                        arrowsize=14)
        style.configure('Studio.Horizontal.TProgressbar', background=self.BLUE,
                        troughcolor='#eef0fc', borderwidth=0, thickness=3)
        outer = tk.Frame(root, bg=self.BG, padx=28, pady=24)
        outer.pack()
        header = tk.Frame(outer, bg=self.BG)
        header.pack(fill='x', pady=(0, 24))
        tk.Label(header, text='S', bg=self.BLUE, fg='white', width=3,
                 font=('Segoe UI', 22, 'bold'), pady=5).pack(side='left', padx=(0, 14))
        titles = tk.Frame(header, bg=self.BG)
        titles.pack(side='left')
        self.label(titles, 'Sudoku Studio', 25, bold=True, bg=self.BG).pack(anchor='w')
        self.label(titles, 'A little logic. A clear solution.', 10, color=self.MUTED,
                   bg=self.BG).pack(anchor='w')
        body = tk.Frame(outer, bg=self.BG)
        body.pack()
        board_card = tk.Frame(body, bg='white', padx=20, pady=18)
        board_card.pack(side='left', anchor='n', padx=(0, 20))
        board_top = tk.Frame(board_card, bg='white')
        board_top.pack(fill='x', pady=(0, 14))
        tk.Label(board_top, textvariable=self.puzzle_label, bg='white', fg=self.INK,
                 font=('Segoe UI', 13, 'bold')).pack(side='left')
        self.label(board_top, '9 × 9', 10, color=self.MUTED).pack(side='right')
        grid = tk.Frame(board_card, bg='#aab4c8', padx=2, pady=2)
        grid.pack()
        validator = (root.register(lambda value: value == '' or
                                   (len(value) == 1 and value in '123456789')), '%P')
        for r in range(9):
            for c in range(9):
                cell = tk.Frame(grid, width=44, height=44, bg='white')
                cell.grid(row=r, column=c, padx=(0, 2 if c in (2, 5) else 0),
                          pady=(0, 2 if r in (2, 5) else 0))
                cell.pack_propagate(False)
                entry = tk.Entry(cell, justify='center', font=('Segoe UI', 19),
                                 relief='flat', borderwidth=0, bg='white', fg=self.INK,
                                 validate='key', validatecommand=validator,
                                 highlightthickness=1, highlightbackground='#e7ebf2',
                                 highlightcolor=self.BLUE, insertbackground=self.BLUE,
                                 selectbackground='#dce2ff', selectforeground=self.INK,
                                 disabledforeground=self.INK)
                entry.pack(fill='both', expand=True)
                index = r * 9 + c
                entry.bind('<FocusIn>', lambda event, i=index: self.highlight(i))
                for key, dr, dc in (('Up', -1, 0), ('Down', 1, 0),
                                    ('Left', 0, -1), ('Right', 0, 1)):
                    entry.bind('<' + key + '>',
                               lambda event, i=index, y=dr, x=dc: self.move(i, y, x))
                self.entries.append(entry)
        legend = tk.Frame(board_card, bg='white')
        legend.pack(fill='x', pady=(14, 0))
        self.label(legend, '●  Given numbers', 9, color=self.INK).pack(side='left')
        self.label(legend, '●  Solution', 9, color=self.BLUE).pack(side='left', padx=20)
        self.label(board_card, 'Click a cell to edit · Arrow keys to move', 9,
                   color=self.MUTED).pack(anchor='w', pady=(8, 0))

        side = tk.Frame(body, bg=self.BG, width=310)
        side.pack(side='left', fill='y')
        side.pack_propagate(False)
        settings = tk.Frame(side, bg='white', padx=18, pady=18)
        settings.pack(fill='x')
        self.label(settings, 'MAKE IT YOURS', 9, color=self.MUTED, bold=True).pack(anchor='w')
        self.label(settings, 'Difficulty', 11, bold=True).pack(anchor='w', pady=(16, 8))
        levels = tk.Frame(settings, bg='white')
        levels.pack(fill='x')
        for level in ('easy', 'medium', 'hard'):
            button = self.button(levels, level.title(), lambda v=level: self.controller.load(v))
            button.pack(side='left', expand=True, fill='x', padx=(0, 3))
            self.level_buttons[level] = button
        self.label(settings, 'Solve with', 11, bold=True).pack(anchor='w', pady=(18, 8))
        choice = ttk.Combobox(settings, textvariable=self.method,
                              values=('BFS', 'Backtracking', 'Hybrid'), state='readonly',
                              style='Studio.TCombobox', font=('Segoe UI', 10))
        choice.pack(fill='x')
        self.controls.append(choice)
        self.solve_button = self.button(settings, 'Solve puzzle  →',
                                        lambda: self.controller.solve(), primary=True)
        self.solve_button.pack(fill='x', pady=(18, 8))
        self.button(settings, 'Clear board', lambda: self.controller.clear()).pack(fill='x')
        self.progress = ttk.Progressbar(settings, mode='indeterminate',
                                        style='Studio.Horizontal.TProgressbar')
        self.progress.pack(fill='x', pady=(12, 0))
        result = tk.Frame(side, bg='white', padx=18, pady=16)
        result.pack(fill='both', expand=True, pady=(14, 0))
        self.label(result, 'SEARCH INSIGHTS', 9, color=self.MUTED, bold=True).pack(anchor='w')
        tk.Label(result, textvariable=self.status, wraplength=274, justify='left',
                 bg='white', fg=self.INK, font=('Segoe UI', 10, 'bold')).pack(anchor='w', pady=(10, 10))
        tk.Label(result, textvariable=self.details, wraplength=274, justify='left',
                 anchor='w', bg='white', fg=self.MUTED,
                 font=('Segoe UI', 9)).pack(fill='x')
        self.label(outer, 'SUDOKU STUDIO   /   Explore search, one cell at a time', 9,
                   color=self.MUTED, bg=self.BG).pack(anchor='w', pady=(16, 0))

    def label(self, parent, text, size, color=None, bold=False, bg='white'):
        return tk.Label(parent, text=text, bg=bg, fg=color or self.INK,
                        font=('Segoe UI', size, 'bold' if bold else 'normal'))

    def button(self, parent, text, command, primary=False):
        button = tk.Button(parent, text=text, command=command, relief='flat', borderwidth=0,
                           font=('Segoe UI', 10, 'bold'), cursor='hand2', pady=9,
                           bg=self.BLUE if primary else '#f0f3f9',
                           fg='white' if primary else self.INK,
                           activebackground='#3e4ed0' if primary else '#e1e6f2',
                           activeforeground='white' if primary else self.INK,
                           disabledforeground='#a0aac0', highlightthickness=0)
        self.controls.append(button)
        return button

    def select_level(self, level):
        self.puzzle_label.set(f'{level.title()} puzzle' if level else 'Your own puzzle')
        for name, button in self.level_buttons.items():
            button.configure(bg='#e6eaff' if name == level else '#f0f3f9',
                             fg=self.BLUE if name == level else self.MUTED)

    def highlight(self, index):
        self.active_cell = index
        r, c = divmod(index, 9)
        for i, entry in enumerate(self.entries):
            y, x = divmod(i, 9)
            related = y == r or x == c or (y // 3, x // 3) == (r // 3, c // 3)
            bg = '#dfe5ff' if i == index else ('#f1f4fc' if related else 'white')
            entry.configure(bg=bg, disabledbackground=bg)

    def move(self, index, dr, dc):
        if not self.busy:
            r, c = divmod(index, 9)
            target = self.entries[max(0, min(8, r + dr)) * 9 + max(0, min(8, c + dc))]
            target.focus_set()
            target.selection_range(0, 'end')
        return 'break'

    def read_board(self):
        return tuple(int(entry.get()) if entry.get() else 0 for entry in self.entries)

    def show_board(self, values, clues=None):
        clues = values if clues is None else clues
        for i, (entry, value) in enumerate(zip(self.entries, values)):
            entry.delete(0, 'end')
            if value:
                entry.insert(0, str(value))
            entry.configure(fg=self.INK if clues[i] else self.BLUE,
                            disabledforeground=self.INK if clues[i] else self.BLUE,
                            font=('Segoe UI', 19, 'bold' if clues[i] else 'normal'))
        if self.active_cell is not None:
            self.highlight(self.active_cell)

    def set_busy(self, busy):
        self.busy = busy
        for widget in self.controls:
            widget.configure(state='disabled' if busy else
                             ('readonly' if isinstance(widget, ttk.Combobox) else 'normal'))
        for entry in self.entries:
            entry.configure(state='disabled' if busy else 'normal')
        self.solve_button.configure(text='Solving…' if busy else 'Solve puzzle  →')
        if busy:
            self.progress.start(12)
        else:
            self.progress.stop()
