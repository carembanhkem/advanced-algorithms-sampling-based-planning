# Topic 1 · Sampling-Based Motion Planning — presentation transcript

Recorded video, 16:17 in total at 150 words per minute: Nhat Tan 6:34 on slides 1–25, Phi Hong 9:43 on slides 26–60. 113 animation clicks in all. Generated from the speaker notes in `slides/content_tan.js` and `slides/content_hong.js` by `slides/build_deck.js` and `slides/animate.py`; edit the notes or the scripts, not this file. (CLICK) marks the next animation step; (DEMO) marks the live demo.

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
| 18 | Our kd-tree: measured speed-up | Tan | 4:22–4:42 | 2 |
| 19 | Expansion phase | Tan | 4:42–4:56 | 2 |
| 20 | Query phase | Tan | 4:56–5:12 | 2 |
| 21 | Why PRM is probabilistically complete | Tan | 5:12–5:34 | 3 |
| 22 | PRM is not asymptotically optimal | Tan | 5:34–5:50 | 1 |
| 23 | PRM*: a shrinking connection radius | Tan | 5:50–6:10 | 2 |
| 24 | PRM family: complexity | Tan | 6:10–6:19 | 0 |
| 25 | PRM: summary | Tan | 6:19–6:34 | 1 |
| 26 | Rapidly-exploring Random Trees | Hong | 6:34–6:40 | 0 |
| 27 | Trees instead of graphs | Hong | 6:40–6:54 | 3 |
| 28 | RRT step by step | Hong | 6:54–7:10 | 3 |
| 29 | RRT pseudocode | Hong | 7:10–7:25 | 2 |
| 30 | Two tuning knobs: step size and goal bias | Hong | 7:25–7:39 | 1 |
| 31 | Why RRT explores rapidly: Voronoi bias | Hong | 7:39–7:52 | 2 |
| 32 | RRT guarantees | Hong | 7:52–8:00 | 1 |
| 33 | RRT-Connect: two trees | Hong | 8:00–8:20 | 2 |
| 34 | EXTEND and CONNECT | Hong | 8:20–8:27 | 1 |
| 35 | RRT-Connect pseudocode | Hong | 8:27–8:43 | 2 |
| 36 | Path shortcutting | Hong | 8:43–8:56 | 2 |
| 37 | RRT*: adding cost to the tree | Hong | 8:56–9:14 | 3 |
| 38 | RRT*: choose parent, then rewire | Hong | 9:14–9:32 | 1 |
| 39 | RRT* pseudocode (new step 4) | Hong | 9:32–9:47 | 2 |
| 40 | RRT* radius and complexity | Hong | 9:47–10:04 | 2 |
| 41 | RRT vs RRT* | Hong | 10:04–10:24 | 2 |
| 42 | But asymptotic optimality is slow | Hong | 10:24–10:44 | 2 |
| 43 | Informed RRT*: sample only where it can help | Hong | 10:44–11:08 | 3 |
| 44 | Proof: the informed set contains every improving state | Hong | 11:08–11:26 | 2 |
| 45 | Sampling the hyperspheroid directly | Hong | 11:26–11:43 | 2 |
| 46 | How much does informed sampling help? | Hong | 11:43–12:05 | 2 |
| 47 | Informed RRT*: what changes | Hong | 12:05–12:20 | 3 |
| 48 | BIT*: Batch Informed Trees | Hong | 12:20–12:36 | 3 |
| 49 | State of the art | Hong | 12:36–12:50 | 0 |
| 50 | All planners at a glance | Hong | 12:50–13:04 | 0 |
| 51 | Our project: what we measured | Hong | 13:04–13:09 | 0 |
| 52 | Setup: 3 problem classes × 3 dimensions × 5 planners | Hong | 13:09–13:29 | 2 |
| 53 | Live demo: one bug-trap problem, 2 seconds each | Hong | 13:29–14:08 | 1 + demo |
| 54 | First solution: RRT-Connect is the most reliable | Hong | 14:08–14:27 | 2 |
| 55 | Solution quality: only the star planners keep improving | Hong | 14:27–14:53 | 3 |
| 56 | Gap to the optimum: the informed advantage grows with d | Hong | 14:53–15:13 | 3 |
| 57 | Where the time goes: neighbour search, not collisions | Hong | 15:13–15:32 | 2 |
| 58 | Ablation: the radius bound and informed sampling matter | Hong | 15:32–15:50 | 2 |
| 59 | Conclusions | Hong | 15:50–16:11 | 3 |
| 60 | References | Hong | 16:11–16:17 | 0 |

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

# Part 1 — Nguyen Nhat Tan (slides 1–25: foundations and PRM, 6:34)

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

**Tan** · 4:22–4:42 · 0:20 · 2 clicks

We measured our own kd-tree against brute force.

