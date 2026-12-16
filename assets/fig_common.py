"""Shared helpers for the illustration figures (palette, box world, drawing, saving).

Owner: Tan. Used by make_figures_prm.py (Tan) and make_figures_rrt.py (Hong).
These drawings are NOT the evaluated planner implementation (see topic1-sbp/); they only
illustrate the ideas. Every figure is written to assets/figures/ and copied to report/figures/.
"""
from __future__ import annotations

import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Rectangle

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figures")
os.makedirs(OUT, exist_ok=True)

# Palette (matches the deck theme)
NAVY = "#0B3C49"
TEAL = "#2E7F86"
AMBER = "#F2A541"
RUST = "#C8553D"
SAGE = "#5B8E7D"
GREY = "#8A9BA8"
LIGHT = "#E8F1F2"
OBST = "#3D4F5C"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.edgecolor": GREY,
    "axes.labelcolor": NAVY,
    "xtick.color": NAVY,
    "ytick.color": NAVY,
    "savefig.dpi": 200,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.05,
})


# ----------------------------------------------------------------- helpers
class Boxes:
    def __init__(self, boxes):
        b = np.array(boxes, dtype=float)  # (m, 4) x0 y0 x1 y1
        self.lo = b[:, :2]
        self.hi = b[:, 2:]

    def free(self, p):
        p = np.atleast_2d(p)
        inside = np.all((p[:, None, :] >= self.lo) & (p[:, None, :] <= self.hi), axis=2)
        return ~inside.any(axis=1)

    def seg_free(self, a, b):
        # slab test, segment vs every box
        a = np.asarray(a, float)
        d = np.asarray(b, float) - a
        with np.errstate(divide="ignore", invalid="ignore"):
            t1 = (self.lo - a) / d
            t2 = (self.hi - a) / d
        tmin = np.where(d == 0, np.where((a >= self.lo) & (a <= self.hi), -np.inf, np.inf), np.minimum(t1, t2))
        tmax = np.where(d == 0, np.where((a >= self.lo) & (a <= self.hi), np.inf, -np.inf), np.maximum(t1, t2))
        enter = tmin.max(axis=1)
        leave = tmax.min(axis=1)
        hit = (enter <= leave) & (leave >= 0) & (enter <= 1)
        return not hit.any()

    def draw(self, ax):
        for lo, hi in zip(self.lo, self.hi):
            ax.add_patch(Rectangle(lo, *(hi - lo), color=OBST, zorder=1))


def frame(ax, lim=(0, 1)):
    ax.set_xlim(*lim)
    ax.set_ylim(*lim)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color(GREY)


def start_goal(ax, s, g, r=0.025):
    ax.add_patch(Circle(s, r, color=SAGE, zorder=6))
    ax.add_patch(Circle(g, r, color=AMBER, zorder=6))
    ax.annotate("start", s, xytext=(s[0], s[1] - 0.075), ha="center", color=NAVY, fontsize=10, zorder=7)
    ax.annotate("goal", g, xytext=(g[0], g[1] - 0.075), ha="center", color=NAVY, fontsize=10, zorder=7)


REPORT_FIG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "report", "figures")


def save(fig, name):
    fig.savefig(os.path.join(OUT, name))
    plt.close(fig)
    if os.path.isdir(REPORT_FIG):
        import shutil
        shutil.copy(os.path.join(OUT, name), os.path.join(REPORT_FIG, name))


def dijkstra(n, adj, s, g):
    import heapq
    dist = [math.inf] * n
    par = [-1] * n
    dist[s] = 0
    pq = [(0.0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        if u == g:
            break
        for v, w in adj[u]:
            if d + w < dist[v]:
                dist[v] = d + w
                par[v] = u
                heapq.heappush(pq, (dist[v], v))
    if dist[g] == math.inf:
        return None
    path = [g]
    while path[-1] != s:
        path.append(par[path[-1]])
    return path[::-1]


ENV = Boxes([(0.25, 0.0, 0.35, 0.6), (0.55, 0.4, 0.65, 1.0), (0.75, 0.1, 0.9, 0.3)])
S, G = np.array([0.1, 0.15]), np.array([0.9, 0.85])


def sample_free(env, n, rng):
    pts = []
    while len(pts) < n:
        p = rng.random(2)
        if env.free(p)[0]:
            pts.append(p)
    return np.array(pts)


# ----------------------------------------------------------------- figures
