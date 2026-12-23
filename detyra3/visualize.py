"""
Krijon një faqe interaktive nga results/results.json.

    python visualize.py          # krijon results/demo.html
    python visualize.py --open   # e hap edhe në shfletues
"""

import argparse
import json
import webbrowser
from pathlib import Path

import chess

from chess_minimax import START_FEN, fen_for_side, format_score

HERE = Path(__file__).resolve().parent


def snapshots(board, pv_san):
    """Pozita e çdo figure (sipas id-së) para dhe pas secilës lëvizje të PV-së."""
    ids = {sq: i for i, sq in enumerate(sorted(board.piece_map()))}

    def snap():
        return {ids[sq]: [sq, p.symbol()] for sq, p in board.piece_map().items()}

    snaps, moves = [snap()], []
    for san in pv_san:
        move = board.parse_san(san)
        if board.is_en_passant(move):
            ids.pop(chess.square(chess.square_file(move.to_square),
                                 chess.square_rank(move.from_square)))
        ids[move.to_square] = ids.pop(move.from_square)
        board.push(move)
        moves.append([move.from_square, move.to_square])
        snaps.append(snap())
    return snaps, moves


def build_data(results):
    data = {"w": {}, "b": {}}
    for r in results:
        side = "w" if r["side"] == "E Bardha" else "b"
        run = data[side].setdefault(r["depth"], {})
        run["mm" if r["algorithm"] == "MiniMax" else "ab"] = {"nodes": r["nodes"], "time": r["time_ms"]}
        if r["algorithm"] == "Alpha-Beta":
            snaps, moves = snapshots(chess.Board(fen_for_side(START_FEN, side)), r["pv_san"])
            run.update(best=r["best_move_san"], score=r["score_cp"], scoreText=format_score(r["score_cp"]),
                       pv=r["pv_san"], snaps=snaps, moves=moves, cutoffs=r["cutoffs"])
    return data


def main():
    parser = argparse.ArgumentParser(description="Faqja interaktive e rezultateve")
    parser.add_argument("--results", default=str(HERE / "results" / "results.json"))
    parser.add_argument("--open", action="store_true", help="hape në shfletues")
    args = parser.parse_args()

    results = json.loads(Path(args.results).read_text(encoding="utf-8"))
    data = json.dumps(build_data(results), ensure_ascii=False).replace("<", "\\u003c")
    template = (HERE / "demo_template.html").read_text(encoding="utf-8")
    out = Path(args.results).resolve().parent / "demo.html"
    out.write_text(template.replace("/*DATA*/null", data), encoding="utf-8")
    print(f"U krijua: {out}")
    if args.open:
        webbrowser.open(out.as_uri())


if __name__ == "__main__":
    main()
