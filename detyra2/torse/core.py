"""Core of the SpOC-3 Torso Decompositions problem (official ESA scoring).

Decision vector: x = [p_1, ..., p_n, t]  (permutation + threshold).
Objectives (both minimised): (width, t), where width = max out-degree of the
last n-t vertices after fill-in. Score = -hypervolume with reference (n, n),
using at most 20 decision vectors. More negative score = better.
"""
from __future__ import annotations

import json
import os
import random

MAX_TW = 500
MAX_VECTORS = 20


# ---------------------------------------------------------------- graph I/O
def load_graph(path):
    edges = []
    with open(path) as f:
        for line in f:
            p = line.split()
            if len(p) >= 2:
                edges.append((int(p[0]), int(p[1])))
    n = max(max(u, v) for u, v in edges) + 1
    adj = [set() for _ in range(n)]
    for u, v in edges:
        if u != v:
            adj[u].add(v)
            adj[v].add(u)
    bits = [0] * n
    for v in range(n):
        m = 0
        for u in adj[v]:
            m |= 1 << u
        bits[v] = m
    return n, adj, bits


# ------------------------------------------------------- official evaluation
def evaluate(perm, t, bits, n):
    """Official fitness (width, t) for one decision vector (ESA rules)."""
    if len(set(perm)) != n:
        return (MAX_TW + 1, n)
    deg = step_degrees(perm, bits, n)
    if max(deg) > MAX_TW:                 # cap applies to every step
        return (MAX_TW + 1, t)
    return (max(deg[t:]) if t < n else 0, t)


def step_degrees(perm, bits, n):
    """Out-degree of every elimination step (with fill-in), one pass.

    From this one array we get the whole (width, t) staircase of a permutation:
    width(t) = max(deg[t:]).
    """
    suffix = [0] * n
    cur = 0
    for i in range(n - 1, -1, -1):
        suffix[i] = cur
        cur |= 1 << perm[i]
    temp = list(bits)
    deg = [0] * n
    for i in range(n):
        succ = temp[perm[i]] & suffix[i]
        if not succ:
            continue
        d = succ.bit_count()
        deg[i] = d
        if d > MAX_TW:                    # invalid anyway, stop early
            for j in range(i, n):
                deg[j] = max(deg[j], d)
            return deg
        s = succ
        while s:
            b = s & -s
            s ^= b
            temp[b.bit_length() - 1] |= succ ^ b
    return deg


def staircase(deg):
    """All Pareto points (width, t) offered by one permutation."""
    n = len(deg)
    if max(deg) > MAX_TW:
        return []
    pts = []
    suf = 0
    best = {}
    for t in range(n - 1, -1, -1):
        suf = max(suf, deg[t])
        best[suf] = t                     # smallest t for this width
    for w, t in best.items():
        pts.append((w, t))
    return pts


def hypervolume(points, n):
    """2-D hypervolume (min/min) against reference (n, n) – same as pygmo."""
    valid = sorted((x, y) for x, y in points if x < n and y < n)
    nd, best_y = [], n
    for x, y in valid:
        if y < best_y:
            nd.append((x, y))
            best_y = y
    hv = 0
    for i, (x, y) in enumerate(nd):
        nx = nd[i + 1][0] if i + 1 < len(nd) else n
        hv += (nx - x) * (n - y)
    return hv


