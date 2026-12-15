"""Uniform sampling of the informed set (prolate hyperspheroid), Gammell et al. 2014.

    X_f = { x : ||x - x_start|| + ||x_goal - x|| <= c_best }
    x   = C L x_ball + x_centre
"""
from __future__ import annotations

import math

import numpy as np

from ..core.space import EuclideanSpace, unit_ball_volume


def sample_unit_ball(rng: np.random.Generator, d: int, n: int | None = None) -> np.ndarray:
    """Uniform in the unit d-ball: Gaussian direction times U^(1/d)."""
    m = 1 if n is None else n
    z = rng.standard_normal((m, d))
    z /= np.linalg.norm(z, axis=1, keepdims=True)
    r = rng.random(m) ** (1.0 / d)
    out = z * r[:, None]
    return out[0] if n is None else out


def rotation_to_world(start: np.ndarray, goal: np.ndarray) -> np.ndarray:
    """Rotation C with C e_1 = (goal - start)/||goal - start|| (SVD construction)."""
    d = len(start)
    a1 = (goal - start) / np.linalg.norm(goal - start)
    M = np.outer(a1, np.eye(d)[0])
    U, _, Vt = np.linalg.svd(M)
    D = np.eye(d)
    D[-1, -1] = np.linalg.det(U) * np.linalg.det(Vt.T)
    return U @ D @ Vt


def informed_volume(c_best: float, c_min: float, d: int) -> float:
    """Lebesgue measure of the prolate hyperspheroid."""
    if not math.isfinite(c_best):
        return math.inf
    return c_best * max(c_best**2 - c_min**2, 0.0) ** ((d - 1) / 2) * unit_ball_volume(d) / 2**d


class InformedSampler:
    def __init__(self, space: EuclideanSpace, start, goal, max_tries: int = 1000):
        self.space = space
        self.start = np.asarray(start, dtype=float)
        self.goal = np.asarray(goal, dtype=float)
        self.d = space.d
        self.c_min = float(np.linalg.norm(self.goal - self.start))
        self.centre = (self.start + self.goal) / 2
        self.C = rotation_to_world(self.start, self.goal)
        self.max_tries = max_tries
        self.n_rejected = 0  # samples outside the domain bounds

    def heuristic(self, X: np.ndarray) -> np.ndarray:
        """f_hat(x) = ||x - start|| + ||goal - x|| (vectorised)."""
        X = np.atleast_2d(X)
        return np.linalg.norm(X - self.start, axis=1) + np.linalg.norm(self.goal - X, axis=1)

    def _ellipse_sample(self, rng, c_best: float) -> np.ndarray:
        r1 = c_best / 2
        ri = math.sqrt(max(c_best**2 - self.c_min**2, 0.0)) / 2
        L = np.full(self.d, ri)
        L[0] = r1
        return self.C @ (L * sample_unit_ball(rng, self.d)) + self.centre

    def sample(self, rng: np.random.Generator, c_best: float) -> np.ndarray:
        """Direct sampling of X_f intersected with the domain (uniform if c_best = inf)."""
        if not math.isfinite(c_best):
            return self.space.sample_uniform(rng)
        # if the ellipsoid is larger than the box, sampling the box is cheaper
        if informed_volume(c_best, self.c_min, self.d) >= self.space.volume:
            return self.sample_rejection(rng, c_best)
        for _ in range(self.max_tries):
            x = self._ellipse_sample(rng, c_best)
            if self.space.contains(x):
                return x
            self.n_rejected += 1
        return self.space.sample_uniform(rng)

    def sample_rejection(self, rng: np.random.Generator, c_best: float) -> np.ndarray:
        """Ablation: uniform in the box, rejected until inside X_f."""
        for _ in range(self.max_tries * 100):
            x = self.space.sample_uniform(rng)
            if self.heuristic(x)[0] <= c_best:
                return x
            self.n_rejected += 1
        return self.space.sample_uniform(rng)
