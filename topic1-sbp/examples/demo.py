"""Beginner demo: solve one 2D problem with all four planners and draw the result.

    python examples/demo.py                      # bug trap, 2 s per planner
    python examples/demo.py --cls C2 --seed 3 --time 1

Writes examples/demo.png and prints one line per planner.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from sbp import PLANNERS  # noqa: E402
from sbp.envs.problems import make_problem  # noqa: E402
from sbp.baselines.visibility_graph import shortest_path_2d  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cls", default="C3", help="C0 empty, C1 clutter, C2 narrow passage, C3 bug trap")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--time", type=float, default=2.0, help="seconds per planner")
    args = ap.parse_args()

    # 1. Build a problem: the space [0,1]^2, box obstacles, a start and a goal.
    pb = make_problem(args.cls, 2, args.seed)
    c_star, _ = shortest_path_2d(pb)             # exact optimum (2D only)
    print(f"{pb.name}: {len(pb.cc.box_lo)} boxes, exact optimum c* = {c_star:.3f}")

    # 2. Run every planner on the same problem with the same time budget.
    fig, axes = plt.subplots(1, 4, figsize=(14, 4.4))
    for ax, (name, cls) in zip(axes, PLANNERS.items()):
        res = cls(pb, seed=1, time_limit=args.time).solve()
        if res.success:
            print(f"  {name:14s} cost {res.cost:.3f} ({res.cost / c_star:.3f} x c*)  "
                  f"first solution after {res.t_first * 1000:.0f} ms, {res.n_nodes} tree nodes")
        else:
            print(f"  {name:14s} no solution within {args.time} s")

        # 3. Draw obstacles, start (green), goal (red) and the path found.
        for lo, hi in zip(pb.cc.box_lo, pb.cc.box_hi):
            lo, hi = lo.clip(0, 1), hi.clip(0, 1)
            ax.add_patch(Rectangle(lo, *(hi - lo), color="0.35"))
        if res.success:
            ax.plot(res.path[:, 0], res.path[:, 1], "-", color="#C8553D", lw=2)
        ax.plot(*pb.start, "o", color="green"); ax.plot(*pb.goal, "o", color="red")
        title = f"{name}\ncost {res.cost / c_star:.3f}·c*" if res.success else f"{name}\nno solution"
        ax.set_title(title, fontsize=10)
        ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout()
    out = ROOT / "examples" / "demo.png"
    fig.savefig(out, dpi=120, bbox_inches="tight")
    print(f"picture saved to {out}")


if __name__ == "__main__":
    main()
