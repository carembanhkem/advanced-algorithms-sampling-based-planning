"""Baseline: OMPL's RRT-Connect (C++), validated by *our* collision checker.

Runs inside the Docker image (OMPL >= 2.0 Python wheels, Linux only). OMPL calls
our state checker and our exact motion validator through Python callbacks, so
the collision model and the collision-check counters are identical to ours.
The planner range is set to the same eta as our planners (OMPL's default, 20 %
of the space's maximum extent).
"""
from __future__ import annotations

import math
import time

import numpy as np

from ..planners.base import Problem, Result


def run_ompl(pb: Problem, seed: int, time_limit: float, planner: str = "RRTConnect") -> Result:
    from ompl import base as ob
    from ompl import geometric as og
    from ompl import util as ou

    ou.setLogLevel(ou.LogLevel.LOG_NONE) if hasattr(ou, "setLogLevel") else None
    ou.RNG.setSeed(int(seed) + 1)  # OMPL rejects seed 0

    d = pb.d
    space = ob.RealVectorStateSpace(d)
    bounds = ob.RealVectorBounds(d)
    for i in range(d):
        bounds.setLow(i, float(pb.space.lo[i]))
        bounds.setHigh(i, float(pb.space.hi[i]))
    space.setBounds(bounds)
    si = ob.SpaceInformation(space)
    cc = pb.cc

    def to_np(state):
        return np.fromiter((state[i] for i in range(d)), dtype=float, count=d)

    class Validity(ob.StateValidityChecker):
        def isValid(self, state):
            return cc.state_valid(to_np(state))

    class Motion(ob.MotionValidator):
        def checkMotion(self, s1, s2, *rest):
            return cc.motion_valid(to_np(s1), to_np(s2))

    validity = Validity(si)
    motion = Motion(si)
    si.setStateValidityChecker(validity)
    si.setMotionValidator(motion)
    si.setup()

    start = space.allocState()
    goal = space.allocState()
    for i in range(d):
        start[i] = float(pb.start[i])
        goal[i] = float(pb.goal[i])
    pdef = ob.ProblemDefinition(si)
    pdef.setStartAndGoalStates(start, goal)

    p = getattr(og, planner)(si)
    p.setRange(0.2 * float(np.linalg.norm(pb.space.hi - pb.space.lo)))
    p.setProblemDefinition(pdef)
    p.setup()

    cc.reset_counters()
    t0 = time.perf_counter()
    p.solve(float(time_limit))
    t = time.perf_counter() - t0

    success = bool(pdef.hasExactSolution())
    cost, path = math.inf, None
    if success:
        sol = pdef.getSolutionPath()
        path = np.array([to_np(sol.getState(i)) for i in range(sol.getStateCount())])
        cost = float(np.linalg.norm(np.diff(path, axis=0), axis=1).sum())
    pd = ob.PlannerData(si)
    p.getPlannerData(pd)
    return Result(
        planner=f"OMPL {planner}", success=success, cost=cost, path=path,
        t_first=t if success else math.inf, t_total=t, iterations=-1,
        n_nodes=int(pd.numVertices()), n_state_checks=cc.n_state,
        n_motion_checks=cc.n_motion, t_collision=cc.time,
        log=[(t, -1, int(pd.numVertices()), cost)] if success else [],
        extra={"ompl_range": p.getRange()},
    )
