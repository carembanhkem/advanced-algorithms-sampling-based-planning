"""Benchmark problem classes in [0,1]^d (point robot, axis-aligned box obstacles).

C0  empty            sanity checks
C1  random clutter   boxes until ~25 % of the volume is covered
C2  narrow passage   a thick wall across axis 0 with one square hole of width w
C3  bug trap         a box cage around the start, open on the side facing away
                     from the goal

Start (0.1, 0.5, ..., 0.5) and goal (0.9, 0.5, ..., 0.5) unless stated, c_min = 0.8.
Instances are generated from a seed and saved/loaded as JSON.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from ..core.collision import CollisionChecker
from ..core.space import EuclideanSpace
from ..planners.base import Problem


def default_start_goal(d: int):
    s = np.full(d, 0.5); s[0] = 0.1
    g = np.full(d, 0.5); g[0] = 0.9
    return s, g


def _make(d, boxes_lo, boxes_hi, start, goal, name, meta, mc_samples=100_000):
    space = EuclideanSpace(np.zeros(d), np.ones(d))
    lo = np.asarray(boxes_lo, dtype=float).reshape(-1, d)
    hi = np.asarray(boxes_hi, dtype=float).reshape(-1, d)
    cc = CollisionChecker(space, lo, hi)
    vol = cc.free_volume(np.random.default_rng(777), mc_samples)
    pb = Problem(space, cc, np.asarray(start, float), np.asarray(goal, float), name, vol)
    pb.meta = dict(meta)
    return pb


def slab_with_hole(d, axis0_lo, axis0_hi, lo_other, hi_other, hole_lo, hole_hi):
    """Boxes covering {x0 in [axis0_lo, axis0_hi], x_rest in [lo_other, hi_other]}
    minus the square hole [hole_lo, hole_hi] in the other coordinates: 2(d-1) boxes."""
    lo_list, hi_list = [], []
    for j in range(1, d):
        for side in ("below", "above"):
            lo = np.empty(d); hi = np.empty(d)
            lo[0], hi[0] = axis0_lo, axis0_hi
            lo[1:], hi[1:] = lo_other, hi_other
            for k in range(1, j):
                lo[k], hi[k] = hole_lo[k - 1], hole_hi[k - 1]
            if side == "below":
                hi[j] = hole_lo[j - 1]
            else:
                lo[j] = hole_hi[j - 1]
            if np.all(hi > lo):
                lo_list.append(lo); hi_list.append(hi)
    return lo_list, hi_list


# ---------------------------------------------------------------------- C0
def empty(d: int, seed: int = 0) -> Problem:
    s, g = default_start_goal(d)
    return _make(d, [], [], s, g, f"C0-empty-d{d}-s{seed}", {"cls": "C0", "d": d, "seed": seed})


# ---------------------------------------------------------------------- C1
def random_clutter(d: int, seed: int = 0, coverage: float = 0.25, n_target: int = 40,
                   clearance: float = 0.05) -> Problem:
    rng = np.random.default_rng(seed)
    s, g = default_start_goal(d)
    side = (coverage * 1.3 / n_target) ** (1 / d)
    space = EuclideanSpace(np.zeros(d), np.ones(d))
    lo_list, hi_list = [], []
    probe = space.sample_uniform(np.random.default_rng(seed + 10_000), 20_000)
    covered = np.zeros(len(probe), bool)
    while covered.mean() < coverage:
        size = side * rng.uniform(0.6, 1.4, d)
        lo = rng.uniform(0, 1, d) * (1 - size)
        hi = lo + size
        # keep start and goal (with clearance) free
        if any(np.all((p > lo - clearance) & (p < hi + clearance)) for p in (s, g)):
            continue
        lo_list.append(lo); hi_list.append(hi)
        covered |= np.all((probe > lo) & (probe < hi), axis=1)
    # make sure the straight start-goal segment is blocked (otherwise trivial)
    tmp = CollisionChecker(space, np.array(lo_list).reshape(-1, d), np.array(hi_list).reshape(-1, d))
    if tmp.motion_valid(s, g):
        c = s + rng.uniform(0.35, 0.65) * (g - s)
        size = side * rng.uniform(0.8, 1.2, d)
        size[0] = min(size[0], 0.3)
        lo_list.append(np.clip(c - size / 2, 0, 1)); hi_list.append(np.clip(c + size / 2, 0, 1))
    return _make(d, lo_list, hi_list, s, g, f"C1-clutter-d{d}-s{seed}",
                 {"cls": "C1", "d": d, "seed": seed, "coverage": float(covered.mean())})


# ---------------------------------------------------------------------- C2
# default hole width per dimension (chosen in the pilot so that the problem is hard
# but solvable within the budget; see experiments/README)
NARROW_WIDTH = {2: 0.02, 3: 0.05, 4: 0.10}


def narrow_passage(d: int, seed: int = 0, width: float | None = None, thickness: float = 0.05) -> Problem:
    """Wall x0 in [0.5 - t/2, 0.5 + t/2]; hole = square of side `width` in the other
    coordinates, at a random position away from the straight start-goal line."""
    if width is None:
        width = NARROW_WIDTH[d]
    rng = np.random.default_rng(seed)
    s, g = default_start_goal(d)
    x0lo, x0hi = 0.5 - thickness / 2, 0.5 + thickness / 2
    # hole centre in [0.15, 0.85]^(d-1), at least 0.2 from the start-goal line (all 0.5)
    while True:
        c = rng.uniform(0.15, 0.85, d - 1)
        if np.linalg.norm(c - 0.5) >= 0.2:
            break
    hlo, hhi = c - width / 2, c + width / 2
    lo_list, hi_list = slab_with_hole(d, x0lo, x0hi, np.zeros(d - 1), np.ones(d - 1), hlo, hhi)
    return _make(d, lo_list, hi_list, s, g, f"C2-narrow-w{width}-d{d}-s{seed}",
                 {"cls": "C2", "d": d, "seed": seed, "width": width, "hole_centre": c.tolist()})


# ---------------------------------------------------------------------- C3
def bug_trap(d: int, seed: int = 0, thickness: float = 0.03, mouth: float = 0.4) -> Problem:
    """Cage [s - a, s + a] around the start (half-size a, walls of the given thickness).
    The only exit is a square mouth (side mouth * 2a) in the -x0 face, which points
    away from the goal, so greedy growth towards the goal gets trapped."""
    rng = np.random.default_rng(seed)
    s, g = default_start_goal(d)
    s = s.copy(); s[0] = 0.3
    s[1:] += rng.uniform(-0.05, 0.05, d - 1)
    a = rng.uniform(0.12, 0.18)
    lo_c, hi_c = s - a, s + a
    lo_list, hi_list = [], []
    # +x0 face (towards the goal), closed
    lo = lo_c.copy(); hi = hi_c.copy(); lo[0] = hi_c[0] - thickness
    lo_list.append(lo); hi_list.append(hi)
    # side faces on every other axis
    for j in range(1, d):
        for low_side in (True, False):
            lo = lo_c.copy(); hi = hi_c.copy()
            if low_side:
                hi[j] = lo_c[j] + thickness
            else:
                lo[j] = hi_c[j] - thickness
            lo_list.append(lo); hi_list.append(hi)
    # -x0 face with the mouth
    half = mouth * a
    L, H = slab_with_hole(d, lo_c[0], lo_c[0] + thickness, lo_c[1:], hi_c[1:], s[1:] - half, s[1:] + half)
    lo_list += L; hi_list += H
    return _make(d, lo_list, hi_list, s, g, f"C3-bugtrap-d{d}-s{seed}",
                 {"cls": "C3", "d": d, "seed": seed, "half_size": float(a), "mouth": mouth})


GENERATORS = {"C0": empty, "C1": random_clutter, "C2": narrow_passage, "C3": bug_trap}


def make_problem(cls: str, d: int, seed: int, **kw) -> Problem:
    return GENERATORS[cls](d, seed, **kw)


# ---------------------------------------------------------------------- JSON
def to_json(pb: Problem) -> dict:
    return {"name": pb.name, "d": pb.d, "start": pb.start.tolist(), "goal": pb.goal.tolist(),
            "box_lo": pb.cc.box_lo.tolist(), "box_hi": pb.cc.box_hi.tolist(),
            "free_volume": pb.free_volume, "meta": getattr(pb, "meta", {})}


def from_json(data: dict, mode: str = "exact", resolution: float = 0.01) -> Problem:
    d = data["d"]
    space = EuclideanSpace(np.zeros(d), np.ones(d))
    cc = CollisionChecker(space, np.array(data["box_lo"]).reshape(-1, d),
                          np.array(data["box_hi"]).reshape(-1, d), mode=mode, resolution=resolution)
    pb = Problem(space, cc, np.array(data["start"]), np.array(data["goal"]), data["name"],
                 data["free_volume"])
    pb.meta = data.get("meta", {})
    return pb


def save(pb: Problem, path: Path):
    Path(path).write_text(json.dumps(to_json(pb)))


def load(path: Path, **kw) -> Problem:
    return from_json(json.loads(Path(path).read_text()), **kw)
