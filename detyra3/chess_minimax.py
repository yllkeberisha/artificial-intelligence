"""
Detyra 3 - Teoria e lojërave: MiniMax dhe Alpha-Beta Pruning në shah.

Pozita fillestare (FEN):
    8/5pk1/6p1/3q4/3P4/5Q2/5PK1/8 w - - 0 1

Skripta:
  * implementon MiniMax klasik dhe MiniMax me Alpha-Beta pruning,
  * vlerëson pozitat me një funksion heuristik (materiali, pozita e figurave,
    siguria e mbretit, pionët e lirë, mobiliteti),
  * gjen lëvizjen optimale për të dy lojtarët (e Bardha dhe e Zeza në lëvizje),
  * mat nyjet e eksploruara dhe kohën për thellësitë 1..4,
  * ruan rezultatet në results/ (JSON, Markdown dhe grafikë).

Ekzekutimi:
    python chess_minimax.py                 # benchmark i plotë, thellësitë 1..4
    python chess_minimax.py --max-depth 3   # më shpejt
    python chess_minimax.py --side w --depth 4 --algo alphabeta
"""

from __future__ import annotations

import argparse
import json
import math
import os
import time
from dataclasses import dataclass, asdict, field

import chess

START_FEN = "8/5pk1/6p1/3q4/3P4/5Q2/5PK1/8 w - - 0 1"

MATE_SCORE = 100_000
INF = math.inf

# ---------------------------------------------------------------------------
# Funksioni i vlerësimit
# Vlera pozitive => avantazh për të Bardhën, negative => për të Zezën (centipion).
# ---------------------------------------------------------------------------

PIECE_VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 0,
}

# Tabelat pozicionale (Piece-Square Tables), të shkruara nga perspektiva e
# të Bardhës me rreshtin e 8-të në krye (indeksi 0 = a8, 63 = h1).
PST = {
    chess.PAWN: [
        0,   0,   0,   0,   0,   0,   0,   0,
        80,  80,  80,  80,  80,  80,  80,  80,
        50,  50,  50,  50,  50,  50,  50,  50,
        30,  30,  30,  35,  35,  30,  30,  30,
        15,  15,  20,  30,  30,  20,  15,  15,
        5,   5,   10,  15,  15,  10,  5,   5,
        0,   0,   0,  -10, -10,  0,   0,   0,
        0,   0,   0,   0,   0,   0,   0,   0,
    ],
    chess.KNIGHT: [
        -50, -40, -30, -30, -30, -30, -40, -50,
        -40, -20,   0,   0,   0,   0, -20, -40,
        -30,   0,  10,  15,  15,  10,   0, -30,
        -30,   5,  15,  20,  20,  15,   5, -30,
        -30,   0,  15,  20,  20,  15,   0, -30,
        -30,   5,  10,  15,  15,  10,   5, -30,
        -40, -20,   0,   5,   5,   0, -20, -40,
        -50, -40, -30, -30, -30, -30, -40, -50,
    ],
    chess.BISHOP: [
        -20, -10, -10, -10, -10, -10, -10, -20,
        -10,   0,   0,   0,   0,   0,   0, -10,
        -10,   0,   5,  10,  10,   5,   0, -10,
        -10,   5,   5,  10,  10,   5,   5, -10,
        -10,   0,  10,  10,  10,  10,   0, -10,
        -10,  10,  10,  10,  10,  10,  10, -10,
        -10,   5,   0,   0,   0,   0,   5, -10,
        -20, -10, -10, -10, -10, -10, -10, -20,
    ],
    chess.ROOK: [
        0,  0,  0,  0,  0,  0,  0,  0,
        5, 10, 10, 10, 10, 10, 10,  5,
       -5,  0,  0,  0,  0,  0,  0, -5,
       -5,  0,  0,  0,  0,  0,  0, -5,
       -5,  0,  0,  0,  0,  0,  0, -5,
       -5,  0,  0,  0,  0,  0,  0, -5,
       -5,  0,  0,  0,  0,  0,  0, -5,
        0,  0,  0,  5,  5,  0,  0,  0,
    ],
    chess.QUEEN: [
        -20, -10, -10, -5, -5, -10, -10, -20,
        -10,   0,   0,  0,  0,   0,   0, -10,
        -10,   0,   5,  5,  5,   5,   0, -10,
         -5,   0,   5,  5,  5,   5,   0,  -5,
          0,   0,   5,  5,  5,   5,   0,  -5,
        -10,   5,   5,  5,  5,   5,   0, -10,
        -10,   0,   5,  0,  0,   0,   0, -10,
        -20, -10, -10, -5, -5, -10, -10, -20,
    ],
    # Mbreti në fazën e lojës së fundit: preferohet qendra, por me dama në
    # tabelë ndëshkohet edhe ekspozimi (shih king_safety).
    chess.KING: [
        -50, -40, -30, -20, -20, -30, -40, -50,
        -30, -20, -10,   0,   0, -10, -20, -30,
        -30, -10,  20,  30,  30,  20, -10, -30,
        -30, -10,  30,  40,  40,  30, -10, -30,
        -30, -10,  30,  40,  40,  30, -10, -30,
        -30, -10,  20,  30,  30,  20, -10, -30,
        -30, -30,   0,   0,   0,   0, -30, -30,
        -50, -30, -30, -30, -30, -30, -30, -50,
    ],
}

