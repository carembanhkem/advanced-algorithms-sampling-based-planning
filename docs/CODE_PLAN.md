# Code plan — Topic 1: Informed & batch sampling-based planning

> Status: **APPROVED decisions recorded in §10 (2026-12-13).** No planner code is written until this plan is approved.
> (The small matplotlib scripts in `slides/figures/` only draw illustrations for the slides and report; they are not the evaluated implementation.)

## 0. What the code must deliver (from the topic sheet)

| Source | Requirement | Where it is met |
|---|---|---|
| Topic 1 – minimum | Implement **RRT\*** and **Informed RRT\*** in R²–R⁴ | `planners/rrt_star.py`, `planners/informed_rrt_star.py` |
| Topic 1 – minimum | Compare with **RRT-Connect (OMPL)** | `baselines/ompl_runner.py` (+ our own `rrt_connect.py` for same-language timing) |
| Topic 1 – minimum | ≥ 3 problem classes, ≥ 50 runs per planner | `envs/generators.py`, `experiments/configs/main.yaml` |
| Topic 1 – minimum | success rate, time to first solution, cost–time curves | `core/logger.py`, `analysis/metrics.py`, `analysis/plots.py` |
| Topic 1 – analysis | informed set proof, P(sample ∈ informed set) vs d, per-iteration complexity, PC vs AO | report Ch. 4–5, checked by experiments E3, E2 |
| §3.2 point 4 | log–log runtime vs n + profiling | experiment E2 |
| §3.2 point 5 | ≥ 1 ablation + parameter sensitivity | experiment E4 |
| §3.2 point 6 | optimality gap vs optimum / lower bound | `baselines/visibility_graph.py` (exact 2D optimum), experiment E5 |
| §3.3 | fixed seeds, tuning ≠ reporting instances, median + IQR, Mann–Whitney/Wilcoxon, same budget, hardware log | `experiments/runner.py`, `analysis/stats.py`, `experiments/env_info.py` |
| §5.3 | Python 3.10+, one Git repo, README reproduces everything, unit tests, attribution | whole repo |
| Slides | PRM / PRM\* stay knowledge-only (slides + report Ch. 3); no PRM code or experiments (decision §10.3) | — |
| Extension (bonus) | EIT\*/FCIT\* on MotionBenchMaker (Panda 7-DoF), share of time in collision checking | `extensions/mbm/` (optional, Docker) |

## 1. Technology choices

- **Language:** Python ≥ 3.10 (tested on 3.11 and 3.12; the local machine has 3.15). Core code is pure NumPy so every member can read it.
- **Libraries allowed as infrastructure:** `numpy`, `scipy` (stats tests only), `matplotlib`, `pyyaml`, `pandas`, `pytest`, `tqdm`. OMPL Python bindings run only inside the baseline runner.
- **What we write ourselves (the "core algorithm" rule):**
  - every planner
  - the kd-tree
  - the collision checker
  - the informed sampler
  - the visibility-graph solver
  - the statistics glue
- **OMPL on Windows:** run it in **Docker** (decision §10.2): an image based on Ubuntu 24.04 with `pip install ompl` (Linux wheels for OMPL ≥ 1.7), our package, and a pinned `requirements.txt`. `docker compose run bench …` runs the experiments, so all results come from one reproducible environment. Our package is installed in the same image, so OMPL uses **our collision checker** through a Python `StateValidityChecker`. The collision model is then identical for both, and collision checks are counted the same way. Runtime results comparing Python callbacks with C++ planners are labelled as such (§5.3 rule). Collision-check counts are the language-independent measure.

## 2. Repository layout

