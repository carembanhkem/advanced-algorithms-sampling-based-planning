import math

import numpy as np
import pytest
from scipy import stats

from sbp.core.space import EuclideanSpace
from sbp.sampling import informed
from sbp.sampling.informed import (InformedSampler, informed_volume, rotation_to_world,
                                   sample_unit_ball)


def test_rotation_maps_e1():
    rng = np.random.default_rng(0)
    for d in [2, 3, 4, 6]:
        s, g = rng.random(d), rng.random(d)
        C = rotation_to_world(s, g)
        assert np.allclose(C @ C.T, np.eye(d))
        assert abs(np.linalg.det(C) - 1) < 1e-9
        assert np.allclose(C[:, 0], (g - s) / np.linalg.norm(g - s))


def test_samples_inside_informed_set_and_uniform():
    rng = np.random.default_rng(1)
    for d in [2, 3, 4]:
        space = EuclideanSpace(-2 * np.ones(d), 2 * np.ones(d))
        s, g = np.zeros(d), np.ones(d) * 0.3
        smp = InformedSampler(space, s, g)
        c_best = 1.3 * smp.c_min
        X = np.array([smp.sample(rng, c_best) for _ in range(4000)])
        assert np.all(smp.heuristic(X) <= c_best + 1e-9)
        assert np.allclose(X.mean(axis=0), smp.centre, atol=0.03)
        # map back to the unit ball: radius^d must be U(0,1)
        r1 = c_best / 2; ri = math.sqrt(c_best**2 - smp.c_min**2) / 2
        L = np.full(d, ri); L[0] = r1
        B = ((X - smp.centre) @ smp.C) / L
        u = np.linalg.norm(B, axis=1) ** d
        assert stats.kstest(u, "uniform").pvalue > 0.01


def test_unit_ball_volume_fraction():
    rng = np.random.default_rng(2)
    X = sample_unit_ball(rng, 3, 20000)
    assert np.all(np.linalg.norm(X, axis=1) <= 1)
    # fraction inside the radius-1/2 ball should be 1/8
    assert abs((np.linalg.norm(X, axis=1) <= 0.5).mean() - 0.125) < 0.01


def test_informed_volume_formula_matches_monte_carlo():
    rng = np.random.default_rng(3)
    d, c_min, c_best = 3, 1.0, 1.3
    s, g = np.array([-0.5, 0, 0]), np.array([0.5, 0, 0])
    X = rng.uniform(-1, 1, (400_000, d))
    fhat = np.linalg.norm(X - s, axis=1) + np.linalg.norm(g - X, axis=1)
    mc = (fhat <= c_best).mean() * 8
    assert abs(mc - informed_volume(c_best, c_min, d)) / mc < 0.02


def test_infinite_cost_gives_uniform():
    rng = np.random.default_rng(4)
    space = EuclideanSpace(np.zeros(2), np.ones(2))
    smp = InformedSampler(space, np.array([0.1, 0.5]), np.array([0.9, 0.5]))
    x = smp.sample(rng, math.inf)
    assert space.contains(x)


@pytest.mark.parametrize("method, cost, seed, misses", [
    ("sample", 1.0, 0, 1),
    ("sample_rejection", 0.801, 3, 100),
])
def test_exhausted_informed_sampling_returns_no_sample(method, cost, seed, misses):
    space = EuclideanSpace(np.zeros(2), np.ones(2))
    smp = InformedSampler(space, [0.1, 0.0], [0.9, 0.0], max_tries=1)
    assert getattr(smp, method)(np.random.default_rng(seed), cost) is None
    assert smp.n_rejected == misses


def test_rejection_sampling_stops_at_the_deadline(monkeypatch):
    space = EuclideanSpace(np.zeros(2), np.ones(2))
    smp = InformedSampler(space, [0.1, 0.0], [0.9, 0.0])
    monkeypatch.setattr(space, "sample_uniform", lambda rng: np.array([0.5, 1.0]))
    monkeypatch.setattr(informed, "perf_counter", lambda: float(smp.n_rejected))
    assert smp.sample_rejection(np.random.default_rng(0), 1.0, deadline=1.0) is None
    assert smp.n_rejected == 1


def test_minimum_cost_rejection_sampling_draws_on_the_segment():
    space = EuclideanSpace(np.zeros(2), np.ones(2))
    smp = InformedSampler(space, [0.1, 0.0], [0.9, 0.0], max_tries=1)
    rng = np.random.default_rng(5)
    X = np.array([smp.sample_rejection(rng, smp.c_min) for _ in range(500)])
    np.testing.assert_array_equal(X[:, 1], 0.0)
    assert stats.kstest((X[:, 0] - 0.1) / 0.8, "uniform").pvalue > 0.01


def test_coincident_endpoints_allow_a_zero_cost_sample():
    space = EuclideanSpace(np.zeros(2), np.ones(2))
    point = np.array([0.3, 0.4])
    smp = InformedSampler(space, point, point)
    np.testing.assert_array_equal(smp.sample(np.random.default_rng(0), 0.0), point)
