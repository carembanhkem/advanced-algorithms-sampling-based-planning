"""Turn results/*/runs.jsonl into the report's figures (PDF) and tables (LaTeX).

    python analysis/analyze.py            # writes ../report/figures/exp_*.pdf, ../report/tables/*.tex
    python analysis/analyze.py --nn-microbench PATH  # use a separate read-only E2b input

Statistics: median and IQR; cost-time curves use the median over *all* runs with
unsolved runs counted as +inf (drawn only where > 50 % of runs have a solution);
pairwise claims use two-sided Mann-Whitney U tests with Holm correction.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402
from matplotlib.ticker import NullFormatter  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.e3_informed_probability import N as E3_DRAWS  # noqa: E402
from sbp.baselines.visibility_graph import shortest_path_2d  # noqa: E402
from sbp.envs import problems  # noqa: E402

RES = ROOT / "results"
REPORT = ROOT.parent / "report"
FIG = REPORT / "figures"
TAB = REPORT / "tables"
FIG.mkdir(parents=True, exist_ok=True)
TAB.mkdir(parents=True, exist_ok=True)

CLASSES = ["C1", "C2", "C3"]
CLASS_NAME = {"C1": "C1 clutter", "C2": "C2 narrow passage", "C3": "C3 bug trap"}
DIMS = [2, 3, 4]
BUDGET = {2: 2.0, 3: 5.0, 4: 10.0}
PLANNERS = ["OMPL RRTConnect", "RRT-Connect", "RRT", "RRT*", "Informed RRT*"]
LABEL = {"OMPL RRTConnect": "RRT-Connect (OMPL)", "RRT-Connect": "RRT-Connect (ours)",
         "RRT": "RRT", "RRT*": "RRT*", "Informed RRT*": "Informed RRT*"}
COLOR = {"OMPL RRTConnect": "#8A9BA8", "RRT-Connect": "#5B8E7D", "RRT": "#F2A541",
         "RRT*": "#C8553D", "Informed RRT*": "#0B3C49"}

plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlesize": 9, "legend.fontsize": 8, "figure.dpi": 150})


def load(exp):
    p = RES / exp / "runs.jsonl"
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]


def fin(x):
    return x if x is not None else math.inf


def med_iqr(v):
    v = np.asarray(v, float)
    if len(v) == 0:
        return math.nan, math.nan, math.nan
    if np.any(np.isposinf(v)):
        finite = np.sort(v[v != math.inf])
        if not finite.size:
            return math.inf, math.inf, math.inf
        # Do not interpolate between a finite time and a censored observation.
        ranks = (len(v) - 1) * np.array([0.25, 0.5, 0.75])
        q1, m, q3 = np.interp(ranks, np.arange(len(finite)), finite, right=math.inf)
    else:
        q1, m, q3 = np.percentile(v, [25, 50, 75])
    return m, q1, q3


def fmt(x, nd=3):
    if x is None or (isinstance(x, float) and (math.isnan(x))):
        return "--"
    if math.isinf(x):
        return r"$\infty$"
    if abs(x) < 10 ** -nd and x != 0:
        return f"{x:.1e}"
    return f"{x:.{nd}f}"


def holm(pvals):
    """Holm step-down adjusted p-values."""
    idx = np.argsort(pvals)
    m = len(pvals)
    adj = np.empty(m)
    run = 0.0
    for rank, i in enumerate(idx):
        run = max(run, (m - rank) * pvals[i])
        adj[i] = min(1.0, run)
    return adj


# ---------------------------------------------------------------- reference costs
def reference_costs(e1, e5):
    """Reference per instance: exact (visibility graph) in 2D, best of E1/E5ref in 3D/4D."""
    ref = {}
    cache = RES / "reference_costs.json"
    if cache.exists():
        ref = {tuple(json.loads(k)): v for k, v in json.loads(cache.read_text()).items()}
    for cls in CLASSES:
        for inst in range(100, 110):
            key = (cls, 2, inst)
            if key not in ref:
                pb = problems.load(RES / "instances" / f"{cls}_d2_s{inst}.json")
                ref[key] = {"cost": shortest_path_2d(pb)[0], "exact": True}
    best = defaultdict(lambda: math.inf)
    for r in e1 + e5:
        if r["d"] in (3, 4) and r["cost"] is not None:
            k = (r["cls"], r["d"], r["inst"])
            best[k] = min(best[k], r["cost"])
    for k, v in best.items():
        ref[k] = {"cost": v, "exact": False}
    cache.write_text(json.dumps({json.dumps(list(k)): v for k, v in ref.items()}, indent=0))
    return ref


# ---------------------------------------------------------------- E1
def cost_at(log, t):
    c = math.inf
    for tt, _, _, cc in log:
        if tt <= t:
            c = fin(cc)
        else:
            break
    return c


def e1_tables_and_figures(e1, ref):
    groups = defaultdict(list)
    for r in e1:
        groups[(r["cls"], r["d"], r["planner"])].append(r)

    # ---- table: success, t_first, final cost (normalised), collision share
    lines = [r"\begin{tabular}{llrrrrr}", r"\toprule",
             r"Class & Planner & Success & $t_{\mathrm{first}}$ [s] median (IQR) & cost / $c_{\mathrm{ref}}$ median (IQR) & CC checks & CC time share\\",
             r"\midrule"]
    summary = {}
    for cls in CLASSES:
        for d in DIMS:
            lines.append(rf"\multicolumn{{7}}{{l}}{{\textbf{{{CLASS_NAME[cls]}, $d={d}$}} (budget {BUDGET[d]:g}\,s)}}\\")
            for pl in PLANNERS:
                rs = groups.get((cls, d, pl), [])
                if not rs:
                    continue
                n = len(rs)
                succ = [r for r in rs if r["success"]]
                tf = [fin(r["t_first"]) for r in rs]
                m, q1, q3 = med_iqr(tf)
                norm = [r["cost"] / ref[(cls, d, r["inst"])]["cost"] for r in succ]
                cm, cq1, cq3 = med_iqr(norm) if norm else (math.nan,) * 3
                checks = np.median([r["n_motion_checks"] + r["n_state_checks"] for r in rs])
                share = np.median([r["t_collision"] / r["t_total"] for r in rs if r["t_total"] > 0])
                summary[(cls, d, pl)] = dict(n=n, succ=len(succ) / n, tf=m, cost=cm)
                lines.append(f" & {LABEL[pl]} & {len(succ)}/{n} & {fmt(m)} ({fmt(q1)}--{fmt(q3)}) & "
                             f"{fmt(cm)} ({fmt(cq1)}--{fmt(cq3)}) & {checks:.0f} & {100 * share:.0f}\\%\\\\")
            lines.append(r"\addlinespace")
    lines += [r"\bottomrule", r"\end{tabular}"]
    (TAB / "e1_summary.tex").write_text("\n".join(lines))

    # ---- cost-time curves
    fig, axes = plt.subplots(3, 3, figsize=(7.2, 6.6), sharex=False)
    for i, cls in enumerate(CLASSES):
        for j, d in enumerate(DIMS):
            ax = axes[i, j]
            grid = np.geomspace(1e-3, BUDGET[d], 80)
            for pl in PLANNERS:
                rs = groups.get((cls, d, pl), [])
                if not rs:
                    continue
                M = np.array([[cost_at(r["log"], t) / ref[(cls, d, r["inst"])]["cost"] for t in grid] for r in rs])
                frac = np.mean(np.isfinite(M), axis=0)
                med = np.median(M, axis=0)
                med[frac <= 0.5] = np.nan
                ax.plot(grid, med, color=COLOR[pl], lw=1.6 if "Informed" in pl else 1.2, label=LABEL[pl])
            ax.set_xscale("log")
            ax.xaxis.set_minor_formatter(NullFormatter())
            ax.set_title(f"{CLASS_NAME[cls]}, d={d}")
            ax.axhline(1, color="0.6", lw=0.6, ls=":")
            if j == 0:
                ax.set_ylabel(r"median cost / $c_{\mathrm{ref}}$")
            if i == 2:
                ax.set_xlabel("time [s]")
            ax.set_ylim(bottom=0.98)
    h, l = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=5, frameon=False)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(FIG / "exp_e1_cost_time.pdf"); plt.close(fig)

    # ---- success fraction over time (cumulative distribution of t_first)
    fig, axes = plt.subplots(3, 3, figsize=(7.2, 6.0))
    for i, cls in enumerate(CLASSES):
        for j, d in enumerate(DIMS):
            ax = axes[i, j]
            grid = np.geomspace(1e-4, BUDGET[d], 120)
            for pl in PLANNERS:
                rs = groups.get((cls, d, pl), [])
                if not rs:
                    continue
                tf = np.array([fin(r["t_first"]) for r in rs])
                ax.plot(grid, [(tf <= t).mean() for t in grid], color=COLOR[pl], label=LABEL[pl], lw=1.3)
            ax.set_xscale("log"); ax.set_ylim(0, 1.02)
            ax.set_title(f"{CLASS_NAME[cls]}, d={d}")
            if j == 0:
                ax.set_ylabel("fraction solved")
            if i == 2:
                ax.set_xlabel("time [s]")
    h, l = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=5, frameon=False)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(FIG / "exp_e1_success_time.pdf"); plt.close(fig)

    # ---- statistical tests
    tests = []
    for cls in CLASSES:
        for d in DIMS:
            def vals(pl, key):
                rs = groups.get((cls, d, pl), [])
                if key == "t_first":
                    return [fin(r["t_first"]) for r in rs]
                return [fin(r["cost"]) / ref[(cls, d, r["inst"])]["cost"] for r in rs]
            for a, b, key in [("Informed RRT*", "RRT*", "cost"),
                              ("OMPL RRTConnect", "RRT-Connect", "t_first"),
                              ("RRT-Connect", "RRT*", "t_first"),
                              ("Informed RRT*", "RRT*", "t_first")]:
                x, y = vals(a, key), vals(b, key)
                if len(x) and len(y):
                    xs = np.where(np.isfinite(x), x, 1e9); ys = np.where(np.isfinite(y), y, 1e9)
                    if np.all(xs == xs[0]) and np.all(ys == xs[0]):
                        p = 1.0
                    else:
                        p = stats.mannwhitneyu(xs, ys, alternative="two-sided").pvalue
                    tests.append(dict(cls=cls, d=d, a=a, b=b, metric=key,
                                      med_a=float(np.median(xs)), med_b=float(np.median(ys)), p=p))
    if tests:
        adj = holm(np.array([t["p"] for t in tests]))
        for t, pa in zip(tests, adj):
            t["p_holm"] = float(pa)
    lines = [r"\begin{tabular}{lllrrrl}", r"\toprule",
             r"Class, $d$ & Comparison & Metric & median A & median B & $p_{\mathrm{Holm}}$ & \\", r"\midrule"]
    for t in tests:
        sig = "*" if t["p_holm"] < 0.05 else ""
        unit = r"cost/$c_{\mathrm{ref}}$" if t["metric"] == "cost" else r"$t_{\mathrm{first}}$"
        lines.append(f"{t['cls']}, {t['d']} & {LABEL[t['a']]} vs {LABEL[t['b']]} & {unit} & "
                     f"{fmt(t['med_a'])} & {fmt(t['med_b'])} & {fmt(t['p_holm'], 4)} & {sig}\\\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    (TAB / "e1_tests.tex").write_text("\n".join(lines))
    (RES / "E1" / "summary.json").write_text(json.dumps(
        {"|".join(map(str, k)): v for k, v in summary.items()}, indent=0))
    (RES / "E1" / "tests.json").write_text(json.dumps(tests, indent=0))
    return summary, tests


# ---------------------------------------------------------------- E5 (gap)
def e5_gap(e1, ref):
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.6), sharey=True)
    lines = [r"\begin{tabular}{llrrr}", r"\toprule",
             r"Class & Planner & gap $d=2$ (exact) & gap $d=3$ (best found) & gap $d=4$ (best found)\\", r"\midrule"]
    for i, cls in enumerate(CLASSES):
        ax = axes[i]
        data, labels, cols = [], [], []
        rows = defaultdict(dict)
        for d in DIMS:
            for pl in PLANNERS:
                g = [(r["cost"] - ref[(cls, d, r["inst"])]["cost"]) / ref[(cls, d, r["inst"])]["cost"]
                     for r in e1 if r["cls"] == cls and r["d"] == d and r["planner"] == pl and r["success"]]
                m, q1, q3 = med_iqr(g)
                rows[pl][d] = f"{100 * m:.1f}\\% ({100 * q1:.1f}--{100 * q3:.1f})" if g else "--"
                if d == 2:
                    data.append(np.maximum(g, 1e-5) if g else [np.nan]); labels.append(LABEL[pl]); cols.append(COLOR[pl])
        bp = ax.boxplot(data, patch_artist=True, showfliers=False, widths=0.6)
        for patch, c in zip(bp["boxes"], cols):
            patch.set_facecolor(c); patch.set_alpha(0.75)
        ax.set_yscale("log"); ax.set_xticks(range(1, len(labels) + 1))
        ax.set_xticklabels(labels, rotation=35, ha="right")
        ax.set_title(f"{CLASS_NAME[cls]}, d=2")
        if i == 0:
            ax.set_ylabel("gap $(c-c^*)/c^*$")
        for pl in PLANNERS:
            lines.append(f"{cls} & {LABEL[pl]} & {rows[pl].get(2, '--')} & {rows[pl].get(3, '--')} & {rows[pl].get(4, '--')}\\\\")
        lines.append(r"\addlinespace")
    lines += [r"\bottomrule", r"\end{tabular}"]
    (TAB / "e5_gap.tex").write_text("\n".join(lines))
    fig.tight_layout(); fig.savefig(FIG / "exp_e5_gap_2d.pdf"); plt.close(fig)


# ---------------------------------------------------------------- E2 (scaling)
def e2_scaling(e2):
    if not e2:
        return {}
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.9))
    slopes = {}
    for d, ls in zip(DIMS, ["-", "--", ":"]):
        for nn, col in [("kdtree", "#0B3C49"), ("brute", "#C8553D")]:
            rs = [r for r in e2 if r["d"] == d and r["params"]["nn"] == nn and r["planner"] == "RRT*"]
            if not rs:
                continue
            ns = sorted({r["iterations"] for r in rs})
            t = [np.median([r["t_total"] for r in rs if r["iterations"] == n]) for n in ns]
            axes[0].loglog(ns, t, ls=ls, color=col, marker="o", ms=3, label=f"{nn}, d={d}")
            k = np.polyfit(np.log(ns), np.log(t), 1)[0]
            slopes[(nn, d)] = k
            # time per iteration excluding collision checking
            nn_t = [np.median([(r["extra"]["prof"]["nearest"] + r["extra"]["prof"]["near"]) / r["iterations"]
                               for r in rs if r["iterations"] == n]) for n in ns]
            axes[1].semilogx(ns, np.array(nn_t) * 1e6, ls=ls, color=col, marker="o", ms=3, label=f"{nn}, d={d}")
    xs = np.array([1000, 32000])
    axes[0].loglog(xs, 0.6 * xs / 1000 * np.log(xs) / np.log(1000), color="0.6", lw=0.8, label=r"$\propto n\log n$")
    axes[0].set_xlabel("iterations $n$"); axes[0].set_ylabel("total time [s]")
    axes[0].set_title("RRT* total time (log-log)")
    axes[1].set_xlabel("iterations $n$"); axes[1].set_ylabel(r"NN time / iteration [$\mu$s]")
    axes[1].set_title("nearest + near queries per iteration")
    axes[0].legend(fontsize=6, ncol=2); axes[1].legend(fontsize=6, ncol=2)
    fig.tight_layout(); fig.savefig(FIG / "exp_e2_scaling.pdf"); plt.close(fig)

    # profile breakdown at the largest kd-tree n. Collision time is measured exactly by the
    # checker; nearest / near / sample / prune contain no collision calls; the rest
    # (choose-parent and rewire logic, goal bookkeeping, interpreter overhead) is the remainder.
    fig, ax = plt.subplots(figsize=(7.2, 2.4))
    cats = ["collision checking", "nearest", "near (radius)", "sampling", "pruning",
            "choose-parent / rewire / other"]
    colors = ["#C8553D", "#0B3C49", "#2E7F86", "#8A9BA8", "#3D4F5C", "#F2A541"]
    labels, rows, prof_rows = [], [], []
    for pl in ["RRT*", "Informed RRT*"]:
        for d in DIMS:
            rs = [r for r in e2 if r["d"] == d and r["params"]["nn"] == "kdtree" and r["planner"] == pl]
            if not rs:
                continue
            nmax = max(r["iterations"] for r in rs)
            rs = [r for r in rs if r["iterations"] == nmax]
            fr = []
            for r in rs:
                tot, pr = r["t_total"], r["extra"]["prof"]
                parts = [r["t_collision"], pr["nearest"], pr["near"], pr["sample"], pr["prune"]]
                parts = [x / tot for x in parts]
                fr.append(parts + [max(0.0, 1 - sum(parts))])
            fr = np.median(np.array(fr), axis=0); fr = fr / fr.sum()
            labels.append(f"{pl}, d={d}"); rows.append(fr)
            prof_rows.append((pl, d, fr))
    rows = np.array(rows)
    left = np.zeros(len(rows))
    for k, c in enumerate(cats):
        ax.barh(labels, rows[:, k], left=left, color=colors[k], label=c)
        left += rows[:, k]
    ax.set_xlim(0, 1); ax.set_xlabel("share of run time (n = 32000 iterations)")
    ax.legend(ncol=3, fontsize=6.5, loc="upper center", bbox_to_anchor=(0.5, -0.38), frameon=False)
    fig.tight_layout(); fig.savefig(FIG / "exp_e2_profile.pdf"); plt.close(fig)
    lines_p = [r"\begin{tabular}{l" + "r" * len(cats) + "}", r"\toprule",
               "Planner, $d$ & " + " & ".join(cats) + r"\\", r"\midrule"]
    for pl, d, fr in prof_rows:
        lines_p.append(f"{pl}, {d} & " + " & ".join(f"{100 * x:.0f}\\%" for x in fr) + r"\\")
    lines_p += [r"\bottomrule", r"\end{tabular}"]
    (TAB / "e2_profile.tex").write_text("\n".join(lines_p))

    lines = [r"\begin{tabular}{lrrr}", r"\toprule", r"NN structure & $d=2$ & $d=3$ & $d=4$\\", r"\midrule"]
    for nn in ["kdtree", "brute"]:
        lines.append(f"{'kd-tree' if nn == 'kdtree' else 'brute force'} & " +
                     " & ".join(fmt(slopes.get((nn, d), math.nan), 2) for d in DIMS) + r"\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    (TAB / "e2_slopes.tex").write_text("\n".join(lines))
    return slopes


def e2_microbench(rows_mb):
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.7))
    for d, ls in zip(DIMS, ["-", "--", ":"]):
        for nn, col in [("kdtree", "#0B3C49"), ("brute", "#C8553D")]:
            rr = [r for r in rows_mb if r["d"] == d and r["nn"] == nn]
            ns = [r["n"] for r in rr]
            axes[0].loglog(ns, [r["nearest_us"] for r in rr], ls=ls, color=col, marker="o", ms=3,
                           label=f"{'kd-tree' if nn == 'kdtree' else 'brute'}, d={d}")
            axes[1].loglog(ns, [r["radius_us"] for r in rr], ls=ls, color=col, marker="o", ms=3)
        rr = [r for r in rows_mb if r["d"] == d and r["nn"] == "kdtree"]
        axes[2].semilogx([r["n"] for r in rr], [r["mean_k"] for r in rr], ls=ls, color="#2E7F86",
                         marker="o", ms=3, label=f"d={d}")
    axes[0].set_title("nearest query"); axes[1].set_title("radius query ($r_n$)")
    axes[2].set_title("points within $r_n$")
    for ax in axes:
        ax.set_xlabel("stored points $n$")
    axes[0].set_ylabel(r"time per query [$\mu$s]"); axes[2].set_ylabel("mean count")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=6, fontsize=6, frameon=False)
    axes[2].legend(fontsize=6)
    fig.tight_layout(rect=(0, 0.09, 1, 1))
    fig.savefig(FIG / "exp_e2_nn_microbench.pdf"); plt.close(fig)
    lines = [r"\begin{tabular}{rrrrrrr}", r"\toprule",
             r"$n$ & \multicolumn{2}{c}{$d=2$} & \multicolumn{2}{c}{$d=3$} & \multicolumn{2}{c}{$d=4$}\\",
             r" & kd-tree & brute & kd-tree & brute & kd-tree & brute\\", r"\midrule"]
    for n in sorted({r["n"] for r in rows_mb}):
        cells = []
        for d in DIMS:
            for nn in ["kdtree", "brute"]:
                v = next(r["nearest_us"] for r in rows_mb if r["d"] == d and r["n"] == n and r["nn"] == nn)
                cells.append(f"{v:.0f}")
        lines.append(f"{n:,} & " + " & ".join(cells) + r"\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    (TAB / "e2_nn_microbench.tex").write_text("\n".join(lines))


# ---------------------------------------------------------------- E3
def e3_plot():
    p = RES / "E3" / "p_informed.json"
    if not p.exists():
        return
    rows = json.loads(p.read_text())
    fig, ax = plt.subplots(figsize=(4.6, 3.0))
    for ratio, col in zip([1.5, 1.2, 1.05], ["#2E7F86", "#F2A541", "#C8553D"]):
        rr = [r for r in rows if r["ratio"] == ratio]
        ds = [r["d"] for r in rr]
        ax.semilogy(ds, [r["analytic"] for r in rr], color=col, label=f"analytic, $c_{{best}}/c_{{min}}$={ratio}")
        mc = [r for r in rr if r["hits"] > 0]
        ci = [stats.binomtest(r["hits"], E3_DRAWS).proportion_ci() for r in mc]
        yerr = [[r["mc"] - c.low for r, c in zip(mc, ci)],
                [c.high - r["mc"] for r, c in zip(mc, ci)]]
        ax.errorbar([r["d"] for r in mc], [r["mc"] for r in mc], yerr=yerr, fmt="o",
                    ms=3, color=col, capsize=2)
    ax.axhline(1 / E3_DRAWS, color="0.6", lw=0.6, ls=":")
    ax.text(2.1, 1.4 / E3_DRAWS, "1 hit per $10^6$ samples", fontsize=7, color="0.4")
    ax.set_xlabel("dimension $d$"); ax.set_ylabel("P(uniform sample in $X_{\\hat f}$)")
    ax.legend(fontsize=7, frameon=False)
    fig.tight_layout(); fig.savefig(FIG / "exp_e3_probability.pdf"); plt.close(fig)


# ---------------------------------------------------------------- E4
def e4_ablation(e4, ref):
    if not e4:
        return
    variants = list(dict.fromkeys(r["variant"] for r in e4))
    cells = [("C1", 2), ("C1", 4), ("C2", 2), ("C2", 4)]
    lines = [r"\begin{tabular}{l" + "rr" * len(cells) + "}", r"\toprule",
             "Variant & " + " & ".join(rf"\multicolumn{{2}}{{c}}{{{c}, $d={d}$}}" for c, d in cells) + r"\\",
             " & " + " & ".join([r"cost/$c_{\mathrm{ref}}$ & $t_{\mathrm{first}}$"] * len(cells)) + r"\\", r"\midrule"]
    curves = {}
    for v in variants:
        row = [v.replace("_", r"\_")]
        for cls, d in cells:
            rs = [r for r in e4 if r["variant"] == v and r["cls"] == cls and r["d"] == d]
            final = [fin(r["cost"]) / ref[(cls, d, r["inst"])]["cost"] for r in rs]
            tf = [fin(r["t_first"]) for r in rs]
            row += [fmt(float(np.median(final))), fmt(float(np.median(tf)))]
            grid = np.geomspace(1e-3, BUDGET[d], 60)
            M = np.array([[cost_at(r["log"], t) / ref[(cls, d, r["inst"])]["cost"] for t in grid] for r in rs])
            med = np.median(M, axis=0); med[np.mean(np.isfinite(M), axis=0) <= 0.5] = np.nan
            curves[(v, cls, d)] = (grid, med)
        lines.append(" & ".join(row) + r"\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    (TAB / "e4_ablation.tex").write_text("\n".join(lines))
    groups = {"sampling / pruning": ["Informed RRT* (default)", "(a) uniform sampling = RRT*",
                                     "(b) rejection informed sampling", "(c) no pruning"],
              "radius": ["Informed RRT* (default)", "(d) gamma x0.5", "(d) gamma x2", "(d) gamma x4", "(e) k-nearest"],
              "step / CC / NN": ["Informed RRT* (default)", "(f) eta x0.25", "(f) eta x0.5",
                                 "(g) discrete CC (res 0.01)", "(h) brute-force NN"]}
    fig, axes = plt.subplots(3, 4, figsize=(7.2, 6.2), sharey="col")
    pal = ["#0B3C49", "#C8553D", "#F2A541", "#5B8E7D", "#8A9BA8"]
    for i, (gname, vs) in enumerate(groups.items()):
        for j, (cls, d) in enumerate(cells):
            ax = axes[i, j]
            for k, v in enumerate(vs):
                if (v, cls, d) in curves:
                    g, m = curves[(v, cls, d)]
                    ax.plot(g, m, color=pal[k], lw=1.5 if k == 0 else 1.1, label=v)
            ax.set_xscale("log"); ax.axhline(1, color="0.6", lw=0.6, ls=":")
            ax.xaxis.set_minor_formatter(NullFormatter())
            if i == 0:
                ax.set_title(f"{cls}, d={d}")
            if j == 0:
                ax.set_ylabel(gname + "\n" + r"cost / $c_{\mathrm{ref}}$")
            if i == 2:
                ax.set_xlabel("time [s]")
        axes[i, 3].legend(fontsize=5.5, loc="center left", bbox_to_anchor=(1.02, 0.5), frameon=False)
    fig.tight_layout(); fig.savefig(FIG / "exp_e4_ablation.pdf"); plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="Regenerate experiment data summaries, figures and tables.")
    parser.add_argument("--nn-microbench", type=Path, default=RES / "E2" / "nn_microbench.json",
                        help="path to the E2b input JSON (default: results/E2/nn_microbench.json)")
    args = parser.parse_args()
    e1, e2, e4, e5 = load("E1"), load("E2"), load("E4"), load("E5ref")
    if e2:
        rows_mb = json.loads(args.nn_microbench.read_text())
        if not rows_mb:
            raise ValueError(f"No microbenchmark rows in {args.nn_microbench}")
    print(f"runs: E1={len(e1)} E2={len(e2)} E4={len(e4)} E5ref={len(e5)}")
    ref = reference_costs(e1, e5)
    e3_plot()
    if e1:
        summary, tests = e1_tables_and_figures(e1, ref)
        e5_gap(e1, ref)
        for k, v in sorted(summary.items()):
            print(k, {kk: (round(vv, 3) if isinstance(vv, float) else vv) for kk, vv in v.items()})
    if e2:
        print("E2 slopes", e2_scaling(e2))
        e2_microbench(rows_mb)
    if e4:
        e4_ablation(e4, ref)
    print("figures ->", FIG, "\ntables ->", TAB)


if __name__ == "__main__":
    main()
