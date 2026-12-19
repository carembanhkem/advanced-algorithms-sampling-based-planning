"""RRT* (Karaman & Frazzoli 2011) and Informed RRT* (Gammell et al. 2014).

The goal is a single state. A node v that can see the goal (within the
connection radius) is a *goal parent*; the solution cost through it is
g(v) + ||goal - v||. Costs only decrease under rewiring, so c_best is the
minimum over the (small) goal-parent list.
"""
from __future__ import annotations

import math

import numpy as np

import time

from ..core.space import EuclideanSpace, unit_ball_volume
from ..core.tree import Tree
from ..nn.kdtree import BruteNN, DynamicKDTree
from ..sampling.informed import InformedSampler
from .base import Planner


def gamma_star(d: int, free_volume: float) -> float:
    """Lower bound on gamma_RRT* (Karaman & Frazzoli 2011, IJRR):
    (2 (1 + 1/d))^(1/d) (mu(X_free) / zeta_d)^(1/d)."""
    return (2 * (1 + 1 / d)) ** (1 / d) * (free_volume / unit_ball_volume(d)) ** (1 / d)


class RRTStar(Planner):
    name = "RRT*"

    def __init__(self, problem, seed=0, time_limit=1.0, gamma_factor: float = 1.1,
                 neighbours: str = "radius", nn: str = "kdtree", informed: bool = False,
                 informed_mode: str = "direct", prune: bool = False,
                 prune_threshold: float = 0.05, debug: bool = False, **kw):
        super().__init__(problem, seed=seed, time_limit=time_limit, **kw)
        d = problem.d
        vol = problem.free_volume
        if vol is None:
            vol = problem.cc.free_volume(np.random.default_rng(12345))
        self.gamma = gamma_factor * gamma_star(d, vol)
        self.k_rrg = math.e * (1 + 1 / d)  # k-nearest constant
        self.neighbours = neighbours
        self.nn_cls = DynamicKDTree if nn == "kdtree" else BruteNN
        self.informed = informed
        self.informed_mode = informed_mode
        self.prune_enabled = prune
        self.prune_threshold = prune_threshold
        self.debug = debug
        self.sampler = InformedSampler(problem.space, problem.start, problem.goal)
        self.n_rewires = 0
        self.n_prunes = 0
        self.n_pruned_nodes = 0
        # wall-clock per phase (collision time is measured by the checker itself)
        self.prof = {"sample": 0.0, "nearest": 0.0, "near": 0.0, "choose_parent": 0.0,
                     "rewire": 0.0, "prune": 0.0, "bookkeeping": 0.0}

    def n_nodes(self):
        return self.tree.n

    def extra_stats(self):
        return {"gamma": self.gamma, "n_rewires": self.n_rewires, "n_prunes": self.n_prunes,
                "n_pruned_nodes": self.n_pruned_nodes, "n_rejected_samples": self.sampler.n_rejected,
                "prof": dict(self.prof)}

    # ------------------------------------------------------------------ pieces
    def radius(self, n: int) -> float:
        n = max(n, 2)
        return min(self.gamma * (math.log(n) / n) ** (1 / self.pb.d), self.eta)

    def _sample(self) -> np.ndarray | None:
        if self.informed and math.isfinite(self.best_cost):
            sample = self.sampler.sample if self.informed_mode == "direct" else self.sampler.sample_rejection
            return sample(self.rng, self.best_cost, deadline=self._t0 + self.time_limit)
        if self.rng.random() < self.goal_bias:
            return self.pb.goal
        return self.pb.space.sample_uniform(self.rng)

    def _near(self, x: np.ndarray):
        T = self.tree
        if self.neighbours == "radius":
            return T.near(x, self.radius(T.n + 1))
        k = max(1, int(math.ceil(self.k_rrg * math.log(T.n + 1))))
        return T.knear(x, k)

    def _update_best(self):
        T = self.tree
        if not self.goal_parents:
            return
        gp = np.fromiter(self.goal_parents, dtype=np.int64)
        costs = T.cost[gp] + self.goal_dist[gp]
        j = int(np.argmin(costs))
        if costs[j] < self.best_cost - 1e-12:
            v = int(gp[j])
            path = T.path_to(v)
            if self.goal_dist[v] > 0:
                path = np.vstack([path, self.pb.goal])
            self._record(float(costs[j]), path, T.n)

    def _maybe_prune(self):
        if not (self.prune_enabled and math.isfinite(self.best_cost)):
            return
        if self.best_cost > self._last_prune_cost * (1 - self.prune_threshold):
            return
        T = self.tree
        fhat = self.sampler.heuristic(T.X)
        keep = fhat <= self.best_cost + 1e-9
        if keep.all():
            self._last_prune_cost = self.best_cost
            return
        new_idx = T.prune(keep)
        self.n_prunes += 1
        self.n_pruned_nodes += int((new_idx < 0).sum())
        self.goal_parents = {int(new_idx[v]) for v in self.goal_parents if new_idx[v] >= 0}
        self.goal_dist = np.linalg.norm(T.X - self.pb.goal, axis=1)
        self._goal_dist_grow()
        self._last_prune_cost = self.best_cost

    def _goal_dist_grow(self):
        cap = max(1024, 2 * self.tree.n)
        g = np.full(cap, np.inf)
        m = min(self.tree.n, len(self.goal_dist))
        g[:m] = self.goal_dist[:m]
        self.goal_dist = g

    # ------------------------------------------------------------------ main loop
    def _run(self):
        pb, cc = self.pb, self.pb.cc
        self.tree = T = Tree(pb.start, nn_cls=self.nn_cls)
        goal = pb.goal
        self.goal_parents: set[int] = set()
        self.goal_dist = np.full(1024, np.inf)
        self.goal_dist[0] = float(np.linalg.norm(goal - pb.start))
        self._last_prune_cost = math.inf
        if cc.motion_valid(pb.start, goal):            # trivial problem
            self.goal_parents.add(0)
            self._update_best()

        prof = self.prof
        clock = time.perf_counter
        while not self._done():
            self.iterations += 1
            t0 = clock()
            x_rand = self._sample()
            t1 = clock(); prof["sample"] += t1 - t0
            if x_rand is None:
                continue
            i_near, _ = T.nearest(x_rand)
            x_near = T.point(i_near)
            x_new = EuclideanSpace.steer(x_near, x_rand, self.eta)
            t0 = clock(); prof["nearest"] += t0 - t1
            if not cc.motion_valid(x_near, x_new):
                continue
            t1 = clock()
            near_idx, near_dist = self._near(x_new)
            t0 = clock(); prof["near"] += t0 - t1
            # --- choose parent: cheapest collision-free candidate (sorted, stop at first)
            cand_cost = T.cost[near_idx] + near_dist
            order = np.argsort(cand_cost)
            best_p = i_near
            best_c = T.cost[i_near] + float(np.linalg.norm(x_new - x_near))
            checked_free = {i_near: True}
            for j in order:
                v = int(near_idx[j])
                c = float(cand_cost[j])
                if c >= best_c:
                    break
                if v == i_near:
                    continue
                ok = cc.motion_valid(T.point(v), x_new)
                checked_free[v] = ok
                if ok:
                    best_p, best_c = v, c
                    break
            i_new = T.add(x_new, best_p, best_c)
            if i_new >= len(self.goal_dist):
                self._goal_dist_grow()
            dg = float(np.linalg.norm(goal - x_new))
            self.goal_dist[i_new] = dg
            t1 = clock(); prof["choose_parent"] += t1 - t0
            # --- rewire neighbours through x_new
            for j in range(len(near_idx)):
                v = int(near_idx[j])
                if v == best_p:
                    continue
                c_via = best_c + float(near_dist[j])
                if c_via < T.cost[v] - 1e-12:
                    ok = checked_free.get(v)
                    if ok is None:
                        ok = cc.motion_valid(x_new, T.point(v))
                    if ok:
                        T.rewire(v, i_new, c_via)
                        self.n_rewires += 1
            t0 = clock(); prof["rewire"] += t0 - t1
            # --- goal connection
            if dg <= self.radius(T.n) and (dg == 0.0 or cc.motion_valid(x_new, goal)):
                self.goal_parents.add(i_new)
            self._update_best()
            t1 = clock(); prof["bookkeeping"] += t1 - t0
            self._maybe_prune()
            prof["prune"] += clock() - t1
            if self.debug:
                T.check_invariants()


class InformedRRTStar(RRTStar):
    name = "Informed RRT*"

    def __init__(self, problem, seed=0, time_limit=1.0, **kw):
        kw.setdefault("informed", True)
        kw.setdefault("prune", True)
        super().__init__(problem, seed=seed, time_limit=time_limit, **kw)
