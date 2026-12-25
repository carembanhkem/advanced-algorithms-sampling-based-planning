# Topic 1 · Sampling-Based Motion Planning — presentation transcript

Recorded video, 18:06 in total at 150 words per minute: Nhat Tan 6:37 on slides 1–25, Phi Hong 11:29 on slides 26–60. 121 animation clicks in all. Generated from the speaker notes in `slides/content_tan.js` and `slides/content_hong.js` by `slides/build_deck.js` and `slides/animate.py`; edit the notes or the scripts, not this file. (CLICK) marks the next animation step; (DEMO) marks the live demo.

| # | Slide | Speaker | Time | Clicks |
|---|---|---|---|---|
| 1 | Sampling-Based Motion Planning | Tan | 0:00–0:15 | 0 |
| 2 | Roadmap of this talk | Tan | 0:15–0:29 | 3 |
| 3 | The motion planning problem | Tan | 0:29–0:46 | 2 |
| 4 | Configuration space | Tan | 0:46–1:04 | 2 |
| 5 | Why complete planning does not scale | Tan | 1:04–1:22 | 2 |
| 6 | The sampling-based idea | Tan | 1:22–1:41 | 3 |
| 7 | Guarantees vocabulary | Tan | 1:41–1:57 | 0 |
| 8 | Probabilistic Roadmaps | Tan | 1:57–2:01 | 0 |
| 9 | PRM at a glance | Tan | 2:01–2:18 | 3 |
| 10 | Three phases | Tan | 2:18–2:29 | 2 |
| 11 | Learning phase | Tan | 2:29–2:48 | 3 |
| 12 | Sampling I: uniform is not always uniform | Tan | 2:48–3:03 | 3 |
| 13 | Sampling II: the narrow-passage problem | Tan | 3:03–3:19 | 2 |
| 14 | Sampling III: biased samplers | Tan | 3:19–3:33 | 3 |
| 15 | Sampling IV: quasi-random sequences | Tan | 3:33–3:45 | 2 |
| 16 | The local planner: checking an edge | Tan | 3:45–4:04 | 3 |
| 17 | Nearest neighbours: brute force vs kd-tree | Tan | 4:04–4:22 | 3 |
| 18 | Our kd-tree: measured speed-up | Tan | 4:22–4:45 | 2 |
| 19 | Expansion phase | Tan | 4:45–4:59 | 2 |
| 20 | Query phase | Tan | 4:59–5:15 | 2 |
| 21 | Why PRM is probabilistically complete | Tan | 5:15–5:37 | 3 |
| 22 | PRM is not asymptotically optimal | Tan | 5:37–5:53 | 1 |
| 23 | PRM*: a shrinking connection radius | Tan | 5:53–6:13 | 2 |
| 24 | PRM family: complexity | Tan | 6:13–6:22 | 0 |
| 25 | PRM: summary | Tan | 6:22–6:37 | 1 |
| 26 | Rapidly-exploring Random Trees | Hong | 6:37–6:43 | 0 |
| 27 | Trees instead of graphs | Hong | 6:43–6:59 | 3 |
| 28 | RRT step by step | Hong | 6:59–7:15 | 3 |
| 29 | RRT pseudocode | Hong | 7:15–7:33 | 3 |
| 30 | Two tuning knobs: step size and goal bias | Hong | 7:33–7:49 | 1 |
| 31 | Why RRT explores rapidly: Voronoi bias | Hong | 7:49–8:09 | 3 |
| 32 | RRT guarantees | Hong | 8:09–8:25 | 1 |
| 33 | RRT-Connect: two trees | Hong | 8:25–8:45 | 2 |
| 34 | EXTEND and CONNECT | Hong | 8:45–8:52 | 1 |
| 35 | RRT-Connect pseudocode | Hong | 8:52–9:13 | 2 |
| 36 | Path shortcutting | Hong | 9:13–9:31 | 3 |
| 37 | RRT*: adding cost to the tree | Hong | 9:31–9:52 | 3 |
| 38 | RRT*: choose parent, then rewire | Hong | 9:52–10:10 | 1 |
| 39 | RRT* pseudocode (new step 4) | Hong | 10:10–10:30 | 3 |
| 40 | RRT* radius and complexity | Hong | 10:30–10:50 | 3 |
| 41 | RRT vs RRT* | Hong | 10:50–11:05 | 2 |
| 42 | But asymptotic optimality is slow | Hong | 11:05–11:26 | 2 |
| 43 | Informed RRT*: sample only where it can help | Hong | 11:26–11:53 | 3 |
| 44 | Proof: the informed set contains every improving state | Hong | 11:53–12:11 | 2 |
| 45 | Sampling the hyperspheroid directly | Hong | 12:11–12:33 | 2 |
| 46 | How much does informed sampling help? | Hong | 12:33–13:01 | 2 |
| 47 | Informed RRT*: what changes | Hong | 13:01–13:28 | 3 |
| 48 | BIT*: Batch Informed Trees | Hong | 13:28–13:45 | 3 |
| 49 | Selected related planners | Hong | 13:45–14:01 | 0 |
| 50 | All planners at a glance | Hong | 14:01–14:13 | 0 |
| 51 | Our project: what we measured | Hong | 14:13–14:18 | 0 |
| 52 | Setup: 3 problem classes × 3 dimensions × 5 planners | Hong | 14:18–14:46 | 2 |
| 53 | Live demo: one 2D bug trap, 2 seconds each | Hong | 14:46–15:33 | 1 + demo |
| 54 | First solution: success in the narrow passage | Hong | 15:33–15:57 | 3 |
| 55 | Solution quality after the first path | Hong | 15:57–16:21 | 3 |
| 56 | Final cost gap to the reference | Hong | 16:21–16:48 | 3 |
| 57 | E2 profile: neighbour queries take the largest share | Hong | 16:48–17:08 | 3 |
| 58 | E4 ablation: radius and sampling affect final cost | Hong | 17:08–17:34 | 3 |
| 59 | Conclusions | Hong | 17:34–18:00 | 3 |
| 60 | References | Hong | 18:00–18:06 | 0 |

