import numpy as np
import pytest

from sbp.nn.kdtree import BruteNN, DynamicKDTree


@pytest.mark.parametrize("d", [2, 3, 4, 5, 7])
def test_queries_match_brute_force(d):
    rng = np.random.default_rng(d)
    kd, br = DynamicKDTree(d), BruteNN(d)
    for i in range(1500):
        x = rng.random(d)
        if i % 50 == 0 and i > 0:
            x = kd.points[rng.integers(kd.n)].copy()   # duplicates
        assert kd.insert(x) == br.insert(x)
        if i % 97 == 0 or i > 1400:
            q = rng.random(d)
            i1, d1 = kd.nearest(q); i2, d2 = br.nearest(q)
            assert abs(d1 - d2) < 1e-12
            r = 0.3
            a, da = kd.radius(q, r); b, db = br.radius(q, r)
            assert set(a.tolist()) == set(b.tolist())
            k = 7
            a, da = kd.knn(q, k); b, db = br.knn(q, k)
            assert np.allclose(da, db)


def test_bulk_build_matches():
    rng = np.random.default_rng(1)
    P = rng.random((3000, 3))
    kd, br = DynamicKDTree.from_points(P), BruteNN.from_points(P)
    for _ in range(100):
        q = rng.random(3)
        assert abs(kd.nearest(q)[1] - br.nearest(q)[1]) < 1e-12
        assert set(kd.radius(q, 0.1)[0].tolist()) == set(br.radius(q, 0.1)[0].tolist())
    kd.insert(rng.random(3))   # still dynamic after bulk build
    assert kd.n == 3001


def test_block_sizes_logarithmic():
    kd = DynamicKDTree(2)
    rng = np.random.default_rng(0)
    for _ in range(10_000):
        kd.insert(rng.random(2))
    assert len(kd.blocks) <= np.log2(10_000 / kd.buffer_size) + 2


@pytest.mark.parametrize("cls", [DynamicKDTree, BruteNN])
def test_edge_cases(cls):
    s = cls(2)
    with pytest.raises(ValueError):
        s.nearest(np.zeros(2))                      # empty structure
    assert len(s.radius(np.zeros(2), 1.0)[0]) == 0
    assert len(s.knn(np.zeros(2), 3)[0]) == 0
    rng = np.random.default_rng(3)
    P = rng.random((200, 2))                        # > buffer_size: several blocks
    for p in P:
        s.insert(p)
    q = np.array([0.5, 0.5])
    assert len(s.knn(q, 0)[0]) == 0                 # k = 0
    idx, dist = s.knn(q, 500)                       # k > n returns all n, sorted
    assert len(idx) == 200 and np.all(np.diff(dist) >= 0)
    i, d = s.nearest(P[17])                         # query on a stored point
    assert d == 0.0 and np.allclose(s.points[i], P[17])
    assert len(s.radius(q, 0.0)[0]) == 0            # r = 0 away from every point
