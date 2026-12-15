"""sbp - sampling-based planning (Topic 1, Advanced Algorithms)."""
from .core.space import EuclideanSpace
from .core.collision import CollisionChecker
from .planners.base import Problem, Result
from .planners.rrt import RRT, RRTConnect
from .planners.rrt_star import RRTStar, InformedRRTStar

PLANNERS = {"RRT": RRT, "RRT-Connect": RRTConnect, "RRT*": RRTStar, "Informed RRT*": InformedRRTStar}

__version__ = "0.1.0"