# --------------------------------------------------------------- archive
class Archive:
    """Best threshold for every width: w -> (t, perm). Width is an integer
    <= 500, so adding a point is O(1); the Pareto front is filtered on demand.
    Final choice of <= 20 points = exact Hypervolume Subset Selection (DP)."""

    def __init__(self, n):
        self.n = n
        self.best = {}                    # w -> (t, perm tuple)

    def add_perm(self, perm, deg=None, bits=None):
        if deg is None:
            deg = step_degrees(perm, bits, self.n)
        changed = False
        tp = None
        for w, t in staircase(deg):
            cur = self.best.get(w)
            if cur is None or t < cur[0]:
                if tp is None:
                    tp = tuple(perm)
                self.best[w] = (t, tp)
                changed = True
        return changed

    def add(self, w, t, perm):
        if w > MAX_TW:
            return False
        cur = self.best.get(w)
        if cur is None or t < cur[0]:
            self.best[w] = (t, tuple(perm))
            return True
        return False

    @property
    def pts(self):
        front, best_t = {}, self.n + 1
        for w in sorted(self.best):
            t, p = self.best[w]
            if t < best_t:
                front[(w, t)] = p
                best_t = t
        return front

    def merge(self, other):
        for w, (t, p) in other.best.items():
            self.add(w, t, p)

    def best_subset(self, k=MAX_VECTORS):
        """Exact Hypervolume Subset Selection (dynamic programming, 2-D)."""
        n = self.n
        pts = [p for p in sorted(self.pts) if p[0] < n and p[1] < n]
        m = len(pts)
        if m <= k:
            return pts
        NEG = -1
        dp = [[NEG] * m for _ in range(k + 1)]
        nxt = [[-1] * m for _ in range(k + 1)]
        for i, (x, y) in enumerate(pts):
            dp[1][i] = (n - x) * (n - y)
        for j in range(2, k + 1):
            prev = dp[j - 1]
            for i in range(m - j + 1):
                x, y = pts[i]
                h = n - y
                best, bi = NEG, -1
                for ip in range(i + 1, m):
                    pv = prev[ip]
                    if pv < 0:
                        continue
                    val = (pts[ip][0] - x) * h + pv
                    if val > best:
                        best, bi = val, ip
                dp[j][i], nxt[j][i] = best, bi
        start = max(range(m), key=lambda i: dp[k][i])
        out, i = [], start
        for j in range(k, 0, -1):
            out.append(pts[i])
            i = nxt[j][i]
            if i < 0:
                break
        return sorted(out)

    def hv_all(self):
        return hypervolume(list(self.pts), self.n)

    def score(self, k=MAX_VECTORS):
        return -hypervolume(self.best_subset(k), self.n)

    def decision_vectors(self, k=MAX_VECTORS):
        front = self.pts
        return [list(front[p]) + [p[1]] for p in self.best_subset(k)]


def perm_value(deg, n, k=MAX_VECTORS):
    """Scalar fitness of ONE permutation = hypervolume of its own staircase."""
    a = Archive(n)
    for w, t in staircase(deg):
        a.add(w, t, ())
    return hypervolume(a.best_subset(k), n)


# ------------------------------------------------------- greedy orderings
def greedy_order(n, adj, rng=None, alpha=0.0, rule="degree", weights=None,
                 feature_fn=None):
    """Elimination-game greedy: min-degree / min-fill / random RCL / NN score.

    alpha = 0 -> pure greedy; alpha > 0 -> GRASP restricted candidate list.
    feature_fn(v, g, remaining) -> score (used by the neural network policy).
    """
    import heapq
    g = [set(s) for s in adj]
    alive = [True] * n
    order = []
    if rule == "degree" and alpha == 0.0 and feature_fn is None:
        heap = [(len(g[v]), rng.random() if rng else 0, v) for v in range(n)]
        heapq.heapify(heap)
        while heap:
            d, _, v = heapq.heappop(heap)
            if not alive[v] or d != len(g[v]):
                continue
            alive[v] = False
            order.append(v)
            nb = list(g[v])
            for u in nb:
                g[u].discard(v)
            for i, u in enumerate(nb):
                gu = g[u]
                for w in nb[i + 1:]:
                    if w not in gu:
                        gu.add(w)
                        g[w].add(u)
            for u in nb:
                heapq.heappush(heap, (len(g[u]), rng.random() if rng else 0, u))
        return order
    raise ValueError("use rcl_order for randomised rules")


def fill_count(g, v):
    nb = list(g[v])
    c = 0
    for i, u in enumerate(nb):
        gu = g[u]
        for w in nb[i + 1:]:
            if w not in gu:
                c += 1
    return c


def save_submission(archive, problem, path):
    vectors = archive.decision_vectors()
    data = [{
        "decisionVector": vectors,
        "problem": problem,
        "challenge": "spoc-3-torso-decompositions",
    }]
    with open(path, "w") as f:
        json.dump(data, f)
    return len(vectors)
