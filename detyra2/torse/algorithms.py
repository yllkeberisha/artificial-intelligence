"""Metaheuristics for SpOC-3 Torso Decompositions.

Solution representation: a permutation of the n vertices (+ threshold t).
Because one pass over a permutation gives the degree of every elimination
step, we evaluate *all* thresholds t at once: width(t) = max(deg[t:]).
So each permutation yields a whole staircase of (width, t) Pareto points,
and the threshold part of the decision vector is optimised exactly.

Evaluation function of a permutation (to maximise), lexicographic:
    1. HV  = hypervolume of its staircase against (n, n)
    2. -#steps that reach the maximum width   (plateau breaker)
    3. -sum(deg^2)                             (smoothness, fewer big steps)
Competition score = -HV of the best <= 20 points in the global archive.
"""
from __future__ import annotations

import math
import random
import time

from core import (MAX_TW, Archive, hypervolume, staircase, step_degrees)


# =================================================================== helpers
def evaluate_perm(perm, P):
    deg = step_degrees(perm, P.bits, P.n)
    mx = max(deg)
    if mx > MAX_TW:
        return (-1, 0, 0), deg
    hv = hypervolume(staircase(deg), P.n)
    return (hv, -deg.count(mx), -sum(d * d for d in deg)), deg


class Problem:
    def __init__(self, n, adj, bits, rng, log=print):
        self.n, self.adj, self.bits, self.rng, self.log = n, adj, bits, rng, log
        self.archive = Archive(n)         # global archive (all algorithms)
        self.evals = 0

    def evaluate(self, perm, archive=None):
        f, deg = evaluate_perm(perm, self)
        self.evals += 1
        if f[0] >= 0:
            self.archive.add_perm(perm, deg)
            if archive is not None:
                archive.add_perm(perm, deg)
        return f, deg


# ------------------------------------------------------------ neighbourhood
def op_swap(perm, rng, deg=None):
    p = list(perm)
    i, j = rng.sample(range(len(p)), 2)
    p[i], p[j] = p[j], p[i]
    return p, "swap"


def op_shift(perm, rng, deg=None):
    """Random shift (insertion): take a vertex out and insert it elsewhere."""
    p = list(perm)
    i, j = rng.sample(range(len(p)), 2)
    v = p.pop(i)
    p.insert(j, v)
    return p, "shift"


def op_bottleneck_shift(perm, rng, deg):
    """Shift one of the vertices that create the maximum width."""
    p = list(perm)
    mx = max(deg)
    cands = [i for i, d in enumerate(deg) if d >= mx - 1]
    i = rng.choice(cands)
    v = p.pop(i)
    # move it later (it will have fewer successors) or a bit earlier
    if rng.random() < 0.7:
        j = rng.randrange(i, len(p) + 1)
    else:
        j = rng.randrange(0, i + 1)
    p.insert(j, v)
    return p, "bshift"


def op_block_reverse(perm, rng, deg=None):
    p = list(perm)
    i = rng.randrange(len(p) - 1)
    j = min(len(p), i + rng.randint(2, 12))
    p[i:j] = reversed(p[i:j])
    return p, "reverse"


OPS = [(op_shift, 0.35), (op_bottleneck_shift, 0.35),
       (op_swap, 0.20), (op_block_reverse, 0.10)]


def random_move(perm, rng, deg):
    r = rng.random()
    acc = 0
    for op, w in OPS:
        acc += w
        if r <= acc:
            return op(perm, rng, deg)
    return op_shift(perm, rng, deg)


# ----------------------------------------------------- elimination engine
def eliminate(P, choose, pool_extra=0, max_pool=None):
    """Greedy elimination game on bitsets.

    At each step the candidates are the alive vertices with current degree
    <= min_degree + pool_extra; `choose(cands, state)` picks one.
    """
    n = P.n
    g = list(P.bits)
    deg = [b.bit_count() for b in g]
    orig = deg[:]
    buckets = {}
    for v in range(n):
        buckets.setdefault(deg[v], set()).add(v)
    elim_nb = [0] * n                      # eliminated neighbours so far
    order = []
    mind = 0
    state = {"g": g, "deg": deg, "orig": orig, "elim_nb": elim_nb,
             "step": 0, "n": n}
    for step in range(n):
        while not buckets.get(mind):
            mind += 1
        cands = []
        d = mind
        while d <= mind + pool_extra and d <= n:
            b = buckets.get(d)
            if b:
                cands.extend(b)
            d += 1
            if max_pool and len(cands) >= max_pool:
                break
        if max_pool and len(cands) > max_pool:
            cands = P.rng.sample(cands, max_pool)
        state["step"] = step
        state["mind"] = mind
        v = choose(cands, state) if len(cands) > 1 else cands[0]
        nb = g[v]
        buckets[deg[v]].discard(v)
        order.append(v)
        vb = 1 << v
        s = nb
        while s:
            b = s & -s
            s ^= b
            u = b.bit_length() - 1
            g[u] = (g[u] | nb) & ~b & ~vb
            elim_nb[u] += 1
            nd = g[u].bit_count()
            if nd != deg[u]:
                buckets[deg[u]].discard(u)
                deg[u] = nd
                buckets.setdefault(nd, set()).add(u)
                if nd < mind:
                    mind = nd
        g[v] = 0
    return order


