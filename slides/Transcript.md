# Transcript — Sampling-Based Motion Planning (Topic 1)

Read along with `Topic1_Sampling_Based_Planning.pptx`. The same text is in each slide's speaker notes.

Total: 60 slides, 3358 words ≈ 22 minutes at 150 words/min.
Speakers: **Nguyen Nhat Tan** slides 1–30 (Foundations + PRM) · **Hoang Phi Hong** slides 31–60 (RRT family).


## Nguyen Nhat Tan

### Slide 1 — Sampling-Based Motion Planning

Hello everyone, we are Nhat Tan and Phi Hong. In this presentation we explain sampling-based motion planning, the topic of our course project. We start from the basic question of how a robot finds a collision-free path, build up Probabilistic Roadmaps, then Rapidly-exploring Random Trees, and finish with the informed and batch planners that our project implements and evaluates.

### Slide 2 — Roadmap of this talk

The talk has four parts. First the foundations: what the planning problem is and what guarantees we can hope for. Second, Probabilistic Roadmaps, which build a graph once and answer many queries. Third, the RRT family, which grows trees for a single query. Finally, informed and batch planners, and how our project evaluates them.

### Slide 3 — The motion planning problem

The motion planning problem is simple to state. We have a robot, some obstacles, a start configuration and a goal region. We want a continuous path that never collides. In optimal planning we also want the path with minimum cost, which in our project is the path length. The same question appears for mobile robots, drones and robot arms.

### Slide 4 — Configuration space

We plan in configuration space. A configuration lists every degree of freedom of the robot, for example x, y and heading, or all joint angles of an arm. The obstacle region holds every configuration in collision, and free space is the rest. In this space the robot is just a point and obstacles grow by the robot's shape, so planning becomes finding a curve inside free space.

### Slide 5 — Why complete planning does not scale

Why not just discretise and run A star? Because the number of cells grows exponentially with dimension. With one hundred cells per axis, two dimensions give ten thousand cells, but seven dimensions give ten to the fourteen. This is not just bad luck: general motion planning is PSPACE-hard, and even shortest paths among three-dimensional polyhedra are NP-hard.

### Slide 6 — Three ways to make planning tractable

There are three classic escapes. We can reduce the dimension, for example ignoring orientation for a round robot. We can restrict the search to a few configurations, at the risk of missing narrow passages. Or we can relax the guarantees: accept completeness and optimality only in probability. Sampling-based planners take this third route, and keep searching the whole space.

### Slide 7 — The sampling-based idea

The key idea is to never compute the obstacle region explicitly. A collision checker answers one question: is this configuration, or this short motion, free? We draw random configurations, keep the free ones and connect nearby ones. Everything we build later is made of four operations: sampling, nearest-neighbour search, steering and collision checking.

### Slide 8 — Guarantees vocabulary

We will use four guarantees. A complete planner always answers correctly in finite time. A resolution-complete planner does so at a given grid resolution. A probabilistically complete planner finds a path with probability approaching one as samples grow. An asymptotically optimal planner's best cost converges to the optimum with probability one.

### Slide 9 — Probabilistic Roadmaps

Let us start with the first sampling-based planner: the Probabilistic Roadmap, or PRM.

### Slide 10 — PRM at a glance

PRM was introduced by Kavraki and colleagues in 1996. We scatter random free configurations, connect configurations that are close, and obtain a graph that captures the free space. When someone asks for a path, we attach the start and goal to this graph and run a graph search. Because the roadmap is reused, PRM is a multi-query planner.

### Slide 11 — Three phases

PRM has three phases. In the learning phase we build the roadmap. The optional expansion phase adds samples around difficult regions, such as narrow passages, to connect separate parts of the graph. In the query phase we connect the start and goal and run A star or Dijkstra.

### Slide 12 — Learning phase

