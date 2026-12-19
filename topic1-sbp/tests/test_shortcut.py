import numpy as np
import pytest

from sbp.core.collision import CollisionChecker
from sbp.core.space import EuclideanSpace
from sbp.postprocess.shortcut import shortcut


@pytest.mark.parametrize("with_obstacle, kept", [
    (False, [0, 4]),
    (True, [0, 2, 4]),
])
def test_shortcut_takes_farthest_visible_waypoints(with_obstacle, kept):
    space = EuclideanSpace(np.zeros(2), np.ones(2))
    lo, hi = ([[0.4, 0.2]], [[0.6, 0.65]]) if with_obstacle else ([], [])
    cc = CollisionChecker(space, lo, hi)
    path = np.array([[0.1, 0.4], [0.2, 0.7], [0.5, 0.9], [0.8, 0.7], [0.9, 0.4]])
    assert all(cc.motion_valid(a, b) for a, b in zip(path[:-1], path[1:]))
    assert cc.motion_valid(path[0], path[-1]) == (not with_obstacle)

    shortened = shortcut(path, cc)

    np.testing.assert_array_equal(shortened, path[kept])
    assert EuclideanSpace.path_length(shortened) < EuclideanSpace.path_length(path)
    assert all(cc.motion_valid(a, b) for a, b in zip(shortened[:-1], shortened[1:]))