## Before recording

**Who records what.** Nhat Tan presents slides 1–25 (foundations and PRM), Phi Hong presents
slides 26–60 (the RRT family, informed sampling and our results). Each part must be at least
5 minutes. Record each part as its own clip in PowerPoint (Slide Show → Record) or with screen capture, then
join the clips. The handover is scripted: Tan's last sentence on slide 25 hands over, and Hong's first
sentence on slide 26 thanks Tan.

**Clicks.** Every slide opens with its first block already visible. At each **(CLICK)** press → (or
Space or click) once, then keep reading; the next block fades in. The number of (CLICK)s per slide is
listed in the table below and in the first line of each slide's speaker notes in PowerPoint. Slides
with 0 clicks have no animation; just read and move on.

**Live demo on slide 53 (Hong, about 25 s).** Prepare a terminal before recording:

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

# Part 1 — Nguyen Nhat Tan (slides 1–25: foundations and PRM, 6:37)

## 01 · Sampling-Based Motion Planning

**Tan** · 0:00–0:15 · 0:15 · 0 clicks

Hello everyone, we are Nhat Tan and Phi Hong. Our topic is sampling-based motion planning. We build the ideas from the ground up, from roadmaps to trees to informed sampling, and then show what our own experiments measured.

## 02 · Roadmap of this talk

**Tan** · 0:15–0:29 · 0:14 · 3 clicks

The talk has four parts.

(CLICK) First the foundations and the guarantees we can hope for.

(CLICK) Then Probabilistic Roadmaps, which I present.

(CLICK) Phi Hong then covers the tree planners, informed sampling, and our experimental results.

## 03 · The motion planning problem

**Tan** · 0:29–0:46 · 0:17 · 2 clicks

The problem is simple to state.

(CLICK) We have a robot, obstacles, a start and a goal region, and we want a continuous path that never collides.

(CLICK) In optimal planning we also want the cheapest path, which for us is the shortest one.

## 04 · Configuration space

**Tan** · 0:46–1:04 · 0:18 · 2 clicks

We plan in configuration space, where one point describes the whole robot.

(CLICK) Configurations in collision form the obstacle region, the rest is free space.

(CLICK) The robot becomes a point and the obstacles grow by its shape, so planning means finding a curve inside free space.

## 05 · Why complete planning does not scale

