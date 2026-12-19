"""Our own kd-tree for nearest-neighbour queries.

StaticKDTree   balanced tree built by median splits (axis = widest spread),
               leaf buckets searched with vectorised NumPy.
DynamicKDTree  supports insertions with the logarithmic method (Bentley & Saxe):
               points live in static trees of sizes B*2^k plus a small buffer.
               Insert: amortised O(log^2 n) build work (O(log n) per level);
               query: O(log n) trees, each O(log n) expected in low d.

All query results are *global* point indices (the order of insertion).
"""
from __future__ import annotations

import heapq

import numpy as np


class StaticKDTree:
    def __init__(self, points: np.ndarray, ids: np.ndarray, leaf_size: int = 16):
        self.pts = np.ascontiguousarray(points, dtype=float)
        self.ids = np.asarray(ids, dtype=np.int64)
        self.n, self.d = self.pts.shape
        self.leaf_size = leaf_size
        # node arrays (grown in Python lists, then frozen)
        dim, val, left, right, start, end = [], [], [], [], [], []
        perm = np.arange(self.n)

        def new_node():
            dim.append(-1); val.append(0.0); left.append(-1); right.append(-1)
            start.append(0); end.append(0)
            return len(dim) - 1

        root = new_node()
        stack = [(root, 0, self.n)]
        while stack:
            node, s, e = stack.pop()
            start[node], end[node] = s, e
            if e - s <= leaf_size:
                continue
            sub = self.pts[perm[s:e]]
            axis = int(np.argmax(sub.max(axis=0) - sub.min(axis=0)))
            mid = (e - s) // 2
            order = np.argpartition(sub[:, axis], mid)
            perm[s:e] = perm[s:e][order]
            split = float(self.pts[perm[s + mid], axis])
            dim[node], val[node] = axis, split
            l, r = new_node(), new_node()
            left[node], right[node] = l, r
            stack.append((l, s, s + mid))
            stack.append((r, s + mid, e))
        self.perm = perm
        self.pts = self.pts[perm]          # store points in leaf order for locality
        self.ids = self.ids[perm]
        self.dim = dim
        self.val = val
        self.left = left
        self.right = right
        self.start = start
        self.end = end

    # -------------------------------------------------------------- nearest
    def nearest(self, q: np.ndarray, best_d2: float = np.inf, best_id: int = -1):
        """Return (squared distance, id) of the nearest point, improving on best."""
        stack = [(0, 0.0)]
        dim, val, left, right = self.dim, self.val, self.left, self.right
        while stack:
            node, lb = stack.pop()
            if lb >= best_d2:
                continue
            a = dim[node]
            if a < 0:
                s, e = self.start[node], self.end[node]
                diff = self.pts[s:e] - q
                d2 = np.einsum("ij,ij->i", diff, diff)
                j = int(np.argmin(d2))
                if d2[j] < best_d2:
                    best_d2, best_id = float(d2[j]), int(self.ids[s + j])
                continue
            delta = q[a] - val[node]
            near, far = (left[node], right[node]) if delta < 0 else (right[node], left[node])
            far_lb = max(lb, delta * delta)
            if far_lb < best_d2:
                stack.append((far, far_lb))
            stack.append((near, lb))
        return best_d2, best_id

    # -------------------------------------------------------------- radius
    def radius(self, q: np.ndarray, r2: float, out_ids: list, out_d2: list):
        stack = [(0, 0.0)]
        dim, val, left, right = self.dim, self.val, self.left, self.right
        while stack:
            node, lb = stack.pop()
            if lb > r2:
                continue
            a = dim[node]
            if a < 0:
                s, e = self.start[node], self.end[node]
                diff = self.pts[s:e] - q
                d2 = np.einsum("ij,ij->i", diff, diff)
                mask = d2 <= r2
                if mask.any():
                    out_ids.extend(self.ids[s:e][mask].tolist())
                    out_d2.extend(d2[mask].tolist())
                continue
            delta = q[a] - val[node]
            near, far = (left[node], right[node]) if delta < 0 else (right[node], left[node])
            far_lb = max(lb, delta * delta)
            if far_lb <= r2:
                stack.append((far, far_lb))
            stack.append((near, lb))

    # -------------------------------------------------------------- k nearest
    def knn(self, q: np.ndarray, k: int, heap: list):
        """heap: max-heap of (-d2, id) with at most k entries (shared across trees)."""
        stack = [(0, 0.0)]
        dim, val, left, right = self.dim, self.val, self.left, self.right
        while stack:
            node, lb = stack.pop()
            worst = -heap[0][0] if len(heap) == k else np.inf
            if lb >= worst:
                continue
            a = dim[node]
            if a < 0:
                s, e = self.start[node], self.end[node]
                diff = self.pts[s:e] - q
                d2 = np.einsum("ij,ij->i", diff, diff)
                for j in np.argsort(d2)[:k]:
                    item = (-float(d2[j]), int(self.ids[s + j]))
                    if len(heap) < k:
                        heapq.heappush(heap, item)
                    elif item[0] > heap[0][0]:
                        heapq.heapreplace(heap, item)
                    else:
                        break
                continue
            delta = q[a] - val[node]
            near, far = (left[node], right[node]) if delta < 0 else (right[node], left[node])
            stack.append((far, max(lb, delta * delta)))
            stack.append((near, lb))