Here is the learning phase. First we draw samples and keep only collision-free ones until we have N vertices. Then for each vertex we look at its neighbours and ask the local planner whether the connecting motion is free. Each free connection becomes an edge. Each line hides a design choice, which the next slides discuss.

### Slide 13 — What the roadmap stores

A detail that matters for memory: the roadmap stores vertices and edges as pairs, not the actual motions. When we need the motion we call the local planner again. This only works if the local planner is deterministic, so that the same pair always gives the same, already-validated motion.

### Slide 14 — Sampling I: uniform is not always uniform

Random sampling sounds trivial, but it is not. For positions, sampling each coordinate uniformly is fine. For orientations it is not: choosing latitude and longitude uniformly puts too many points at the poles, as on the left. The correct method, on the right, samples the sine of latitude uniformly. For full 3D rotations we sample uniform quaternions.

### Slide 15 — Sampling II: the narrow-passage problem

The most famous weakness of uniform sampling is the narrow passage. The chance of a sample landing somewhere is proportional to the volume of that region, so a thin passage is almost never hit. The roadmap splits into components, shown in different colours, and the query fails even though a path exists.

### Slide 16 — Sampling III: biased samplers

Biased samplers fix this. The Gaussian sampler keeps samples near obstacle boundaries. The bridge test is smarter: it picks two colliding points and keeps their midpoint if it is free, which happens mostly inside narrow passages. We should still mix in some uniform samples, otherwise we can lose probabilistic completeness.

### Slide 17 — Sampling IV: quasi-random and grid sampling

Even uniform random points are not evenly spread: they form clumps and holes by chance. Quasi-random sequences such as Halton and Sobol fill the space evenly, which lowers dispersion. Grid jittering, one random sample per cell, also balances coverage, but like any grid it does not scale to high dimension.

### Slide 18 — The local planner

The local planner proposes the motion between two configurations. For a holonomic robot this is a straight line; for a car-like robot it is a curve. We prefer deterministic local planners so we store only edge pairs, and fast ones, because they are called for every candidate edge. The final path can be smoothed afterwards.

### Slide 19 — Checking an edge for collisions

To validate an edge we discretise the motion and check each point. If the step is too large we may jump over a thin wall, as here: every checked point is free, yet the segment crosses the obstacle. If it is too small, collision checking dominates runtime. Bisection order finds collisions earlier. For box obstacles we can even test segments exactly.

### Slide 20 — What does 'close' mean? Distance metrics

Neighbours depend on a distance metric. In R^d we use the Euclidean distance, which is what our project needs. With orientation we add a weighted angle term, handling wrap-around. The most faithful measure is the area swept by the robot, or the time to move, but it is expensive to compute.

### Slide 21 — Nearest neighbours: brute force vs kd-tree

Finding neighbours naively means comparing with every vertex, which costs order n squared for the whole roadmap. A kd-tree splits the points at the median, alternating coordinates. A query goes down to the leaf containing the point and backtracks only where the search ball crosses a splitting plane. Grid cells and spatial hashing are alternatives.

### Slide 22 — kd-tree cost and the curse of dimensionality

Building a balanced kd-tree costs n log n. Nearest-neighbour queries take logarithmic time on average in low dimension, plus the number of reported points for k-nearest or radius queries. In high dimension the pruning stops working and queries approach linear time, so large planners switch to approximate nearest neighbours.

### Slide 23 — Expansion phase

The expansion phase targets difficult regions. Each node gets a weight: high if it has few neighbours, if it is far from other components, or if the local planner often failed from it. We pick nodes with probability proportional to weight and perform a random bounce walk, adding new nodes that can bridge separate components.

### Slide 24 — Query phase

In the query phase we connect the start and goal to several nearby roadmap vertices with the local planner, then run A star with the Euclidean heuristic, which is admissible and consistent. The result is the shortest path in the graph, which is not necessarily the shortest path in configuration space.

### Slide 25 — When the query fails

