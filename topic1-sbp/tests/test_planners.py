import json
import math
import sys

import numpy as np
import pytest

from sbp import PLANNERS, InformedRRTStar, RRTConnect, RRTStar
from sbp.baselines.visibility_graph import shortest_path_2d
from sbp.core.space import EuclideanSpace
from sbp.envs.problems import from_json, make_problem, to_json
from sbp.postprocess.shortcut import shortcut


def path_is_valid(pb, path, tol=1e-9):
    assert np.allclose(path[0], pb.start) and np.allclose(path[-1], pb.goal)
    return all(pb.cc.motion_valid(a, b) for a, b in zip(path[:-1], path[1:]))


@pytest.mark.parametrize("name", list(PLANNERS))
@pytest.mark.parametrize("cls", ["C0", "C1", "C3"])
def test_planners_return_valid_paths(name, cls):
    pb = make_problem(cls, 2, 0)
    r = PLANNERS[name](pb, seed=0, time_limit=1.0).solve()
    assert r.success
    assert path_is_valid(pb, r.path)
    assert abs(EuclideanSpace.path_length(r.path) - r.cost) < 1e-7
    assert r.cost >= pb.c_min - 1e-9


def test_tree_invariants_hold_during_rrt_star():
    pb = make_problem("C1", 2, 1)
    p = RRTStar(pb, seed=3, time_limit=60, max_iterations=1500, debug=True)
    p.solve()
    p.tree.check_invariants(cc=pb.cc)


def test_invariants_after_pruning():
    pb = make_problem("C1", 2, 2)
    p = InformedRRTStar(pb, seed=1, time_limit=60, max_iterations=1500, debug=True)
    r = p.solve()
    assert p.n_prunes >= 1
    p.tree.check_invariants(cc=pb.cc)
    assert np.all(p.sampler.heuristic(p.tree.X) <= p.best_cost * 1.06 + 1e-9)


def test_cost_is_monotone():
    pb = make_problem("C1", 3, 0)
    r = InformedRRTStar(pb, seed=0, time_limit=1.0).solve()
    costs = [c for *_, c in r.log]
    assert all(b <= a for a, b in zip(costs, costs[1:]))


def test_rrt_star_converges_to_visibility_optimum():
    pb = make_problem("C1", 2, 3)
    c_star, _ = shortest_path_2d(pb)
    r = InformedRRTStar(pb, seed=0, time_limit=3.0).solve()
    assert r.cost <= 1.02 * c_star
    assert r.cost >= c_star - 1e-6


def test_empty_space_optimum_is_straight_line():
    pb = make_problem("C0", 4, 0)
    r = RRTStar(pb, seed=0, time_limit=0.5).solve()
    assert abs(r.cost - pb.c_min) < 1e-9


def test_rrt_connect_stops_extending_at_the_deadline(monkeypatch):
    pb = make_problem("C0", 2, 0)
    p = RRTConnect(pb, seed=0, eta=0.01, time_limit=0.2)
    monkeypatch.setattr(p, "_elapsed", lambda: 0.1 * pb.cc.n_motion)
    r = p.solve()
    assert not r.success
    assert r.n_motion_checks == 2


def test_informed_rrt_star_keeps_the_solution_when_sampling_misses(monkeypatch):
    pb = make_problem("C0", 2, 0)
    p = InformedRRTStar(pb, max_iterations=3)
    monkeypatch.setattr(p.sampler, "sample", lambda rng, cost, *, deadline: None)
    r = p.solve()
    assert r.success
    np.testing.assert_array_equal(r.path, [pb.start, pb.goal])
    assert r.n_nodes == 1


def test_visibility_graph_known_case():
    import numpy as np
    from sbp.core.collision import CollisionChecker
    from sbp.planners.base import Problem
    space = EuclideanSpace(np.zeros(2), np.ones(2))
    cc = CollisionChecker(space, [[0.4, 0.0]], [[0.6, 0.6]])
    pb = Problem(space, cc, np.array([0.1, 0.1]), np.array([0.9, 0.1]))
    c, path = shortest_path_2d(pb)
    expected = 2 * math.hypot(0.3, 0.5) + 0.2
    assert abs(c - expected) < 1e-12
    assert len(path) == 4


def test_seed_reproducibility():
    pb = make_problem("C1", 2, 4)
    a = RRTStar(pb, seed=7, time_limit=60, max_iterations=800).solve()
    b = RRTStar(pb, seed=7, time_limit=60, max_iterations=800).solve()
    assert a.cost == b.cost and np.array_equal(a.path, b.path)


def test_completed_experiment_keeps_run_provenance(tmp_path, monkeypatch):
    from experiments import run

    out = tmp_path / "E1"
    out.mkdir()
    run_log = "".join(json.dumps({"id": job["id"]}) + "\n" for job in run.jobs_E1())
    env_log = '{"workers": 5}\n'
    (out / "runs.jsonl").write_text(run_log)
    (out / "env.json").write_text(env_log)

    def unexpected_worker_pool(*args, **kwargs):
        pytest.fail("A completed experiment must not start workers")

    monkeypatch.setattr(run, "RESULTS", tmp_path)
    monkeypatch.setattr(sys, "argv", ["run", "E1", "--workers", "8"])
    monkeypatch.setattr(run.mp, "get_context", unexpected_worker_pool)
    run.main()

    assert (out / "env.json").read_text() == env_log
    assert (out / "runs.jsonl").read_text() == run_log


def test_json_roundtrip():
    pb = make_problem("C2", 3, 5)
    q = from_json(to_json(pb))
    assert np.array_equal(q.cc.box_lo, pb.cc.box_lo) and q.name == pb.name


def test_shortcut_never_longer_and_valid():
    pb = make_problem("C1", 2, 6)
    r = PLANNERS["RRT"](pb, seed=0, time_limit=1.0).solve()
    s = shortcut(r.path, pb.cc)
    assert EuclideanSpace.path_length(s) <= r.cost + 1e-12
    assert path_is_valid(pb, s)


@pytest.mark.parametrize("cls", ["C1", "C2", "C3"])
@pytest.mark.parametrize("d", [2, 3, 4])
def test_generated_problems_are_well_formed(cls, d):
    pb = make_problem(cls, d, 0)
    assert pb.cc.state_valid(pb.start) and pb.cc.state_valid(pb.goal)
    assert not pb.cc.motion_valid(pb.start, pb.goal)      # never trivial
