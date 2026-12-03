"""Vendosja e 100 mysafireve ne 10 tavolina si problem SAT."""
import sys

from pysat.card import CardEnc, EncType
from pysat.formula import CNF, IDPool
from pysat.solvers import Solver

NUM_GUESTS = 100
NUM_TABLES = 10
SEATS = 10
MAX_DIFF = 3  # |meshkuj - femra| <= 3 ne cdo tavoline

# Te dhena shembull - ndryshoji sipas nevojes
MALES = set(range(1, 51))  # mysafiret 1-50 meshkuj, 51-100 femra
NOT_TOGETHER = [(1, 2), (1, 3), (1, 5), (3, 5), (20, 82), (99, 100)]
MUST_TOGETHER = [(3, 4), (10, 20), (10, 100), (24, 82)]

GUESTS = range(1, NUM_GUESTS + 1)
TABLES = range(1, NUM_TABLES + 1)


def build_cnf():
    pool = IDPool()
    cnf = CNF()

    def x(m, t):
        return pool.id((m, t))

    # Rezervo variablat x(m,t) si 1..1000, para variablave ndihmese
    for m in GUESTS:
        for t in TABLES:
            x(m, t)

    def card(method, lits, k):
        enc = method(lits=lits, bound=k, vpool=pool, encoding=EncType.seqcounter)
        cnf.extend(enc.clauses)

    # K1: cdo mysafir ne saktesisht nje tavoline
    for m in GUESTS:
        card(CardEnc.equals, [x(m, t) for t in TABLES], 1)

    # |M - F| <= D dhe M + F = S  =>  ceil((S-D)/2) <= M <= floor((S+D)/2)
    min_m = max(0, (SEATS - MAX_DIFF + 1) // 2)
    max_m = min(SEATS, (SEATS + MAX_DIFF) // 2)

    for t in TABLES:
        # K2: saktesisht SEATS mysafire ne tavoline
        card(CardEnc.equals, [x(m, t) for m in GUESTS], SEATS)
        # K3: balanca gjinore
        males = [x(m, t) for m in GUESTS if m in MALES]
        card(CardEnc.atleast, males, min_m)
        card(CardEnc.atmost, males, max_m)
        # K4: ciftet qe nuk ulen bashke
        for a, b in NOT_TOGETHER:
            cnf.append([-x(a, t), -x(b, t)])
        # K5: ciftet qe duhet te ulen bashke
        for a, b in MUST_TOGETHER:
            cnf.append([-x(a, t), x(b, t)])
            cnf.append([x(a, t), -x(b, t)])

    return cnf, x


def verify(tables):
    """Kontrollon zgjidhjen pavaresisht nga formula."""
    seat = {m: t for t, guests in tables.items() for m in guests}
    assert sorted(m for g in tables.values() for m in g) == list(GUESTS)
    for guests in tables.values():
        males = sum(m in MALES for m in guests)
        assert len(guests) == SEATS
        assert abs(males - (len(guests) - males)) <= MAX_DIFF
    assert all(seat[a] != seat[b] for a, b in NOT_TOGETHER)
    assert all(seat[a] == seat[b] for a, b in MUST_TOGETHER)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    cnf, x = build_cnf()
    cnf.to_file("problem.cnf")
    print(f"Variabla: {cnf.nv}, klauzola: {len(cnf.clauses)}")

    with Solver(name="glucose3", bootstrap_with=cnf.clauses) as solver:
        if not solver.solve():
            print("UNSAT")
            return
        true_vars = {v for v in solver.get_model() if v > 0}

    tables = {t: [m for m in GUESTS if x(m, t) in true_vars] for t in TABLES}
    verify(tables)
    print("SAT")
    for t, guests in tables.items():
        males = sum(m in MALES for m in guests)
        print(f"Tavolina {t:2} (M={males}, F={len(guests) - males}): {guests}")


if __name__ == "__main__":
    main()