class DynamicKDTree:
    """Insert-only kd-tree via the logarithmic method."""

    def __init__(self, d: int, leaf_size: int = 16, buffer_size: int = 64):
        self.d = d
        self.leaf_size = leaf_size
        self.buffer_size = buffer_size
        self._pts = np.empty((1024, d))
        self.n = 0
        self.blocks: list[StaticKDTree] = []
        self.buf_start = 0  # points [buf_start, n) are in the buffer

    @classmethod
    def from_points(cls, points: np.ndarray, **kw) -> "DynamicKDTree":
        """Bulk build: one balanced static tree over all points, O(n log n)."""
        points = np.asarray(points, dtype=float)
        t = cls(points.shape[1], **kw)
        n = len(points)
        t._pts = np.empty((max(1024, 2 * n), t.d))
        t._pts[:n] = points
        t.n = n
        if n >= t.buffer_size:
            ids = np.arange(n)
            t.blocks = [StaticKDTree(points, ids, t.leaf_size)]
            t.buf_start = n
        return t

    @property
    def points(self) -> np.ndarray:
        return self._pts[: self.n]

    def insert(self, x: np.ndarray) -> int:
        if self.n == len(self._pts):
            grown = np.empty((2 * len(self._pts), self.d))
            grown[: self.n] = self._pts[: self.n]
            self._pts = grown
        self._pts[self.n] = x
        self.n += 1
        if self.n - self.buf_start >= self.buffer_size:
            ids = np.arange(self.buf_start, self.n)
            self.blocks.append(StaticKDTree(self._pts[ids], ids, self.leaf_size))
            self.buf_start = self.n
            while len(self.blocks) >= 2 and self.blocks[-1].n >= self.blocks[-2].n:
                b2, b1 = self.blocks.pop(), self.blocks.pop()
                ids = np.concatenate([b1.ids, b2.ids])
                self.blocks.append(StaticKDTree(self._pts[ids], ids, self.leaf_size))
        return self.n - 1

    def _buffer(self):
        return self._pts[self.buf_start: self.n]

    def nearest(self, q: np.ndarray) -> tuple[int, float]:
        """Return (index, distance) of the nearest stored point."""
        if self.n == 0:
            raise ValueError("empty tree")
        best_d2, best_id = np.inf, -1
        buf = self._buffer()
        if len(buf):
            diff = buf - q
            d2 = np.einsum("ij,ij->i", diff, diff)
            j = int(np.argmin(d2))
            best_d2, best_id = float(d2[j]), self.buf_start + j
        for b in reversed(self.blocks):  # small blocks first
            best_d2, best_id = b.nearest(q, best_d2, best_id)
        return best_id, float(np.sqrt(best_d2))

    def radius(self, q: np.ndarray, r: float) -> tuple[np.ndarray, np.ndarray]:
        """Return (indices, distances) of all points within distance r."""
        r2 = r * r
        ids: list = []
        d2s: list = []
        buf = self._buffer()
        if len(buf):
            diff = buf - q
            d2 = np.einsum("ij,ij->i", diff, diff)
            mask = d2 <= r2
            ids.extend((np.nonzero(mask)[0] + self.buf_start).tolist())
            d2s.extend(d2[mask].tolist())
        for b in self.blocks:
            b.radius(q, r2, ids, d2s)
        return np.asarray(ids, dtype=np.int64), np.sqrt(np.asarray(d2s, dtype=float))

    def knn(self, q: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray]:
        """Return (indices, distances) of the k nearest points, sorted by distance."""
        k = min(k, self.n)
        if k <= 0:
            return np.empty(0, dtype=np.int64), np.empty(0)
        heap: list = []
        buf = self._buffer()
        if len(buf):
            diff = buf - q
            d2 = np.einsum("ij,ij->i", diff, diff)
            for j in np.argsort(d2)[:k]:
                heapq.heappush(heap, (-float(d2[j]), int(self.buf_start + j)))
        for b in reversed(self.blocks):
            b.knn(q, k, heap)
        heap.sort(reverse=True)
        return (np.array([i for _, i in heap], dtype=np.int64),
                np.sqrt(np.array([-v for v, _ in heap], dtype=float)))


class BruteNN:
    """Reference / ablation: linear scan with the same interface."""

    def __init__(self, d: int, **_):
        self.d = d
        self._pts = np.empty((1024, d))
        self.n = 0

    @classmethod
    def from_points(cls, points: np.ndarray, **kw) -> "BruteNN":
        t = cls(points.shape[1])
        for p in points:
            t.insert(p)
        return t

    @property
    def points(self):
        return self._pts[: self.n]

    def insert(self, x):
        if self.n == len(self._pts):
            grown = np.empty((2 * len(self._pts), self.d))
            grown[: self.n] = self._pts[: self.n]
            self._pts = grown
        self._pts[self.n] = x
        self.n += 1
        return self.n - 1

    def _d2(self, q):
        diff = self._pts[: self.n] - q
        return np.einsum("ij,ij->i", diff, diff)

    def nearest(self, q):
        if self.n == 0:
            raise ValueError("empty tree")
        d2 = self._d2(q)
        j = int(np.argmin(d2))
        return j, float(np.sqrt(d2[j]))

    def radius(self, q, r):
        d2 = self._d2(q)
        idx = np.nonzero(d2 <= r * r)[0]
        return idx.astype(np.int64), np.sqrt(d2[idx])

    def knn(self, q, k):
        k = min(k, self.n)
        if k <= 0:
            return np.empty(0, dtype=np.int64), np.empty(0)
        d2 = self._d2(q)
        idx = np.argpartition(d2, k - 1)[:k] if k < self.n else np.arange(self.n)
        idx = idx[np.argsort(d2[idx])]
        return idx.astype(np.int64), np.sqrt(d2[idx])