If the query fails, the roadmap is probably too sparse. We do not restart: we keep adding samples to the existing graph. Learning and querying can even run in parallel. Lazy PRM goes further, postponing edge collision checks until an edge appears on a candidate shortest path, which saves most of the checking cost.

### Slide 26 — Why PRM is probabilistically complete

Why does PRM eventually succeed? Take a solution path with some clearance. Cover it with small balls. If every ball contains a sample, consecutive samples can be connected. Each ball is missed with probability decaying exponentially in n, so failure goes to zero. Note the clearance to the power d: narrow passages in high dimension remain hard.

### Slide 27 — PRM is not asymptotically optimal

More samples do not make PRM optimal. The original PRM only connects vertices in different components, so it builds a forest and keeps the first route it finds. With a fixed number of neighbours, connections become too local. A fixed radius is optimal but connects to a growing number of neighbours, which is quadratic. The answer is a radius that shrinks slowly.

### Slide 28 — PRM*: a shrinking connection radius

PRM star connects each vertex to all vertices within a radius that shrinks like log n over n to the power one over d. The constant gamma depends on the free-space volume and the unit-ball volume. This radius keeps about log n neighbours, the threshold from random geometric graph theory that guarantees connectivity, so PRM star is asymptotically optimal at n log n cost.

### Slide 29 — PRM family: complexity

This table summarises the PRM family. All variants with logarithmic or constant neighbourhoods build in n log n time with a kd-tree. Only the fixed radius and PRM star are asymptotically optimal, and PRM star is the one that achieves it without quadratic cost.

### Slide 30 — PRM: summary

To summarise PRM: the roadmap is reusable, which is ideal for many queries in the same environment, and the algorithm is simple and parallel. But for a single query we waste effort building a whole roadmap, and narrow passages remain a problem. This motivates tree-based planners.


## Hoang Phi Hong

### Slide 31 — Rapidly-exploring Random Trees

Now we move to the second family: Rapidly-exploring Random Trees.

### Slide 32 — Single-query vs multi-query

Before 1998, single queries were often answered with potential fields or bug algorithms, while roadmaps served repeated queries. LaValle's RRT changed this: it answers one query quickly by growing a tree from the start, exploring only what it needs, without building a full roadmap.

### Slide 33 — Trees instead of graphs

A tree is simpler than a graph: each node has exactly one parent, and the root is the start. Once a branch reaches the goal, we just follow parent pointers back to the root and reverse the list. No graph search is needed.

### Slide 34 — RRT step by step

One RRT iteration has four steps. Sample a random configuration. Find the nearest node in the tree. Steer from that node toward the sample, but only for a maximum step eta; the point reached is q new. If the motion is collision-free, add q new with q near as its parent. The random sample itself is thrown away.

### Slide 35 — RRT pseudocode

Here is the complete algorithm. Notice the inputs: the configuration space, obstacles, a maximum number of iterations K, the step eta and the goal bias. The output is the path and the tree. Visualising the tree is the best way to understand why a run failed.

### Slide 36 — Trick 1: the step size η

The first trick is the step size eta. If it is too large, long motions keep hitting obstacles in cluttered maps and samples are wasted. If it is too small, the tree needs very many iterations and we lose the speed advantage. Eta should match the scale of the environment.

### Slide 37 — Trick 2: goal bias

The second trick is goal bias. Hitting the goal region by pure chance is rare, so with a small probability we use the goal itself as the sample. The tree is then pulled toward the goal while still exploring. In open environments a larger bias works well; in cluttered ones keep it small.

### Slide 38 — Why RRT explores rapidly: Voronoi bias

Why is RRT rapidly exploring? A node is extended exactly when the random sample falls in its Voronoi cell. Frontier nodes have huge cells, shown dark here, while interior nodes have tiny ones. So the tree is strongly pulled toward unexplored space. This Voronoi bias is RRT's main strength.

### Slide 39 — RRT parameters cheat sheet

