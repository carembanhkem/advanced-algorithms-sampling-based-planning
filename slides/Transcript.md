# Topic 1 · Sampling-Based Motion Planning — presentation transcript

Recorded video, 23:11 in total at 150 words per minute: Nhat Tan 10:44 on slides 1–30, Phi Hong 12:27 on slides 31–60. 111 animation clicks in all. Generated from the speaker notes in `slides/content.js` by `slides/build_deck.js` and `slides/animate.py`; edit the notes or the scripts, not this file. (CLICK) marks the next animation step; (DEMO) marks the live demo.

| # | Slide | Speaker | Time | Clicks |
|---|---|---|---|---|
| 1 | Sampling-Based Motion Planning | Tan | 0:00–0:24 | 0 |
| 2 | Roadmap of this talk | Tan | 0:24–0:46 | 3 |
| 3 | The motion planning problem | Tan | 0:46–1:10 | 3 |
| 4 | Configuration space | Tan | 1:10–1:37 | 3 |
| 5 | Why complete planning does not scale | Tan | 1:37–2:00 | 3 |
| 6 | Three ways to make planning tractable | Tan | 2:00–2:24 | 2 |
| 7 | The sampling-based idea | Tan | 2:24–2:45 | 3 |
| 8 | Guarantees vocabulary | Tan | 2:45–3:05 | 0 |
| 9 | Probabilistic Roadmaps | Tan | 3:05–3:10 | 0 |
| 10 | PRM at a glance | Tan | 3:10–3:33 | 3 |
| 11 | Three phases | Tan | 3:33–3:52 | 2 |
| 12 | Learning phase | Tan | 3:52–4:14 | 2 |
| 13 | What the roadmap stores | Tan | 4:14–4:34 | 1 |
| 14 | Sampling I: uniform is not always uniform | Tan | 4:34–4:57 | 3 |
| 15 | Sampling II: the narrow-passage problem | Tan | 4:57–5:18 | 2 |
| 16 | Sampling III: biased samplers | Tan | 5:18–5:38 | 3 |
| 17 | Sampling IV: quasi-random and grid sampling | Tan | 5:38–5:58 | 2 |
| 18 | The local planner | Tan | 5:58–6:20 | 1 |
| 19 | Checking an edge for collisions | Tan | 6:20–6:44 | 3 |
| 20 | What does 'close' mean? Distance metrics | Tan | 6:44–7:04 | 2 |
| 21 | Nearest neighbours: brute force vs kd-tree | Tan | 7:04–7:26 | 3 |
| 22 | kd-tree cost and the curse of dimensionality | Tan | 7:26–7:46 | 0 |
| 23 | Expansion phase | Tan | 7:46–8:08 | 2 |
| 24 | Query phase | Tan | 8:08–8:28 | 1 |
| 25 | When the query fails | Tan | 8:28–8:50 | 2 |
| 26 | Why PRM is probabilistically complete | Tan | 8:50–9:13 | 3 |
| 27 | PRM is not asymptotically optimal | Tan | 9:13–9:38 | 1 |
| 28 | PRM*: a shrinking connection radius | Tan | 9:38–10:04 | 2 |
| 29 | PRM family: complexity | Tan | 10:04–10:22 | 0 |
| 30 | PRM: summary | Tan | 10:22–10:44 | 1 |
| 31 | Rapidly-exploring Random Trees | Hong | 10:44–10:50 | 0 |
| 32 | Single-query vs multi-query | Hong | 10:50–11:08 | 1 |
| 33 | Trees instead of graphs | Hong | 11:08–11:25 | 2 |
| 34 | RRT step by step | Hong | 11:25–11:48 | 3 |
| 35 | RRT pseudocode | Hong | 11:48–12:06 | 2 |
| 36 | Trick 1: the step size η | Hong | 12:06–12:26 | 1 |
| 37 | Trick 2: goal bias | Hong | 12:26–12:47 | 2 |
| 38 | Why RRT explores rapidly: Voronoi bias | Hong | 12:47–13:07 | 3 |
| 39 | RRT parameters cheat sheet | Hong | 13:07–13:23 | 0 |
| 40 | RRT guarantees | Hong | 13:23–13:44 | 1 |
| 41 | RRT-Connect: two trees | Hong | 13:44–14:07 | 3 |
| 42 | EXTEND and CONNECT | Hong | 14:07–14:27 | 2 |
| 43 | RRT-Connect pseudocode | Hong | 14:27–14:51 | 1 |
| 44 | Path shortcutting | Hong | 14:51–15:14 | 3 |
| 45 | RRT*: adding cost to the tree | Hong | 15:14–15:39 | 3 |
| 46 | RRT*: choose parent, then rewire | Hong | 15:39–16:03 | 0 |
| 47 | RRT* pseudocode (new step 4) | Hong | 16:03–16:27 | 1 |
| 48 | RRT* radius and complexity | Hong | 16:27–16:50 | 2 |
| 49 | RRT vs RRT* | Hong | 16:50–17:12 | 0 |
| 50 | Asymptotic optimality is slow | Hong | 17:12–17:32 | 2 |
| 51 | Informed RRT*: sample only where it can help | Hong | 17:32–18:02 | 3 |
| 52 | Proof: the informed set contains every improving state | Hong | 18:02–18:31 | 3 |
| 53 | Sampling the hyperspheroid directly | Hong | 18:31–18:58 | 3 |
| 54 | How much does informed sampling help? | Hong | 18:58–19:24 | 3 |
| 55 | Informed RRT*: what changes | Hong | 19:24–19:44 | 2 |
| 56 | BIT*: Batch Informed Trees | Hong | 19:44–20:09 | 3 |
| 57 | State of the art | Hong | 20:09–20:32 | 0 |
| 58 | All planners at a glance | Hong | 20:32–20:54 | 0 |
| 59 | Our project: what the experiments show | Hong | 20:54–22:46 | 3 + demo |
| 60 | Summary and key references | Hong | 22:46–23:11 | 3 |

