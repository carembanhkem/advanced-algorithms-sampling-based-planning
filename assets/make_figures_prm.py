"""Illustration figures for Foundations and PRM (slides 1–25, report ch. 2–3).  Owner: Tan.

    python assets/make_figures_prm.py   -> assets/figures/*.png (copied to report/figures/)
"""
from __future__ import annotations

import math

import numpy as np
from matplotlib.patches import Circle, Ellipse, FancyArrowPatch, Rectangle

from fig_common import *  # noqa: F401,F403  palette, Boxes, frame, start_goal, save, dijkstra, sample_free
from fig_common import plt, OUT, os  # noqa: F401

def fig_cspace():
    fig, axs = plt.subplots(1, 2, figsize=(9, 4.2))
    obst = [(0.35, 0.3, 0.6, 0.55)]
    r = 0.08
    for ax, title in zip(axs, ["Workspace: disc robot", "C-space: robot = point"]):
        frame(ax)
        ax.set_title(title, color=NAVY)
    Boxes(obst).draw(axs[0])
    axs[0].add_patch(Circle((0.18, 0.75), r, color=TEAL, alpha=0.9))
    axs[0].plot(0.18, 0.75, "o", color="white", ms=3)
    # inflated obstacle (Minkowski sum with disc)
    x0, y0, x1, y1 = obst[0]
    axs[1].add_patch(Rectangle((x0 - r, y0), x1 - x0 + 2 * r, y1 - y0, color=RUST, alpha=0.35, lw=0))
    axs[1].add_patch(Rectangle((x0, y0 - r), x1 - x0, y1 - y0 + 2 * r, color=RUST, alpha=0.35, lw=0))
    for cx, cy in [(x0, y0), (x0, y1), (x1, y0), (x1, y1)]:
        axs[1].add_patch(Circle((cx, cy), r, color=RUST, alpha=0.35, lw=0))
    Boxes(obst).draw(axs[1])
    axs[1].plot(0.18, 0.75, "o", color=TEAL, ms=8)
    axs[1].text(0.5, 0.08, r"$C_{obs}$ = obstacle $\oplus$ robot", ha="center", color=RUST)
    axs[1].text(0.82, 0.85, r"$C_{free}$", ha="center", color=SAGE, fontsize=14)
    save(fig, "cspace.png")


def fig_prm_roadmap(name="prm_roadmap.png", n=90, k=6, seed=3, query=True):
    rng = np.random.default_rng(seed)
    V = sample_free(ENV, n, rng)
    if query:
        V = np.vstack([V, S, G])
    m = len(V)
    adj = [[] for _ in range(m)]
    E = []
    for i in range(m):
        d = np.linalg.norm(V - V[i], axis=1)
        for j in np.argsort(d)[1:k + 1]:
            if j > i or i not in [a for a, _ in adj[j]]:
                if ENV.seg_free(V[i], V[j]):
                    adj[i].append((j, d[j]))
                    adj[j].append((i, d[j]))
                    E.append((i, j))
    fig, ax = plt.subplots(figsize=(5, 5))
    frame(ax)
    ENV.draw(ax)
    for i, j in E:
        ax.plot(*V[[i, j]].T, color=GREY, lw=0.8, zorder=2)
    ax.plot(*V[:n].T, "o", color=TEAL, ms=3.5, zorder=3)
    if query:
        p = dijkstra(m, adj, m - 2, m - 1)
        if p:
            ax.plot(*V[p].T, color=AMBER, lw=3, zorder=5)
        start_goal(ax, S, G)
    save(fig, name)


def fig_sphere_sampling():
    rng = np.random.default_rng(1)
    n = 1500
    fig = plt.figure(figsize=(9, 4.3))
    for k, (title, mode) in enumerate([("Uniform angles (biased to poles)", "naive"),
                                       ("Uniform on the sphere", "good")]):
        ax = fig.add_subplot(1, 2, k + 1, projection="3d")
        if mode == "naive":
            th = rng.uniform(-np.pi, np.pi, n)
            ph = rng.uniform(-np.pi / 2, np.pi / 2, n)
        else:
            th = rng.uniform(-np.pi, np.pi, n)
            ph = np.arcsin(rng.uniform(-1, 1, n))
        x, y, z = np.cos(ph) * np.cos(th), np.cos(ph) * np.sin(th), np.sin(ph)
        ax.scatter(x, y, z, s=2, color=TEAL if mode == "good" else RUST)
        ax.view_init(elev=55, azim=30)
        ax.set_box_aspect((1, 1, 1))
        ax.set_axis_off()
        ax.set_title(title, color=NAVY)
    save(fig, "sphere_sampling.png")