```
topic1-sbp/
├── README.md                 # setup, one command per table/figure
├── pyproject.toml            # package "sbp", pinned versions
├── requirements.txt / environment.yml
├── sbp/
│   ├── core/
│   │   ├── problem.py        # Problem dataclass: bounds, obstacles, start, goal, goal_radius, seed, class, dim
│   │   ├── space.py          # Euclidean R^d state space: sample_uniform, distance, steer, interpolate
│   │   ├── collision.py      # CollisionChecker: is_state_valid, is_motion_valid (exact + discretised), counters
│   │   ├── tree.py           # Tree: parent array, cost array, children sets, path extraction, rewire helpers
│   │   ├── graph.py          # Roadmap graph (adjacency lists) + Dijkstra/A*
│   │   ├── result.py         # PlannerResult + anytime log (time, cost, iters, nodes, cc_state, cc_motion)
│   │   └── timer.py          # wall-clock budget, perf_counter based
│   ├── nn/
│   │   ├── brute.py          # vectorised brute-force kNN / radius (reference + small n)
│   │   └── kdtree.py         # our incremental kd-tree (insert, nearest, k-nearest, radius), periodic rebuild
│   ├── sampling/
│   │   ├── uniform.py        # uniform in box, goal bias wrapper
│   │   ├── informed.py       # prolate hyperspheroid direct sampler + rejection sampler (for ablation)
│   ├── planners/
│   │   ├── base.py           # Planner interface: setup(problem, rng), solve(budget) -> PlannerResult
│   │   ├── rrt.py            # RRT with goal bias, step size η
│   │   ├── rrt_connect.py    # RRT-Connect (EXTEND/CONNECT, Reached/Advanced/Trapped)
│   │   ├── rrt_star.py       # RRT* (radius r_n or k-nearest), choose-parent + rewire, cost propagation
│   │   ├── informed_rrt_star.py  # subclass: informed sampling + pruning
│   │   └── bit_star.py       # (stretch) BIT* with edge/vertex queues, lazy collision checking
│   ├── postprocess/shortcut.py   # path shortcutting (slide 44)
│   ├── envs/
│   │   ├── generators.py     # problem classes in R^d (see §4)
│   │   └── io.py             # JSON (de)serialisation shared with the OMPL runner
│   ├── baselines/
│   │   ├── visibility_graph.py   # exact 2D shortest path among boxes (Dijkstra on visibility graph)
│   │   └── ompl_runner.py        # runs OMPL RRTConnect (+ RRT*, InformedRRT*, BIT* for cross-checking) on our JSON problems
│   └── viz/
│       ├── plot2d.py         # trees, roadmaps, ellipses, paths
│       └── animate.py        # GIF/MP4 of tree growth for the video
├── experiments/
│   ├── configs/{main,scaling,informed_prob,ablation,optgap}.yaml
│   ├── runner.py             # (planner × problem × seed) grid, multiprocessing, writes results/*.parquet
│   └── env_info.py           # CPU, RAM, OS, Python and library versions → results/env.json
├── analysis/
│   ├── metrics.py            # success, t_first, cost(t) on a common time grid, gap
│   ├── stats.py              # median+IQR, bootstrap CI of median, Mann–Whitney U, Holm correction
│   ├── plots.py              # every report figure (deterministic file names)
│   └── tables.py             # every report table → LaTeX
├── tests/                    # pytest (see §7)
└── report/figures, report/tables   # generated outputs, consumed by LaTeX
```

## 3. Core components (design + complexity)

### 3.1 State space `EuclideanSpace(d, lo, hi)`
- `sample_uniform(rng)` costs O(d).
- `distance(a, B)` is vectorised Euclidean distance.
- `steer(x_near, x_rand, η)`: if `‖x_rand − x_near‖ ≤ η`, return x_rand. Otherwise move from x_near a distance η toward x_rand.
- The path cost is the Euclidean length. This is the cost Topic 1 needs. It also makes the informed-set bound tight (the heuristic f̂ is exact in free space).

### 3.2 Collision checker
- **Obstacles:** axis-aligned hyper-rectangles stored as two arrays `lo[m,d]` and `hi[m,d]`.
- **`is_state_valid(x)`:** a vectorised point-in-box test, O(m·d).
- **`is_motion_valid(a, b)`**, two modes:
  - `exact` (default): the slab method for segment versus box, O(m·d), with no missed thin walls.
  - `discrete(res)`: interpolate points at step `res` and check them in bisection order. This mode matches the slides and is used in the ablation (exact vs. discretised: missed collisions vs. time).
- **Optional speed-up:** a uniform grid hash over obstacles (spatial hashing) when m is large. We'll profile first.
- **Counters:** `n_state_checks`, `n_motion_checks`, and `time_in_cc`. These are needed for "share of time spent in collision checking".