## Before recording

**Who records what.** Nhat Tan presents slides 1–30 (foundations and PRM), Phi Hong presents slides
31–60 (the RRT family and our project). Each part must be at least 5 minutes. Record each part as its own
clip in PowerPoint (Slide Show → Record) or with screen capture, then join the clips. The handover is
scripted: Tan's last sentence on slide 30 hands over, and Hong's first sentence on slide 31 thanks Tan.

**Clicks.** Every slide opens with its first block already visible. At each **(CLICK)** press → (or
Space or click) once, then keep reading; the next block fades in. The number of (CLICK)s per slide is
listed in the table below and in the first line of each slide's speaker notes in PowerPoint. Slides
with 0 clicks have no animation; just read and move on.

**Live demo on slide 59 (Hong, about 25 s).** Prepare a terminal before recording:

1. Open PowerShell in the code folder:

   ```powershell
   cd "<project folder>\topic1-sbp"
   ```

2. Do a dry run. It takes about 10 seconds, prints one line per planner and saves `examples\demo.png`:

   ```powershell
   python examples/demo.py
   ```

3. Make it readable on video: run `cls`, enlarge the font (Ctrl + mouse wheel), type the command again
   and **do not press Enter yet**. Also open `examples\demo.png` in the Photos app and leave it open.
4. Keep both windows next to the slide show, ready for Alt + Tab.

If a live switch is awkward, record the terminal and the picture as a separate 15-second clip and cut it
in at (DEMO).

# Part 1 — Nguyen Nhat Tan (slides 1–30: foundations and PRM, 10:44)

## 01 · Sampling-Based Motion Planning

**Tan** · 0:00–0:24 · 0:24 · 0 clicks

Hello everyone, we are Nhat Tan and Phi Hong. In this presentation we explain sampling-based motion planning, the topic of our course project. We start from the basic question of how a robot finds a collision-free path, build up Probabilistic Roadmaps, then Rapidly-exploring Random Trees, and finish with the informed and batch planners that our project implements and evaluates.

## 02 · Roadmap of this talk

**Tan** · 0:24–0:46 · 0:22 · 3 clicks

The talk has four parts.

(CLICK) First the foundations: what the planning problem is and what guarantees we can hope for.

