"""
Killer Sudoku Solver - Constraint Satisfaction Problem (CSP)

Modeli CSP:
  Variablat : 81 qelizat (r, c), r, c ne 0..8
  Domainet  : {1..9} per secilen qelize (te ngushtuara nga kafazet)
  Kufizimet : AllDifferent per cdo rresht, kolone, kuti 3x3 dhe kafaz
              Sum(kafaz) == shuma e kafazit

Teknikat:
  - Backtracking search
  - Forward checking (heqja e vleres nga fqinjet: rresht/kolone/kuti/kafaz)
  - Propagim i kafazeve (vetem shifrat qe dalin ne nje kombinim valid te shumes)
  - Naked singles (qeliza me nje vlere te vetme caktohet menjehere)
  - Heuristika MRV + tie-break me "degree" (me shume fqinje te pacaktuar)
  - LCV (Least Constraining Value) per renditjen e vlerave

Perdorimi:
  python killer_sudoku_csp.py                 # zgjidh shembullin e integruar
  python killer_sudoku_csp.py puzzle.json     # zgjidh nje enigme nga JSON
"""

from __future__ import annotations

import json
import sys
import time
from functools import lru_cache
from itertools import combinations

DIGITS = frozenset(range(1, 10))
Cell = tuple[int, int]


# --------------------------------------------------------------------------- #
#  Ndihmes: kombinimet e shifrave per nje kafaz
# --------------------------------------------------------------------------- #
@lru_cache(maxsize=None)
def cage_combinations(size: int, total: int, available: frozenset) -> tuple[frozenset, ...]:
    """Te gjitha bashkesite me `size` shifra te ndryshme nga `available` me shume `total`."""
    if size == 0:
        return (frozenset(),) if total == 0 else ()
    return tuple(
        frozenset(combo)
        for combo in combinations(sorted(available), size)
        if sum(combo) == total
    )