# Peshat e komponentëve të vlerësimit
W_SHIELD = 12           # për çdo pion mbrojtës para/pranë mbretit
W_KING_ZONE = 10        # për çdo fushë rreth mbretit të sulmuar nga kundërshtari
W_TROPISM = 4           # afërsia e damës kundërshtare me mbretin
W_QUEEN_MOBILITY = 2    # për çdo fushë të sulmuar nga dama
W_CHECK = 25            # ndëshkim i vogël kur mbreti është në shah
PASSED_BONUS = [0, 10, 15, 25, 45, 75, 120, 0]  # sipas rreshtit relativ


def pst_value(piece_type: int, square: int, color: bool) -> int:
    idx = square ^ 56 if color == chess.WHITE else square
    return PST[piece_type][idx]


def is_passed_pawn(board: chess.Board, square: int, color: bool) -> bool:
    file = chess.square_file(square)
    rank = chess.square_rank(square)
    enemy_pawns = board.pieces(chess.PAWN, not color)
    for sq in enemy_pawns:
        f, r = chess.square_file(sq), chess.square_rank(sq)
        if abs(f - file) <= 1 and ((color == chess.WHITE and r > rank) or
                                   (color == chess.BLACK and r < rank)):
            return False
    return True


def king_safety(board: chess.Board, color: bool) -> int:
    """Vlerësimi i sigurisë së mbretit për ngjyrën `color` (pozitive = i sigurt)."""
    king_sq = board.king(color)
    if king_sq is None:
        return 0
    enemy = not color
    score = 0

    # 1) Mburoja e pionëve: pionët e vet në një/dy rreshta para mbretit.
    kf, kr = chess.square_file(king_sq), chess.square_rank(king_sq)
    direction = 1 if color == chess.WHITE else -1
    own_pawns = board.pieces(chess.PAWN, color)
    for df in (-1, 0, 1):
        f = kf + df
        if not 0 <= f <= 7:
            continue
        for dr in (0, 1, 2):
            r = kr + direction * dr
            if 0 <= r <= 7 and chess.square(f, r) in own_pawns:
                score += W_SHIELD if dr <= 1 else W_SHIELD // 2

    # 2) Zona e mbretit: fushat përreth të sulmuara nga kundërshtari.
    zone = chess.BB_KING_ATTACKS[king_sq] | chess.BB_SQUARES[king_sq]
    attacked = 0
    for sq in chess.scan_forward(zone):
        if board.is_attacked_by(enemy, sq):
            attacked += 1
    score -= W_KING_ZONE * attacked

    # 3) Afërsia e damës kundërshtare (king tropism).
    for q in board.pieces(chess.QUEEN, enemy):
        score -= W_TROPISM * (7 - chess.square_distance(q, king_sq))

    # 4) Shahu aktual.
    if board.turn == color and board.is_check():
        score -= W_CHECK
    return score