(CLICK) Second, Probabilistic Roadmaps, which build a graph once and answer many queries. Third, the RRT family, which grows trees for a single query.

(CLICK) Finally, informed and batch planners, and how our project evaluates them.

## 03 · The motion planning problem

**Tan** · 0:46–1:10 · 0:24 · 3 clicks

The motion planning problem is simple to state.

(CLICK) We have a robot, some obstacles, a start configuration and a goal region.

(CLICK) We want a continuous path that never collides. In optimal planning we also want the path with minimum cost, which in our project is the path length.

(CLICK) The same question appears for mobile robots, drones and robot arms.

## 04 · Configuration space

**Tan** · 1:10–1:37 · 0:27 · 3 clicks

We plan in configuration space.

(CLICK) A configuration lists every degree of freedom of the robot, for example x, y and heading, or all joint angles of an arm.

(CLICK) The obstacle region holds every configuration in collision, and free space is the rest.

(CLICK) In this space the robot is just a point and obstacles grow by the robot's shape, so planning becomes finding a curve inside free space.

## 05 · Why complete planning does not scale

**Tan** · 1:37–2:00 · 0:23 · 3 clicks

Why not just discretise and run A star?

(CLICK) Because the number of cells grows exponentially with dimension.

(CLICK) With one hundred cells per axis, two dimensions give ten thousand cells, but seven dimensions give ten to the fourteen.

(CLICK) This is not just bad luck: general motion planning is PSPACE-hard, and even shortest paths among three-dimensional polyhedra are NP-hard.

## 06 · Three ways to make planning tractable

**Tan** · 2:00–2:24 · 0:24 · 2 clicks

There are three classic escapes. We can reduce the dimension, for example ignoring orientation for a round robot.

(CLICK) We can restrict the search to a few configurations, at the risk of missing narrow passages.

(CLICK) Or we can relax the guarantees: accept completeness and optimality only in probability. Sampling-based planners take this third route, and keep searching the whole space.

## 07 · The sampling-based idea

**Tan** · 2:24–2:45 · 0:21 · 3 clicks

The key idea is to never compute the obstacle region explicitly.

(CLICK) A collision checker answers one question: is this configuration, or this short motion, free?

(CLICK) We draw random configurations, keep the free ones and connect nearby ones.

(CLICK) Everything we build later is made of four operations: sampling, nearest-neighbour search, steering and collision checking.

## 08 · Guarantees vocabulary

**Tan** · 2:45–3:05 · 0:20 · 0 clicks

We will use four guarantees. A complete planner always answers correctly in finite time. A resolution-complete planner does so at a given grid resolution. A probabilistically complete planner finds a path with probability approaching one as samples grow. An asymptotically optimal planner's best cost converges to the optimum with probability one.

## 09 · Probabilistic Roadmaps

**Tan** · 3:05–3:10 · 0:05 · 0 clicks

Let us start with the first sampling-based planner: the Probabilistic Roadmap, or PRM.

## 10 · PRM at a glance

**Tan** · 3:10–3:33 · 0:23 · 3 clicks

PRM was introduced by Kavraki and colleagues in 1996.

(CLICK) We scatter random free configurations, connect configurations that are close, and obtain a graph that captures the free space.

(CLICK) When someone asks for a path, we attach the start and goal to this graph and run a graph search.

(CLICK) Because the roadmap is reused, PRM is a multi-query planner.

## 11 · Three phases

**Tan** · 3:33–3:52 · 0:19 · 2 clicks

PRM has three phases.

(CLICK) In the learning phase we build the roadmap. The optional expansion phase adds samples around difficult regions, such as narrow passages, to connect separate parts of the graph.

(CLICK) In the query phase we connect the start and goal and run A star or Dijkstra.

## 12 · Learning phase

**Tan** · 3:52–4:14 · 0:22 · 2 clicks

Here is the learning phase. First we draw samples and keep only collision-free ones until we have N vertices.

(CLICK) Then for each vertex we look at its neighbours and ask the local planner whether the connecting motion is free.

(CLICK) Each free connection becomes an edge. Each line hides a design choice, which the next slides discuss.

## 13 · What the roadmap stores

