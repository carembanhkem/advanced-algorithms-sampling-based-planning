"""Common planner interface, problem and result containers."""
from __future__ import annotations

import math
import time
from dataclasses import dataclass, field

import numpy as np

from ..core.collision import CollisionChecker
from ..core.space import EuclideanSpace


@dataclass
class Problem:
    space: EuclideanSpace
    cc: CollisionChecker
    start: np.ndarray
    goal: np.ndarray
    name: str = ""
    free_volume: float | None = None  # Monte-Carlo estimate, cached by the generator

    @property
    def d(self) -> int:
        return self.space.d

    @property
    def c_min(self) -> float:
        return float(np.linalg.norm(self.goal - self.start))


@dataclass
class Result:
    planner: str
    success: bool
    cost: float
    path: np.ndarray | None
    t_first: float            # time to first solution (inf if none)
    t_total: float
    iterations: int
    n_nodes: int
    n_state_checks: int
    n_motion_checks: int
    t_collision: float
    log: list = field(default_factory=list)   # (t, iteration, n_nodes, best_cost)
    extra: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "planner": self.planner, "success": self.success,
            "cost": self.cost if math.isfinite(self.cost) else None,
            "t_first": self.t_first if math.isfinite(self.t_first) else None,
            "t_total": self.t_total, "iterations": self.iterations, "n_nodes": self.n_nodes,
            "n_state_checks": self.n_state_checks, "n_motion_checks": self.n_motion_checks,
            "t_collision": self.t_collision,
            "log": [[t, it, n, (c if math.isfinite(c) else None)] for t, it, n, c in self.log],
            "extra": self.extra,
        }


class Planner:
    """Base class. Subclasses implement `_run(deadline)` and use the helpers."""
    name = "planner"

    def __init__(self, problem: Problem, seed: int = 0, time_limit: float = 1.0,
                 max_iterations: int | None = None, eta: float | None = None,
                 goal_bias: float = 0.05):
        self.pb = problem
        self.rng = np.random.default_rng(seed)
        self.time_limit = time_limit
        self.max_iterations = max_iterations
        # OMPL default range: 20 % of the space's maximum extent (its diagonal)
        self.eta = eta if eta is not None else 0.2 * float(np.linalg.norm(problem.space.hi - problem.space.lo))
        self.goal_bias = goal_bias
        self.log: list = []
        self.best_cost = math.inf
        self.best_path = None
        self.t_first = math.inf
        self.iterations = 0

    # ------------------------------------------------------------------ helpers
    def _elapsed(self) -> float:
        return time.perf_counter() - self._t0

    def _record(self, cost: float, path: np.ndarray, n_nodes: int):
        if cost < self.best_cost - 1e-12:
            t = self._elapsed()
            if not math.isfinite(self.best_cost):
                self.t_first = t
            self.best_cost = cost
            self.best_path = path
            self.log.append((t, self.iterations, n_nodes, cost))

    def _done(self) -> bool:
        if self.max_iterations is not None and self.iterations >= self.max_iterations:
            return True
        return self._elapsed() >= self.time_limit

    def n_nodes(self) -> int:
        return 0

    # ------------------------------------------------------------------ main
    def solve(self) -> Result:
        cc = self.pb.cc
        cc.reset_counters()
        self._t0 = time.perf_counter()
        self._run()
        t_total = self._elapsed()
        return Result(
            planner=self.name, success=math.isfinite(self.best_cost), cost=self.best_cost,
            path=self.best_path, t_first=self.t_first, t_total=t_total,
            iterations=self.iterations, n_nodes=self.n_nodes(),
            n_state_checks=cc.n_state, n_motion_checks=cc.n_motion, t_collision=cc.time,
            log=self.log, extra=self.extra_stats(),
        )

    def extra_stats(self) -> dict:
        return {}

    def _run(self):
        raise NotImplementedError
