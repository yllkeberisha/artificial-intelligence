"""Blocked N-Queens zgjidhur me A* (f = g + h).

Modeli:
  * Gjendja  : tuple me kolonat e mbretëreshave të vendosura rresht pas rreshti.
  * Veprimi  : vendos mbretëreshën e rreshtit tjetër në një kolonë të sigurt.
  * Kostoja  : g(n) = numri i mbretëreshave të vendosura (kosto 1 për veprim).
  * Qëllimi  : të gjitha N rreshtat të plotësuar.
  * Qelizat e bllokuara: nuk lejojnë vendosje mbretëreshe. Me --block-lines
    ato ndërpresin edhe vijat e sulmit (kolona/diagonale).

Përdorimi:
  python blocked_queens_astar.py -n 8 -b "[1,1,2,4]" --heuristic h2 --all
  python blocked_queens_astar.py --asp instance.lp      # formati i ASP-competition
  python blocked_queens_astar.py --compare
  python blocked_queens_astar.py --check-admissible
"""
import argparse
import heapq
import itertools
import random
import time
from typing import Callable, Dict, List, Optional, Set, Tuple

INF = float("inf")
State = Tuple[int, ...]


class BlockedQueensAStar:
    def __init__(self, n: int, blocked: Optional[Set[Tuple[int, int]]] = None,
                 block_lines: bool = False):
        self.n = n
        self.blocked = set(blocked or ())
        self.block_lines = block_lines
        self.heuristics: Dict[str, Callable[[State], float]] = {
            "h1": self.h_remaining_rows,
            "h2": self.h_forward_checking,
            "h3": self.h_weighted_scarcity,
        }
        self.solutions: List[State] = []
        self.expanded = 0
        self.generated = 0

    # ---------- rregullat e problemit ----------
    def attacks(self, r1: int, c1: int, r2: int, c2: int) -> bool:
        """A sulmon mbretëresha (r1,c1) qelizën (r2,c2)? Supozon r1 < r2."""
        dr, dc = r2 - r1, c2 - c1
        if not (dc == 0 or abs(dc) == dr):
            return False
        if self.block_lines:
            step = (dc > 0) - (dc < 0)
            r, c = r1 + 1, c1 + step
            while r < r2:
                if (r, c) in self.blocked:
                    return False
                r, c = r + 1, c + step
        return True

    def is_safe(self, state: State, row: int, col: int) -> bool:
        if (row, col) in self.blocked:
            return False
        return not any(self.attacks(r, c, row, col) for r, c in enumerate(state))

    def free_cols(self, state: State, row: int) -> List[int]:
        return [c for c in range(self.n) if self.is_safe(state, row, c)]

    # ---------- heuristikat (vlerësojnë koston e mbetur deri te qëllimi) ----------
    def h_remaining_rows(self, state: State) -> float:
        """h1: numri i rreshtave të mbetur. ADMISSIBLE (dhe konsistente)."""
        return self.n - len(state)

    def h_forward_checking(self, state: State) -> float:
        """h2: si h1, por INF nëse ndonjë rresht i mbetur nuk ka kolonë të lirë.
        ADMISSIBLE: INF vihet vetëm kur gjendja realisht nuk ka zgjidhje."""
        row = len(state)
        for r in range(row, self.n):
            if not self.free_cols(state, r):
                return INF
        return self.n - row

    def h_weighted_scarcity(self, state: State) -> float:
        """h3: h2 + sum(1/kolona të lira) për rreshtat e mbetur.
        Favorizon gjendjet ku rreshtat kanë më shumë liri. NUK është admissible
        (mbivlerëson koston reale n - row)."""
        row = len(state)
        total = float(self.n - row)
        for r in range(row, self.n):
            k = len(self.free_cols(state, r))
            if k == 0:
                return INF
            total += 1.0 / k
        return total

    # ---------- A* ----------
    def solve(self, heuristic: str = "h2", find_all: bool = False) -> List[State]:
        h = self.heuristics[heuristic]
        self.solutions, self.expanded, self.generated = [], 0, 0
        counter = itertools.count()
        start: State = ()
        h0 = h(start)
        if h0 == INF:
            return self.solutions
        # (f, -g, id, state): në barazim f, preferohet gjendja më e thellë
        heap = [(h0, 0, next(counter), start)]
        while heap:
            _, _, _, state = heapq.heappop(heap)
            if len(state) == self.n:
                self.solutions.append(state)
                if not find_all:
                    break
                continue
            self.expanded += 1
            row = len(state)
            for col in range(self.n):
                if not self.is_safe(state, row, col):
                    continue
                new = state + (col,)
                hv = h(new)
                if hv == INF:
                    continue
                g = len(new)
                self.generated += 1
                heapq.heappush(heap, (g + hv, -g, next(counter), new))
        return self.solutions

    def print_solution(self, solution: State) -> None:
        for i in range(self.n):
            print(" ".join("Q" if j == solution[i] else "B" if (i, j) in self.blocked else "."
                           for j in range(self.n)))
        print()