**Tan** · 4:14–4:34 · 0:20 · 1 click

A detail that matters for memory: the roadmap stores vertices and edges as pairs, not the actual motions. When we need the motion we call the local planner again.

(CLICK) This only works if the local planner is deterministic, so that the same pair always gives the same, already-validated motion.

## 14 · Sampling I: uniform is not always uniform

**Tan** · 4:34–4:57 · 0:23 · 3 clicks

Random sampling sounds trivial, but it is not.

(CLICK) For positions, sampling each coordinate uniformly is fine.

(CLICK) For orientations it is not: choosing latitude and longitude uniformly puts too many points at the poles, as on the left. The correct method, on the right, samples the sine of latitude uniformly.

(CLICK) For full 3D rotations we sample uniform quaternions.

## 15 · Sampling II: the narrow-passage problem

**Tan** · 4:57–5:18 · 0:21 · 2 clicks

The most famous weakness of uniform sampling is the narrow passage.

(CLICK) The chance of a sample landing somewhere is proportional to the volume of that region, so a thin passage is almost never hit.

(CLICK) The roadmap splits into components, shown in different colours, and the query fails even though a path exists.

## 16 · Sampling III: biased samplers

**Tan** · 5:18–5:38 · 0:20 · 3 clicks

Biased samplers fix this.

(CLICK) The Gaussian sampler keeps samples near obstacle boundaries.

(CLICK) The bridge test is smarter: it picks two colliding points and keeps their midpoint if it is free, which happens mostly inside narrow passages.

(CLICK) We should still mix in some uniform samples, otherwise we can lose probabilistic completeness.

## 17 · Sampling IV: quasi-random and grid sampling

**Tan** · 5:38–5:58 · 0:20 · 2 clicks

Even uniform random points are not evenly spread: they form clumps and holes by chance.

(CLICK) Quasi-random sequences such as Halton and Sobol fill the space evenly, which lowers dispersion.

(CLICK) Grid jittering, one random sample per cell, also balances coverage, but like any grid it does not scale to high dimension.

## 18 · The local planner

**Tan** · 5:58–6:20 · 0:22 · 1 click

The local planner proposes the motion between two configurations. For a holonomic robot this is a straight line; for a car-like robot it is a curve.

(CLICK) We prefer deterministic local planners so we store only edge pairs, and fast ones, because they are called for every candidate edge. The final path can be smoothed afterwards.

## 19 · Checking an edge for collisions

**Tan** · 6:20–6:44 · 0:24 · 3 clicks

To validate an edge we discretise the motion and check each point.

(CLICK) If the step is too large we may jump over a thin wall, as here: every checked point is free, yet the segment crosses the obstacle.

(CLICK) If it is too small, collision checking dominates runtime. Bisection order finds collisions earlier.

(CLICK) For box obstacles we can even test segments exactly.

## 20 · What does 'close' mean? Distance metrics

**Tan** · 6:44–7:04 · 0:20 · 2 clicks

Neighbours depend on a distance metric.

(CLICK) In R^d we use the Euclidean distance, which is what our project needs. With orientation we add a weighted angle term, handling wrap-around.

(CLICK) The most faithful measure is the area swept by the robot, or the time to move, but it is expensive to compute.

## 21 · Nearest neighbours: brute force vs kd-tree

**Tan** · 7:04–7:26 · 0:22 · 3 clicks

Finding neighbours naively means comparing with every vertex, which costs order n squared for the whole roadmap.

(CLICK) A kd-tree splits the points at the median, alternating coordinates.

(CLICK) A query goes down to the leaf containing the point and backtracks only where the search ball crosses a splitting plane.

(CLICK) Grid cells and spatial hashing are alternatives.

## 22 · kd-tree cost and the curse of dimensionality

**Tan** · 7:26–7:46 · 0:20 · 0 clicks

Building a balanced kd-tree costs n log n. Nearest-neighbour queries take logarithmic time on average in low dimension, plus the number of reported points for k-nearest or radius queries. In high dimension the pruning stops working and queries approach linear time, so large planners switch to approximate nearest neighbours.

## 23 · Expansion phase

**Tan** · 7:46–8:08 · 0:22 · 2 clicks

