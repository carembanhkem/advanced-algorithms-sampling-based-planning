# Topic 1 — Aligned structure of Slides ↔ Transcript ↔ Report

Topic: **Informed & batch sampling-based planning** (Advanced Algorithms course project, Topic 1).

The slide order follows the two reference lectures:

- **Lecture 1**, *Sampling Based Motion Planning: Probabilistic Roadmaps (PRM)*, Intelligent Robotics UdG, 58:56.
  Order: motivation → guarantees → PRM phases → sampling → local planner → collision checking → distance → kd-tree → expansion → query → failure handling.
- **Lecture 2**, *Sampling Based Motion Planning: RRT algorithms*, same channel, 1:11:25.
  Order: single- vs multi-query → RRT → step size and goal bias → RRT-Connect (extend/connect) → RRT* (choose-parent, rewire) → path simplification.

Topic 1 adds material the lectures do not cover, plus our own experimental evaluation:

- PRM\* theory and measured kd-tree scaling
- Voronoi bias and asymptotic optimality
- Informed RRT\*, BIT\*, and state of the art
- Experimental setup, live demo, E1–E5 results, and ablations

**Rule of alignment.** Each slide group maps to the matching report section in the same order. The slide gives the idea in one figure, table, or code block plus concise bullets. The report section gives the full definitions, proofs, complexity analysis, tables, and references. The transcript (`slides/Transcript.md`) is generated from speaker notes in `slides/content_tan.js` (slides 1–25) and `slides/content_hong.js` (slides 26–60).

## Slide → report map (60 slides)