def evaluate(board: chess.Board) -> int:
    """Vlerësimi statik i pozitës nga perspektiva e të Bardhës (centipion)."""
    score = 0
    for color in (chess.WHITE, chess.BLACK):
        sign = 1 if color == chess.WHITE else -1
        for piece_type in PIECE_VALUES:
            for sq in board.pieces(piece_type, color):
                # Materiali + pozita e figurës
                score += sign * (PIECE_VALUES[piece_type] + pst_value(piece_type, sq, color))
                if piece_type == chess.PAWN and is_passed_pawn(board, sq, color):
                    rel_rank = chess.square_rank(sq) if color == chess.WHITE else 7 - chess.square_rank(sq)
                    score += sign * PASSED_BONUS[rel_rank]
                elif piece_type == chess.QUEEN:
                    score += sign * W_QUEEN_MOBILITY * len(board.attacks(sq))
        score += sign * king_safety(board, color)
    return score


def terminal_score(board: chess.Board, ply: int) -> int:
    """Thirret vetëm kur nuk ka lëvizje legale: mat ose pat."""
    if board.is_check():
        # Mati më i shpejtë vlerësohet më shumë (ply më i vogël).
        return -(MATE_SCORE - ply) if board.turn == chess.WHITE else (MATE_SCORE - ply)
    return 0  # pat


def is_draw(board: chess.Board) -> bool:
    return board.is_insufficient_material() or board.halfmove_clock >= 100 or board.is_repetition(3)


# ---------------------------------------------------------------------------
# Renditja e lëvizjeve (e njëjtë për të dy algoritmet, për krahasim të drejtë)
# ---------------------------------------------------------------------------

def order_moves(board: chess.Board) -> list[chess.Move]:
    def key(move: chess.Move) -> int:
        k = 0
        if move.promotion:
            k += 10_000 + PIECE_VALUES[move.promotion]
        if board.is_capture(move):
            victim = board.piece_at(move.to_square)
            victim_value = PIECE_VALUES[victim.piece_type] if victim else PIECE_VALUES[chess.PAWN]
            attacker_value = PIECE_VALUES[board.piece_type_at(move.from_square)]
            k += 5_000 + victim_value * 10 - attacker_value // 10   # MVV-LVA
        if board.gives_check(move):
            k += 2_000
        return k

    # sorted() është stabil: lëvizjet me çelës të njëjtë mbajnë rendin e python-chess.
    return sorted(board.legal_moves, key=key, reverse=True)


# ---------------------------------------------------------------------------
# Algoritmet
# ---------------------------------------------------------------------------

@dataclass
class Stats:
    nodes: int = 0          # të gjitha nyjet e vizituara (përfshirë rrënjën)
    leaves: int = 0         # nyjet e vlerësuara statikisht / terminale
    cutoffs: int = 0        # prerjet alpha-beta


def minimax(board: chess.Board, depth: int, ply: int, stats: Stats) -> tuple[float, list[chess.Move]]:
    """MiniMax klasik. E Bardha maksimizon, e Zeza minimizon."""
    stats.nodes += 1
    if is_draw(board):
        stats.leaves += 1
        return 0, []
    moves = order_moves(board)
    if not moves:
        stats.leaves += 1
        return terminal_score(board, ply), []
    if depth == 0:
        stats.leaves += 1
        return evaluate(board), []

    maximizing = board.turn == chess.WHITE
    best = -INF if maximizing else INF
    best_pv: list[chess.Move] = []
    for move in moves:
        board.push(move)
        value, pv = minimax(board, depth - 1, ply + 1, stats)
        board.pop()
        if (maximizing and value > best) or (not maximizing and value < best):
            best, best_pv = value, [move] + pv
    return best, best_pv


def alphabeta(board: chess.Board, depth: int, alpha: float, beta: float,
              ply: int, stats: Stats) -> tuple[float, list[chess.Move]]:
    """MiniMax me Alpha-Beta pruning (fail-soft)."""
    stats.nodes += 1
    if is_draw(board):
        stats.leaves += 1
        return 0, []
    moves = order_moves(board)
    if not moves:
        stats.leaves += 1
        return terminal_score(board, ply), []
    if depth == 0:
        stats.leaves += 1
        return evaluate(board), []

    maximizing = board.turn == chess.WHITE
    best = -INF if maximizing else INF
    best_pv: list[chess.Move] = []
    for move in moves:
        board.push(move)
        value, pv = alphabeta(board, depth - 1, alpha, beta, ply + 1, stats)
        board.pop()
        if maximizing:
            if value > best:
                best, best_pv = value, [move] + pv
            alpha = max(alpha, best)
        else:
            if value < best:
                best, best_pv = value, [move] + pv
            beta = min(beta, best)
        if alpha >= beta:
            stats.cutoffs += 1
            break   # degët e mbetura nuk mund ta ndryshojnë vendimin
    return best, best_pv


