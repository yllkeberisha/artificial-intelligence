"""Phase 2: Iterated Targeted Local Search (ITLS) on top of the saved results.

    python improve.py easy   --minutes 15
    python improve.py medium --minutes 20
    python improve.py hard   --minutes 30

Why: the score is the area under 20 (width, t) points. Phase 1 mostly
optimised the point at t = 0. Here each point is optimised on its own:
for a target width w, minimise
        t_w(perm) = 1 + (last position whose step degree > w)
i.e. the smallest threshold at which that permutation reaches width w.
(On hard, width 499 at t=0 is already optimal: the graph's degeneracy is
499, a lower bound on treewidth, so all remaining gain is in these points.)

Speed-up: incremental evaluation. A move that changes positions >= i does not
change the elimination before i, so we restart from a stored checkpoint of the
fill-in state instead of from step 0.

The archive starts from results/<inst>_submission.json, and the file is
overwritten only when the score improves.
"""
import argparse
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import MAX_TW, Archive, load_graph, save_submission, step_degrees  # noqa

PROBLEM_ID = {"easy": "small-graph", "medium": "medium-graph", "hard": "large-graph"}


class IncEval:
    """Elimination degrees with checkpoints every K steps (incremental)."""

    def __init__(self, bits, n, K=48):
        self.bits, self.n, self.K = bits, n, K
        self.perm = None
        self.deg = None
        self.ck = {}                       # step -> temp state before that step

    def _run(self, perm, start, base):
        n, K = self.n, self.K
        suffix = [0] * n
        cur = 0
        for i in range(n - 1, start - 1, -1):
            suffix[i] = cur
            cur |= 1 << perm[i]
        temp = list(base)
        deg = [0] * (n - start)
        cks = {}
        for i in range(start, n):
            if i % K == 0:
                cks[i] = list(temp)
            succ = temp[perm[i]] & suffix[i]
            if not succ:
                continue
            d = succ.bit_count()
            deg[i - start] = d
            if d > MAX_TW:
                return None, None
            s = succ
            while s:
                b = s & -s
                s ^= b
                temp[b.bit_length() - 1] |= succ ^ b
        return deg, cks

    def set(self, perm):
        deg, cks = self._run(perm, 0, self.bits)
        self.perm, self.deg, self.ck = list(perm), deg, cks
        return deg

    def try_perm(self, perm, first_changed):
        """Degrees of `perm`, which equals the current perm before first_changed."""
        c = (first_changed // self.K) * self.K
        tail, cks = self._run(perm, c, self.ck[c])
        if tail is None:
            return None, None
        return self.deg[:c] + tail, (c, cks)

    def accept(self, perm, deg, info):
        c, cks = info
        self.perm, self.deg = list(perm), deg
        for k in list(self.ck):
            if k >= c:
                del self.ck[k]
        self.ck.update(cks)


def t_of(deg, w):
    for i in range(len(deg) - 1, -1, -1):
        if deg[i] > w:
            return i + 1
    return 0


def key_for(deg, w):
    """Minimise: t_w, then how many steps exceed w, then the total excess."""
    t = t_of(deg, w)
    over = [d - w for d in deg[:t] if d > w]
    return (t, len(over), sum(over))


def targeted_search(E, w, seconds, rng, archive):
    n = E.n
    deg = E.deg
    best = key_for(deg, w)
    t0 = time.time()
    it = acc = 0
    while time.time() - t0 < seconds:
        it += 1
        p = list(E.perm)
        tw = best[0]
        r = rng.random()
        if r < 0.55 and tw > 0:
            # pull a vertex that violates the target out of the torso, either
            # into the head (earlier) or let it trade places nearby
            viol = [i for i in range(max(0, tw - 400), tw) if deg[i] > w]
            i = viol[-1] if rng.random() < 0.6 else rng.choice(viol)
            v = p.pop(i)
            j = rng.randrange(0, i + 1) if rng.random() < 0.8 else rng.randrange(i, n)
            p.insert(j, v)
            first = min(i, j)
        elif r < 0.8:
            i, j = rng.sample(range(n), 2)
            v = p.pop(i)
            p.insert(j, v)
            first = min(i, j)
        else:
            i, j = rng.sample(range(n), 2)
            p[i], p[j] = p[j], p[i]
            first = min(i, j)
        nd, info = E.try_perm(p, first)
        if nd is None:
            continue
        k = key_for(nd, w)
        if k <= best:
            if k < best:
                acc += 1
            E.accept(p, nd, info)
            deg, best = nd, k
            archive.add_perm(p, nd)
    return best, it, acc


def width0_search(E, seconds, rng, archive):
    """Plain local search on the main point: minimise max degree (t = 0)."""
    n = E.n
    def k0(d):
        m = max(d)
        return (m, d.count(m))
    best = k0(E.deg)
    t0 = time.time()
    it = 0
    while time.time() - t0 < seconds:
        it += 1
        p = list(E.perm)
        mx = best[0]
        cands = [i for i, d in enumerate(E.deg) if d >= mx]
        i = rng.choice(cands) if rng.random() < 0.7 else rng.randrange(n)
        v = p.pop(i)
        j = rng.randrange(i, n) if rng.random() < 0.7 else rng.randrange(0, n)
        p.insert(j, v)
        nd, info = E.try_perm(p, min(i, j))
        if nd is None:
            continue
        k = k0(nd)
        if k <= best:
            E.accept(p, nd, info)
            best = k
            archive.add_perm(p, nd)
    return best, it


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("instance", choices=["easy", "medium", "hard"])
    ap.add_argument("--minutes", type=float, default=15)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--round", type=float, default=None,
                    help="seconds per target width (default depends on n)")
    args = ap.parse_args()
    here = os.path.dirname(os.path.abspath(__file__))
    res = os.path.join(here, "results")
    sub_path = os.path.join(res, f"{args.instance}_submission.json")
    log = open(os.path.join(res, f"{args.instance}_improve_log.txt"), "w", encoding="utf-8")

    def say(m):
        print(m, flush=True)
        log.write(m + "\n")
        log.flush()

    n, adj, bits = load_graph(os.path.join(here, f"{args.instance}.gr"))
    rng = random.Random(args.seed)
    arch = Archive(n)
    for x in json.load(open(sub_path))[0]["decisionVector"]:
        arch.add_perm(x[:-1], step_degrees(x[:-1], bits, n))
    start_score = best_score = arch.score()
    say(f"=== ITLS {args.instance}: start score {start_score:,} ===")
    E = IncEval(bits, n)
    rnd = args.round or (20 if n < 2000 else 40)
    t_end = time.time() + 60 * args.minutes
    r = 0
    while time.time() < t_end:
        r += 1
        sel = arch.best_subset()
        front = arch.pts
        # targets: the selected widths plus a few random widths in between
        widths = sorted({w for w, _ in sel if 0 < w})
        wmax = max(widths)
        targets = rng.sample(widths, min(4, len(widths))) + \
            [rng.randrange(1, wmax) for _ in range(2)]
        for w in targets:
            if time.time() >= t_end:
                break
            # start from the archive permutation that reaches width <= w earliest
            ok = [(t, p) for (ww, t), p in front.items() if ww <= w]
            t_start, perm = min(ok) if ok else (n, rng.choice(list(front.values())))
            E.set(perm)
            before = t_of(E.deg, w)
            k, it, acc = targeted_search(E, w, min(rnd, t_end - time.time()), rng, arch)
            say(f"  round {r} target w={w}: t {before} -> {k[0]} ({it} moves, {acc} improving)")
        # one slot for the main point (t = 0)
        if time.time() < t_end:
            _, p0 = min(((w, p) for (w, t), p in arch.pts.items() if t == 0),
                        default=(None, None))
            if p0 is not None:
                E.set(p0)
                k0, it = width0_search(E, min(rnd, t_end - time.time()), rng, arch)
                say(f"  round {r} width at t=0: {k0[0]} ({it} moves)")
        sc = arch.score()
        if sc < best_score:
            best_score = sc
            save_submission(arch, PROBLEM_ID[args.instance], sub_path)
        say(f"round {r}: score {sc:,} (start {start_score:,}, saved best {best_score:,})")
    say(f"FINAL {args.instance}: {start_score:,} -> {best_score:,}")
    summ = os.path.join(res, f"{args.instance}_summary.json")
    if os.path.exists(summ):
        s = json.load(open(summ))
        s.setdefault("algorithms", []).append(
            {"algorithm": "[9] Iterated Targeted Local Search", "score": best_score,
             "cumulative_score": best_score, "seconds": round(60 * args.minutes, 1),
             "front": arch.best_subset()})
        s["final_score"] = best_score
        s["final_front"] = arch.best_subset()
        json.dump(s, open(summ, "w"), indent=1)


if __name__ == "__main__":
    main()