NARROW = Boxes([(0.45, 0.0, 0.55, 0.47), (0.45, 0.53, 0.55, 1.0)])


def components(V, env, r):
    n = len(V)
    par = list(range(n))

    def f(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a

    E = []
    for i in range(n):
        d = np.linalg.norm(V - V[i], axis=1)
        for j in np.nonzero((d < r) & (np.arange(n) > i))[0]:
            if env.seg_free(V[i], V[j]):
                E.append((i, j))
                par[f(i)] = f(j)
    return E, [f(i) for i in range(n)]


def fig_narrow_passage():
    rng = np.random.default_rng(7)
    V = sample_free(NARROW, 70, rng)
    E, comp = components(V, NARROW, 0.16)
    fig, ax = plt.subplots(figsize=(5, 5))
    frame(ax)
    NARROW.draw(ax)
    labels = {c: i for i, c in enumerate(sorted(set(comp), key=lambda c: -comp.count(c)))}
    cols = [TEAL, AMBER, RUST, SAGE, GREY]
    for i, j in E:
        ax.plot(*V[[i, j]].T, color=cols[min(labels[comp[i]], 4)], lw=0.9, zorder=2)
    for i, p in enumerate(V):
        ax.plot(*p, "o", ms=4, color=cols[min(labels[comp[i]], 4)], zorder=3)
    start_goal(ax, np.array([0.15, 0.5]), np.array([0.85, 0.5]))
    ax.text(0.5, 0.505, "gap", color="white", ha="center", va="center", fontsize=8, rotation=90, zorder=4)
    save(fig, "narrow_passage.png")


def fig_biased_samplers():
    rng = np.random.default_rng(11)
    fig, axs = plt.subplots(1, 3, figsize=(11, 3.9))
    titles = ["Uniform", "Gaussian sampler", "Bridge test"]
    for ax, t in zip(axs, titles):
        frame(ax)
        NARROW.draw(ax)
        ax.set_title(t, color=NAVY)
    U = rng.random((260, 2))
    U = U[NARROW.free(U)]
    axs[0].plot(*U.T, "o", ms=2.5, color=TEAL)
    gs = []
    while len(gs) < 220:
        a = rng.random(2)
        b = a + rng.normal(0, 0.04, 2)
        fa, fb = NARROW.free(a)[0], NARROW.free(b)[0]
        if fa != fb:
            gs.append(a if fa else b)
    axs[1].plot(*np.array(gs).T, "o", ms=2.5, color=AMBER)
    bs, tries = [], 0
    while len(bs) < 60 and tries < 400000:
        tries += 1
        a = rng.random(2)
        if NARROW.free(a)[0]:
            continue
        b = a + rng.normal(0, 0.07, 2)
        if NARROW.free(b)[0] or np.any(b < 0) or np.any(b > 1):
            continue
        m = (a + b) / 2
        if NARROW.free(m)[0]:
            bs.append(m)
    axs[2].plot(*np.array(bs).T, "o", ms=3.5, color=RUST)
    save(fig, "biased_samplers.png")


def halton(n, base):
    out = np.zeros(n)
    for i in range(n):
        f, r, k = 1.0, 0.0, i + 1
        while k > 0:
            f /= base
            r += f * (k % base)
            k //= base
        out[i] = r
    return out


def fig_halton():
    rng = np.random.default_rng(2)
    n = 256
    fig, axs = plt.subplots(1, 2, figsize=(8.5, 4.2))
    P = [rng.random((n, 2)), np.c_[halton(n, 2), halton(n, 3)]]
    for ax, p, t, c in zip(axs, P, ["Pseudo-random (clumps and holes)", "Halton (low dispersion)"], [RUST, TEAL]):
        frame(ax)
        ax.plot(*p.T, "o", ms=3, color=c)
        ax.set_title(t, color=NAVY)
    save(fig, "halton.png")


def fig_edge_resolution():
    fig, ax = plt.subplots(figsize=(7, 2.6))
    ax.set_xlim(0, 1)
    ax.set_ylim(-0.25, 0.3)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Rectangle((0.47, -0.2), 0.025, 0.45, color=OBST))
    a, b = np.array([0.05, 0]), np.array([0.95, 0])
    ax.plot(*np.c_[a, b], color=GREY, lw=1.5)
    coarse = np.linspace(0, 1, 6)
    for t in coarse:
        p = a + t * (b - a)
        ax.plot(*p, "o", color=SAGE, ms=8)
    ax.text(0.5, 0.26, "thin wall missed: every checked point is free", ha="center", color=RUST)
    ax.text(0.05, -0.12, "q", color=NAVY)
    ax.text(0.93, -0.12, "q'", color=NAVY)
    save(fig, "edge_resolution.png")