def fill_in(g, v):
    nb = g[v]
    total = 0
    s = nb
    while s:
        b = s & -s
        s ^= b
        total += (nb & ~g[b.bit_length() - 1] & ~b).bit_count()
    return total // 2


def min_degree_order(P, tie="random"):
    rng = P.rng
    return eliminate(P, lambda c, s: rng.choice(c))


def min_fill_tiebreak_order(P):
    """Min-degree; ties broken by min fill-in (classic hybrid)."""
    rng = P.rng
    def ch(c, s):
        c = c if len(c) <= 24 else rng.sample(c, 24)
        return min(c, key=lambda v: (fill_in(s["g"], v), rng.random()))
    return eliminate(P, ch)


# ====================================================== 1. HILL CLIMBING
def hill_climbing(P, start, budget, name="HC"):
    """First-improvement stochastic hill climbing (swap, shift, bottleneck)."""
    arch = Archive(P.n)
    rng = P.rng
    cur = list(start)
    fc, dc = P.evaluate(cur, arch)
    t0 = time.time()
    it = acc = 0
    stats = {}
    P.log(f"  [{name}] start: HV={fc[0]}, width(t=0)={max(dc)}")
    while time.time() - t0 < budget:
        it += 1
        cand, opname = random_move(cur, rng, dc)
        f, d = P.evaluate(cand, arch)
        if f >= fc:                       # accept equal -> walk on plateaus
            if f > fc:
                acc += 1
                stats[opname] = stats.get(opname, 0) + 1
            cur, fc, dc = cand, f, d
        if it % 2000 == 0:
            P.log(f"  [{name}] iter {it}: HV={fc[0]} width0={max(dc)} "
                  f"archive -HV={-arch.hv_all()}")
    P.log(f"  [{name}] done: {it} iters, {acc} improving moves {stats}")
    return arch, cur, fc


# ================================================== 2. SIMULATED ANNEALING
def simulated_annealing(P, start, budget, T0=None, name="SA"):
    arch = Archive(P.n)
    rng = P.rng
    cur = list(start)
    fc, dc = P.evaluate(cur, arch)
    best, fb = cur, fc
    n = P.n
    # temperature in HV units: a width step costs about n of HV
    T0 = T0 or 0.5 * n
    t0 = time.time()
    it = acc = 0
    while True:
        el = time.time() - t0
        if el >= budget:
            break
        T = T0 * (0.001 ** (el / budget))      # geometric cooling
        it += 1
        cand, _ = random_move(cur, rng, dc)
        f, d = P.evaluate(cand, arch)
        if f[0] < 0:
            continue
        delta = (f[0] - fc[0]) + 1e-3 * (f[1] - fc[1]) + 1e-6 * (f[2] - fc[2])
        if delta >= 0 or rng.random() < math.exp(delta / T):
            cur, fc, dc = cand, f, d
            acc += 1
            if fc > fb:
                best, fb = cur, fc
        if it % 2000 == 0:
            P.log(f"  [{name}] iter {it} T={T:.1f}: cur HV={fc[0]} best HV={fb[0]} "
                  f"archive -HV={-arch.hv_all()}")
    P.log(f"  [{name}] done: {it} iters, accepted {acc}")
    return arch, best, fb


