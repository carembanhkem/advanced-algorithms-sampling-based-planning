"""Figures used only by the slides: the three problem classes and a PNG copy of the demo result.

    python slides/make_slide_figures.py   -> assets/figures/problem_classes.png, demo_result.png
"""
import json
import shutil
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parent.parent
INST = ROOT / "topic1-sbp" / "results" / "instances"
OUT = ROOT / "assets" / "figures"
NAVY, TEAL, ORANGE, RED = "#0B3C49", "#2E7F86", "#F2A541", "#C8553D"


def problem_classes():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.2))
    titles = {"C1": "C1 · random clutter", "C2": "C2 · narrow passage", "C3": "C3 · bug trap"}
    for ax, c in zip(axes, ["C1", "C2", "C3"]):
        inst = json.loads((INST / f"{c}_d2_s0.json").read_text())
        for lo, hi in zip(inst["box_lo"], inst["box_hi"]):
            lo = [max(0, v) for v in lo]; hi = [min(1, v) for v in hi]
            ax.add_patch(Rectangle(lo, hi[0] - lo[0], hi[1] - lo[1], color=NAVY, lw=0))
        ax.plot(*inst["start"], "o", ms=11, color=TEAL)
        ax.plot(*inst["goal"], "o", ms=11, color=ORANGE)
        ax.annotate("start", inst["start"], xytext=(0, -18), textcoords="offset points", ha="center", fontsize=12, color=TEAL)
        ax.annotate("goal", inst["goal"], xytext=(0, -18), textcoords="offset points", ha="center", fontsize=12, color="#B07A20")
        ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal")
        ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color("#8A9BA8")
        ax.set_title(titles[c], fontsize=15, color=NAVY, loc="left")
    fig.tight_layout()
    fig.savefig(OUT / "problem_classes.png", dpi=160, bbox_inches="tight")
    plt.close(fig)


def cost_time():
    """Median cost / c* over time for one class at d = 2, 3, 4, sized for a slide."""
    import sys
    import math
    import numpy as np
    from collections import defaultdict
    sys.path.insert(0, str(ROOT / "topic1-sbp" / "analysis"))
    import analyze as A
    e1 = A.load("E1")
    ref = A.reference_costs(e1, A.load("E5ref"))
    groups = defaultdict(list)
    for r in e1:
        groups[(r["cls"], r["d"], r["planner"])].append(r)
    plt.rcParams.update({"font.size": 14, "axes.spines.top": False, "axes.spines.right": False})
    for cls in ["C1"]:
        fig, axes = plt.subplots(1, 3, figsize=(10.5, 5.6), sharey=True)
        for ax, d in zip(axes, A.DIMS):
            grid = np.logspace(-3, math.log10(A.BUDGET[d]), 80)
            for pl in A.PLANNERS:
                rs = groups[(cls, d, pl)]
                M = np.array([[A.cost_at(r["log"], t) / ref[(cls, d, r["inst"])]["cost"] for t in grid] for r in rs])
                med = np.median(M, axis=0)
                med[np.mean(np.isfinite(M), axis=0) <= 0.5] = np.nan
                ax.plot(grid, med, color=A.COLOR[pl], lw=3.2 if "Informed" in pl else 2.2, label=A.LABEL[pl])
            ax.set_xscale("log")
            ax.axhline(1, color="0.6", lw=1, ls=":")
            ax.set_ylim(0.95, 2.6 if cls == "C1" else 3.2)
            ax.set_title(f"d = {d}", color=NAVY, fontsize=16)
            ax.set_xlabel("time [s]")
        axes[0].set_ylabel("median cost / $c^*$")
        h, l = axes[0].get_legend_handles_labels()
        fig.legend(h, l, loc="lower center", ncol=3, frameon=False, fontsize=13)
        fig.tight_layout(rect=(0, 0.12, 1, 1))
        fig.savefig(OUT / f"slide_cost_time_{cls}.png", dpi=150)
        plt.close(fig)


def main():
    problem_classes()
    cost_time()
    demo = ROOT / "topic1-sbp" / "examples" / "demo.png"
    if demo.exists():
        shutil.copy(demo, OUT / "demo_result.png")
    print("ok")


if __name__ == "__main__":
    main()
