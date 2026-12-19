"""Greedy path shortcutting (two pointers): from waypoint i jump to the farthest
visible waypoint j. Never increases length (triangle inequality); O(m^2) checks."""
from __future__ import annotations

import numpy as np


def shortcut(path: np.ndarray, cc) -> np.ndarray:
    """Remove waypoints from an already collision-free path without moving its endpoints."""
    path = np.asarray(path)
    if len(path) <= 2:
        return path.copy()
    out = [path[0]]
    i = 0
    while i < len(path) - 1:
        j = len(path) - 1
        while j > i + 1 and not cc.motion_valid(path[i], path[j]):
            j -= 1
        out.append(path[j])
        i = j
    return np.array(out)