def fig_kdtree():
    rng = np.random.default_rng(5)
    P = rng.random((24, 2))
    fig, ax = plt.subplots(figsize=(5, 5))
    frame(ax)

    def build(idx, lo, hi, depth):
        if len(idx) == 0 or depth > 4:
            return
        ax_ = depth % 2
        idx = idx[np.argsort(P[idx, ax_])]
        m = len(idx) // 2
        v = P[idx[m], ax_]
        if ax_ == 0:
            ax.plot([v, v], [lo[1], hi[1]], color=[TEAL, AMBER, RUST, SAGE, GREY][depth], lw=2.4 - 0.4 * depth)
            build(idx[:m], lo, (v, hi[1]), depth + 1)
            build(idx[m + 1:], (v, lo[1]), hi, depth + 1)
        else:
            ax.plot([lo[0], hi[0]], [v, v], color=[TEAL, AMBER, RUST, SAGE, GREY][depth], lw=2.4 - 0.4 * depth)
            build(idx[:m], lo, (hi[0], v), depth + 1)
            build(idx[m + 1:], (lo[0], v), hi, depth + 1)

    build(np.arange(len(P)), (0, 0), (1, 1), 0)
    ax.plot(*P.T, "o", color=NAVY, ms=5, zorder=5)
    save(fig, "kdtree.png")


def fig_bounce_walk():
    fig, ax = plt.subplots(figsize=(5, 5))
    frame(ax)
    NARROW.draw(ax)
    rng = np.random.default_rng(4)
    V = sample_free(NARROW, 45, rng)
    ax.plot(*V.T, "o", ms=4, color=GREY)
    p = np.array([0.38, 0.62])
    ax.plot(*p, "o", ms=9, color=RUST, zorder=5)
    ax.text(p[0] - 0.02, p[1] + 0.04, "high-weight node", color=RUST, ha="right")
    pts = [p]
    dirs = [(0.9, -0.55), (0.2, -0.95), (-0.5, 0.8)]
    for dx, dy in dirs:
        d = np.array([dx, dy]) / np.hypot(dx, dy)
        q = pts[-1].copy()
        for _ in range(60):
            nq = q + 0.005 * d
            if not NARROW.free(nq)[0] or np.any(nq < 0) or np.any(nq > 1):
                break
            q = nq
        ax.add_patch(FancyArrowPatch(pts[-1], q, arrowstyle="-|>", mutation_scale=14, color=AMBER, lw=2, zorder=4))
        pts.append(q)
        ax.plot(*q, "o", ms=7, color=AMBER, zorder=5)
    save(fig, "bounce_walk.png")



def fig_k_power():
    fig, ax = plt.subplots(figsize=(6, 3.8))
    ds = np.arange(1, 8)
    ax.semilogy(ds, 100.0 ** ds, "-o", color=RUST)
    ax.set_xlabel("dimension d")
    ax.set_ylabel("grid cells (100 per axis)")
    ax.grid(alpha=0.3, which="both")
    save(fig, "grid_explosion.png")



if __name__ == "__main__":
    fig_cspace()
    fig_k_power()
    fig_prm_roadmap()
    fig_sphere_sampling()
    fig_narrow_passage()
    fig_biased_samplers()
    fig_halton()
    fig_edge_resolution()
    fig_kdtree()
    fig_bounce_walk()
    print("PRM figures written to", OUT)
