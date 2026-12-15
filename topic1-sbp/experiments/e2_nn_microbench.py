"""E2b: nearest-neighbour data structures in isolation (no planner around them).

For n uniform points in [0,1]^d (built incrementally, as in RRT), time 2000 queries
of each kind: nearest, and radius with the RRT* radius r_n (gamma = 1.1 gamma*,
free space). Shows O(log n)-like growth of the kd-tree against O(n) brute force,
and where they cross in our Python/NumPy implementation.
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from sbp.nn.kdtree import BruteNN, DynamicKDTree  # noqa: E402
from sbp.planners.rrt_star import gamma_star  # noqa: E402

NS = [1_000, 4_000, 16_000, 64_000, 256_000, 1_000_000]
Q = 2000


def main():
    rows = []
    for d in [2, 3, 4]:
        rng = np.random.default_rng(d)
        P = rng.random((max(NS), d))
        Qs = rng.random((Q, d))
        for n in NS:
            r = 1.1 * gamma_star(d, 1.0) * (math.log(n) / n) ** (1 / d)
            for name, cls in [("kdtree", DynamicKDTree), ("brute", BruteNN)]:
                t0 = time.perf_counter()
                s = cls(d)
                for p in P[:n]:
                    s.insert(p)
                t_build = time.perf_counter() - t0
                t0 = time.perf_counter()
                for q in Qs:
                    s.nearest(q)
                t_nn = (time.perf_counter() - t0) / Q
                t0 = time.perf_counter()
                k = 0
                for q in Qs:
                    k += len(s.radius(q, r)[0])
                t_rad = (time.perf_counter() - t0) / Q
                rows.append(dict(d=d, n=n, nn=name, insert_us=1e6 * t_build / n, nearest_us=1e6 * t_nn,
                                 radius_us=1e6 * t_rad, mean_k=k / Q))
                print(rows[-1], flush=True)
    out = ROOT / "results" / "E2"
    out.mkdir(parents=True, exist_ok=True)
    (out / "nn_microbench.json").write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