The expansion phase targets difficult regions.

(CLICK) Each node gets a weight: high if it has few neighbours, if it is far from other components, or if the local planner often failed from it.

(CLICK) We pick nodes with probability proportional to weight and perform a random bounce walk, adding new nodes that can bridge separate components.

## 24 · Query phase

**Tan** · 8:08–8:28 · 0:20 · 1 click

In the query phase we connect the start and goal to several nearby roadmap vertices with the local planner, then run A star with the Euclidean heuristic, which is admissible and consistent.

(CLICK) The result is the shortest path in the graph, which is not necessarily the shortest path in configuration space.

## 25 · When the query fails

**Tan** · 8:28–8:50 · 0:22 · 2 clicks

If the query fails, the roadmap is probably too sparse.

(CLICK) We do not restart: we keep adding samples to the existing graph. Learning and querying can even run in parallel.

(CLICK) Lazy PRM goes further, postponing edge collision checks until an edge appears on a candidate shortest path, which saves most of the checking cost.

## 26 · Why PRM is probabilistically complete

**Tan** · 8:50–9:13 · 0:23 · 3 clicks

Why does PRM eventually succeed? Take a solution path with some clearance.

(CLICK) Cover it with small balls.

(CLICK) If every ball contains a sample, consecutive samples can be connected.

(CLICK) Each ball is missed with probability decaying exponentially in n, so failure goes to zero. Note the clearance to the power d: narrow passages in high dimension remain hard.

## 27 · PRM is not asymptotically optimal

**Tan** · 9:13–9:38 · 0:25 · 1 click

More samples do not make PRM optimal. The original PRM only connects vertices in different components, so it builds a forest and keeps the first route it finds.

(CLICK) With a fixed number of neighbours, connections become too local. A fixed radius is optimal but connects to a growing number of neighbours, which is quadratic. The answer is a radius that shrinks slowly.

## 28 · PRM*: a shrinking connection radius

**Tan** · 9:38–10:04 · 0:26 · 2 clicks

PRM star connects each vertex to all vertices within a radius that shrinks like log n over n to the power one over d.

(CLICK) The constant gamma depends on the free-space volume and the unit-ball volume.

(CLICK) This radius keeps about log n neighbours, the threshold from random geometric graph theory that guarantees connectivity, so PRM star is asymptotically optimal at n log n cost.

## 29 · PRM family: complexity

**Tan** · 10:04–10:22 · 0:18 · 0 clicks

This table summarises the PRM family. All variants with logarithmic or constant neighbourhoods build in n log n time with a kd-tree. Only the fixed radius and PRM star are asymptotically optimal, and PRM star is the one that achieves it without quadratic cost.

## 30 · PRM: summary

**Tan** · 10:22–10:44 · 0:22 · 1 click

To summarise PRM: the roadmap is reusable, which is ideal for many queries in the same environment, and the algorithm is simple and parallel. But for a single query we waste effort building a whole roadmap, and narrow passages remain a problem.

(CLICK) This motivates tree-based planners. Phi Hong will now take over with the RRT family.

# Part 2 — Hoang Phi Hong (slides 31–60: the RRT family and our project, 12:27)

## 31 · Rapidly-exploring Random Trees

**Hong** · 10:44–10:50 · 0:06 · 0 clicks

Thank you, Nhat Tan. Now we move to the second family: Rapidly-exploring Random Trees.

## 32 · Single-query vs multi-query

**Hong** · 10:50–11:08 · 0:18 · 1 click

Before 1998, single queries were often answered with potential fields or bug algorithms, while roadmaps served repeated queries.

(CLICK) LaValle's RRT changed this: it answers one query quickly by growing a tree from the start, exploring only what it needs, without building a full roadmap.

## 33 · Trees instead of graphs

**Hong** · 11:08–11:25 · 0:17 · 2 clicks

A tree is simpler than a graph: each node has exactly one parent, and the root is the start.

(CLICK) Once a branch reaches the goal, we just follow parent pointers back to the root and reverse the list.

(CLICK) No graph search is needed.

## 34 · RRT step by step

**Hong** · 11:25–11:48 · 0:23 · 3 clicks

