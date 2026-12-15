"""Collision checking against axis-aligned boxes.

Obstacles are open boxes (lo, hi): a configuration collides iff it lies strictly
inside some box. Touching a box boundary is allowed, which makes the
visibility-graph optimum (paths that touch corners) feasible for our planners too.

Two motion-validation modes:
  * "exact"    - slab method, segment vs. every box, O(m*d), never misses a wall
  * "discrete" - check points every `resolution` along the segment, bisection order
"""
from __future__ import annotations

import time

import numpy as np

from .space import EuclideanSpace


def bisection_order(n: int) -> list[int]:
    """Indices 1..n of a segment split into n steps: endpoint first, then midpoints
    breadth-first (van der Corput order), so collisions are found early on average."""
    order = [n]
    queue = [(0, n)]
    head = 0
    while head < len(queue):
        lo, hi = queue[head]
        head += 1
        if hi - lo > 1:
            mid = (lo + hi) // 2
            order.append(mid)
            queue.append((lo, mid))
            queue.append((mid, hi))
    return order


class CollisionChecker:
    def __init__(self, space: EuclideanSpace, box_lo, box_hi, mode: str = "exact",
                 resolution: float = 0.01):
        self.space = space
        self.box_lo = np.asarray(box_lo, dtype=float).reshape(-1, space.d)
        self.box_hi = np.asarray(box_hi, dtype=float).reshape(-1, space.d)
        # A face lying on the domain boundary is pushed outwards, otherwise an open
        # box would leave a zero-width gap along the boundary (walls would not close).
        span = space.hi - space.lo
        self.box_lo = np.where(self.box_lo <= space.lo, space.lo - span, self.box_lo)
        self.box_hi = np.where(self.box_hi >= space.hi, space.hi + span, self.box_hi)
        if mode not in ("exact", "discrete"):
            raise ValueError(mode)
        self.mode = mode
        self.resolution = resolution
        self.reset_counters()

    # ------------------------------------------------------------------ counters
    def reset_counters(self):
        self.n_state = 0
        self.n_motion = 0
        self.time = 0.0

    @property
    def m(self) -> int:
        return len(self.box_lo)

    # ------------------------------------------------------------------ states
    def _in_bounds(self, x: np.ndarray) -> bool:
        return bool(np.all(x >= self.space.lo) and np.all(x <= self.space.hi))

    def _state_free(self, x: np.ndarray) -> bool:
        if not self._in_bounds(x):
            return False
        if self.m == 0:
            return True
        inside = np.all((x > self.box_lo) & (x < self.box_hi), axis=1)
        return not bool(inside.any())

    def state_valid(self, x) -> bool:
        t0 = time.perf_counter()
        self.n_state += 1
        ok = self._state_free(np.asarray(x, dtype=float))
        self.time += time.perf_counter() - t0
        return ok

    def states_valid(self, X: np.ndarray) -> np.ndarray:
        """Vectorised validity for many points (used for volume estimation)."""
        X = np.atleast_2d(X)
        ok = np.all((X >= self.space.lo) & (X <= self.space.hi), axis=1)
        for lo, hi in zip(self.box_lo, self.box_hi):
            ok &= ~np.all((X > lo) & (X < hi), axis=1)
        return ok

    # ------------------------------------------------------------------ motions
    def _segment_hits_any_box(self, a: np.ndarray, b: np.ndarray) -> bool:
        if self.m == 0:
            return False
        lo, hi = self.box_lo, self.box_hi
        d = b - a
        with np.errstate(divide="ignore", invalid="ignore"):
            inv = 1.0 / d
            t1 = (lo - a) * inv
            t2 = (hi - a) * inv
        tmin = np.minimum(t1, t2)
        tmax = np.maximum(t1, t2)
        # axes with zero direction: inside the open slab -> (-inf, inf), else empty
        zero = d == 0.0
        if zero.any():
            inside = (a > lo) & (a < hi)
            zmask = np.broadcast_to(zero, tmin.shape)
            tmin = np.where(zmask, np.where(inside, -np.inf, np.inf), tmin)
            tmax = np.where(zmask, np.where(inside, np.inf, -np.inf), tmax)
        t_enter = tmin.max(axis=1)
        t_exit = tmax.min(axis=1)
        # open-box interior meets the closed segment [0, 1]
        hit = (t_enter < t_exit) & (t_enter < 1.0) & (t_exit > 0.0)
        # guard against grazing contacts from round-off
        hit &= (np.minimum(t_exit, 1.0) - np.maximum(t_enter, 0.0)) > 1e-12
        return bool(hit.any())

    def _motion_discrete(self, a: np.ndarray, b: np.ndarray) -> bool:
        length = float(np.linalg.norm(b - a))
        n = max(1, int(np.ceil(length / self.resolution)))
        for k in bisection_order(n):
            if not self._state_free(a + (b - a) * (k / n)):
                return False
        return True

    def motion_valid(self, a, b) -> bool:
        """Is the straight segment a->b collision-free (a assumed valid)?"""
        t0 = time.perf_counter()
        self.n_motion += 1
        a = np.asarray(a, dtype=float)
        b = np.asarray(b, dtype=float)
        if not self._in_bounds(b):
            ok = False
        elif self.mode == "exact":
            ok = not self._segment_hits_any_box(a, b)
        else:
            ok = self._motion_discrete(a, b)
        self.time += time.perf_counter() - t0
        return ok

    # ------------------------------------------------------------------ volume
    def free_volume(self, rng: np.random.Generator, n: int = 100_000) -> float:
        X = self.space.sample_uniform(rng, n)
        return self.space.volume * float(self.states_valid(X).mean())
