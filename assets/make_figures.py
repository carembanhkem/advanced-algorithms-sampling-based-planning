"""Illustration figures shared by the slide deck and the report.

These are small, self-contained drawings (numpy + matplotlib only). They are NOT the
evaluated planner implementation (see docs/CODE_PLAN.md); they only exist to draw
pictures of the ideas. Run:  python assets/make_figures.py   -> assets/figures/*.png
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


def save(fig, name):
    fig.savefig(os.path.join(OUT, name))
    plt.close(fig)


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


def rrt(env, n, eta, seed, bias=0.05, star=False, gamma=1.0, informed=False, s=S, g=G, stop_at_goal=False):
    rng = np.random.default_rng(seed)
    X = [np.array(s)]
    par = [-1]
    cost = [0.0]
    best = math.inf
    best_i = -1
    cmin = np.linalg.norm(g - s)
    for it in range(n):
        if informed and best < math.inf:
            while True:
                d = 2
                v = rng.normal(size=d)
                v /= np.linalg.norm(v)
                v *= rng.random() ** (1 / d)
                a1 = (g - s) / cmin
                C = np.array([[a1[0], -a1[1]], [a1[1], a1[0]]])
                L = np.diag([best / 2, math.sqrt(max(best ** 2 - cmin ** 2, 0)) / 2])
                q = C @ L @ v + (s + g) / 2
                if np.all(q >= 0) and np.all(q <= 1):
                    break
        else:
            q = g.copy() if rng.random() < bias else rng.random(2)
        A = np.array(X)
        dist = np.linalg.norm(A - q, axis=1)
        i = int(np.argmin(dist))
        step = q - A[i]
        L_ = np.linalg.norm(step)
        new = q if L_ <= eta else A[i] + step / L_ * eta
        if not env.free(new)[0] or not env.seg_free(A[i], new):
            continue
        p = i
        c = cost[i] + np.linalg.norm(new - A[i])
        if star:
            r = min(gamma * (math.log(len(X) + 1) / (len(X) + 1)) ** 0.5, eta * 2.5)
            near = np.nonzero(np.linalg.norm(A - new, axis=1) <= r)[0]
            for j in near:
                cj = cost[j] + np.linalg.norm(new - A[j])
                if cj < c and env.seg_free(A[j], new):
                    p, c = j, cj
        X.append(new)
        par.append(p)
        cost.append(c)
        k = len(X) - 1
        if star:
            for j in near:
                cj = c + np.linalg.norm(new - A[j])
                if cj < cost[j] and env.seg_free(new, A[j]):
                    par[j] = k
                    delta = cost[j] - cj
                    stack = [j]
                    while stack:
                        u = stack.pop()
                        cost[u] -= delta
                        stack.extend([w for w in range(len(par)) if par[w] == u])
        if np.linalg.norm(new - g) < 0.03 and env.seg_free(new, g):
            if c + np.linalg.norm(new - g) < best:
                best = c + np.linalg.norm(new - g)
                best_i = k
            if stop_at_goal:
                break
        # refresh best through any goal node (costs may have dropped by rewiring)
        if star and best_i >= 0:
            best = cost[best_i] + np.linalg.norm(X[best_i] - g)
    return np.array(X), par, cost, best_i, best


def path_of(par, i):
    p = [i]
    while par[p[-1]] != -1:
        p.append(par[p[-1]])
    return p[::-1]


def draw_tree(ax, X, par, color=GREY, lw=0.7):
    for i, p in enumerate(par):
        if p >= 0:
            ax.plot(*X[[p, i]].T, color=color, lw=lw, zorder=2)


def fig_rrt_step():
    fig, ax = plt.subplots(figsize=(6, 4.6))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 0.75)
    ax.set_aspect("equal")
    ax.axis("off")
    T = np.array([[0.1, 0.1], [0.25, 0.22], [0.2, 0.4], [0.42, 0.3], [0.35, 0.5]])
    par = [-1, 0, 1, 1, 2]
    draw_tree(ax, T, par, color=TEAL, lw=1.6)
    ax.plot(*T.T, "o", color=TEAL, ms=7)
    qr = np.array([0.88, 0.55])
    qn = T[3]
    qnew = qn + (qr - qn) / np.linalg.norm(qr - qn) * 0.2
    ax.plot(*qr, "*", color=RUST, ms=16)
    ax.plot([qn[0], qr[0]], [qn[1], qr[1]], "--", color=GREY)
    ax.add_patch(FancyArrowPatch(qn, qnew, arrowstyle="-|>", mutation_scale=16, color=AMBER, lw=2.5))
    ax.plot(*qnew, "o", color=AMBER, ms=10)
    ax.text(*(qr + [0.0, 0.05]), r"$q_{rand}$", color=RUST, ha="center", fontsize=13)
    ax.text(*(qn + [0.0, -0.07]), r"$q_{near}$", color=TEAL, ha="center", fontsize=13)
    ax.text(*(qnew + [0.0, 0.05]), r"$q_{new}$", color=AMBER, ha="center", fontsize=13)
    ax.text(0.5, 0.33, r"$\eta$", color=AMBER, fontsize=13)
    ax.text(*(T[0] + [-0.02, -0.07]), r"$q_{start}$", color=NAVY, fontsize=12)
    save(fig, "rrt_step.png")


def fig_rrt_tree():
    X, par, cost, bi, best = rrt(ENV, 1400, 0.05, seed=2, stop_at_goal=True)
    fig, ax = plt.subplots(figsize=(5, 5))
    frame(ax)
    ENV.draw(ax)
    draw_tree(ax, X, par)
    if bi >= 0:
        p = path_of(par, bi)
        ax.plot(*np.vstack([X[p], G]).T, color=AMBER, lw=3, zorder=5)
    start_goal(ax, S, G)
    save(fig, "rrt_tree.png")
    return X, par, bi


def fig_voronoi():
    X, par, _, _, _ = rrt(Boxes([(2, 2, 3, 3)]), 60, 0.07, seed=8, bias=0.0, s=np.array([0.5, 0.5]), g=np.array([0.95, 0.95]))
    gx, gy = np.meshgrid(np.linspace(0, 1, 400), np.linspace(0, 1, 400))
    Q = np.c_[gx.ravel(), gy.ravel()]
    lab = np.argmin(((Q[:, None, :] - X[None]) ** 2).sum(-1), axis=1)
    area = np.bincount(lab, minlength=len(X)) / len(Q)
    fig, ax = plt.subplots(figsize=(5, 5))
    frame(ax)
    ax.imshow(area[lab].reshape(gx.shape), origin="lower", extent=(0, 1, 0, 1), cmap="Blues", alpha=0.85)
    draw_tree(ax, X, par, color=NAVY, lw=1.2)
    ax.plot(*X.T, "o", ms=3.5, color=AMBER)
    save(fig, "voronoi_bias.png")


def fig_rrt_connect():
    rng = np.random.default_rng(9)
    env = ENV
    Ta = [S.copy()]
    pa = [-1]
    Tb = [G.copy()]
    pb = [-1]
    eta = 0.06
    trees = [(Ta, pa), (Tb, pb)]
    link = None

    def extend(T, P, q):
        A = np.array(T)
        i = int(np.argmin(np.linalg.norm(A - q, axis=1)))
        d = q - A[i]
        L = np.linalg.norm(d)
        new = q if L <= eta else A[i] + d / L * eta
        if not env.free(new)[0] or not env.seg_free(A[i], new):
            return "trapped", None
        T.append(new)
        P.append(i)
        return ("reached" if L <= eta else "advanced"), new

    for _ in range(3000):
        q = rng.random(2)
        (T1, P1), (T2, P2) = trees
        st, new = extend(T1, P1, q)
        if st != "trapped":
            while True:
                s2, n2 = extend(T2, P2, new)
                if s2 != "advanced":
                    break
            if s2 == "reached":
                link = (len(T1) - 1, len(T2) - 1, T1 is Ta)
                break
        trees.reverse()
    fig, ax = plt.subplots(figsize=(5, 5))
    frame(ax)
    env.draw(ax)
    A, B = np.array(Ta), np.array(Tb)
    draw_tree(ax, A, pa, color=TEAL, lw=1)
    draw_tree(ax, B, pb, color=RUST, lw=1)
    if link:
        i, j, a_first = link
        ia, ib = (i, j) if a_first else (j, i)
        p1 = A[path_of(pa, ia)]
        p2 = B[path_of(pb, ib)][::-1]
        ax.plot(*np.vstack([p1, p2]).T, color=AMBER, lw=3, zorder=5)
    start_goal(ax, S, G)
    save(fig, "rrt_connect.png")


def shortcut(env, P):
    P = list(P)
    out = [P[0]]
    i = 0
    while i < len(P) - 1:
        j = len(P) - 1
        while j > i + 1 and not env.seg_free(P[i], P[j]):
            j -= 1
        out.append(P[j])
        i = j
    return np.array(out)


def fig_shortcut():
    X, par, cost, bi, best = rrt(ENV, 1400, 0.05, seed=2, stop_at_goal=True)
    P = np.vstack([X[path_of(par, bi)], G])
    Q = shortcut(ENV, P)
    fig, axs = plt.subplots(1, 2, figsize=(9, 4.5))
    for ax, path, t, c in zip(axs, [P, Q], [f"RRT path, {len(P)} waypoints", f"After shortcutting, {len(Q)} waypoints"], [RUST, AMBER]):
        frame(ax)
        ENV.draw(ax)
        ax.plot(*path.T, "-o", color=c, lw=2.5, ms=3)
        start_goal(ax, S, G)
        ax.set_title(t, color=NAVY)
    save(fig, "shortcut.png")


def fig_rewire():
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.4))
    P = {"s": (0.08, 0.15), "a": (0.3, 0.18), "b": (0.32, 0.5), "c": (0.55, 0.62), "d": (0.62, 0.3), "n": (0.5, 0.42)}
    base = [("s", "a"), ("a", "d"), ("s", "b"), ("b", "c")]
    for k_ax, (ax, title) in enumerate(zip(axs, ["1) choose parent", "2) rewire neighbours"])):
        ax.set_xlim(0, 0.8)
        ax.set_ylim(0.05, 0.8)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, color=NAVY, fontsize=13)
        ax.add_patch(Circle(P["n"], 0.22, fill=False, ls="--", color=GREY))
        for u, v in (base if k_ax == 0 else [e for e in base if e != ("a", "d")]):
            ax.plot(*np.array([P[u], P[v]]).T, color=TEAL, lw=1.8)
        for k, p in P.items():
            col = AMBER if k == "n" else TEAL
            ax.plot(*p, "o", color=col, ms=10, zorder=5)
            lab = {"n": r"$q_{new}$", "s": r"$q_{start}$"}.get(k, k)
            ax.text(p[0] + 0.02, p[1] + 0.03, lab, color=NAVY, fontsize=12)
    # choose parent: nearest a (dashed) vs cheaper b
    axs[0].plot(*np.array([P["d"], P["n"]]).T, "--", color=RUST, lw=1.5)
    axs[0].text(0.62, 0.38, "nearest,\nbut costly", color=RUST, fontsize=9)
    axs[0].plot(*np.array([P["b"], P["n"]]).T, color=AMBER, lw=3)
    axs[0].text(0.2, 0.68, "min over neighbours:\ng(x) + c(x, q_new)", color=NAVY, fontsize=10)
    # rewire: d now reached through n
    axs[1].plot(*np.array([P["b"], P["n"]]).T, color=AMBER, lw=3)
    axs[1].plot(*np.array([P["a"], P["d"]]).T, ":", color=RUST, lw=2)
    axs[1].plot(*np.array([P["n"], P["d"]]).T, color=AMBER, lw=3)
    axs[1].text(0.6, 0.2, "old edge\nremoved", color=RUST, fontsize=9)
    axs[1].text(0.18, 0.68, "if g(q_new) + c(q_new, x) < g(x):\nparent(x) := q_new", color=NAVY, fontsize=10)
    save(fig, "rrt_star_rewire.png")


def fig_rrt_vs_star():
    fig, axs = plt.subplots(1, 2, figsize=(9.5, 4.8))
    env = Boxes([(0.4, 0.2, 0.6, 0.8)])
    s, g = np.array([0.1, 0.5]), np.array([0.9, 0.5])
    for ax, star, t in zip(axs, [False, True], ["RRT (2000 iterations)", "RRT* (2000 iterations)"]):
        X, par, cost, bi, best = rrt(env, 2000, 0.05, seed=4, star=star, gamma=1.2, s=s, g=g)
        frame(ax)
        env.draw(ax)
        draw_tree(ax, X, par, lw=0.6)
        if bi >= 0:
            ax.plot(*np.vstack([X[path_of(par, bi)], g]).T, color=AMBER, lw=3, zorder=5)
        start_goal(ax, s, g)
        ax.set_title(f"{t}\ncost = {best:.3f}", color=NAVY)
    save(fig, "rrt_vs_rrtstar.png")


def fig_informed():
    s, g = np.array([0.15, 0.5]), np.array([0.85, 0.5])
    cmin = np.linalg.norm(g - s)
    fig, ax = plt.subplots(figsize=(6.4, 4.8))
    ax.set_xlim(-0.06, 1.06)
    ax.set_ylim(0.1, 0.92)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for cb, col, a in [(1.05, TEAL, 0.18), (0.85, AMBER, 0.25), (0.74, RUST, 0.35)]:
        w, h = cb, math.sqrt(cb ** 2 - cmin ** 2)
        ax.add_patch(Ellipse((0.5, 0.5), w, h, color=col, alpha=a, lw=0))
        ax.add_patch(Ellipse((0.5, 0.5), w, h, fill=False, color=col, lw=1.5))
        ax.text(0.5, 0.5 + h / 2 + 0.015, rf"$c_{{best}}={cb:.2f}$", color=col, ha="center", fontsize=10)
    ax.plot([s[0], g[0]], [0.5, 0.5], "--", color=GREY)
    ax.text(0.5, 0.47, r"$c_{min}$", ha="center", color=NAVY)
    start_goal(ax, s, g, r=0.018)
    x = np.array([0.38, 0.62])
    ax.plot(*x, "o", color=NAVY, ms=5)
    ax.plot([s[0], x[0], g[0]], [s[1], x[1], g[1]], color=NAVY, lw=1)
    ax.text(x[0] - 0.02, x[1] + 0.02, r"$x$", color=NAVY, fontsize=12)
    save(fig, "informed_ellipse.png")


def informed_fraction(d, ratio):
    # volume of informed set over unit hypercube with c_min = 1 (fixed), c_best = ratio
    cb = ratio
    zeta = math.pi ** (d / 2) / math.gamma(d / 2 + 1)
    return cb * (cb ** 2 - 1) ** ((d - 1) / 2) * zeta / 2 ** d


def fig_informed_prob():
    ds = np.arange(2, 11)
    fig, ax = plt.subplots(figsize=(6.4, 4))
    for ratio, col in [(1.5, TEAL), (1.2, AMBER), (1.05, RUST)]:
        # domain: the box [-c_best/2, c_best/2] x [-.5,.5]^(d-1)*... -> use a box of side 2 * c_min (generous)
        ys = [informed_fraction(d, ratio) / 2 ** d for d in ds]
        ax.semilogy(ds, ys, "-o", color=col, label=rf"$c_{{best}}/c_{{min}}={ratio}$")
    ax.set_xlabel("dimension d")
    ax.set_ylabel("P(uniform sample in informed set)")
    ax.grid(alpha=0.3, which="both")
    ax.legend(frameon=False)
    ax.set_title(r"Domain $[-1,1]^d$, $c_{min}=1$", color=NAVY, fontsize=11)
    save(fig, "informed_probability.png")
    return {r: [informed_fraction(d, r) / 2 ** d for d in ds] for r in (1.5, 1.2, 1.05)}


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
    fig_rrt_step()
    fig_rrt_tree()
    fig_voronoi()
    fig_rrt_connect()
    fig_shortcut()
    fig_rewire()
    fig_rrt_vs_star()
    fig_informed()
    probs = fig_informed_prob()
    import json
    with open(os.path.join(OUT, "informed_probability.json"), "w") as f:
        json.dump({str(k): v for k, v in probs.items()}, f, indent=1)
    print("figures written to", OUT)