One RRT iteration has four steps. Sample a random configuration.

(CLICK) Find the nearest node in the tree.

(CLICK) Steer from that node toward the sample, but only for a maximum step eta; the point reached is q new.

(CLICK) If the motion is collision-free, add q new with q near as its parent. The random sample itself is thrown away.

## 35 · RRT pseudocode

**Hong** · 11:48–12:06 · 0:18 · 2 clicks

Here is the complete algorithm.

(CLICK) Notice the inputs: the configuration space, obstacles, a maximum number of iterations K, the step eta and the goal bias. The output is the path and the tree.

(CLICK) Visualising the tree is the best way to understand why a run failed.

## 36 · Trick 1: the step size η

**Hong** · 12:06–12:26 · 0:20 · 1 click

The first trick is the step size eta. If it is too large, long motions keep hitting obstacles in cluttered maps and samples are wasted.

(CLICK) If it is too small, the tree needs very many iterations and we lose the speed advantage. Eta should match the scale of the environment.

## 37 · Trick 2: goal bias

**Hong** · 12:26–12:47 · 0:21 · 2 clicks

The second trick is goal bias.

(CLICK) Hitting the goal region by pure chance is rare, so with a small probability we use the goal itself as the sample. The tree is then pulled toward the goal while still exploring.

(CLICK) In open environments a larger bias works well; in cluttered ones keep it small.

## 38 · Why RRT explores rapidly: Voronoi bias

**Hong** · 12:47–13:07 · 0:20 · 3 clicks

Why is RRT rapidly exploring?

(CLICK) A node is extended exactly when the random sample falls in its Voronoi cell.

(CLICK) Frontier nodes have huge cells, shown dark here, while interior nodes have tiny ones. So the tree is strongly pulled toward unexplored space.

(CLICK) This Voronoi bias is RRT's main strength.

## 39 · RRT parameters cheat sheet

**Hong** · 13:07–13:23 · 0:16 · 0 clicks

This table collects the RRT parameters: an iteration or time budget, so the planner stops when there is no solution; the step size; the goal bias; the distance metric with its nearest-neighbour structure; and the local planner with its collision-checking resolution.

## 40 · RRT guarantees

**Hong** · 13:23–13:44 · 0:21 · 1 click

RRT is probabilistically complete: as iterations grow it covers free space and finds a path with probability approaching one. But it is not asymptotically optimal.

(CLICK) Edges are never changed, so the first, zig-zag path is never improved. Karaman and Frazzoli proved that RRT's cost converges to a suboptimal value with probability one.

## 41 · RRT-Connect: two trees

**Hong** · 13:44–14:07 · 0:23 · 3 clicks

RRT-Connect grows two trees, one from the start and one from the goal.

(CLICK) Each iteration extends one tree toward a random sample, then greedily tries to connect the other tree to the new node.

(CLICK) Then the trees swap roles.

(CLICK) It needs no goal bias and is still one of the fastest planners for finding a first solution.

## 42 · EXTEND and CONNECT

**Hong** · 14:07–14:27 · 0:20 · 2 clicks

EXTEND returns one of three states. Reached means we arrived exactly at the target.

(CLICK) Advanced means we moved one step toward it.

(CLICK) Trapped means the motion collided and nothing was added. CONNECT simply repeats EXTEND while the result is Advanced, so it stops when it reaches the target or gets trapped.

## 43 · RRT-Connect pseudocode

**Hong** · 14:27–14:51 · 0:24 · 1 click

Here is the pseudocode. Extend tree A toward a random sample. If that did not fail, call CONNECT on tree B toward the new node.

(CLICK) If CONNECT reaches it, the trees meet and we join the two half paths. Otherwise swap the trees and continue. The greedy connect gives fast first solutions, but the guarantees are the same as RRT.

## 44 · Path shortcutting

**Hong** · 14:51–15:14 · 0:23 · 3 clicks

RRT paths are jagged, but a cheap post-processing step helps a lot.

(CLICK) We keep two pointers on the path and try to connect them directly; if the straight segment is free we skip all the waypoints in between.

(CLICK) The result has far fewer waypoints and is shorter and smoother.

