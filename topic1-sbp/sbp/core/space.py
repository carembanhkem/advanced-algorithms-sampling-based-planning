"""Euclidean configuration space [lo, hi]^d (point robot)."""
from __future__ import annotations

import math

import numpy as np


def unit_ball_volume(d: int) -> float:
    """zeta_d = pi^(d/2) / Gamma(d/2 + 1)."""
    return math.pi ** (d / 2) / math.gamma(d / 2 + 1)


class EuclideanSpace:
    def __init__(self, lo, hi):
        self.lo = np.asarray(lo, dtype=float)
        self.hi = np.asarray(hi, dtype=float)
        if self.lo.shape != self.hi.shape or np.any(self.hi <= self.lo):
            raise ValueError("invalid bounds")
        self.d = self.lo.size
        self.volume = float(np.prod(self.hi - self.lo))

    def sample_uniform(self, rng: np.random.Generator, n: int | None = None) -> np.ndarray:
        shape = (self.d,) if n is None else (n, self.d)
        return self.lo + (self.hi - self.lo) * rng.random(shape)

    def contains(self, x) -> bool:
        x = np.asarray(x)
        return bool(np.all(x >= self.lo) and np.all(x <= self.hi))

    @staticmethod
    def distance(a, b) -> float:
        return float(np.linalg.norm(np.asarray(b) - np.asarray(a)))

    @staticmethod
    def steer(x_from: np.ndarray, x_to: np.ndarray, eta: float) -> np.ndarray:
        """Move from x_from towards x_to by at most eta."""
        delta = x_to - x_from
        dist = float(np.sqrt(delta @ delta))
        if dist <= eta:
            return x_to.copy()
        return x_from + delta * (eta / dist)

    @staticmethod
    def path_length(path: np.ndarray) -> float:
        path = np.asarray(path)
        if len(path) < 2:
            return 0.0
        return float(np.linalg.norm(np.diff(path, axis=0), axis=1).sum())