**Tan** · 1:04–1:22 · 0:18 · 2 clicks

Why not discretise and run A star?

(CLICK) With one hundred cells per axis, two dimensions give ten thousand cells, but a seven-joint arm gives ten to the fourteen. The hardness is fundamental: general motion planning is PSPACE-hard.

(CLICK) So we give up exactness and sample instead.

## 06 · The sampling-based idea

**Tan** · 1:22–1:41 · 0:19 · 3 clicks

The key idea is never to compute the obstacle region.

(CLICK) A collision checker only answers whether a configuration or a short motion is free.

(CLICK) We draw random configurations and connect nearby free ones.

(CLICK) Everything later is built from four operations: sampling, nearest-neighbour search, steering and collision checking.

## 07 · Guarantees vocabulary

**Tan** · 1:41–1:57 · 0:16 · 0 clicks

We use four guarantees. Complete and resolution complete are the classical ones. Sampling planners are probabilistically complete: the chance of finding a path goes to one as samples grow. The strongest is asymptotic optimality: the best cost converges to the optimum.

## 08 · Probabilistic Roadmaps

**Tan** · 1:57–2:01 · 0:04 · 0 clicks

We start with the first sampling-based planner: the Probabilistic Roadmap.

## 09 · PRM at a glance

**Tan** · 2:01–2:18 · 0:17 · 3 clicks

PRM was introduced in 1996.

(CLICK) We scatter free configurations and connect close ones into a graph that captures free space.

(CLICK) A query attaches the start and goal and runs a graph search.

(CLICK) Because the roadmap is reused, PRM is a multi-query planner.

## 10 · Three phases

**Tan** · 2:18–2:29 · 0:11 · 2 clicks

PRM has three phases.

(CLICK) Learning builds the roadmap. Expansion, which is optional, adds samples around difficult regions.

(CLICK) The query phase connects start and goal and runs A star.

## 11 · Learning phase

**Tan** · 2:29–2:48 · 0:19 · 3 clicks

We draw samples and keep the free ones until we have N vertices.

(CLICK) Then each vertex asks the local planner whether the motion to each neighbour is free, and free motions become edges.

(CLICK) Each line hides a design choice.

(CLICK) Sampling, edge checking and neighbour search come next.

## 12 · Sampling I: uniform is not always uniform

**Tan** · 2:48–3:03 · 0:15 · 3 clicks

Random sampling is subtle.

(CLICK) For positions, uniform coordinates are fine.

(CLICK) For orientations, uniform latitude puts too many points at the poles, as on the left.

(CLICK) Sampling the sine of the latitude uniformly fixes it, on the right.

## 13 · Sampling II: the narrow-passage problem

**Tan** · 3:03–3:19 · 0:16 · 2 clicks

The classic weakness is the narrow passage.

(CLICK) A sample lands in a region with probability proportional to its volume, so a thin passage is almost never hit.

(CLICK) The roadmap splits into components, and the query fails although a path exists.

## 14 · Sampling III: biased samplers

**Tan** · 3:19–3:33 · 0:14 · 3 clicks

Biased samplers help.

(CLICK) The Gaussian sampler keeps points near obstacle boundaries.

(CLICK) The bridge test keeps the free midpoint of two colliding points, which happens mostly inside passages.

(CLICK) We still mix in uniform samples to keep completeness.

## 15 · Sampling IV: quasi-random sequences

**Tan** · 3:33–3:45 · 0:12 · 2 clicks

Even uniform random points clump by chance.

(CLICK) Quasi-random sequences such as Halton fill space evenly.

(CLICK) Grid jittering also balances coverage, but like any grid it does not scale with dimension.

## 16 · The local planner: checking an edge

**Tan** · 3:45–4:04 · 0:19 · 3 clicks

The local planner proposes the motion between two configurations, here a straight line.

(CLICK) To check it we usually test points along it.

(CLICK) If the step is too coarse, we jump over thin walls, as shown.

(CLICK) For box obstacles our code tests segments exactly, so this cannot happen.

## 17 · Nearest neighbours: brute force vs kd-tree

**Tan** · 4:04–4:22 · 0:18 · 3 clicks

Neighbour search is called for every sample.

(CLICK) Brute force compares with every vertex.

