"""E3: probability that a uniform sample lands in the informed set, vs. d.

Analytic: P(d) = lambda(X_f) / lambda(X) with the closed form of the prolate
hyperspheroid; Monte Carlo: 10^6 uniform samples in X = [-1, 1]^d with
start/goal at (-1/2, 0, ...) and (1/2, 0, ...), so c_min = 1 and X_f lies in X
for every ratio used (semi-axes c_best/2 <= 0.75 and sqrt(c_best^2-1)/2 < 0.56).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from sbp.sampling.informed import informed_volume  # noqa: E402

RATIOS = [1.5, 1.2, 1.05]
DIMS = list(range(2, 11))
N = 1_000_000


def main():
    rng = np.random.default_rng(2024)
    rows = []
    for d in DIMS:
        s = np.zeros(d); s[0] = -0.5
        g = np.zeros(d); g[0] = 0.5
        X = rng.uniform(-1, 1, (N, d))
        fhat = np.linalg.norm(X - s, axis=1) + np.linalg.norm(g - X, axis=1)
        for ratio in RATIOS:
            analytic = informed_volume(ratio, 1.0, d) / 2**d
            hits = int((fhat <= ratio).sum())
            mc = hits / N
            se = np.sqrt(max(mc * (1 - mc), 1e-300) / N)
            rows.append({"d": d, "ratio": ratio, "analytic": analytic, "mc": mc, "mc_se": se,
                         "hits": hits, "expected_draws_per_useful": 1 / analytic})
            print(f"d={d:2d} ratio={ratio:4.2f} analytic={analytic:.3e} MC={mc:.3e} (hits {hits})")
    out = ROOT / "results" / "E3"
    out.mkdir(parents=True, exist_ok=True)
    (out / "p_informed.json").write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