(CLICK) At a million points it is eighty-six times faster in two dimensions and fifty-three times in four. But below about sixteen thousand points brute force wins, because the tree has overhead.

(CLICK) The gap shrinks with dimension, exactly as the theory warns.

## 19 · Expansion phase

**Tan** · 4:42–4:56 · 0:14 · 2 clicks

The expansion phase targets difficult regions.

(CLICK) Nodes with few neighbours or many failed connections get high weight.

(CLICK) From such a node we perform a random bounce walk, adding nodes that can bridge separate components.

## 20 · Query phase

**Tan** · 4:56–5:12 · 0:16 · 2 clicks

To answer a query we connect start and goal to several nearby vertices and run A star with the straight-line heuristic.

(CLICK) The result is the shortest path in the graph.

(CLICK) Note: that is not the shortest path in configuration space.

## 21 · Why PRM is probabilistically complete

**Tan** · 5:12–5:34 · 0:22 · 3 clicks

Why does PRM eventually succeed?

(CLICK) Take a solution path with some clearance and cover it with small balls.

(CLICK) If every ball holds a sample, consecutive samples connect. Each ball is missed with probability that decays exponentially in n.

(CLICK) But the clearance appears to the power d, so narrow passages in high dimension stay hard.

## 22 · PRM is not asymptotically optimal

**Tan** · 5:34–5:50 · 0:16 · 1 click

More samples do not make PRM optimal. It keeps the first route it finds, and with a fixed number of neighbours its connections stay too local.

(CLICK) A fixed radius is optimal but quadratic. The answer is a radius that shrinks slowly.

## 23 · PRM*: a shrinking connection radius

**Tan** · 5:50–6:10 · 0:20 · 2 clicks

PRM star connects each vertex to everything within a radius that shrinks like log n over n, to the power one over d.

(CLICK) The constant gamma depends on the free volume.

(CLICK) This keeps about log n neighbours, the threshold for connectivity, so PRM star is optimal at n log n cost.

## 24 · PRM family: complexity

**Tan** · 6:10–6:19 · 0:09 · 0 clicks

In summary, only the fixed radius and PRM star are asymptotically optimal, and only PRM star achieves it at n log n cost.

## 25 · PRM: summary

**Tan** · 6:19–6:34 · 0:15 · 1 click

To summarise: PRM is ideal for many queries in one environment. For a single query, though, it wastes effort on a whole roadmap.

(CLICK) This motivates tree-based planners. Phi Hong will now take over with the RRT family.

# Part 2 — Hoang Phi Hong (slides 26–60: the RRT family, informed sampling and our results, 9:43)

## 26 · Rapidly-exploring Random Trees

**Hong** · 6:34–6:40 · 0:06 · 0 clicks

Thank you, Nhat Tan. Now the second family: Rapidly-exploring Random Trees, for single queries.

## 27 · Trees instead of graphs

**Hong** · 6:40–6:54 · 0:14 · 3 clicks

LaValle's RRT answers one query by growing a tree from the start.

(CLICK) Each node has one parent.

(CLICK) Once a branch reaches the goal, we follow parent pointers back to the root.

(CLICK) No graph search is needed.

## 28 · RRT step by step

**Hong** · 6:54–7:10 · 0:16 · 3 clicks

One iteration has four steps.

(CLICK) Sample a random configuration.

(CLICK) Find the nearest tree node. Steer towards the sample by at most a step eta.

(CLICK) If that motion is free, add the new node with the nearest node as its parent.

## 29 · RRT pseudocode

**Hong** · 7:10–7:25 · 0:15 · 2 clicks

Here is the full algorithm.

(CLICK) Its parameters are an iteration budget K, the step eta and the goal bias.

(CLICK) It returns the path and the tree, and plotting the tree is the best way to debug a failure.

## 30 · Two tuning knobs: step size and goal bias

**Hong** · 7:25–7:39 · 0:14 · 1 click

Two knobs matter most. The step eta: too large and motions keep colliding, too small and we need many iterations.

(CLICK) And the goal bias: sometimes we sample the goal itself, which pulls the tree towards it.

## 31 · Why RRT explores rapidly: Voronoi bias

**Hong** · 7:39–7:52 · 0:13 · 2 clicks

Why is RRT rapidly exploring?

(CLICK) A node is extended exactly when the sample falls in its Voronoi cell.

(CLICK) Frontier nodes own huge cells, shown dark, so the tree is pulled into unexplored space.

## 32 · RRT guarantees

**Hong** · 7:52–8:00 · 0:08 · 1 click

RRT is probabilistically complete.

(CLICK) But it is not asymptotically optimal: edges never change, so the first zig-zag path is kept forever.

## 33 · RRT-Connect: two trees

**Hong** · 8:00–8:20 · 0:20 · 2 clicks

RRT-Connect grows two trees, from the start and from the goal.