(CLICK) It is good enough in practice, but not optimal.

## 45 · RRT*: adding cost to the tree

**Hong** · 15:14–15:39 · 0:25 · 3 clicks

RRT star makes RRT asymptotically optimal.

(CLICK) To optimise, we first need costs: each node stores its cost-to-come g, the cost of the tree path from the start.

(CLICK) The sampling, nearest and steer steps are unchanged; only the step that adds the new node changes.

(CLICK) It now looks at all nodes within a radius and does two things: choose a parent and rewire.

## 46 · RRT*: choose parent, then rewire

**Hong** · 15:39–16:03 · 0:24 · 0 clicks

First, choose parent: among the neighbours within the radius, connect q new to the one that minimises cost-to-come plus edge cost, not simply to the nearest node. Second, rewire: for every neighbour, if going through q new is cheaper than its current path, change its parent to q new and remove the old edge, so the structure stays a tree.

## 47 · RRT* pseudocode (new step 4)

**Hong** · 16:03–16:27 · 0:24 · 1 click

In pseudocode, the choose-parent loop scans the near set and keeps the cheapest collision-free parent. The rewire loop scans the near set again and switches parents whenever the path through q new is cheaper.

(CLICK) An important invariant is that every node's cost equals its parent's cost plus the edge cost, so a rewire must update the costs of the whole subtree.

## 48 · RRT* radius and complexity

**Hong** · 16:27–16:50 · 0:23 · 2 clicks

The radius follows the same law as PRM star, capped by the step size.

(CLICK) It gives about log n neighbours, so each iteration costs logarithmic time for the near query plus logarithmically many collision checks, and n samples cost n log n overall.

(CLICK) The constant gamma is a trade-off: too small converges slowly, too large makes iterations expensive.

## 49 · RRT vs RRT*

**Hong** · 16:50–17:12 · 0:22 · 0 clicks

Here is the difference on the same map and seed. RRT's tree is chaotic and its path is long and jagged. RRT star's tree looks like straight rays from the start, because every node is connected through the cheapest route, and the path hugs the obstacle corner. The price is more computation per iteration.

## 50 · Asymptotic optimality is slow

**Hong** · 17:12–17:32 · 0:20 · 2 clicks

Asymptotic optimality is a statement about infinity; it says nothing about how fast we converge.

(CLICK) After the first solution, most uniform samples land in places that cannot possibly improve it, so they are wasted work. And the useful region becomes exponentially small as dimension grows.

(CLICK) Informed sampling attacks exactly this problem.

## 51 · Informed RRT*: sample only where it can help

**Hong** · 17:32–18:02 · 0:30 · 3 clicks

Informed RRT star, by Gammell and colleagues, samples only where improvement is possible.

(CLICK) For any state x, the straight-line distance from start to x plus x to goal is a lower bound on any path through x.

(CLICK) The informed set keeps the states where this bound is below the current best cost.

(CLICK) It is an ellipse, or a hyperspheroid in higher dimension, with start and goal as foci, and it shrinks as the solution improves.

## 52 · Proof: the informed set contains every improving state

**Hong** · 18:02–18:31 · 0:29 · 3 clicks

The key proof is short. Suppose a state x lies on a path that beats the current best.

(CLICK) That path is at least as long as two straight segments through x, by the triangle inequality, so the heuristic is below the path cost, which is below c best.

(CLICK) Therefore x is in the informed set.

(CLICK) States outside can never help. With obstacles the set is a superset of the truly useful states.

## 53 · Sampling the hyperspheroid directly

**Hong** · 18:31–18:58 · 0:27 · 3 clicks

We do not sample by rejection, which becomes hopeless.

(CLICK) Instead we sample the ellipsoid directly.

(CLICK) Draw a uniform point in the unit ball, stretch it with a diagonal matrix whose first radius is half the best cost and the others depend on c best and c min, rotate the first axis onto the start-goal line, and translate to the centre.

(CLICK) Every sample lands inside the informed set.

## 54 · How much does informed sampling help?

**Hong** · 18:58–19:24 · 0:26 · 3 clicks

How much does this help?

(CLICK) The volume of the informed set has a closed form.

