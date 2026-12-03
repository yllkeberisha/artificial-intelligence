"""Run the full metaheuristic pipeline on one SpOC-3 torso instance.

    python run_torso.py easy  [--scale 1.0] [--seed 1]
    python run_torso.py medium
    python run_torso.py hard

Pipeline (each step starts from what the previous ones found):
  0. Initial solution: random permutation vs. greedy min-degree order
  1. Hill Climbing      (operators: swap, random shift, bottleneck shift, reverse)
  2. Simulated Annealing (from the HC result)
  3. GRASP              (randomised greedy + short local search)
  4. VNS                (from the best so far, k random shifts)
  5. Combination        (union of all Pareto archives, best 20 by exact HSSP)
  6. Evolutionary Alg.  (OX + position crossover, seeded with the best orders)
  7. Neuro-evolution    (ES evolving an MLP that chooses the next vertex)
  8. Final combination  -> results/<instance>_submission.json
"""
import argparse
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import Archive, load_graph, save_submission, step_degrees  # noqa: E402
import algorithms as A  # noqa: E402

PROBLEM_ID = {"easy": "small-graph", "medium": "medium-graph", "hard": "large-graph"}
# seconds per algorithm (multiplied by --scale)
BUDGET = {
    "easy":   dict(hc=60, sa=60, grasp=60, vns=60, ea=60, ne=90),
    "medium": dict(hc=90, sa=90, grasp=90, vns=90, ea=90, ne=120),
    "hard":   dict(hc=150, sa=150, grasp=150, vns=150, ea=150, ne=200),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("instance", choices=["easy", "medium", "hard"])
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()

    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.path.join(here, "results")
    os.makedirs(out_dir, exist_ok=True)
    log_path = os.path.join(out_dir, f"{args.instance}_log.txt")
    logf = open(log_path, "w", encoding="utf-8")

    def log(msg=""):
        print(msg, flush=True)
        logf.write(msg + "\n")
        logf.flush()

    n, adj, bits = load_graph(os.path.join(here, f"{args.instance}.gr"))
    m = sum(len(a) for a in adj) // 2
    rng = random.Random(args.seed)
    P = A.Problem(n, adj, bits, rng, log)
    B = {k: v * args.scale for k, v in BUDGET[args.instance].items()}
    summary = {"instance": args.instance, "problem": PROBLEM_ID[args.instance],
               "n": n, "m": m, "seed": args.seed, "reference": [n, n],
               "max_possible_score": -n * n, "algorithms": []}

    def report(name, arch, secs, extra=None):
        s_alg = arch.score()
        s_all = P.archive.score()
        best = arch.best_subset()
        log(f"==> {name}: score (own archive) = {s_alg:,} | "
            f"score (all so far) = {s_all:,} | {secs:.0f}s")
        log(f"    front: {best}")
        rec = {"algorithm": name, "score": s_alg, "cumulative_score": s_all,
               "seconds": round(secs, 1), "front": best}
        if extra:
            rec.update(extra)
        summary["algorithms"].append(rec)

    log(f"=== TORSO DECOMPOSITIONS: {args.instance} ({PROBLEM_ID[args.instance]}) "
        f"n={n}, m={m}, reference=({n},{n}), best possible score={-n*n:,} ===")

    # ---------------------------------------------------- 0. initial solutions
    t = time.time()
    rand_perm = list(range(n))
    rng.shuffle(rand_perm)
    ra = Archive(n)
    deg = step_degrees(rand_perm, bits, n)
    ra.add_perm(rand_perm, deg)
    log(f"\n[0] Random permutation: width(t=0)={max(deg)} "
        f"({'INVALID >500' if max(deg) > 500 else 'ok'}), score={ra.score():,}")
    summary["algorithms"].append({"algorithm": "Random initial", "score": ra.score(),
                                  "width_t0": max(deg)})
    init_arch = Archive(n)
    init = A.min_degree_order(P)
    P.evaluate(init, init_arch)
    if n < 2000:
        mf = A.min_fill_tiebreak_order(P)
        if P.evaluate(mf, init_arch)[0] > P.evaluate(init)[0]:
            init = mf
    report("[0] Greedy min-degree initial", init_arch, time.time() - t)

    # ---------------------------------------------------- 1. hill climbing
    log("\n[1] HILL CLIMBING (swap + random shift + bottleneck shift + reverse)")
    t = time.time()
    hc_arch, hc_best, hc_f = A.hill_climbing(P, init, B["hc"])
    report("[1] Hill Climbing", hc_arch, time.time() - t)

    # ---------------------------------------------------- 2. simulated annealing
    log("\n[2] SIMULATED ANNEALING (starts from the HC result)")
    t = time.time()
    sa_arch, sa_best, sa_f = A.simulated_annealing(P, hc_best, B["sa"])
    report("[2] Simulated Annealing", sa_arch, time.time() - t)

    # ---------------------------------------------------- 3. GRASP
    log("\n[3] GRASP (randomised greedy construction + local search)")
    t = time.time()
    gr_arch, gr_best, gr_f = A.grasp(P, B["grasp"], ls_budget=B["grasp"] / 8)
    report("[3] GRASP", gr_arch, time.time() - t)

    # ---------------------------------------------------- 4. VNS
    best_so_far = max([(hc_f, hc_best), (sa_f, sa_best), (gr_f, gr_best)],
                      key=lambda x: x[0])[1]
    log("\n[4] VARIABLE NEIGHBOURHOOD SEARCH (from the best so far)")
    t = time.time()
    vn_arch, vn_best, vn_f = A.vns(P, best_so_far, B["vns"])
    report("[4] VNS", vn_arch, time.time() - t)

    # ---------------------------------------------------- 5. combination
    comb = Archive(n)
    for a in (init_arch, hc_arch, sa_arch, gr_arch, vn_arch):
        comb.merge(a)
    report("[5] Combination HC+SA+GRASP+VNS", comb, 0)

    # ---------------------------------------------------- 6. EA
    log("\n[6] EVOLUTIONARY ALGORITHM (seeded with HC/SA/GRASP/VNS)")
    t = time.time()
    seeds = [hc_best, sa_best, gr_best, vn_best, init]
    seeds += [list(p) for p in list(comb.pts.values())[:10]]
    ea_arch, ea_best, ea_f = A.evolutionary(P, seeds, B["ea"])
    report("[6] Evolutionary Algorithm", ea_arch, time.time() - t)

    # ---------------------------------------------------- 7. neuro-evolution
    log("\n[7] NEURO-EVOLUTION (ES evolves an MLP elimination policy)")
    t = time.time()
    ne_arch, ne_order, ne_f, ne_w = A.neuro_evolution(P, B["ne"])
    report("[7] Neuro-evolution", ne_arch, time.time() - t,
           {"nn_weights": [round(w, 4) for w in ne_w]})

    # ---------------------------------------------------- 8. final
    log("\n[8] FINAL: union of every archive, best 20 vectors by exact HSSP")
    final = P.archive
    path = os.path.join(out_dir, f"{args.instance}_submission.json")
    k = save_submission(final, PROBLEM_ID[args.instance], path)
    summary["final_score"] = final.score()
    summary["final_front"] = final.best_subset()
    summary["evaluations"] = P.evals
    log(f"FINAL SCORE {args.instance}: {final.score():,}  ({k} vectors, "
        f"{P.evals:,} evaluations) -> {path}")
    with open(os.path.join(out_dir, f"{args.instance}_summary.json"), "w") as f:
        json.dump(summary, f, indent=1)


if __name__ == "__main__":
    main()