(CLICK) A kd-tree splits points at the median and a query only backtracks where the search ball crosses a split, giving logarithmic time in low dimension.

(CLICK) But how much does it pay in practice?

## 18 · Our kd-tree: measured speed-up

**Tan** · 4:22–4:45 · 0:23 · 2 clicks

We measured our own kd-tree against brute force.

(CLICK) At a million points it is ninety-six times faster in two dimensions and fifty-three times in four. But up to about four thousand points brute force wins, because the tree has overhead; the crossover lies between four and sixteen thousand.

(CLICK) The gap shrinks with dimension, exactly as the theory warns.

## 19 · Expansion phase

**Tan** · 4:45–4:59 · 0:14 · 2 clicks

The expansion phase targets difficult regions.

(CLICK) Nodes with few neighbours or many failed connections get high weight.

(CLICK) From such a node we perform a random bounce walk, adding nodes that can bridge separate components.

## 20 · Query phase

**Tan** · 4:59–5:15 · 0:16 · 2 clicks

To answer a query we connect start and goal to several nearby vertices and run A star with the straight-line heuristic.

(CLICK) The result is the shortest path in the graph.

(CLICK) Note: that is not the shortest path in configuration space.

## 21 · Why PRM is probabilistically complete

**Tan** · 5:15–5:37 · 0:22 · 3 clicks

Why does PRM eventually succeed?

(CLICK) Take a solution path with some clearance and cover it with small balls.

(CLICK) If every ball holds a sample, consecutive samples connect. Each ball is missed with probability that decays exponentially in n.

(CLICK) But the clearance appears to the power d, so narrow passages in high dimension stay hard.

## 22 · PRM is not asymptotically optimal

**Tan** · 5:37–5:53 · 0:16 · 1 click

More samples do not make PRM optimal. It keeps the first route it finds, and with a fixed number of neighbours its connections stay too local.

(CLICK) A fixed radius is optimal but quadratic. The answer is a radius that shrinks slowly.

## 23 · PRM*: a shrinking connection radius

**Tan** · 5:53–6:13 · 0:20 · 2 clicks

PRM star connects each vertex to everything within a radius that shrinks like log n over n, to the power one over d.

(CLICK) The constant gamma depends on the free volume.

(CLICK) This keeps about log n neighbours, the threshold for connectivity, so PRM star is optimal at n log n cost.

## 24 · PRM family: complexity

**Tan** · 6:13–6:22 · 0:09 · 0 clicks

In summary, only the fixed radius and PRM star are asymptotically optimal, and only PRM star achieves it at n log n cost.

## 25 · PRM: summary

**Tan** · 6:22–6:37 · 0:15 · 1 click

To summarise: PRM is ideal for many queries in one environment. For a single query, though, it wastes effort on a whole roadmap.

(CLICK) This motivates tree-based planners. Phi Hong will now take over with the RRT family.

# Part 2 — Hoang Phi Hong (slides 26–60: the RRT family, informed sampling and our results, 11:29)

## 26 · Rapidly-exploring Random Trees

**Hong** · 6:37–6:43 · 0:06 · 0 clicks

Thank you, Nhat Tan. Now the second family: Rapidly-exploring Random Trees, for single queries.

## 27 · Trees instead of graphs

**Hong** · 6:43–6:59 · 0:16 · 3 clicks

LaValle's RRT answers one query by growing a tree from the start.

(CLICK) Every node except the root has one parent.

(CLICK) Once a branch connects to the goal, we follow parent pointers back to the root.

(CLICK) No graph search is needed.

## 28 · RRT step by step

**Hong** · 6:59–7:15 · 0:16 · 3 clicks

One iteration has four steps.

(CLICK) Sample a random configuration.

(CLICK) Find the nearest tree node. Steer towards the sample by at most a step eta.

(CLICK) If that motion is free, add the new node with the nearest node as its parent.

## 29 · RRT pseudocode

**Hong** · 7:15–7:33 · 0:18 · 3 clicks

Notice that we check the final segment, even within one step of the goal.

(CLICK) The inputs include a budget, the step, and goal bias.

(CLICK) When a free segment reaches the exact goal, we return the path.

(CLICK) On failure, we can still inspect the tree.

## 30 · Two tuning knobs: step size and goal bias

