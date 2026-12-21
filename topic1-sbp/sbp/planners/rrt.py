"""RRT (LaValle 1998) and RRT-Connect (Kuffner & LaValle 2000).

Both stop at the first solution (as OMPL's implementations do): they are
probabilistically complete but not asymptotically optimal, so further
iterations would not improve the returned path.
"""
from __future__ import annotations

import numpy as np

from ..core.space import EuclideanSpace
from ..core.tree import Tree
from .base import Planner

REACHED, ADVANCED, TRAPPED = 0, 1, 2


class RRT(Planner):
    name = "RRT"

    def n_nodes(self):
        return self.tree.n

    def _run(self):
        pb, cc = self.pb, self.pb.cc
        self.tree = T = Tree(pb.start)
        goal = pb.goal
        while not self._done():
            self.iterations += 1
            x_rand = goal if self.rng.random() < self.goal_bias else pb.space.sample_uniform(self.rng)
            i_near, _ = T.nearest(x_rand)
            x_near = T.point(i_near)
            x_new = EuclideanSpace.steer(x_near, x_rand, self.eta)
            if not cc.motion_valid(x_near, x_new):
                continue
            i_new = T.add(x_new, i_near, T.cost[i_near] + float(np.linalg.norm(x_new - x_near)))
            dg = float(np.linalg.norm(goal - x_new))
            if dg <= self.eta and (dg == 0.0 or cc.motion_valid(x_new, goal)):
                path = T.path_to(i_new)
                if dg > 0:
                    path = np.vstack([path, goal])
                self._record(T.cost[i_new] + dg, path, T.n)
                return


class RRTConnect(Planner):
    name = "RRT-Connect"

    def n_nodes(self):
        return self.ta.n + self.tb.n

    def _extend(self, T: Tree, q: np.ndarray):
        i_near, _ = T.nearest(q)
        x_near = T.point(i_near)
        x_new = EuclideanSpace.steer(x_near, q, self.eta)
        if not self.pb.cc.motion_valid(x_near, x_new):
            return TRAPPED, -1
        i_new = T.add(x_new, i_near, T.cost[i_near] + float(np.linalg.norm(x_new - x_near)))
        return (REACHED if np.array_equal(x_new, q) else ADVANCED), i_new

    def _connect(self, T: Tree, q: np.ndarray):
        while self._elapsed() < self.time_limit:
            s, i = self._extend(T, q)
            if s != ADVANCED:
                return s, i
        return TRAPPED, -1

    def _run(self):
        pb = self.pb
        self.ta, self.tb = Tree(pb.start), Tree(pb.goal)
        ta, tb = self.ta, self.tb
        a_is_start = True
        while not self._done():
            self.iterations += 1
            q = pb.space.sample_uniform(self.rng)
            s, i_new = self._extend(ta, q)
            if s != TRAPPED:
                x_new = ta.point(i_new)
                s2, j = self._connect(tb, x_new)
                if s2 == REACHED:
                    # node j of tb equals x_new: join the halves, dropping the duplicate
                    t_start, i_s, t_goal, i_g = (ta, i_new, tb, j) if a_is_start else (tb, j, ta, i_new)
                    path = np.vstack([t_start.path_to(i_s), t_goal.path_to(i_g)[::-1][1:]])
                    self._record(EuclideanSpace.path_length(path), path, ta.n + tb.n)
                    return
            ta, tb = tb, ta
            a_is_start = not a_is_start