| # | Slide | Report section |
|---|---|---|
| **Part A — Foundations (slides 1–7, Tan)** | | **Ch. 1 Introduction, Ch. 2 Problem formulation & complexity** |
| 1 | Sampling-Based Motion Planning (Title) | — |
| 2 | Roadmap of this talk | Ch. 1 Introduction |
| 3 | The motion planning problem | 2.1 The motion planning problem |
| 4 | Configuration space | 2.2 Configuration space |
| 5 | Why complete planning does not scale | 2.3 Complexity of planning (PSPACE-hardness, grid blow-up k^d) |
| 6 | The sampling-based idea | 2.5 The sampling-based idea |
| 7 | Guarantees vocabulary | 2.6 Guarantees |
| **Part B — PRM (slides 8–25, Tan)** | | **Ch. 3 Probabilistic Roadmaps** |
| 8 | Section: Probabilistic Roadmaps | — |
| 9 | PRM at a glance | 3.1 Overview (Kavraki et al. 1996) |
| 10 | Three phases | 3.2 Three phases |
| 11 | Learning phase | 3.3 Learning phase |
| 12–15 | Sampling I–IV | 3.5 Sampling (3.5.1 uniform/sphere pitfalls, 3.5.2 narrow passages, 3.5.3 Gaussian/bridge biased samplers, 3.5.4 Halton/Sobol quasi-random) |
| 16 | The local planner: checking an edge | 3.6 Local planner, 3.7 Edge collision checking |
| 17 | Nearest neighbours: brute force vs kd-tree | 3.9 Nearest neighbours and kd-trees |
| 18 | Our kd-tree: measured speed-up | 3.9, 6.3, 7.3 (E2 micro-benchmark) |
| 19 | Expansion phase | 3.10 Expansion phase |
| 20 | Query phase | 3.11 Query phase |
| 21 | Why PRM is probabilistically complete | 3.13 Probabilistic completeness |
| 22 | PRM is not asymptotically optimal | 3.14 PRM is not asymptotically optimal |
| 23 | PRM\*: a shrinking connection radius | 3.15 PRM\* |
| 24 | PRM family: complexity | 3.16 Complexity of the PRM family |
| 25 | PRM: summary | 3.17 Summary |
| **Part C — RRT family (slides 26–42, Hong)** | | **Ch. 4 Rapidly-exploring Random Trees** |
| 26 | Section: Rapidly-exploring Random Trees | — |
| 27 | Trees instead of graphs | 4.1 Single- vs. multi-query planning, 4.2 Trees instead of graphs |
| 28–29 | RRT step by step, RRT pseudocode | 4.3 The RRT algorithm (LaValle 1998) |
| 30 | Two tuning knobs: step size and goal bias | 4.4 Step size and goal bias, 4.6 Parameters |
| 31 | Why RRT explores rapidly: Voronoi bias | 4.5 Voronoi bias |
| 32 | RRT guarantees | 4.7 Guarantees of RRT |
| 33–35 | RRT-Connect: two trees, EXTEND and CONNECT, pseudocode | 4.8 RRT-Connect (Kuffner & LaValle 2000) |
| 36 | Path shortcutting | 4.9 Path shortcutting |
| 37–40 | RRT\*: cost, choose parent & rewire, pseudocode, radius & complexity | 4.10 RRT\* (Karaman & Frazzoli 2011) |
| 41 | RRT vs RRT\* | 4.11 RRT vs. RRT\* (with E1/E5 2D clutter stats) |
| 42 | But asymptotic optimality is slow | 4.12 Why asymptotic optimality is slow |
| **Part D — Informed sampling & state of the art (slides 43–50, Hong)** | | **Ch. 4 (4.13–4.16), Ch. 5, Ch. 8** |
| 43 | Informed RRT\*: sample only where it can help | 4.13 Informed RRT\* (Gammell et al. 2014) |
| 44 | Proof: the informed set contains every improving state | 4.13, 5.2 Correctness: the informed set |
| 45 | Sampling the hyperspheroid directly | 4.13 Informed RRT\* |
| 46 | How much does informed sampling help? | 4.13, 5.3 Probability of sampling the informed set, 7.4 E3 |
| 47 | Informed RRT\*: what changes | 4.13 Informed RRT\* |
| 48 | BIT\*: Batch Informed Trees | 4.14 BIT\*, Ch. 8 Extensions and Future Work |
| 49 | State of the art | 4.15 State of the art (AIT\*/EIT\*, VAMP, FCIT\*), Ch. 8 |
| 50 | All planners at a glance | 4.16 Comparison, 5.4 Complexity tied to data structures |
| **Part E — Our project: results & conclusions (slides 51–60, Hong)** | | **Ch. 6 Implementation, Ch. 7 Experiments, Ch. 9 Conclusion** |
| 51 | Section: Our project: what we measured | Ch. 7 Experiments |
| 52 | Setup: 3 problem classes × 3 dimensions × 5 planners | Ch. 6 Implementation, 7.1 Setup |
| 53 | Live demo: one bug-trap problem, 2 seconds each | `topic1-sbp/examples/demo.py` (6.5–6.7) |
| 54 | First solution: RRT-Connect is the most reliable | 7.2 E1: main comparison |
| 55 | Solution quality: only the star planners keep improving | 7.2 E1: main comparison |
| 56 | Gap to the optimum: the informed advantage grows with d | 5.7 Optimality gap, 7.6 E5: optimality gap |
| 57 | Where the time goes: neighbour search, not collisions | 5.5 Empirical validation and profiling, 7.3 E2: scaling and profiling |
| 58 | Ablation: the radius bound and informed sampling matter | 5.6 Design choices and ablations, 7.5 E4: ablations |
| 59 | Conclusions | Ch. 9 Conclusion and Limitations |
| 60 | References | References |

The report also includes sections that do not have dedicated slides because they provide written depth:

- **Ch. 2–3 extras:** 2.4 Three escape routes, 3.4 What the roadmap stores, 3.8 Distance metrics, 3.12 When the query fails.
- **Ch. 5 Algorithm analysis:** formal definitions, proofs, complexity tied to data structures, empirical validation, ablations, optimality gap, and PC vs. AO.
- **Ch. 6 Implementation:** architecture, collision checking, kd-tree, tree invariants, planners, generators, exact 2D visibility graph, tests.
- **Ch. 7–8 extras:** 7.7 Discussion and threats to validity; Ch. 8 Extensions and Future Work.
- **Appendix:** task split, contribution percentages, AI-use declaration.

## Video timing note

The project rules cap the video at **15–20 minutes**, with each member presenting at least 5 minutes. Across the 60 slides the current narration in `slides/Transcript.md` is **2,379 words** (**16:17** at 150 words per minute, 113 animation clicks), leaving room for the live demo on slide 53 within the 20-minute limit. The depth is in the report.

Speaker split (2 members):

- **Nguyen Nhat Tan (2470892):** slides 1–25 (Foundations + PRM, 6:34 at 150 wpm, `slides/content_tan.js`)
- **Hoang Phi Hong (2570753):** slides 26–60 (RRT family + Informed sampling + Results & live demo, 9:43 at 150 wpm, `slides/content_hong.js`)