This table collects the RRT parameters: an iteration or time budget, so the planner stops when there is no solution; the step size; the goal bias; the distance metric with its nearest-neighbour structure; and the local planner with its collision-checking resolution.

### Slide 40 — RRT guarantees

RRT is probabilistically complete: as iterations grow it covers free space and finds a path with probability approaching one. But it is not asymptotically optimal. Edges are never changed, so the first, zig-zag path is never improved. Karaman and Frazzoli proved that RRT's cost converges to a suboptimal value with probability one.

### Slide 41 — RRT-Connect: two trees

RRT-Connect grows two trees, one from the start and one from the goal. Each iteration extends one tree toward a random sample, then greedily tries to connect the other tree to the new node. Then the trees swap roles. It needs no goal bias and is still one of the fastest planners for finding a first solution.

### Slide 42 — EXTEND and CONNECT

EXTEND returns one of three states. Reached means we arrived exactly at the target. Advanced means we moved one step toward it. Trapped means the motion collided and nothing was added. CONNECT simply repeats EXTEND while the result is Advanced, so it stops when it reaches the target or gets trapped.

### Slide 43 — RRT-Connect pseudocode

Here is the pseudocode. Extend tree A toward a random sample. If that did not fail, call CONNECT on tree B toward the new node. If CONNECT reaches it, the trees meet and we join the two half paths. Otherwise swap the trees and continue. The greedy connect gives fast first solutions, but the guarantees are the same as RRT.

### Slide 44 — Path shortcutting

RRT paths are jagged, but a cheap post-processing step helps a lot. We keep two pointers on the path and try to connect them directly; if the straight segment is free we skip all the waypoints in between. The result has far fewer waypoints and is shorter and smoother. It is good enough in practice, but not optimal.

### Slide 45 — RRT*: adding cost to the tree

RRT star makes RRT asymptotically optimal. To optimise, we first need costs: each node stores its cost-to-come g, the cost of the tree path from the start. The sampling, nearest and steer steps are unchanged; only the step that adds the new node changes. It now looks at all nodes within a radius and does two things: choose a parent and rewire.

### Slide 46 — RRT*: choose parent, then rewire

First, choose parent: among the neighbours within the radius, connect q new to the one that minimises cost-to-come plus edge cost, not simply to the nearest node. Second, rewire: for every neighbour, if going through q new is cheaper than its current path, change its parent to q new and remove the old edge, so the structure stays a tree.

### Slide 47 — RRT* pseudocode (new step 4)

In pseudocode, the choose-parent loop scans the near set and keeps the cheapest collision-free parent. The rewire loop scans the near set again and switches parents whenever the path through q new is cheaper. An important invariant is that every node's cost equals its parent's cost plus the edge cost, so a rewire must update the costs of the whole subtree.

### Slide 48 — RRT* radius and complexity

The radius follows the same law as PRM star, capped by the step size. It gives about log n neighbours, so each iteration costs logarithmic time for the near query plus logarithmically many collision checks, and n samples cost n log n overall. The constant gamma is a trade-off: too small converges slowly, too large makes iterations expensive.

### Slide 49 — RRT vs RRT*

Here is the difference on the same map and seed. RRT's tree is chaotic and its path is long and jagged. RRT star's tree looks like straight rays from the start, because every node is connected through the cheapest route, and the path hugs the obstacle corner. The price is more computation per iteration.

### Slide 50 — Asymptotic optimality is slow

Asymptotic optimality is a statement about infinity; it says nothing about how fast we converge. After the first solution, most uniform samples land in places that cannot possibly improve it, so they are wasted work. And the useful region becomes exponentially small as dimension grows. Informed sampling attacks exactly this problem.

### Slide 51 — Informed RRT*: sample only where it can help