(CLICK) Each iteration extends one tree, then greedily connects the other tree to the new node, and the trees swap roles.

(CLICK) It is still one of the fastest planners for a first solution, and it is OMPL's baseline in our project.

## 34 · EXTEND and CONNECT

**Hong** · 8:20–8:27 · 0:07 · 1 click

EXTEND returns one of three states: reached, advanced, or trapped.

(CLICK) CONNECT repeats EXTEND while the state is advanced.

## 35 · RRT-Connect pseudocode

**Hong** · 8:27–8:43 · 0:16 · 2 clicks

If the extension did not fail, we connect the other tree to the new node.

(CLICK) If it reaches it, the trees meet and we join the two halves.

(CLICK) The greedy connect is fast, but the guarantees are those of RRT.

## 36 · Path shortcutting

**Hong** · 8:43–8:56 · 0:13 · 2 clicks

RRT paths are jagged, but shortcutting helps cheaply.

(CLICK) If two path points can be joined by a free segment, we skip everything between them.

(CLICK) The result is shorter and smoother, but not optimal.

## 37 · RRT*: adding cost to the tree

**Hong** · 8:56–9:14 · 0:18 · 3 clicks

RRT star makes RRT asymptotically optimal.

(CLICK) Each node stores its cost-to-come, the cost of its tree path from the start.

(CLICK) Sampling, nearest and steer are unchanged.

(CLICK) Only adding the node changes: it looks at all nodes within a radius, chooses a parent, and rewires.

## 38 · RRT*: choose parent, then rewire

**Hong** · 9:14–9:32 · 0:18 · 1 click

First, choose parent: among the neighbours, q new connects to the one with the lowest cost through it, not simply the nearest.

(CLICK) Second, rewire: any neighbour that becomes cheaper through q new switches its parent to q new, so the structure stays a tree.

## 39 · RRT* pseudocode (new step 4)

**Hong** · 9:32–9:47 · 0:15 · 2 clicks

The first loop keeps the cheapest free parent.

(CLICK) The second loop switches parents whenever going through q new is cheaper.

(CLICK) Because every cost equals its parent's cost plus the edge, a rewire must update the whole subtree.

## 40 · RRT* radius and complexity

**Hong** · 9:47–10:04 · 0:17 · 2 clicks

The radius follows the same law as PRM star, capped by the step.

(CLICK) It gives about log n neighbours, so n samples cost n log n.

(CLICK) The constant gamma must exceed a bound; later we show what happens when it does not.

## 41 · RRT vs RRT*

**Hong** · 10:04–10:24 · 0:20 · 2 clicks

On the same map, RRT's tree is chaotic and its path jagged, while RRT star grows straight rays from the start.

(CLICK) In our runs on two-dimensional clutter, RRT ends fifty-six percent above the true optimum, RRT star less than one percent.

(CLICK) The price: almost three hundred times more motion checks.

## 42 · But asymptotic optimality is slow

**Hong** · 10:24–10:44 · 0:20 · 2 clicks

Asymptotic optimality is a statement about infinity.

(CLICK) In our four-dimensional clutter runs, RRT star is still twenty percent above the optimum after ten seconds, and the gap grows with dimension. The reason: after a first solution, most uniform samples land where they cannot help.

(CLICK) Informed sampling attacks exactly this.

## 43 · Informed RRT*: sample only where it can help

**Hong** · 10:44–11:08 · 0:24 · 3 clicks

Informed RRT star samples only where improvement is possible.

(CLICK) The straight-line distance from start to x plus x to goal is a lower bound on any path through x.

(CLICK) The informed set keeps states where this bound beats the current best cost.

(CLICK) It is an ellipse with start and goal as foci, and it shrinks as the solution improves.

## 44 · Proof: the informed set contains every improving state

**Hong** · 11:08–11:26 · 0:18 · 2 clicks

The proof is short.

(CLICK) If x lies on a path that beats the current best, the triangle inequality says the heuristic is below that path's cost, which is below c best.

(CLICK) So x is in the informed set, and states outside can never help.

## 45 · Sampling the hyperspheroid directly

**Hong** · 11:26–11:43 · 0:17 · 2 clicks

We do not use rejection sampling, which becomes hopeless.

(CLICK) We draw a uniform point in the unit ball, stretch it to the ellipsoid's radii, rotate it onto the start-goal line and translate it to the centre.

(CLICK) Every sample lands inside the informed set.

## 46 · How much does informed sampling help?

**Hong** · 11:43–12:05 · 0:22 · 2 clicks

How much does this help?

(CLICK) The informed set's volume has a closed form, so we know the chance that a uniform sample is useful. Near the optimum it is one in fifteen in two dimensions, but one in fifteen hundred in four, and it keeps falling exponentially.

(CLICK) We checked the formula by simulation and it matches.

## 47 · Informed RRT*: what changes