# --------------------------------------------------------------------------- #
#  Zgjidhesi
# --------------------------------------------------------------------------- #
class KillerSudokuSolver:
    def __init__(self, cages: list[tuple[int, list[Cell]]], grid: list[list[int]] | None = None):
        self.cages = [(total, [tuple(c) for c in cells]) for total, cells in cages]
        self.grid = grid or [[0] * 9 for _ in range(9)]
        self.variables: list[Cell] = [(r, c) for r in range(9) for c in range(9)]

        self._validate_input()

        # cage_of[cell] -> indeksi i kafazit
        self.cage_of: dict[Cell, int] = {}
        for idx, (_, cells) in enumerate(self.cages):
            for cell in cells:
                self.cage_of[cell] = idx

        # Kufizimet e shumes me shifra te ndryshme: kafazet + "rregulli i 45"
        self.sum_groups: list[tuple[int, list[Cell]]] = list(self.cages)
        self.sum_groups += self._innie_groups()
        self.groups_of: dict[Cell, list[int]] = {v: [] for v in self.variables}
        for idx, (_, cells) in enumerate(self.sum_groups):
            for cell in cells:
                self.groups_of[cell].append(idx)

        # peers[cell] -> qelizat qe nuk mund te kene te njejten vlere
        # (rresht, kolone, kuti 3x3, kafaz)
        self.peers: dict[Cell, frozenset[Cell]] = {}
        for r, c in self.variables:
            p = set()
            p.update((r, k) for k in range(9))
            p.update((k, c) for k in range(9))
            br, bc = 3 * (r // 3), 3 * (c // 3)
            p.update((br + i, bc + j) for i in range(3) for j in range(3))
            p.update(self.cages[self.cage_of[(r, c)]][1])
            p.discard((r, c))
            self.peers[(r, c)] = frozenset(p)

        self.stats = {"nodes": 0, "backtracks": 0}

    # ------------------------------------------------------------------ #
    def _validate_input(self) -> None:
        seen: set[Cell] = set()
        for total, cells in self.cages:
            for cell in cells:
                if not (0 <= cell[0] < 9 and 0 <= cell[1] < 9):
                    raise ValueError(f"Qelize jashte tabeles: {cell}")
                if cell in seen:
                    raise ValueError(f"Qeliza {cell} ndodhet ne me shume se nje kafaz")
                seen.add(cell)
            if len(cells) > 9:
                raise ValueError(f"Kafaz me {len(cells)} qeliza (maksimumi 9)")
            if not cage_combinations(len(cells), total, DIGITS):
                raise ValueError(f"Kafazi {cells} nuk mund te kete shume {total}")
        if len(seen) != 81:
            raise ValueError(f"Kafazet mbulojne {len(seen)}/81 qeliza; duhet t'i mbulojne te gjitha")
        total_sum = sum(t for t, _ in self.cages)
        if total_sum != 405:
            raise ValueError(f"Shuma e kafazeve eshte {total_sum}; duhet te jete 405 (9 x 45)")

    def _innie_groups(self) -> list[tuple[int, list[Cell]]]:
        """
        Rregulli i 45 (innies): ne cdo rresht/kolone/kuti shuma eshte 45.
        Kafazet qe jane krejt brenda njesise e dine shumen e tyre, keshtu qe
        qelizat e mbetura te njesise duhet te kene shumen 45 - (shuma e atyre kafazeve).
        Keto qeliza jane ne te njejten njesi, pra jane edhe te ndryshme -> "kafaz virtual".
        """
        units = [[(r, c) for c in range(9)] for r in range(9)]
        units += [[(r, c) for r in range(9)] for c in range(9)]
        units += [[(br + i, bc + j) for i in range(3) for j in range(3)]
                  for br in (0, 3, 6) for bc in (0, 3, 6)]
        groups = []
        for unit in units:
            unit_set = set(unit)
            inside = {self.cage_of[c] for c in unit
                      if set(self.cages[self.cage_of[c]][1]) <= unit_set}
            rest = [c for c in unit if self.cage_of[c] not in inside]
            if 0 < len(rest) < 9:
                total = 45 - sum(self.cages[i][0] for i in inside)
                groups.append((total, rest))
        return groups

    # ------------------------------------------------------------------ #
    #  Propagimi i kufizimeve
    # ------------------------------------------------------------------ #
    def _initial_domains(self) -> dict[Cell, set[int]] | None:
        domains = {v: set(DIGITS) for v in self.variables}
        for r, c in self.variables:
            if self.grid[r][c]:
                domains[(r, c)] = {self.grid[r][c]}
        return self._propagate(domains, set(self.variables))

    def _filter_group(self, domains: dict[Cell, set[int]], group_idx: int) -> list[Cell] | None:
        """
        Ngushton domainet e qelizave te nje grupi shume (kafaz ose innie):
        nje vlere mbetet vetem nese
        ekziston nje kombinim valid (shifra te ndryshme, shuma e sakte) qe e permban
        dhe qe mund t'u caktohet qelizave te mbetura.
        Kthen qelizat qe ndryshuan, ose None nese kafazi s'ka zgjidhje.
        """
        total, cells = self.sum_groups[group_idx]
        fixed = [domains[c] for c in cells if len(domains[c]) == 1]
        fixed_vals = [next(iter(d)) for d in fixed]
        if len(set(fixed_vals)) != len(fixed_vals):
            return None
        open_cells = [c for c in cells if len(domains[c]) > 1]
        remaining = total - sum(fixed_vals)
        if not open_cells:
            return [] if remaining == 0 else None

        available = frozenset(set().union(*(domains[c] for c in open_cells)) - set(fixed_vals))
        supported: dict[Cell, set[int]] = {c: set() for c in open_cells}
        for combo in cage_combinations(len(open_cells), remaining, available):
            if self._can_match(open_cells, combo, domains):
                for c in open_cells:
                    supported[c] |= domains[c] & combo

        changed = []
        for c in open_cells:
            if not supported[c]:
                return None
            if supported[c] != domains[c]:
                domains[c] = supported[c]
                changed.append(c)
        return changed

    @staticmethod
    def _can_match(cells: list[Cell], combo: frozenset, domains: dict[Cell, set[int]]) -> bool:
        """A mund t'u caktohen shifrat e `combo` qelizave (nje-me-nje)? (matching i thjeshte)"""
        order = sorted(cells, key=lambda c: len(domains[c] & combo))
        used: set[int] = set()

        def assign(i: int) -> bool:
            if i == len(order):
                return True
            for v in domains[order[i]] & combo:
                if v not in used:
                    used.add(v)
                    if assign(i + 1):
                        return True
                    used.discard(v)
            return False

        return assign(0)

    def _propagate(self, domains: dict[Cell, set[int]], queue: set[Cell]) -> dict[Cell, set[int]] | None:
        """
        Propagim deri ne pike fikse:
          1. Qeliza me vlere te vetme -> hiqe vleren nga te gjithe fqinjet (forward checking)
          2. Grupet e shumes te qelizes (kafazi + innies) -> filtrim sipas kombinimeve
        Kthen None nese ndonje domain mbetet bosh (dead end).
        """
        processed_singletons: set[Cell] = set()
        while queue:
            cell = queue.pop()
            dom = domains[cell]
            if not dom:
                return None

            if len(dom) == 1 and cell not in processed_singletons:
                processed_singletons.add(cell)
                val = next(iter(dom))
                for p in self.peers[cell]:
                    if val in domains[p]:
                        if len(domains[p]) == 1:
                            return None
                        domains[p] = domains[p] - {val}
                        queue.add(p)

            for g in self.groups_of[cell]:
                changed = self._filter_group(domains, g)
                if changed is None:
                    return None
                queue.update(changed)
        return domains

    # ------------------------------------------------------------------ #
    #  Kerkimi
    # ------------------------------------------------------------------ #
    def _select_variable(self, domains: dict[Cell, set[int]]) -> Cell:
        """MRV; ne barazim, zgjidh qelizen me me shume fqinje te pacaktuar (degree)."""
        open_vars = [v for v in self.variables if len(domains[v]) > 1]
        return min(
            open_vars,
            key=lambda v: (len(domains[v]), -sum(1 for p in self.peers[v] if len(domains[p]) > 1)),
        )

    def _order_values(self, var: Cell, domains: dict[Cell, set[int]]) -> list[int]:
        """LCV: provo se pari vleren qe heq me pak opsione nga fqinjet."""
        return sorted(domains[var], key=lambda val: sum(val in domains[p] for p in self.peers[var]))

    def _search(self, domains: dict[Cell, set[int]], limit: int, found: list):
        self.stats["nodes"] += 1
        if all(len(d) == 1 for d in domains.values()):
            found.append({v: next(iter(d)) for v, d in domains.items()})
            return
        var = self._select_variable(domains)
        for val in self._order_values(var, domains):
            child = {v: set(d) for v, d in domains.items()}
            child[var] = {val}
            child = self._propagate(child, {var})
            if child is not None:
                self._search(child, limit, found)
                if len(found) >= limit:
                    return
            self.stats["backtracks"] += 1

    def _run(self, limit: int) -> list[dict[Cell, int]]:
        self.stats = {"nodes": 0, "backtracks": 0}
        domains = self._initial_domains()
        found: list[dict[Cell, int]] = []
        if domains is not None:
            self._search(domains, limit, found)
        return found

    # ------------------------------------------------------------------ #
    #  API publike
    # ------------------------------------------------------------------ #
    def solve(self) -> list[list[int]] | None:
        sols = self._run(limit=1)
        if not sols:
            return None
        return [[sols[0][(r, c)] for c in range(9)] for r in range(9)]

    def count_solutions(self, limit: int = 2) -> int:
        """Numeron zgjidhjet deri ne `limit` (limit=2 mjafton per te kontrolluar unicitetin)."""
        return len(self._run(limit))

    def verify(self, solution: list[list[int]]) -> bool:
        """Kontroll i pavarur i te gjitha rregullave."""
        units = [[(r, c) for c in range(9)] for r in range(9)]
        units += [[(r, c) for r in range(9)] for c in range(9)]
        units += [[(br + i, bc + j) for i in range(3) for j in range(3)]
                  for br in (0, 3, 6) for bc in (0, 3, 6)]
        for unit in units:
            if sorted(solution[r][c] for r, c in unit) != list(range(1, 10)):
                return False
        for total, cells in self.cages:
            vals = [solution[r][c] for r, c in cells]
            if sum(vals) != total or len(set(vals)) != len(vals):
                return False
        for r in range(9):
            for c in range(9):
                if self.grid[r][c] and self.grid[r][c] != solution[r][c]:
                    return False
        return True


# --------------------------------------------------------------------------- #
#  Paraqitja
# --------------------------------------------------------------------------- #
def format_grid(grid: list[list[int]]) -> str:
    lines = []
    for r, row in enumerate(grid):
        if r and r % 3 == 0:
            lines.append("------+-------+------")
        parts = []
        for c, v in enumerate(row):
            if c and c % 3 == 0:
                parts.append("|")
            parts.append(str(v) if v else ".")
        lines.append(" ".join(parts))
    return "\n".join(lines)


def format_cages(cages: list[tuple[int, list[Cell]]]) -> str:
    """Tabela ku cdo qelize tregon shkronjen e kafazit te saj; poshte, shumat."""
    labels = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
    board = [["?"] * 9 for _ in range(9)]
    for idx, (_, cells) in enumerate(cages):
        for r, c in cells:
            board[r][c] = labels[idx % len(labels)]
    sums = ", ".join(f"{labels[i % len(labels)]}={t}" for i, (t, _) in enumerate(cages))
    rows = []
    for r, row in enumerate(board):
        if r and r % 3 == 0:
            rows.append("------+-------+------")
        rows.append(" ".join(row[0:3]) + " | " + " ".join(row[3:6]) + " | " + " ".join(row[6:9]))
    return "\n".join(rows) + "\n\nShumat: " + sums


def load_puzzle(path: str) -> tuple[list[tuple[int, list[Cell]]], list[list[int]] | None]:
    """
    Formati JSON:
    {
      "cages": [ {"sum": 10, "cells": [[0,0],[0,1]]}, ... ],
      "grid":  [[0,0,...], ...]      # opsionale
    }
    """
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    cages = [(c["sum"], [tuple(x) for x in c["cells"]]) for c in data["cages"]]
    return cages, data.get("grid")


# --------------------------------------------------------------------------- #
#  Shembull: Killer Sudoku i vertete (tabele bosh, 81 qeliza ne kafaze,
#  zgjidhje unike). Qelizat jane (rresht, kolone), duke filluar nga 0.
# --------------------------------------------------------------------------- #
EXAMPLE_CAGES: list[tuple[int, list[Cell]]] = [
    (10, [(0, 0), (0, 1)]),
    (18, [(0, 2), (0, 3), (1, 2)]),
    (15, [(0, 4), (0, 5), (1, 4)]),
    (17, [(0, 6), (1, 5), (1, 6), (2, 5)]),
    (14, [(0, 7), (1, 7), (2, 7), (3, 7)]),
    (12, [(0, 8), (1, 8)]),
    (14, [(1, 0), (1, 1)]),
    ( 9, [(1, 3), (2, 3)]),
    (11, [(2, 0), (2, 1), (2, 2)]),
    (22, [(2, 4), (3, 3), (3, 4)]),
    (21, [(2, 6), (3, 6), (4, 6), (4, 7)]),
    (17, [(2, 8), (3, 8), (4, 8), (5, 8)]),
    (11, [(3, 0), (3, 1)]),
    (24, [(3, 2), (4, 2), (5, 2), (6, 2)]),
    (16, [(3, 5), (4, 4), (4, 5)]),
    (12, [(4, 0), (4, 1), (5, 0)]),
    (19, [(4, 3), (5, 3), (6, 3)]),
    (16, [(5, 1), (6, 1), (7, 1)]),
    (20, [(5, 4), (6, 4), (6, 5), (6, 6)]),
    ( 9, [(5, 5), (5, 6)]),
    (13, [(5, 7), (6, 7)]),
    (18, [(6, 0), (7, 0), (8, 0)]),
    (12, [(6, 8), (7, 7), (7, 8)]),
    (19, [(7, 2), (7, 3), (7, 4), (8, 1), (8, 2)]),
    (14, [(7, 5), (7, 6), (8, 5)]),
    ( 6, [(8, 3), (8, 4)]),
    (16, [(8, 6), (8, 7), (8, 8)]),
]


def main() -> None:
    if len(sys.argv) > 1:
        cages, grid = load_puzzle(sys.argv[1])
    else:
        cages, grid = EXAMPLE_CAGES, None

    solver = KillerSudokuSolver(cages, grid)
    print("Kafazet:\n")
    print(format_cages(solver.cages))
    print()

    start = time.perf_counter()
    solution = solver.solve()
    elapsed = time.perf_counter() - start

    if solution is None:
        print("Nuk ekziston zgjidhje.")
        return

    print("Zgjidhja:\n")
    print(format_grid(solution))
    print(f"\nKoha: {elapsed * 1000:.1f} ms | nyje: {solver.stats['nodes']} | "
          f"backtrack: {solver.stats['backtracks']}")
    print("E verifikuar:", "PO" if solver.verify(solution) else "JO")

    n = solver.count_solutions(limit=2)
    print("Zgjidhje unike:", "PO" if n == 1 else "JO (ka me shume se nje)")


if __name__ == "__main__":
    main()
