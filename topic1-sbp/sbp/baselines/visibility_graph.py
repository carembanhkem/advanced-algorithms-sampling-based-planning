"""Exact shortest path for a point robot among axis-aligned boxes in 2D.

In the plane an optimal path bends only at obstacle vertices, so Dijkstra on the
visibility graph {start, goal, box corners} gives the optimum c*. Boxes are open,
so paths may touch corners and run along edges, exactly as our collision checker
allows. Complexity: O(V^2 m) visibility tests + O(V^2 log V) Dijkstra.
"""
from __future__ import annotations

import heapq

import numpy as np

from ..planners.base import Problem


def shortest_path_2d(pb: Problem):
    if pb.d != 2:
        raise ValueError("visibility graph is exact only in 2D")
    cc = pb.cc
    nodes = [pb.start, pb.goal]
    for lo, hi in zip(cc.box_lo, cc.box_hi):
        for x in (lo[0], hi[0]):
            for y in (lo[1], hi[1]):
                p = np.array([x, y])
                if cc._state_free(p):
                    nodes.append(p)
    P = np.array(nodes)
    n = len(P)
    adj = [[] for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if cc._in_bounds(P[j]) and not cc._segment_hits_any_box(P[i], P[j]):
                w = float(np.linalg.norm(P[i] - P[j]))
                adj[i].append((j, w)); adj[j].append((i, w))
    dist = np.full(n, np.inf); dist[0] = 0.0
    prev = np.full(n, -1)
    pq = [(0.0, 0)]
    while pq:
        dcur, u = heapq.heappop(pq)
        if dcur > dist[u]:
            continue
        if u == 1:
            break
        for v, w in adj[u]:
            if dcur + w < dist[v]:
                dist[v] = dcur + w; prev[v] = u
                heapq.heappush(pq, (dist[v], v))
    if not np.isfinite(dist[1]):
        return np.inf, None
    path = [1]
    while path[-1] != 0:
        path.append(int(prev[path[-1]]))
    return float(dist[1]), P[path[::-1]]