### 3.3 Nearest-neighbour structure (our kd-tree)
- **Node fields:** point index, split dimension (cycling), left and right child.
- **Operations:**
  - `insert(i)`: O(depth).
  - `nearest(q)`: branch-and-bound, expected O(log n) in low d.
  - `k_nearest(q, k)`: uses a bounded max-heap.
  - `radius(q, r)`.
- **Balance:** incremental inserts make the tree unbalanced. We rebuild by median split when the depth exceeds `2·log2(n)+c`, or at sizes 2^k. Rebuilding is O(n log n) and amortised O(log n) per insert.
- **Brute-force reference:** `nn/brute.py`. Small n (< 256) uses brute force because it is faster in NumPy. The threshold is a parameter, recorded in the ablation table.
- **Correctness:** every query is checked against brute force in `tests/`.

### 3.4 Tree (for RRT family)
- Arrays: `X[n,d]`, `parent[n]`, `cost[n]` (cost-to-come g), and `children: list[set]`.
- **Invariants checked in debug mode and in tests:**
  - (I1) The structure is acyclic, and every node reaches the root.
  - (I2) `cost[v] = cost[parent[v]] + ‖X[v] − X[parent[v]]‖`.
  - (I3) Every edge has passed `is_motion_valid`.
  - (I4) The best solution cost `c_best` never increases.
- `rewire(v, new_parent)` updates the parent and children sets, then pushes the cost change down the subtree with an iterative DFS. That costs O(size of the subtree).
- `path_to(v)` is a parent back-trace, O(depth).

### 3.5 Roadmap graph
- Not implemented: PRM / PRM* are knowledge-only (decision §10.3).

## 4. Problem classes (benchmark instances)

Workspace `[0, 1]^d`, `d ∈ {2, 3, 4}`. Start `x_s = (0.1, 0.5, …)`, goal `x_g = (0.9, 0.5, …)`, goal radius 0.01. Each instance is defined by `(class, d, seed)`.

| Class | Construction | Why |
|---|---|---|
| **C1 Random clutter** | m random boxes, total volume fraction ≈ 0.25; start and goal kept free; reject instances with no solution (check with a fine grid BFS for d ≤ 3, long RRT-Connect run for d = 4) | generic case, many homotopy classes |
| **C2 Narrow passage** | a wall at x₁ = 0.5 spanning all other dimensions, with one rectangular gap of width w ∈ {0.10, 0.05, 0.02} | hit probability ∝ volume (slides 15–17); stresses all planners |
| **C3 Bug trap** | a U-shaped (cup-shaped in higher d) trap around the start opening away from the goal | classic RRT-Connect vs RRT\* behaviour; informed set does not help until a solution exists |
| C0 Empty (sanity) | no obstacles | c\* = ‖x_g − x_s‖ is known exactly → convergence check |

- **Seeds:** tuning instances use seeds 0–9. Reporting instances use seeds 100–109 (10 instances per class and dimension). Planner seeds are 1000+run_id.
- All instances are saved as JSON in `experiments/instances/` so the OMPL runner and our planners read the same files.

## 5. Planners — parameters and outputs

Every planner returns `PlannerResult` with an **anytime log**. A row is appended each time a solution is found or improved, and every 1,000 iterations. Each row holds `(t, iter, n_nodes, best_cost, cc_state, cc_motion, t_cc)`. Results also store peak memory (`tracemalloc`).

| Planner | Key parameters (defaults; tuned on tuning seeds) | Guarantee (for the report) |
|---|---|---|
| RRT | η = 0.05·diag, goal bias 0.05 | PC, not AO (converges a.s. to a suboptimal cost) |
| RRT-Connect (ours + OMPL) | η same as RRT, no goal bias | PC, not AO |
| RRT\* | η, goal bias 0.05, r_n = min(γ(log n/n)^{1/d}, η) or k-nearest variant | PC + AO |
| Informed RRT\* | as RRT\* + direct hyperspheroid sampling once c_best < ∞; pruning of vertices with f̂ > c_best | PC + AO; same convergence, faster in practice |
| BIT\* (stretch) | batch size 100, r from RGG theory | PC + AO, anytime |