# ---------- ndihmëse ----------
def parse_blocked_cells(s: Optional[str], n: int) -> Set[Tuple[int, int]]:
    """Hyrja numërohet nga 1 (si në benchmark); brenda kodit nga 0."""
    if not s:
        return set()
    nums = [int(x) for x in s.strip("[] ").split(",") if x.strip()]
    if len(nums) % 2:
        raise ValueError("Qelizat e bllokuara duhet të jenë çifte x,y")
    if any(not 1 <= x <= n for x in nums):
        raise ValueError(f"Rreshtat dhe kolonat duhet të jenë nga 1 deri në {n}")
    return {(r - 1, c - 1) for r, c in zip(nums[::2], nums[1::2])}


def parse_asp_instance(path: str) -> Tuple[int, Set[Tuple[int, int]]]:
    """Lexon instancen ne formatin e ASP-competition:
    num(1). ... num(N).  dhe  block(i,j).  (numerohen nga 1)."""
    import re
    text = open(path, encoding="utf-8").read()
    nums = [int(k) for k in re.findall(r"\bnum\(\s*(\d+)\s*\)", text)]
    if not nums:
        raise ValueError("Instanca nuk ka fakte num(k).")
    n = max(nums)
    blocked = {(int(i) - 1, int(j) - 1)
               for i, j in re.findall(r"\bblock\(\s*(\d+)\s*,\s*(\d+)\s*\)", text)}
    return n, blocked


def to_asp(solution: State) -> str:
    """Zgjidhja si atome queen(i,j). (numerohen nga 1), si ne benchmark."""
    return " ".join(f"queen({r + 1},{c + 1})." for r, c in enumerate(solution))


def random_blocked(n: int, k: int, seed: int) -> Set[Tuple[int, int]]:
    rng = random.Random(seed)
    cells = [(r, c) for r in range(n) for c in range(n)]
    return set(rng.sample(cells, k))


def compare() -> None:
    configs = [(6, 0), (8, 0), (8, 6), (10, 0), (10, 10)]
    print("| N | bllokuara | mënyra | heuristika | nyje të zgjeruara | nyje të gjeneruara | zgjidhje | koha (s) |")
    print("|---|---|---|---|---|---|---|---|")
    for n, k in configs:
        blocked = random_blocked(n, k, seed=42)
        for find_all in (False, True):
            for name in ("h1", "h2", "h3"):
                s = BlockedQueensAStar(n, blocked)
                t = time.perf_counter()
                sols = s.solve(name, find_all)
                dt = time.perf_counter() - t
                print(f"| {n} | {k} | {'të gjitha' if find_all else 'e para'} | {name} | "
                      f"{s.expanded} | {s.generated} | {len(sols)} | {dt:.3f} |")


def check_admissible(n: int = 6) -> None:
    """Krahason çdo h me koston reale të mbetur h* mbi të gjitha gjendjet e arritshme.
    h*(s) = n - len(s) nëse s mund të plotësohet, përndryshe INF."""
    for k in (0, 4):
        blocked = random_blocked(n, k, seed=7)
        s = BlockedQueensAStar(n, blocked)
        memo: Dict[State, bool] = {}

        def completable(state: State) -> bool:
            if state in memo:
                return memo[state]
            if len(state) == n:
                memo[state] = True
                return True
            ok = any(completable(state + (c,)) for c in range(n) if s.is_safe(state, len(state), c))
            memo[state] = ok
            return ok

        states: List[State] = []

        def collect(state: State) -> None:
            states.append(state)
            if len(state) < n:
                for c in range(n):
                    if s.is_safe(state, len(state), c):
                        collect(state + (c,))

        collect(())
        print(f"N={n}, bllokuara={k}, gjendje të arritshme={len(states)}")
        for name, h in s.heuristics.items():
            viol = sum(1 for st in states
                       if h(st) > ((n - len(st)) if completable(st) else INF))
            print(f"  {name}: shkelje të h <= h* = {viol} -> {'ADMISSIBLE' if viol == 0 else 'JO admissible'}")


def main() -> None:
    p = argparse.ArgumentParser(description="Blocked N-Queens me A*")
    p.add_argument("-n", type=int, help="Madhësia e tabelës")
    p.add_argument("-b", type=str, help="Qelizat e bllokuara [r1,c1,r2,c2,...]")
    p.add_argument("--asp", type=str, help="Skedar instance ne formatin ASP (num/block)")
    p.add_argument("--heuristic", choices=["h1", "h2", "h3"], default="h2")
    p.add_argument("--all", action="store_true", help="Gjej të gjitha zgjidhjet")
    p.add_argument("--block-lines", action="store_true",
                   help="Qelizat e bllokuara ndërpresin edhe sulmet")
    p.add_argument("--compare", action="store_true", help="Tabela krahasuese")
    p.add_argument("--check-admissible", action="store_true", help="Kontrollo admissibility")
    a = p.parse_args()

    if a.compare:
        return compare()
    if a.check_admissible:
        return check_admissible()
    if a.asp:
        n, blocked = parse_asp_instance(a.asp)
    elif a.n is not None:
        n, blocked = a.n, parse_blocked_cells(a.b, a.n)
    else:
        p.error("jepni -n ose --asp")
    s = BlockedQueensAStar(n, blocked, a.block_lines)
    sols = s.solve(a.heuristic, a.all)
    print(f"{len(sols)} zgjidhje | heuristika={a.heuristic} | "
          f"zgjeruar={s.expanded} gjeneruar={s.generated}")
    for i, sol in enumerate(sols, 1):
        print(f"Zgjidhja {i}: {to_asp(sol)}")
        s.print_solution(sol)


if __name__ == "__main__":
    main()