# ============================================================ 3. GRASP
def grasp(P, budget, ls_budget, name="GRASP"):
    """Randomised greedy (RCL over degrees, min-fill tiebreak) + local search."""
    arch = Archive(P.n)
    rng = P.rng
    t0 = time.time()
    best, fb = None, (-1,)
    k = 0
    while time.time() - t0 < budget:
        k += 1
        extra = rng.choice([0, 0, 1, 1, 2, 3])          # RCL width (alpha)
        use_fill = rng.random() < 0.5 and P.n * 1.0 < 2000
        def ch(c, s):
            if use_fill:
                c2 = c if len(c) <= 16 else rng.sample(c, 16)
                sc = sorted(c2, key=lambda v: fill_in(s["g"], v))
                return rng.choice(sc[:max(1, len(sc) // 3)])
            return rng.choice(c)
        order = eliminate(P, ch, pool_extra=extra, max_pool=64)
        f, d = P.evaluate(order, arch)
        # short local improvement
        cur, fc, dc = order, f, d
        t1 = time.time()
        while time.time() - t1 < ls_budget and time.time() - t0 < budget:
            cand, _ = random_move(cur, rng, dc)
            f2, d2 = P.evaluate(cand, arch)
            if f2 >= fc:
                cur, fc, dc = cand, f2, d2
        if fc > fb:
            best, fb = cur, fc
        P.log(f"  [{name}] build {k}: RCL+{extra} fill={use_fill} "
              f"HV {f[0]} -> {fc[0]} | archive -HV={-arch.hv_all()}")
    return arch, best, fb


# =================================================== 4. VNS
def vns(P, start, budget, kmax=6, ls_iters=300, name="VNS"):
    """Variable Neighbourhood Search: shake with k random shifts, then descend."""
    arch = Archive(P.n)
    rng = P.rng
    cur = list(start)
    fc, dc = P.evaluate(cur, arch)
    t0 = time.time()
    k = 1
    rounds = 0
    while time.time() - t0 < budget:
        rounds += 1
        x = cur
        d = dc
        for _ in range(k):                         # shaking in N_k
            x, _ = (op_shift if rng.random() < 0.6 else op_bottleneck_shift)(x, rng, d)
        fx, dx = P.evaluate(x, arch)
        for _ in range(ls_iters):                  # local descent
            if time.time() - t0 >= budget:
                break
            y, _ = random_move(x, rng, dx)
            fy, dy = P.evaluate(y, arch)
            if fy >= fx:
                x, fx, dx = y, fy, dy
        if fx > fc:
            cur, fc, dc = x, fx, dx
            k = 1
        else:
            k = k + 1 if k < kmax else 1
        if rounds % 10 == 0:
            P.log(f"  [{name}] round {rounds} k={k}: HV={fc[0]} "
                  f"width0={max(dc)} archive -HV={-arch.hv_all()}")
    return arch, cur, fc


# =========================================== 5. EVOLUTIONARY ALGORITHM
def order_crossover(a, b, rng):
    n = len(a)
    l, r = sorted(rng.sample(range(n), 2))
    child = [None] * n
    child[l:r] = a[l:r]
    used = set(a[l:r])
    rest = [g for g in b if g not in used]
    k = 0
    for i in range(n):
        if child[i] is None:
            child[i] = rest[k]
            k += 1
    return child


def position_crossover(a, b, rng):
    """Average the positions of each vertex (keeps elimination 'timing')."""
    n = len(a)
    pa = {v: i for i, v in enumerate(a)}
    pb = {v: i for i, v in enumerate(b)}
    w = rng.random()
    return sorted(range(n), key=lambda v: w * pa[v] + (1 - w) * pb[v] + rng.random())


def evolutionary(P, seeds, budget, pop_size=24, name="EA"):
    arch = Archive(P.n)
    rng = P.rng
    pop = []
    for s in seeds:
        f, d = P.evaluate(s, arch)
        pop.append((f, list(s), d))
    while len(pop) < pop_size:
        o = min_degree_order(P)
        f, d = P.evaluate(o, arch)
        pop.append((f, o, d))
    pop.sort(key=lambda x: x[0], reverse=True)
    pop = pop[:pop_size]
    t0 = time.time()
    gen = 0
    while time.time() - t0 < budget:
        gen += 1
        off = []
        for _ in range(pop_size):
            if time.time() - t0 >= budget:
                break
            a = max(rng.sample(pop, 3), key=lambda x: x[0])
            b = max(rng.sample(pop, 3), key=lambda x: x[0])
            if rng.random() < 0.5:
                c = order_crossover(a[1], b[1], rng)
            else:
                c = position_crossover(a[1], b[1], rng)
            d0 = a[2]
            for _ in range(rng.randint(1, 3)):
                c, _ = random_move(c, rng, d0)
            f, d = P.evaluate(c, arch)
            off.append((f, c, d))
        pop = sorted(pop + off, key=lambda x: x[0], reverse=True)[:pop_size]
        if gen % 5 == 0 or gen == 1:
            P.log(f"  [{name}] gen {gen}: best HV={pop[0][0][0]} "
                  f"width0={max(pop[0][2])} archive -HV={-arch.hv_all()}")
    return arch, pop[0][1], pop[0][0]


# ================================================ 6. NEURO-EVOLUTION
class MLP:
    """Tiny neural network (features -> hidden tanh -> score)."""
    NF = 7

    def __init__(self, w, H=8):
        self.H = H
        nf = self.NF
        self.W1 = [w[i * nf:(i + 1) * nf] for i in range(H)]
        o = H * nf
        self.b1 = w[o:o + H]
        self.W2 = w[o + H:o + 2 * H]

    @staticmethod
    def size(H=8):
        return H * MLP.NF + 2 * H

    def __call__(self, x):
        s = 0.0
        for i in range(self.H):
            z = self.b1[i]
            row = self.W1[i]
            for j in range(self.NF):
                z += row[j] * x[j]
            s += self.W2[i] * math.tanh(z)
        return s


def nn_order(P, net, pool_extra=2, max_pool=24):
    """Elimination order built by the neural policy (lowest score first)."""
    n = P.n
    rng = P.rng
    use_fill = n < 2000

    def ch(c, s):
        g, deg, orig, en = s["g"], s["deg"], s["orig"], s["elim_nb"]
        md = s["mind"]
        prog = s["step"] / n
        best, bv = None, None
        for v in c:
            d = deg[v]
            fl = fill_in(g, v) / (1 + d * d) if (use_fill and d < 120) else 0.5
            x = (d / 50.0, (d - md) / 3.0, orig[v] / 50.0,
                 en[v] / (1 + orig[v]), fl, prog, rng.random() * 0.1)
            sc = net(x)
            if bv is None or sc < bv:
                best, bv = v, sc
        return best
    return eliminate(P, ch, pool_extra=pool_extra, max_pool=max_pool)


def neuro_evolution(P, budget, name="NE", H=8, lam=8, sigma0=0.5):
    """(1+lambda)-style Evolution Strategy over the MLP weights.

    The network is the 'brain' that decides which vertex to eliminate next;
    the ES evolves its weights, the fitness is the HV of the order it builds.
    """
    arch = Archive(P.n)
    rng = P.rng
    D = MLP.size(H)
    # start near min-degree: weight on 'degree' feature, small noise elsewhere
    mean = [rng.gauss(0, 0.1) for _ in range(D)]
    mean[0] = 1.0                      # W1[0][deg]
    mean[H * MLP.NF + H] = 1.0         # W2[0]
    sigma = sigma0
    o = nn_order(P, MLP(mean, H))
    fm, d = P.evaluate(o, arch)
    best_w, fb = mean, fm
    t0 = time.time()
    gen = 0
    while time.time() - t0 < budget:
        gen += 1
        cands = []
        for _ in range(lam):
            if time.time() - t0 >= budget:
                break
            w = [m + sigma * rng.gauss(0, 1) for m in mean]
            o = nn_order(P, MLP(w, H))
            f, d = P.evaluate(o, arch)
            cands.append((f, w))
        if not cands:
            break
        cands.sort(key=lambda x: x[0], reverse=True)
        mu = max(1, len(cands) // 4)
        # weighted recombination of the mu best (like CMA-ES mean update)
        if cands[0][0] >= fm:
            mean = [sum(c[1][i] for c in cands[:mu]) / mu for i in range(D)]
            fm = cands[0][0]
            sigma *= 1.1
        else:
            sigma *= 0.85
        if cands[0][0] > fb:
            best_w, fb = cands[0][1], cands[0][0]
        P.log(f"  [{name}] gen {gen}: best HV this gen={cands[0][0][0]} "
              f"overall={fb[0]} sigma={sigma:.3f} archive -HV={-arch.hv_all()}")
    o = nn_order(P, MLP(best_w, H))
    P.evaluate(o, arch)
    return arch, o, fb, best_w


# ================================================== global min-fill (seed)
def global_min_fill_order(P, noise=0.0, deg_weight=0.0):
    """True min-fill heuristic: every alive vertex is a candidate.

    Fill-in is recomputed only for vertices within distance 2 of the
    eliminated vertex (others cannot change). score = fill + deg_weight*deg
    (+ random noise for randomised restarts).
    """
    import heapq
    n, rng = P.n, P.rng
    g = list(P.bits)
    ver = [0] * n
    alive = [True] * n

    def score(v):
        d = g[v].bit_count()
        s = fill_in(g, v) + deg_weight * d
        return s * (1 + noise * rng.random()) if noise else s

    heap = [(score(v), d0, v, 0) for v in range(n) for d0 in [0]]
    heapq.heapify(heap)
    order = []
    while heap:
        s, _, v, vv = heapq.heappop(heap)
        if not alive[v] or vv != ver[v]:
            continue
        alive[v] = False
        order.append(v)
        nb = g[v]
        vb = 1 << v
        touched = nb
        s2 = nb
        while s2:
            b = s2 & -s2
            s2 ^= b
            u = b.bit_length() - 1
            g[u] = (g[u] | nb) & ~b & ~vb
        s2 = nb
        while s2:
            b = s2 & -s2
            s2 ^= b
            touched |= g[b.bit_length() - 1]
        g[v] = 0
        s2 = touched
        while s2:
            b = s2 & -s2
            s2 ^= b
            u = b.bit_length() - 1
            if alive[u]:
                ver[u] += 1
                heapq.heappush(heap, (score(u), 0, u, ver[u]))
    return order