**Hong** · 7:33–7:49 · 0:16 · 1 click

The step eta sets the maximum extension; large steps may collide, and small steps may take longer to make progress.

(CLICK) Goal bias sometimes samples the goal itself; in E1 we used five percent for RRT and both star variants before success.

## 31 · Why RRT explores rapidly: Voronoi bias

**Hong** · 7:49–8:09 · 0:20 · 3 clicks

A sample selects the node in whose Voronoi cell it lands.

(CLICK) For uniform draws, a bigger cell inside the domain means more chances to extend.

(CLICK) Frontier nodes tend to have big cells, so the tree is pulled into unexplored space.

(CLICK) We still have to check that the motion is free.

## 32 · RRT guarantees

**Hong** · 8:09–8:25 · 0:16 · 1 click

RRT is probabilistically complete under the usual geometric assumptions: a path with clearance and a sampler that can explore the domain.

(CLICK) This is not a guarantee of optimal cost even if the tree keeps growing; our implementation returns the first path.

## 33 · RRT-Connect: two trees

**Hong** · 8:25–8:45 · 0:20 · 2 clicks

RRT-Connect grows two trees, from the start and from the goal.

(CLICK) Each iteration extends one tree, then greedily connects the other tree to the new node, and the trees swap roles.

(CLICK) It is still one of the fastest planners for a first solution, and it is OMPL's baseline in our project.

## 34 · EXTEND and CONNECT

**Hong** · 8:45–8:52 · 0:07 · 1 click

EXTEND returns one of three states: reached, advanced, or trapped.

(CLICK) CONNECT repeats EXTEND while the state is advanced.

## 35 · RRT-Connect pseudocode

**Hong** · 8:52–9:13 · 0:21 · 2 clicks

If the extension succeeds, we connect the other tree to the new node.

(CLICK) At the meeting state we join the halves in start-to-goal order, even after swapping the trees, and drop the duplicate state. Connect also stops at the time limit.

(CLICK) This gives a first path, not a guarantee of optimal cost.

## 36 · Path shortcutting

**Hong** · 9:13–9:31 · 0:18 · 3 clicks

RRT paths can be jagged.

(CLICK) If two waypoints can be joined by a free segment, we skip everything between them.

(CLICK) By the triangle inequality, that cannot make the path longer, but it does not guarantee an optimum.

(CLICK) E1 compares the planners without these shortcuts.

## 37 · RRT*: adding cost to the tree

**Hong** · 9:31–9:52 · 0:21 · 3 clicks

RRT star stores the cost of each tree path from the start.

(CLICK) Sampling, nearest and steer are as in RRT, but it considers nearby nodes when adding a vertex.

(CLICK) It chooses the cheapest feasible parent, then rewires neighbours.

(CLICK) It keeps searching after the first path and revisits earlier goal connections after rewiring.

## 38 · RRT*: choose parent, then rewire

**Hong** · 9:52–10:10 · 0:18 · 1 click

First, choose the cheapest feasible route to the new node, counting the parent cost and the new edge. Second, rewire neighbours if the route through the new node is cheaper and free.

(CLICK) An ancestor cannot be rewired under its descendant: the ancestor already costs no more.

## 39 · RRT* pseudocode (new step 4)

**Hong** · 10:10–10:30 · 0:20 · 3 clicks

The first loop chooses a parent, and the second loop rewires.

(CLICK) We start with the checked nearest extension and look only for a cheaper free parent.

(CLICK) We rewire neighbours only when the edge is free and the cost invariant permits a lower cost.

(CLICK) After a rewire we update the whole subtree.

## 40 · RRT* radius and complexity

**Hong** · 10:30–10:50 · 0:20 · 3 clicks

The radius limits which neighbours we consider.

(CLICK) We implement the original rule, capped by the step.

(CLICK) The uniform point model suggests about log n candidates, but sorting, index operations and rewiring add work.

(CLICK) The later proof uses a more slowly shrinking radius; our ablation measures costs at fixed budgets.

## 41 · RRT vs RRT*

**Hong** · 10:50–11:05 · 0:15 · 2 clicks

The map illustrates how rewiring removes detours.

(CLICK) The callouts use separate E1 trials on two-dimensional clutter.