# ---------------------------------------------------------------------------
# Ekzekutimi dhe matja
# ---------------------------------------------------------------------------

@dataclass
class Result:
    side: str
    algorithm: str
    depth: int
    best_move_uci: str
    best_move_san: str
    score_cp: float
    nodes: int
    leaves: int
    cutoffs: int
    time_ms: float
    pv_san: list[str] = field(default_factory=list)


def pv_to_san(board: chess.Board, pv: list[chess.Move]) -> list[str]:
    b = board.copy()
    out = []
    for m in pv:
        out.append(b.san(m))
        b.push(m)
    return out


def format_pv(board: chess.Board, pv_san: list[str]) -> str:
    num = board.fullmove_number
    parts = []
    white = board.turn == chess.WHITE
    for i, san in enumerate(pv_san):
        if white:
            parts.append(f"{num}. {san}")
        elif i == 0:
            parts.append(f"{num}... {san}")
        else:
            parts.append(san)
        if not white:
            num += 1
        white = not white
    return " ".join(parts)


def format_score(score: float) -> str:
    if abs(score) >= MATE_SCORE - 100:
        plies = MATE_SCORE - abs(score)
        return f"{'+' if score > 0 else '-'}M{(int(plies) + 1) // 2}"
    return f"{score / 100:+.2f}"


def search(fen: str, algorithm: str, depth: int) -> Result:
    board = chess.Board(fen)
    stats = Stats()
    t0 = time.perf_counter()
    if algorithm == "minimax":
        score, pv = minimax(board, depth, 0, stats)
    elif algorithm == "alphabeta":
        score, pv = alphabeta(board, depth, -INF, INF, 0, stats)
    else:
        raise ValueError(algorithm)
    elapsed = (time.perf_counter() - t0) * 1000
    pv_san = pv_to_san(board, pv)
    return Result(
        side="E Bardha" if board.turn == chess.WHITE else "E Zeza",
        algorithm="MiniMax" if algorithm == "minimax" else "Alpha-Beta",
        depth=depth,
        best_move_uci=pv[0].uci() if pv else "-",
        best_move_san=pv_san[0] if pv_san else "-",
        score_cp=score,
        nodes=stats.nodes,
        leaves=stats.leaves,
        cutoffs=stats.cutoffs,
        time_ms=round(elapsed, 2),
        pv_san=pv_san,
    )


def fen_for_side(fen: str, side: str) -> str:
    parts = fen.split()
    parts[1] = side
    return " ".join(parts)


def print_result(r: Result, board: chess.Board) -> None:
    print(f"  {r.algorithm:<10} d={r.depth}  lëvizja={r.best_move_san:<7} "
          f"vlerësimi={format_score(r.score_cp):>7}  nyje={r.nodes:>10,}  "
          f"koha={r.time_ms:>10.1f} ms  PV: {format_pv(board, r.pv_san)}")


