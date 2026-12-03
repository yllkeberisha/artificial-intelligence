"""Independent check of a submission JSON with the official ESA rules.

    python verify.py results/easy_submission.json easy.gr

Re-evaluates every decision vector from scratch (permutation validity,
fill-in, 500 cap on every step, width of the last n-t vertices) and
computes -hypervolume against (n, n). Does not use the search code.
"""
import json
import sys

MAX_TW = 500


def fitness(x, bits, n):
    perm, t = x[:-1], int(x[-1])
    if len(perm) != n or sorted(perm) != list(range(n)) or not 0 <= t < n:
        return (MAX_TW + 1, n)
    suffix = [0] * n
    cur = 0
    for i in range(n - 1, -1, -1):
        suffix[i] = cur
        cur |= 1 << perm[i]
    temp = list(bits)
    width = 0
    for i in range(n):
        succ = temp[perm[i]] & suffix[i]
        d = succ.bit_count()
        if d > MAX_TW:
            return (MAX_TW + 1, t)
        if i >= t:
            width = max(width, d)
        s = succ
        while s:
            b = s & -s
            s ^= b
            temp[b.bit_length() - 1] |= succ ^ b
    return (width, t)


def hv(points, n):
    pts = sorted(p for p in points if p[0] < n and p[1] < n)
    nd, by = [], n
    for x, y in pts:
        if y < by:
            nd.append((x, y))
            by = y
    return sum(((nd[i + 1][0] if i + 1 < len(nd) else n) - x) * (n - y)
               for i, (x, y) in enumerate(nd))


def main(sub_path, graph_path):
    edges = [tuple(map(int, l.split())) for l in open(graph_path) if l.strip()]
    n = max(max(e) for e in edges) + 1
    bits = [0] * n
    for u, v in edges:
        bits[u] |= 1 << v
        bits[v] |= 1 << u
    sub = json.load(open(sub_path))[0]
    xs = sub["decisionVector"]
    assert len(xs) <= 20, "too many vectors"
    pts = [fitness(x, bits, n) for x in xs]
    score = -hv(pts, n)
    print(f"{sub['problem']}: {len(xs)} vectors, points={pts}")
    print(f"VERIFIED SCORE = {score:,}")
    return score


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