**γ\*** uses the free-space volume estimated by Monte Carlo (10⁵ samples, fixed seed) for each instance.

**Informed sampler** (`sampling/informed.py`):
1. `c_min = ‖x_g − x_s‖`, `x_centre = (x_s + x_g)/2`.
2. `C` is the rotation from the SVD of `a₁·1ᵀ`, with `det` correction (Gammell et al. 2014).
3. `L = diag(c_best/2, √(c_best² − c_min²)/2, …)`.
4. Draw `x_ball` uniformly in the unit d-ball: a Gaussian direction times `U^{1/d}`.
5. Return `x = C·L·x_ball + x_centre`. Reject it only if it falls outside the workspace bounds (counted).

The rejection sampler "uniform in box, keep if f̂ < c_best" is also implemented for the ablation.

## 6. Experiments (each produces named figures and tables used in the report)

| ID | Question | Design | Output |
|---|---|---|---|
| **E1 Main comparison** (minimum requirement) | How do RRT-Connect (OMPL), RRT-Connect (ours), RRT\*, Informed RRT\* compare? | 3 classes × d ∈ {2,3,4} × 10 instances × **50 runs** per planner; budget T_d = {2 s, 5 s, 10 s} (fixed after pilot) | success-rate table; time-to-first-solution box plots; **cost–time curves** (median + 95 % CI of median, success fraction shown underneath); Mann–Whitney U with Holm correction |
| **E2 Scaling & profiling** (§3.2-4) | Does runtime follow O(n log n)? Where does time go? | RRT\* and Informed RRT\* run to fixed n ∈ {10³ … 10⁵} in C1, d = 2,3,4; cProfile on one run each | log–log plot time vs n with fitted slope vs theory; stacked bar of time shares (NN, collision, rewire, sampling) |
| **E3 Informed-set probability** (topic analysis) | P(uniform sample ∈ X_f̂) vs d and c_best/c_min | analytic formula vs Monte Carlo (10⁶ samples), d = 2…10 | line plot; table |
| **E4 Ablation & sensitivity** (§3.2-5) | Which design choices matter? | (a) informed vs uniform sampling; (b) direct vs rejection sampling; (c) pruning on/off; (d) γ ∈ {0.5, 1, 2, 4}·γ\*; (e) radius vs k-nearest; (f) η; (g) exact vs discretised collision checking; (h) kd-tree vs brute force | small-multiple cost–time curves; sensitivity table (final cost, t_first, time per iteration) |
| **E5 Optimality gap** (§3.2-6) | How far from optimal after budget T? | 2D: exact c\* from visibility graph; 3D/4D: lower bound c_min and reference = best of 10 long (10 × T) Informed RRT\* runs | gap = (c − c\*)/c\* box plots per planner; table |
| E6 Extension (bonus, optional) | Reproduce EIT\* / FCIT\* on MotionBenchMaker Panda 7-DoF; collision-check time share | OMPL (C++) + MotionBenchMaker problems in Docker; 50 runs each | success, cost–time, % time in CC |

**Statistics rules:**
- Report median + IQR.
- Cost–time curves use the median over **all** runs, with unsolved runs counted as +∞, which is the Planner Arena convention. The curve is drawn only where more than 50 % of runs have solved.
- Every "A beats B" claim gets a Mann–Whitney U test (unpaired) with α = 0.05 and Holm correction.
- Every run logs its hardware and library versions.

## 7. Tests (pytest, run in CI on each push)

1. **Collision checker:**
   - Exact segment–box agrees with very fine discretisation on 10⁴ random segments.
   - The thin-wall case: discretised mode can miss the wall, exact mode never does.
2. **kd-tree:** nearest, k-nearest and radius agree with brute force on random data for d = 2…7, including duplicates and after rebuilds.
3. **Informed sampler:**
   - All samples satisfy f̂(x) ≤ c_best + 1e-9.
   - The empirical mean is close to the centre.
   - The radial distribution passes a KS test for uniformity in the ellipsoid.
4. **Tree invariants I1–I4** hold after 5,000 RRT\* iterations, in debug mode.
5. **Planners:**
   - On C0 (empty) every planner solves the problem.
   - RRT\*'s cost decreases toward c\* within 2 %.
