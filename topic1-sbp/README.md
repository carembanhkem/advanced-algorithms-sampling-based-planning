# topic1-sbp: Informed & batch sampling-based planning (Topic 1)

Advanced Algorithms course project by Nguyen Nhat Tan (2470892) and Hoang Phi Hong (2570753).

This repository holds our own implementations of RRT, RRT-Connect, RRT\* and Informed RRT\* for a point robot in [0,1]^d (d = 2, 3, 4). Obstacles are axis-aligned boxes. We also include:

- a kd-tree;
- an exact segment–box collision checker;
- a direct informed (ellipsoid) sampler;
- an exact 2D optimum computed with a visibility graph.

We compare these against OMPL's RRT-Connect on three problem classes, with 50 runs per planner in every (class, dimension) cell.

## Layout

```
sbp/core/        space.py (R^d, steer), collision.py (exact slab test + discrete mode), tree.py
sbp/nn/          kdtree.py: static kd-tree + dynamic (logarithmic method), brute-force reference
sbp/sampling/    informed.py: prolate-hyperspheroid direct sampling, rejection sampling
sbp/planners/    base.py, rrt.py (RRT, RRT-Connect), rrt_star.py (RRT*, Informed RRT*)
sbp/postprocess/ shortcut.py
sbp/envs/        problems.py: C0 empty, C1 clutter, C2 narrow passage, C3 bug trap; JSON I/O
sbp/baselines/   ompl_runner.py (OMPL RRT-Connect + our checker), visibility_graph.py (exact 2D c*)
examples/        demo.py (one 2D problem, all four planners, saves demo.png)
experiments/     run.py (E1, E2, E4, E5ref), e3_informed_probability.py, e2_nn_microbench.py
analysis/        analyze.py -> ../report/figures/exp_*.pdf, ../report/tables/*.tex
tests/           pytest suites (collision, kd-tree, core + problem generators + 2D optimum, informed sampler, planners)
docker/          Dockerfile + pinned requirements (Python 3.12, NumPy, SciPy, OMPL 2.0.3)
results/         instances/*.json and one runs.jsonl per experiment
```

## Quick start (local, without OMPL)

Requires Python 3.10 or newer.

```
python -m pip install numpy scipy matplotlib pytest
python examples/demo.py
```

From Python:

```python
from sbp import InformedRRTStar
from sbp.envs.problems import make_problem
pb = make_problem("C1", d=2, seed=100)
res = InformedRRTStar(pb, seed=0, time_limit=2.0).solve()
print(res.success, res.cost, res.t_first)
```

Run the tests (about 5 minutes):

```
python -m pytest -q
```

Rebuild the report's experiment figures and tables from the saved results (under a minute):

```
python analysis/analyze.py
```

## Reproducing the experiments (Docker)

All reported numbers come from the Docker image, which includes OMPL. Build the image:

```
docker build -t topic1-sbp -f docker/Dockerfile .
```

Run the tests inside the image:

```
docker run --rm -v "${PWD}:/work" topic1-sbp
```

Generate the instances, then run the experiments:

```
docker run --rm -v "${PWD}:/work" topic1-sbp python -m experiments.run instances
docker run --rm -v "${PWD}:/work" topic1-sbp python -m experiments.run E1 --workers 5
docker run --rm -v "${PWD}:/work" topic1-sbp python -m experiments.run E4 --workers 5
docker run --rm -v "${PWD}:/work" topic1-sbp python -m experiments.run E5ref --workers 5
docker run --rm -v "${PWD}:/work" topic1-sbp python -m experiments.run E2 --workers 5
docker run --rm -v "${PWD}:/work" topic1-sbp python experiments/e3_informed_probability.py
docker run --rm -v "${PWD}:/work" topic1-sbp python experiments/e2_nn_microbench.py
docker run --rm -v "${PWD}:/work" -v "${PWD}/../report:/report" topic1-sbp python analysis/analyze.py
```

The runner can be stopped and restarted: finished runs are skipped. The repository already holds all results, so the experiment commands have nothing left to do until you move the matching folder (for example `results/E1`) elsewhere. The reported runs used 5 workers. They took about 90 minutes in total (E1 about 20). On Windows, Git Bash needs `"$(pwd -W)"` in place of `$PWD`.

## Experimental protocol

- **Seeds and instances.** Instance seeds 0–9 are for tuning and pilots only. Seeds 100–109 are used for every reported number. Run seeds are derived from the instance and the repetition.
- **Runs.** Each (class, dimension) cell has 10 instances × 5 runs = 50 runs per planner.
- **Budgets.** Every planner gets the same wall-clock budget: 2 s, 5 s and 10 s for d = 2, 3 and 4.
- **Step size.** η = 0.2·√d is OMPL's default range, and it is used by all planners.
- **Goal bias.** 0.05 for RRT and RRT\*. RRT-Connect uses none.
- **Neighbourhood radius.** RRT\* uses r_n = min{γ(log n/n)^{1/d}, η} with γ = 1.1 γ\*. The free volume in γ\* is a Monte-Carlo estimate from 10^5 samples.
- **Narrow-passage hole width.** 0.02, 0.05 and 0.10 for d = 2, 3 and 4. These were chosen in a pilot on the tuning seeds.
- **Statistics.** We report median and IQR. Pairwise comparisons use the two-sided Mann–Whitney U test with Holm correction.