**Hong** · 12:05–12:20 · 0:15 · 3 clicks

Very little code changes.

(CLICK) Until the first solution it is exactly RRT star.

(CLICK) Afterwards it samples from the ellipsoid and prunes nodes that can no longer help.

(CLICK) The guarantees are the same, but convergence is much faster.

## 48 · BIT*: Batch Informed Trees

**Hong** · 12:20–12:36 · 0:16 · 3 clicks

BIT star combines sampling with heuristic search.

(CLICK) Samples arrive in batches and form an implicit graph.

(CLICK) Edges are processed in order of potential solution cost, like A star, and collisions are checked lazily.

(CLICK) New batches come from the informed set.

## 49 · State of the art

**Hong** · 12:36–12:50 · 0:14 · 0 clicks

Current research builds on these ideas. AIT star and EIT star learn a better heuristic with a reverse search. VAMP shows engineering matters: vectorised checking is hundreds of times faster, which FCIT star exploits.

## 50 · All planners at a glance

**Hong** · 12:50–13:04 · 0:14 · 0 clicks

All tree planners have the same asymptotic time with a kd-tree. So the practical differences come from constants: how many samples are useful and how many collision checks we do. That is what we measured.

## 51 · Our project: what we measured

**Hong** · 13:04–13:09 · 0:05 · 0 clicks

Now our project: we implemented four planners and compared them against OMPL.

## 52 · Setup: 3 problem classes × 3 dimensions × 5 planners

**Hong** · 13:09–13:29 · 0:20 · 2 clicks

We built three problem classes: random clutter, a narrow passage, and a bug trap, each in two, three and four dimensions.

(CLICK) Five planners, including OMPL's RRT-Connect, ran fifty times per setting: two thousand two hundred and fifty runs.

(CLICK) In two dimensions we know the exact optimum from a visibility graph.

## 53 · Live demo: one bug-trap problem, 2 seconds each

**Hong** · 13:29–14:08 · 0:39 · 1 click

Let me first show it running.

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

(CLICK) Now the full results.

## 54 · First solution: RRT-Connect is the most reliable

**Hong** · 14:08–14:27 · 0:19 · 2 clicks

For the first solution, the two-tree planner wins.

(CLICK) In the four-dimensional narrow passage, OMPL's RRT-Connect solves every run, ours ninety-four percent, and RRT star eighty percent. OMPL also finds its path five times sooner than RRT star.

(CLICK) In open clutter every planner finds a path within milliseconds.

## 55 · Solution quality: only the star planners keep improving

**Hong** · 14:27–14:53 · 0:26 · 3 clicks

For quality it is the opposite.

(CLICK) The flat lines are RRT and RRT-Connect: they stop at their first path.

(CLICK) RRT star keeps improving, and Informed RRT star improves fastest: in four-dimensional clutter it ends at one point zero zero two times the best known cost, while RRT star is still twenty percent above.

(CLICK) Informed RRT star wins in all nine settings, and every difference is significant.

## 56 · Gap to the optimum: the informed advantage grows with d

**Hong** · 14:53–15:13 · 0:20 · 3 clicks

Here is the gap to the optimum for every planner.

(CLICK) In two-dimensional clutter Informed RRT star ends one tenth of a percent from the exact optimum.

(CLICK) In four dimensions its gap is a hundred times smaller than RRT star's.

(CLICK) The single-path planners stay thirty to two hundred percent above.

## 57 · Where the time goes: neighbour search, not collisions

**Hong** · 15:13–15:32 · 0:19 · 2 clicks

Where does the time go? Not where textbooks say.

(CLICK) With our cheap exact collision test, most time goes into neighbour search: forty-one to sixty-eight percent.

(CLICK) Collision checking takes twelve to thirty-three percent, and the informed sampler itself is almost free. That is why a fast kd-tree matters.

## 58 · Ablation: the radius bound and informed sampling matter

**Hong** · 15:32–15:50 · 0:18 · 2 clicks

Finally we switched parts off one at a time, in four-dimensional clutter.

(CLICK) Halving the radius constant below the theoretical bound is fatal: the cost stalls at more than twice the optimum, exactly as the theory predicts. Removing informed sampling costs seventeen percent.

(CLICK) Everything else barely matters.

## 59 · Conclusions

**Hong** · 15:50–16:11 · 0:21 · 3 clicks

To conclude. Sampling scales where grids cannot.

(CLICK) Two trees find a first path fastest.

(CLICK) Rewiring buys optimality, and informed sampling makes it practical in higher dimension, exactly as the theory predicts.

(CLICK) Our limits: up to four dimensions, box obstacles, and no BIT star. All code, data and fifty tests are in our repository.

## 60 · References

**Hong** · 16:11–16:17 · 0:06 · 0 clicks

These are our main references; the full list is in the report. Thank you for watching.