6. **Visibility graph:** returns the analytically known shortest path on hand-made instances.
7. **Reproducibility:** the same seed gives an identical result.

## 8. Work split (2 members; each owns code + report sections + half of the video)

| Member | Code | Report | Slides / video |
|---|---|---|---|
| **Nguyen Nhat Tan** (2470892) | `core/*` (space, collision checker, tree), `nn/kdtree.py`, `envs/*` (C0–C3 generators, JSON), `baselines/ompl_runner.py` + Dockerfile, `baselines/visibility_graph.py`, E1, E2 | Ch. 2, Ch. 3, 5.1, 5.4–5.5, Ch. 6 | slides 1–30 (Foundations + PRM), ≈ 10.5 min |
| **Hoang Phi Hong** (2570753) | `planners/rrt.py`, `planners/rrt_connect.py`, `planners/rrt_star.py`, `sampling/informed.py`, `planners/informed_rrt_star.py`, `postprocess/shortcut.py`, `analysis/*`, E3, E4, E5 | Ch. 4, 5.2–5.3, 5.6–5.8, Ch. 7 | slides 31–60 (RRT family), ≈ 11 min |

Shared: Ch. 1, 8, 9, README, tests for one's own modules, and cross-review of the other member's code (each member reviews the other's pull requests).

## 9. Milestones (code)

1. **M1 — Infrastructure:** problem, space, collision, kd-tree, tests 1–2, generators, JSON I/O.
2. **M2 — Planners:** RRT, RRT-Connect, RRT\*, Informed RRT\*, plus tests 3–5 and 7. First 2D animations.
3. **M3 — Baselines:** the OMPL runner working in Docker, and the visibility graph.
4. **M4 — Experiments E1–E5:** first a pilot to fix the budgets, then the full runs (multiprocessing, estimated a few CPU-hours).
5. **M5 — Analysis:** figures, tables and stats, written into `report/`. The report's Ch. 6–7 are filled from these outputs.
6. **M6 (optional) — BIT\* and E6.**

## 10. Decisions (answered 2026-12-13)

1. **Language:** Python 3.10+ with NumPy.
2. **OMPL:** Docker.
3. **PRM / PRM\*:** knowledge only (slides + report); not implemented or benchmarked.
4. **Bonus:** none. E6 and BIT\* are dropped; effort goes to the required part.
5. **Team:** 2 members, Nguyen Nhat Tan (2470892) and Hoang Phi Hong (2570753); work split in §8.

## 11. Implementation notes and deviations (recorded during coding, 2026-12-13)

1. **Runs per cell:** 10 reporting instances × 5 runs = **50 runs per planner per (class, d)**, instead of 50 runs on each of the 10 instances. This covers the variation between instances better at 1/10 of the compute.
2. **Step size:** η = 0.2·√d, which is OMPL's default range. It is used by every planner, including the OMPL baseline, instead of 0.05·√d.
3. **C2 hole width per dimension:** 0.02, 0.05 and 0.10 for d = 2, 3 and 4. These were chosen in a pilot on tuning seeds 0–3. The pilot also tried 0.01, 0.03 and 0.07, which left too many runs unsolved.
4. **C3 bug trap:** the exit is a mouth of side 0.8a in the face pointing away from the goal. A fully open back face was too easy.
5. **C1:** if the clutter leaves the straight start–goal segment free, a box is added on it, so no instance is trivial.
6. **Collision model:** boxes are open. Faces lying on the domain boundary are extended outward, which closes zero-width gaps. The visibility-graph solver exposed this gap.
7. **kd-tree:** the dynamic tree uses the logarithmic method (static trees of sizes 64·2^k plus a buffer) rather than periodic rebuilding.
8. **Pruning:** pruning runs when c_best has improved by at least 5% since the last prune, as OMPL does.
9. **RRT and RRT-Connect** stop at their first solution, as OMPL's versions do.
10. **OMPL:** version 2.0.3 (nanobind bindings) in Docker on Python 3.12. OMPL calls our state checker and our exact motion validator.
11. **Parallelism:** 8 worker processes, to limit timing noise from the CPU's efficiency cores (i7-13700K).