(CLICK) RRT ends 56.4 percent above the exact optimum, RRT star 0.9 percent; RRT star makes about 148 times as many collision checks.

## 42 · But asymptotic optimality is slow

**Hong** · 11:05–11:26 · 0:21 · 2 clicks

Asymptotic optimality says nothing about a ten-second run.

(CLICK) In four-dimensional clutter, RRT star ends twenty-one point eight percent above the best known reference, not the exact optimum.

(CLICK) Compare that with zero point nine percent above the exact optimum in two-dimensional clutter; informed sampling targets the small region that can contain a better path.

## 43 · Informed RRT*: sample only where it can help

**Hong** · 11:26–11:53 · 0:27 · 3 clicks

After the first path, Informed RRT star samples only where improvement could occur.

(CLICK) The straight-line distance from start to x plus x to goal is a lower bound on any path through x.

(CLICK) The informed set keeps states where this bound beats the current best cost.

(CLICK) It is a hyperspheroid, an ellipse in two dimensions, with start and goal as foci; it shrinks as the solution improves.

## 44 · Proof: the informed set contains every improving state

**Hong** · 11:53–12:11 · 0:18 · 2 clicks

The proof is short.

(CLICK) If x lies on a path that beats the current best, the triangle inequality says the heuristic is at most that path's cost, which is strictly below c best.

(CLICK) So x is in the informed set, and states outside can never help.

## 45 · Sampling the hyperspheroid directly

**Hong** · 12:11–12:33 · 0:22 · 2 clicks

We want uniform targets in the part of the ellipsoid within the planning box.

(CLICK) Start with a uniform unit-ball draw, then stretch it along the principal axes.

(CLICK) Rotate onto the start-goal line and translate to the midpoint; reject draws outside the box, or propose from the box itself if it has the smaller volume.

## 46 · How much does informed sampling help?

**Hong** · 12:33–13:01 · 0:28 · 2 clicks

The chart gives analytic hit probabilities for an ellipsoid inside the box. In E3, nineteen of twenty-one cells with hits covered the formula in their pointwise ninety-five percent intervals.

(CLICK) At a cost of one point zero five times the straight-line bound, the hit rate is about one in fifteen in two dimensions.

(CLICK) In four dimensions it is about one in fifteen hundred. A hit is not necessarily a better path.

## 47 · Informed RRT*: what changes

**Hong** · 13:01–13:28 · 0:27 · 3 clicks

After the first path, draw an informed target, or skip the iteration if the sampler runs out of tries.

(CLICK) Before that first path, the search rule is the same as RRT star.

(CLICK) The focus is on improving the current path, not getting the first one faster.

(CLICK) Pruning at the first path and after each five-percent drop since the last prune trades a smaller tree for index rebuilds.

## 48 · BIT*: Batch Informed Trees

**Hong** · 13:28–13:45 · 0:17 · 3 clicks

BIT star is related work; we did not implement it.

(CLICK) Samples arrive in batches and form an implicit graph.

(CLICK) Edges are processed in order of potential solution cost, like A star, and collisions are checked lazily.

(CLICK) New batches come from the informed set.

## 49 · Selected related planners

**Hong** · 13:45–14:01 · 0:16 · 0 clicks

These are published approaches, not our benchmarks. AIT star and EIT star use a reverse search to refine their heuristic. VAMP speeds up motion validation with vectorisation, and FCIT star uses fast checking to search a fully connected informed graph.

## 50 · All planners at a glance

**Hong** · 14:01–14:13 · 0:12 · 0 clicks

Compare the search strategies and the guarantees under their stated assumptions. They do not all have the same running time. We measured the four RRT-family planners, not PRM or BIT star.

## 51 · Our project: what we measured

**Hong** · 14:13–14:18 · 0:05 · 0 clicks

Now our project: we implemented four planners and compared them against OMPL.

## 52 · Setup: 3 problem classes × 3 dimensions × 5 planners

**Hong** · 14:18–14:46 · 0:28 · 2 clicks

We used clutter, narrow passage and bug trap in two, three and four dimensions.

(CLICK) At each setting, five planners ran five times on each of ten held-out instances: 2,250 runs in total, with budgets of two, five or ten seconds by dimension. A visibility graph gives the exact 2D optimum; higher dimensions use the best cost found.