def write_markdown(results: list[Result], path: str, max_depth: int) -> None:
    lines = ["# Rezultatet e matjeve", "",
             f"Pozita: `{START_FEN}`", "",
             "Vlerësimi është në pion (centipion/100) nga perspektiva e të Bardhës: "
             "pozitiv = avantazh i të Bardhës, negativ = avantazh i të Zezës.", ""]
    for side_key, side_name in (("w", "E Bardha"), ("b", "E Zeza")):
        rs = [r for r in results if r.side == side_name]
        if not rs:
            continue
        board = chess.Board(fen_for_side(START_FEN, side_key))
        lines += [f"## {side_name} në lëvizje", "",
                  "| Thellësia | Algoritmi | Nyje të eksploruara | Koha (ms) | Lëvizja më e mirë | Vlerësimi | Variacioni kryesor (PV) |",
                  "|---|---|---:|---:|---|---:|---|"]
        for r in rs:
            lines.append(f"| {r.depth} | {r.algorithm} | {r.nodes:,} | {r.time_ms:,.1f} | "
                         f"{r.best_move_san} | {format_score(r.score_cp)} | {format_pv(board, r.pv_san)} |")
        lines += ["", "### Përmirësimi nga Alpha-Beta", "",
                  "| Thellësia | Nyje MiniMax | Nyje Alpha-Beta | Ulja e nyjeve | Përshpejtimi (koha) | Prerje | E njëjta lëvizje & vlerë |",
                  "|---|---:|---:|---:|---:|---:|---|"]
        for d in range(1, max_depth + 1):
            mm = next((r for r in rs if r.depth == d and r.algorithm == "MiniMax"), None)
            ab = next((r for r in rs if r.depth == d and r.algorithm == "Alpha-Beta"), None)
            if not (mm and ab):
                continue
            reduction = 100 * (1 - ab.nodes / mm.nodes)
            speedup = mm.time_ms / ab.time_ms if ab.time_ms else float("nan")
            same = "Po" if (mm.best_move_uci == ab.best_move_uci and mm.score_cp == ab.score_cp) else (
                "Vlera po, lëvizja ndryshon" if mm.score_cp == ab.score_cp else "Jo")
            lines.append(f"| {d} | {mm.nodes:,} | {ab.nodes:,} | {reduction:.1f}% | {speedup:.1f}× | {ab.cutoffs:,} | {same} |")
        lines.append("")
    lines += ["![Nyjet e eksploruara](nodes.png)", "", "![Koha e ekzekutimit](time.png)", ""]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def plot(results: list[Result], out_dir: str) -> None:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib mungon, grafikët nuk u krijuan.")
        return

    for metric, ylabel, fname, title in (
        ("nodes", "Nyje të eksploruara (shkallë log)", "nodes.png", "Nyjet e eksploruara sipas thellësisë"),
        ("time_ms", "Koha (ms, shkallë log)", "time.png", "Koha e ekzekutimit sipas thellësisë"),
    ):
        fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
        for ax, side in zip(axes, ("E Bardha", "E Zeza")):
            for algo, color, marker in (("MiniMax", "#c0392b", "o"), ("Alpha-Beta", "#2471a3", "s")):
                rs = sorted((r for r in results if r.side == side and r.algorithm == algo), key=lambda r: r.depth)
                if rs:
                    ax.plot([r.depth for r in rs], [max(getattr(r, metric), 1e-3) for r in rs],
                            marker=marker, color=color, label=algo, linewidth=2)
            ax.set_yscale("log")
            ax.set_xlabel("Thellësia e kërkimit")
            ax.set_title(f"{side} në lëvizje")
            ax.grid(True, which="both", alpha=0.3)
            ax.set_xticks(sorted({r.depth for r in results}))
            ax.legend()
        axes[0].set_ylabel(ylabel)
        fig.suptitle(title)
        fig.tight_layout()
        fig.savefig(os.path.join(out_dir, fname), dpi=130)
        plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description="MiniMax vs Alpha-Beta në shah")
    parser.add_argument("--fen", default=START_FEN)
    parser.add_argument("--side", choices=["w", "b", "both"], default="both",
                        help="kush është në lëvizje (default: të dy skenarët)")
    parser.add_argument("--max-depth", type=int, default=4, help="benchmark për thellësitë 1..N")
    parser.add_argument("--depth", type=int, help="ekzekuto vetëm një thellësi")
    parser.add_argument("--algo", choices=["minimax", "alphabeta", "both"], default="both")
    parser.add_argument("--out", default="results", help="dosja për rezultatet")
    args = parser.parse_args()

    sides = ["w", "b"] if args.side == "both" else [args.side]
    algos = ["minimax", "alphabeta"] if args.algo == "both" else [args.algo]
    depths = [args.depth] if args.depth else list(range(1, args.max_depth + 1))

    results: list[Result] = []
    for side in sides:
        fen = fen_for_side(args.fen, side)
        board = chess.Board(fen)
        print("=" * 100)
        print(f"{'E Bardha' if side == 'w' else 'E Zeza'} në lëvizje  |  FEN: {fen}")
        print(board)
        print(f"Vlerësimi statik: {format_score(evaluate(board))}")
        for d in depths:
            for algo in algos:
                r = search(fen, algo, d)
                results.append(r)
                print_result(r, board)

    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "results.json"), "w", encoding="utf-8") as f:
        json.dump([asdict(r) for r in results], f, ensure_ascii=False, indent=2)
    if args.side == "both" and args.algo == "both" and not args.depth:
        write_markdown(results, os.path.join(args.out, "RESULTS.md"), max(depths))
        plot(results, args.out)
    print(f"\nRezultatet u ruajtën në {args.out}/")


if __name__ == "__main__":
    main()