Informed RRT star, by Gammell and colleagues, samples only where improvement is possible. For any state x, the straight-line distance from start to x plus x to goal is a lower bound on any path through x. The informed set keeps the states where this bound is below the current best cost. It is an ellipse, or a hyperspheroid in higher dimension, with start and goal as foci, and it shrinks as the solution improves.

### Slide 52 — Proof: the informed set contains every improving state

The key proof is short. Suppose a state x lies on a path that beats the current best. That path is at least as long as two straight segments through x, by the triangle inequality, so the heuristic is below the path cost, which is below c best. Therefore x is in the informed set. States outside can never help. With obstacles the set is a superset of the truly useful states.

### Slide 53 — Sampling the hyperspheroid directly

We do not sample by rejection, which becomes hopeless. Instead we sample the ellipsoid directly. Draw a uniform point in the unit ball, stretch it with a diagonal matrix whose first radius is half the best cost and the others depend on c best and c min, rotate the first axis onto the start-goal line, and translate to the centre. Every sample lands inside the informed set.

### Slide 54 — How much does informed sampling help?

How much does this help? The volume of the informed set has a closed form. Dividing by the volume of the planning domain gives the chance that a uniform sample is useful. The chart shows it on a log scale: it falls exponentially with dimension and as the solution approaches the optimum. At ten dimensions, near the optimum, almost no uniform sample would help.

### Slide 55 — Informed RRT*: what changes

Informed RRT star changes very little code. Until a first solution exists it is exactly RRT star. Afterwards it samples from the ellipsoid, and whenever the best cost improves it prunes nodes whose heuristic exceeds the best cost. It keeps the same guarantees as RRT star, but converges much faster.

### Slide 56 — BIT*: Batch Informed Trees

BIT star, Batch Informed Trees, combines sampling with heuristic graph search. Samples arrive in batches and implicitly define a random geometric graph. Instead of processing samples in random order, BIT star processes edges in order of their potential solution cost, like A star, and checks collisions lazily, only when an edge could still help. New batches are drawn from the informed set.

### Slide 57 — State of the art

Current research builds on these ideas. AIT star and EIT star run a cheap reverse search to obtain a much better heuristic than the straight line. VAMP shows that engineering matters too: vectorised collision checking makes planning hundreds of times faster. FCIT star uses this speed to search a fully connected graph instead of a radius-limited one.

### Slide 58 — All planners at a glance

This table summarises everything. PRM and PRM star serve multiple queries, the tree planners serve single queries. The planners with a shrinking radius are asymptotically optimal. All have the same asymptotic time with a kd-tree, so the practical differences come from constants: how many samples are useful and how many collision checks are done.

### Slide 59 — Our project: what the experiments show

Finally, how this became our project. We implemented RRT, RRT-Connect, RRT star and Informed RRT star in two to four dimensions, with our own kd-tree and an exact collision checker, and used OMPL's RRT-Connect as the baseline. PRM stays as background knowledge. We ran three problem classes, three dimensions and five planners with fifty runs each, two thousand two hundred and fifty runs in total. The picture matches the theory. For the first solution, RRT-Connect is the most reliable: in the four-dimensional narrow passage OMPL solves every run, while RRT star solves eighty percent. For quality it is the opposite. The flat curves are RRT and RRT-Connect, which stop at their first path, thirty to two hundred percent above the optimum. RRT star keeps improving, and Informed RRT star improves fastest, beating RRT star in all nine settings. In four-dimensional clutter it ends within a fifth of a percent of the best known cost, while RRT star is still twenty percent above. And when we halve the radius constant below the theoretical bound, RRT star stops converging in four dimensions.

### Slide 60 — Summary and key references

To conclude: sampling-based planners trade exact guarantees for probabilistic ones and in exchange scale to high dimension. PRM builds reusable roadmaps, RRT answers single queries fast, the star versions add asymptotic optimality, and informed and batch planners spend samples only where they can help. Our own experiments confirmed this: the higher the dimension, the more informed sampling pays off. Thank you for watching.