(CLICK) Dividing by the volume of the planning domain gives the chance that a uniform sample is useful. The chart shows it on a log scale: it falls exponentially with dimension and as the solution approaches the optimum.

(CLICK) At ten dimensions, near the optimum, almost no uniform sample would help.

## 55 · Informed RRT*: what changes

**Hong** · 19:24–19:44 · 0:20 · 2 clicks

Informed RRT star changes very little code.

(CLICK) Until a first solution exists it is exactly RRT star. Afterwards it samples from the ellipsoid, and whenever the best cost improves it prunes nodes whose heuristic exceeds the best cost.

(CLICK) It keeps the same guarantees as RRT star, but converges much faster.

## 56 · BIT*: Batch Informed Trees

**Hong** · 19:44–20:09 · 0:25 · 3 clicks

BIT star, Batch Informed Trees, combines sampling with heuristic graph search.

(CLICK) Samples arrive in batches and implicitly define a random geometric graph.

(CLICK) Instead of processing samples in random order, BIT star processes edges in order of their potential solution cost, like A star, and checks collisions lazily, only when an edge could still help.

(CLICK) New batches are drawn from the informed set.

## 57 · State of the art

**Hong** · 20:09–20:32 · 0:23 · 0 clicks

Current research builds on these ideas. AIT star and EIT star run a cheap reverse search to obtain a much better heuristic than the straight line. VAMP shows that engineering matters too: vectorised collision checking makes planning hundreds of times faster. FCIT star uses this speed to search a fully connected graph instead of a radius-limited one.

## 58 · All planners at a glance

**Hong** · 20:32–20:54 · 0:22 · 0 clicks

This table summarises everything. PRM and PRM star serve multiple queries, the tree planners serve single queries. The planners with a shrinking radius are asymptotically optimal. All have the same asymptotic time with a kd-tree, so the practical differences come from constants: how many samples are useful and how many collision checks are done.

## 59 · Our project: what the experiments show

**Hong** · 20:54–22:46 · 1:52 · 3 clicks

Finally, how this became our project. We implemented RRT, RRT-Connect, RRT star and Informed RRT star in two to four dimensions, with our own kd-tree and an exact collision checker, and used OMPL's RRT-Connect as the baseline. PRM stays as background knowledge.

(CLICK) We ran three problem classes, three dimensions and five planners with fifty runs each, two thousand two hundred and fifty runs in total. Let me first show it running on one bug-trap problem.

> **(DEMO) — live run, about 25 s.** Alt + Tab to the prepared terminal and press Enter on
>
> ```powershell
> python examples/demo.py
> ```
>
> When the four result lines appear, Alt + Tab to the picture `examples\demo.png` and point at the four
> panels from left to right (RRT, RRT-Connect, RRT*, Informed RRT*). Then Alt + Tab back to the slides
> and continue. Setup: "Before recording" at the top of this file.

In two seconds, RRT and RRT-Connect stop at long paths, while RRT star and Informed RRT star come within two percent of the optimum.

(CLICK) Across all runs, the picture matches the theory. For the first solution, RRT-Connect is the most reliable: in the four-dimensional narrow passage OMPL solves every run, while RRT star solves eighty percent. For quality it is the opposite. The flat curves are RRT and RRT-Connect, which stop at their first path, thirty to two hundred percent above the optimum.

(CLICK) RRT star keeps improving, and Informed RRT star improves fastest, beating RRT star in all nine settings. In four-dimensional clutter it ends within a fifth of a percent of the best known cost, while RRT star is still twenty percent above. And when we halve the radius constant below the theoretical bound, RRT star stops converging in four dimensions.

## 60 · Summary and key references

**Hong** · 22:46–23:11 · 0:25 · 3 clicks

To conclude: sampling-based planners trade exact guarantees for probabilistic ones and in exchange scale to high dimension.

(CLICK) PRM builds reusable roadmaps, RRT answers single queries fast, the star versions add asymptotic optimality, and informed and batch planners spend samples only where they can help.

(CLICK) Our own experiments confirmed this: the higher the dimension, the more informed sampling pays off.

(CLICK) Thank you for watching.