(CLICK) We report medians and interquartile ranges and rank timeouts last in the Holm-adjusted comparisons.

## 53 · Live demo: one 2D bug trap, 2 seconds each

**Hong** · 14:46–15:33 · 0:47 · 1 click

This saved figure uses one two-dimensional bug trap, with instance seed zero and planner seed one. I'll run the same setup with two seconds per planner

> **(DEMO) — live run, about 25 s.** Alt + Tab to the prepared terminal and press Enter on
>
> ```powershell
> python examples/demo.py
> ```
>
> When the four result lines appear, Alt + Tab to the picture `examples\demo.png` and point at the four
> panels from left to right (RRT, RRT-Connect, RRT*, Informed RRT*). Then Alt + Tab back to the slides
> and continue. Setup: "Before recording" at the top of this file.

.

(CLICK) The saved cost ratios in planner order are 1.913, 1.661, 1.030 and 1.015. This is one illustration, and the timed costs can vary when we run it live.

## 54 · First solution: success in the narrow passage

**Hong** · 15:33–15:57 · 0:24 · 3 clicks

In the four-dimensional passage OMPL solves all fifty runs, our Connect ninety percent, and both star variants sixty-two percent each.

(CLICK) Across E1 we solved 2,144 of 2,250 runs.

(CLICK) OMPL was significantly faster than our Connect in that passage, with medians of 0.462 and 1.637 seconds.

(CLICK) In clutter all runs solved and the medians ranged from one to eleven milliseconds.

## 55 · Solution quality after the first path

**Hong** · 15:57–16:21 · 0:24 · 3 clicks

Each unstarred planner keeps its first path, though a group median can change as more runs solve.

(CLICK) In four-dimensional clutter, Informed RRT star finishes at 1.002 times the best known reference.

(CLICK) RRT star finishes at 1.218 times that reference.

(CLICK) The informed median was lower in all nine timeout-ranked comparisons, significantly in eight; the four-dimensional passage had adjusted p of 0.0878.

## 56 · Final cost gap to the reference

**Hong** · 16:21–16:48 · 0:27 · 3 clicks

These are median gaps among successful runs, measured against the exact optimum in two dimensions and the best known reference in four.

(CLICK) In two-dimensional clutter, Informed RRT star ends one tenth of a percent above the exact optimum.

(CLICK) In four-dimensional clutter, its reference gap is 0.2 percent versus 21.8 percent for RRT star.

(CLICK) The first-solution planners range from 30.2 to 202.9 percent above their references across E1.

## 57 · E2 profile: neighbour queries take the largest share

**Hong** · 16:48–17:08 · 0:20 · 3 clicks

This profiles three C1 runs per row at thirty-two thousand iterations with the kd-tree.

(CLICK) Nearest and radius queries together took about forty-two to sixty-eight percent before rounding.

(CLICK) Collision checking took twelve to thirty-three percent on boxes.

(CLICK) Sampling took one to seven percent; this is not a profile of robot arms.

## 58 · E4 ablation: radius and sampling affect final cost

**Hong** · 17:08–17:34 · 0:26 · 3 clicks

E4 solved 872 of 960 runs; this table shows the four-dimensional cells.

(CLICK) Halving the default gamma raised the clutter median to 2.195 times the reference within ten seconds, not proof of convergence failure.

(CLICK) Uniform RRT star, which also disables pruning, finished at 1.212 in clutter.

(CLICK) In the passage, brute-force neighbours lowered the median cost to 1.032 and the median first time from 3.726 to 1.368 seconds.

## 59 · Conclusions

**Hong** · 17:34–18:00 · 0:26 · 3 clicks

Sampling avoids constructing an explicit grid.

(CLICK) In the four-dimensional passage, OMPL solved all fifty runs and our Connect solved forty-five.

(CLICK) Rewiring brings RRT star within zero point nine percent of the exact optimum in two-dimensional clutter, against 56.4 percent for RRT.

(CLICK) Informed RRT star had lower final medians in all nine tests, eight significant; we tested point robots among boxes, not BIT star or robot arms.

## 60 · References

**Hong** · 18:00–18:06 · 0:06 · 0 clicks

These are our main references; the full list is in the report. Thank you for watching.
