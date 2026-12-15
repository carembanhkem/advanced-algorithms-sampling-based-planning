"""Search tree for the RRT family: arrays + kd-tree + child lists.

Invariants (checked by `check_invariants`, used in tests and debug mode):
  I1  parent pointers form a tree rooted at index 0 (no cycles, all reach root)
  I2  every edge was validated by the collision checker (enforced by planners;
      re-checked here if a checker is passed)
  I3  cost[v] == cost[parent[v]] + ||X[v] - X[parent[v]]||
"""
from __future__ import annotations

import numpy as np

from ..nn.kdtree import DynamicKDTree


class Tree:
    def __init__(self, root: np.ndarray, nn_cls=DynamicKDTree):
        self.d = len(root)
        self.nn_cls = nn_cls
        self.nn = nn_cls(self.d)
        cap = 1024
        self.parent = np.full(cap, -1, dtype=np.int64)
        self.cost = np.zeros(cap)
        self.children: list[list[int]] = []
        self.n = 0
        self.add(np.asarray(root, dtype=float), -1, 0.0)

    # --------------------------------------------------------------- storage
    @property
    def X(self) -> np.ndarray:
        return self.nn.points

    def _grow(self):
        cap = 2 * len(self.parent)
        p = np.full(cap, -1, dtype=np.int64); p[: self.n] = self.parent[: self.n]
        c = np.zeros(cap); c[: self.n] = self.cost[: self.n]
        self.parent, self.cost = p, c

    def add(self, x: np.ndarray, parent: int, cost: float) -> int:
        if self.n == len(self.parent):
            self._grow()
        i = self.nn.insert(x)
        assert i == self.n
        self.parent[i] = parent
        self.cost[i] = cost
        self.children.append([])
        if parent >= 0:
            self.children[parent].append(i)
        self.n += 1
        return i

    # --------------------------------------------------------------- queries
    def nearest(self, q: np.ndarray) -> tuple[int, float]:
        return self.nn.nearest(q)

    def near(self, q: np.ndarray, r: float):
        return self.nn.radius(q, r)

    def knear(self, q: np.ndarray, k: int):
        return self.nn.knn(q, k)

    def point(self, i: int) -> np.ndarray:
        return self.nn.points[i]

    def path_to(self, i: int) -> np.ndarray:
        idx = []
        while i >= 0:
            idx.append(i)
            i = int(self.parent[i])
        return self.X[idx[::-1]].copy()

    # --------------------------------------------------------------- rewiring
    def rewire(self, v: int, new_parent: int, new_cost: float) -> int:
        """Make new_parent the parent of v and push the cost change to v's subtree.
        Returns the number of nodes whose cost changed."""
        old = int(self.parent[v])
        if old >= 0:
            self.children[old].remove(v)
        self.parent[v] = new_parent
        self.children[new_parent].append(v)
        delta = new_cost - self.cost[v]
        self.cost[v] = new_cost
        stack = list(self.children[v])
        count = 1
        while stack:
            u = stack.pop()
            self.cost[u] += delta
            count += 1
            stack.extend(self.children[u])
        return count

    # --------------------------------------------------------------- pruning
    def prune(self, keep: np.ndarray) -> np.ndarray:
        """Keep nodes with keep[i] whose ancestors are all kept; rebuild compactly.
        Returns old->new index map (-1 for removed)."""
        n = self.n
        new_idx = np.full(n, -1, dtype=np.int64)
        order = [0]
        new_idx[0] = 0
        head = 0
        while head < len(order):
            u = order[head]; head += 1
            for c in self.children[u]:
                if keep[c]:
                    new_idx[c] = len(order)
                    order.append(c)
        order = np.asarray(order)
        X = self.X[order].copy()
        par = self.parent[order]
        cost = self.cost[order].copy()
        self.nn = self.nn_cls.from_points(X) if hasattr(self.nn_cls, "from_points") else None
        m = len(order)
        cap = max(1024, 2 * m)
        self.parent = np.full(cap, -1, dtype=np.int64)
        self.cost = np.zeros(cap)
        self.parent[:m] = np.where(par >= 0, new_idx[np.maximum(par, 0)], -1)
        self.parent[0] = -1
        self.cost[:m] = cost
        self.children = [[] for _ in range(m)]
        for i in range(1, m):
            self.children[int(self.parent[i])].append(i)
        self.n = m
        return new_idx

    # --------------------------------------------------------------- checks
    def check_invariants(self, cc=None, tol: float = 1e-9):
        n = self.n
        X = self.X
        assert self.parent[0] == -1 and abs(self.cost[0]) < tol
        for v in range(1, n):
            p = int(self.parent[v])
            assert 0 <= p < n, f"bad parent of {v}"
            assert v in self.children[p], f"child list of {p} misses {v}"
            expect = self.cost[p] + np.linalg.norm(X[v] - X[p])
            assert abs(self.cost[v] - expect) < 1e-7, f"I3 broken at {v}"
            if cc is not None:
                assert cc.motion_valid(X[p], X[v]), f"I2 broken at {v}"
        # I1: every node reaches the root without cycles
        depth = np.full(n, -1)
        depth[0] = 0
        stack = [0]
        while stack:
            u = stack.pop()
            for c in self.children[u]:
                assert depth[c] == -1, "cycle or duplicate child"
                depth[c] = depth[u] + 1
                stack.append(c)
        assert np.all(depth >= 0), "unreachable node"
