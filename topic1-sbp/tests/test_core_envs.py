"""Core space, collision checker, search tree, problem generators and the 2D optimum."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pytest

from sbp import InformedRRTStar
from sbp.baselines.visibility_graph import shortest_path_2d
from sbp.core.collision import CollisionChecker
from sbp.core.space import EuclideanSpace
from sbp.core.tree import Tree
from sbp.envs import problems
from sbp.envs.problems import make_problem


# ---------------------------------------------------------------- space
def test_steer_never_overshoots():
    rng = np.random.default_rng(0)
    for d in (2, 3, 4):
        for _ in range(200):
            a, b = rng.random(d), rng.random(d)
            eta = rng.uniform(0.01, 1.0)
            x = EuclideanSpace.steer(a, b, eta)
            dist = np.linalg.norm(b - a)
            assert np.linalg.norm(x - a) <= eta + 1e-12
            if dist <= eta:
                assert np.allclose(x, b)            # reaches the target when close
            else:                                   # otherwise exactly eta along a->b
                assert abs(np.linalg.norm(x - a) - eta) < 1e-12
                assert abs(np.linalg.norm(x - a) + np.linalg.norm(b - x) - dist) < 1e-12


def test_path_length():
    P = np.array([[0, 0], [3, 4], [3, 0]], float)
    assert EuclideanSpace.path_length(P) == pytest.approx(9.0)
    assert EuclideanSpace.path_length(P[:1]) == 0.0


# ---------------------------------------------------------------- collision
def _box_world():
    space = EuclideanSpace(np.zeros(2), np.ones(2))
    # one box, and one wall 0.001 thick
    return space, CollisionChecker(space, [[0.4, 0.4], [0.7, 0.0]], [[0.6, 0.6], [0.701, 0.3]])


def test_degenerate_segment():
    _, cc = _box_world()
    assert not cc.motion_valid([0.5, 0.5], [0.5, 0.5])     # a point inside the box
    assert cc.motion_valid([0.2, 0.2], [0.2, 0.2])         # a point in free space


def test_touching_is_allowed():
    _, cc = _box_world()
    assert cc.state_valid([0.4, 0.4])                      # box corner
    assert cc.motion_valid([0.3, 0.4], [0.5, 0.4])         # along the bottom edge
    assert cc.motion_valid([0.3, 0.3], [0.5, 0.5]) is False  # through the interior


def test_exact_catches_thin_wall_discrete_misses_it():
    space, exact = _box_world()
    coarse = CollisionChecker(space, exact.box_lo, exact.box_hi, mode="discrete", resolution=0.05)
    a, b = np.array([0.66, 0.1]), np.array([0.76, 0.1])    # crosses the 0.001 wall
    assert not exact.motion_valid(a, b)
    assert coarse.motion_valid(a, b)                       # samples step over the wall


# ---------------------------------------------------------------- tree
def _random_tree(n=300, d=3, seed=0):
    rng = np.random.default_rng(seed)
    t = Tree(rng.random(d))
    for _ in range(n - 1):
        x = rng.random(d)
        p, dist = t.nearest(x)
        t.add(x, p, t.cost[p] + dist)
    return t, rng


def test_tree_costs_and_paths():
    t, _ = _random_tree()
    t.check_invariants()
    for i in (1, 50, t.n - 1):
        assert EuclideanSpace.path_length(t.path_to(i)) == pytest.approx(t.cost[i])


def test_rewire_updates_subtree():
    t, rng = _random_tree()
    for v in rng.choice(np.arange(1, t.n), 20, replace=False):
        v = int(v)
        t.rewire(v, 0, float(np.linalg.norm(t.point(v) - t.point(0))))   # root is never below v
        t.check_invariants()


def test_prune_keeps_only_kept_ancestors():
    t, rng = _random_tree()
    keep = rng.random(t.n) < 0.7
    keep[0] = True
    old_X, old_parent, old_n = t.X.copy(), t.parent[: t.n].copy(), t.n
    new_idx = t.prune(keep)
    t.check_invariants()
    for i in range(old_n):                      # kept <=> itself and all ancestors kept
        j, ok = i, True
        while j >= 0:
            ok &= bool(keep[j]); j = int(old_parent[j])
        assert (new_idx[i] >= 0) == ok
        if ok:
            assert np.allclose(t.point(int(new_idx[i])), old_X[i])
    assert t.nearest(t.point(t.n - 1))[1] == 0.0    # neighbour structure rebuilt


# ---------------------------------------------------------------- problems
@pytest.mark.parametrize("cls", ["C1", "C2", "C3"])
@pytest.mark.parametrize("d", [2, 3, 4])
def test_generators(cls, d):
    pb = make_problem(cls, d, 100)
    assert pb.cc.state_valid(pb.start) and pb.cc.state_valid(pb.goal)
    assert not pb.cc.motion_valid(pb.start, pb.goal)        # never trivially solvable
    assert 0.0 < pb.free_volume < 1.0
    again = make_problem(cls, d, 100)                        # reproducible from the seed
    assert np.array_equal(pb.cc.box_lo, again.cc.box_lo) and np.array_equal(pb.cc.box_hi, again.cc.box_hi)


def test_different_seeds_differ():
    a, b = make_problem("C1", 2, 100), make_problem("C1", 2, 101)
    assert a.cc.box_lo.shape != b.cc.box_lo.shape or not np.array_equal(a.cc.box_lo, b.cc.box_lo)


def test_json_round_trip(tmp_path):
    pb = make_problem("C3", 3, 105)
    problems.save(pb, tmp_path / "pb.json")
    back = problems.load(tmp_path / "pb.json")
    assert back.name == pb.name and back.free_volume == pb.free_volume
    for attr in ("start", "goal"):
        assert np.array_equal(getattr(back, attr), getattr(pb, attr))
    assert np.array_equal(back.cc.box_lo, pb.cc.box_lo) and np.array_equal(back.cc.box_hi, pb.cc.box_hi)
    assert back.meta == pb.meta


# ---------------------------------------------------------------- 2D optimum
def test_visibility_graph_empty_space_is_straight_line():
    cost, path = shortest_path_2d(make_problem("C0", 2, 0))
    assert cost == pytest.approx(0.8) and len(path) == 2


@pytest.mark.parametrize("cls", ["C1", "C2", "C3"])
def test_visibility_graph_is_feasible_and_a_lower_bound(cls):
    pb = make_problem(cls, 2, 100)
    cost, path = shortest_path_2d(pb)
    assert np.isfinite(cost) and cost > 0.8               # obstacles block the line
    assert np.allclose(path[0], pb.start) and np.allclose(path[-1], pb.goal)
    for a, b in zip(path[:-1], path[1:]):
        assert pb.cc.motion_valid(a, b)
    assert cost == pytest.approx(EuclideanSpace.path_length(path))
    res = InformedRRTStar(pb, seed=0, time_limit=1.0).solve()
    if res.success:
        assert cost <= res.cost + 1e-9                      # c* is a lower bound
