# Topic 1 — Aligned structure of Slides ↔ Transcript ↔ Report

Topic: **Informed & batch sampling-based planning** (Advanced Algorithms course project, Topic 1).

The slide order follows the two reference lectures:

- **Lecture 1**, *Sampling Based Motion Planning: Probabilistic Roadmaps (PRM)*, Intelligent Robotics UdG, 58:56.
  Order: motivation → guarantees → PRM phases → sampling → local planner → collision checking → distance → kd-tree → expansion → query → failure handling.
- **Lecture 2**, *Sampling Based Motion Planning: RRT algorithms*, same channel, 1:11:25.
  Order: single- vs multi-query → RRT → step size and goal bias → RRT-Connect (extend/connect) → RRT* (choose-parent, rewire) → path simplification.

Topic 1 needs material the lectures do not cover. These slides are added at the end of each part:

- PRM\* theory
- Voronoi bias
- asymptotic optimality
- Informed RRT\*
- BIT\*
- the state of the art

**Rule of alignment.** Each slide group has a report section with the same title, in the same order. The slide gives the idea in one picture plus a few bullets. The report section gives the full definitions, proofs, complexity analysis and references. The transcript is read over the slides and stays at slide depth.

## Slide → report map (60 slides)

| # | Slide | Report section |
|---|---|---|
| **Part A — Foundations** | | **Ch. 1 Introduction, Ch. 2 Problem formulation & complexity** |
| 1 | Title | — |
| 2 | Roadmap of this talk | 1.3 Organisation |
| 3 | The motion planning problem | 2.1 Problem statement |
| 4 | Configuration space | 2.2 Configuration space, C_free, C_obs |
| 5 | Why complete planning does not scale | 2.3 Complexity (PSPACE-hardness, grid blow-up k^d) |
| 6 | Three escape routes | 2.4 Ways to make planning tractable |
| 7 | The sampling-based idea | 2.5 Sampling-based paradigm, collision checker as an oracle |
| 8 | Guarantees vocabulary | 2.6 Completeness and optimality notions (formal definitions) |
| **Part B — PRM (slides 9–30)** | | **Ch. 3 Probabilistic Roadmaps** |
| 9 | Section: PRM | — |
| 10 | PRM at a glance | 3.1 Overview (Kavraki et al. 1996) |
| 11 | Three phases | 3.2 Learning, expansion, query |
| 12 | Learning phase | 3.3 Roadmap construction (pseudocode) |
| 13 | What we store | 3.3.1 Graph representation |
| 14–17 | Sampling I–IV | 3.4 Sampling strategies (uniform, SO(2)/SO(3) pitfalls, narrow passages, obstacle-based / Gaussian / bridge, Halton / Sobol, dispersion) |
| 18 | Local planner | 3.5 Local planners |
| 19 | Edge collision checking | 3.6 Collision checking (resolution, bisection order, exact segment–box test) |
| 20 | Distance metrics | 3.7 Metrics on C |
| 21–22 | Nearest neighbours, kd-tree | 3.8 Neighbour search data structures (kd-tree build/query complexity, curse of dimensionality) |
| 23 | Expansion phase | 3.9 Expansion (node weights, random bounce walk) |
| 24 | Query phase | 3.10 Query (A\*/Dijkstra, admissible heuristic) |
| 25 | When the query fails | 3.11 Incremental and lazy PRM |
| 26 | Why PRM is probabilistically complete | 3.12 Analysis: ε-goodness, (ε,α,β)-expansiveness, failure bound |
| 27 | PRM is not asymptotically optimal | 3.13 Optimality of k-PRM / r-PRM |
| 28 | PRM\* | 3.14 PRM\*: r_n = γ(log n / n)^{1/d}, γ\* derivation sketch |
| 29 | PRM vs PRM\* complexity | 3.15 Complexity |
| 30 | PRM summary | 3.16 Discussion |
| **Part C — RRT (slides 31–61)** | | **Ch. 4 Rapidly-exploring Random Trees** |
| 31 | Section: RRT | — |
| 32 | Single- vs multi-query | 4.1 Motivation |
| 33 | Trees vs graphs | 4.2 Tree data structure, path extraction |
| 34–35 | RRT step by step, pseudocode | 4.3 RRT algorithm (LaValle 1998) |
| 36–37 | Step size, goal bias | 4.4 Design parameters |
| 38 | Voronoi bias | 4.5 Why RRT explores rapidly |
| 39 | Parameters cheat sheet | 4.4 (table) |
| 40 | RRT guarantees | 4.6 Probabilistic completeness, non-optimality of RRT |
| 41–43 | RRT-Connect | 4.7 RRT-Connect (EXTEND/CONNECT, Reached/Advanced/Trapped) |
| 44 | Path shortcutting | 4.8 Path simplification |
| 45–49 | RRT\* | 4.9 RRT\* (cost, choose-parent, rewire, radius, complexity, invariants) |
| 50–51 | RRT vs RRT\*, slow convergence | 4.10 Asymptotic optimality and its cost |
| 52–56 | Informed RRT\* | 4.11 Informed RRT\* (informed set proof, hyperspheroid sampling, P(d), pruning) |
| 57 | BIT\* | 4.12 Batch Informed Trees |
| 58 | State of the art | 4.13 AIT\*/EIT\*, VAMP, FCIT\* |
| 59 | Comparison table | 4.14 Summary of guarantees and complexity |
| 60 | From theory to our project | Ch. 5 Algorithm analysis, Ch. 6 Implementation, Ch. 7 Experiments |
| 61 | Summary & references | Ch. 9 Conclusion, References |

The report has extra chapters with no knowledge slides. They are filled in after the code is written.

- **Ch. 5 Algorithm analysis:** the six mandatory points of §3.2, gathered for Topic 1.
- **Ch. 6 Implementation:** the code work.
- **Ch. 7 Experiments & results.**
- **Ch. 8 Extensions.**
- **Appendix:** task split, contribution percentages, AI-use declaration.

If the video needs results slides, they are added after slide 60 once the experiments exist.

## Video timing note

The project rules cap the video at **15–20 minutes**, with each member presenting at least 5 minutes. With 60 slides that works out to about 18 seconds per slide. The transcript is therefore written at about 45–55 words per slide, which comes to about 3,000 words and about 19–20 minutes at 150 words per minute. The depth is in the report.

Speaker split (2 members):

- **Nguyen Nhat Tan (2470892):** slides 1–30 (Foundations + PRM)
- **Hoang Phi Hong (2570753):** slides 31–60 (RRT family)
