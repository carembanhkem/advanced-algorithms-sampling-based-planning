import numpy as np
import pytest

from sbp.core.collision import CollisionChecker, bisection_order
from sbp.core.space import EuclideanSpace


def random_checker(rng, d, m):
    space = EuclideanSpace(np.zeros(d), np.ones(d))
    lo = rng.uniform(0, 0.8, (m, d))
    hi = lo + rng.uniform(0.05, 0.2, (m, d))
    return CollisionChecker(space, lo, hi)


@pytest.mark.parametrize("d", [2, 3, 4])
def test_exact_matches_fine_sampling(d):
    rng = np.random.default_rng(d)
    cc = random_checker(rng, d, 15)
    fine = CollisionChecker(cc.space, cc.box_lo, cc.box_hi, mode="discrete", resolution=2e-4)
    disagree = 0
    for _ in range(2000):
        a, b = rng.random(d), rng.random(d)
        if not cc.state_valid(a):
            continue
        e, f = cc.motion_valid(a, b), fine.motion_valid(a, b)
        if e != f:
            # the only allowed disagreement: fine sampling missed a sliver thinner than 2e-4
            assert f and not e
            disagree += 1
    assert disagree <= 5


def test_thin_wall_missed_by_coarse_but_not_exact():
    space = EuclideanSpace(np.zeros(2), np.ones(2))
    lo, hi = np.array([[0.495, 0.0]]), np.array([[0.505, 1.0]])
    exact = CollisionChecker(space, lo, hi)
    coarse = CollisionChecker(space, lo, hi, mode="discrete", resolution=0.1)
    a, b = np.array([0.05, 0.5]), np.array([0.95, 0.5])   # samples at 0.05, 0.15, ..., skip the wall
    assert coarse.motion_valid(a, b)
    assert not exact.motion_valid(a, b)


def test_boundary_contact_is_free():
    space = EuclideanSpace(np.zeros(2), np.ones(2))
    cc = CollisionChecker(space, [[0.4, 0.4]], [[0.6, 0.6]])
    assert cc.motion_valid([0.1, 0.4], [0.9, 0.4])          # along an edge
    assert cc.motion_valid([0.3, 0.5], [0.5, 0.7])          # through a corner
    assert not cc.motion_valid([0.3, 0.45], [0.7, 0.45])    # through the interior
    assert not cc.state_valid([0.5, 0.5])
    assert cc.state_valid([0.4, 0.5])


def test_out_of_bounds_invalid():
    space = EuclideanSpace(np.zeros(2), np.ones(2))
    cc = CollisionChecker(space, np.empty((0, 2)), np.empty((0, 2)))
    assert not cc.state_valid([1.1, 0.5])
    assert not cc.motion_valid([0.5, 0.5], [1.2, 0.5])


def test_bisection_order_is_permutation():
    for n in [1, 2, 7, 16, 33]:
        o = bisection_order(n)
        assert sorted(o) == list(range(1, n + 1))
        assert o[0] == n


def test_counters():
    rng = np.random.default_rng(0)
    cc = random_checker(rng, 2, 5)
    cc.state_valid([0.1, 0.1]); cc.motion_valid([0.1, 0.1], [0.2, 0.2])
    assert cc.n_state == 1 and cc.n_motion == 1 and cc.time > 0
