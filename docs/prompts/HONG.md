# Daily prompts: Hong (PC-H)

Open Claude Code in the repository folder on PC-H and paste the day's prompt as your first message.
Each prompt is self-contained; the rules and file ownership come from `docs/PLAN_7DAYS.md`.

---

## Day 1 · Thu 17 Dec: set up PC-H and code walkthrough

Before Claude: accept the GitHub invite from Tan, install Git, Python 3.12, Docker Desktop, and GitHub CLI
(`winget install Git.Git Python.Python.3.12 Docker.DockerDesktop GitHub.cli`), run `gh auth login`, then
`git clone https://github.com/carembanhkem/advanced-algorithms-sampling-based-planning.git` and open
Claude Code in that folder.

```text
I am Hoang Phi Hong (Hong), working on PC-H. Read docs/PLAN_7DAYS.md first: follow its rules (§0) and only
create, edit, generate or delete files that §1 lists under "Hong". Today is Day 1.

1. Check my setup: git, python (3.10+), docker, gh are installed; git config user.name / user.email are set
   to my name and my GitHub no-reply email (help me set them for this repository only if missing).
   Install the Python packages: pip install numpy scipy matplotlib pytest python-pptx.
2. Report how many CPU cores and how much RAM PC-H has, and whether Docker can use ≥ 4 cores. If not, tell
   me to warn Tan that Day 3 experiments move to PC-T (§0 rule 5).
3. In topic1-sbp/: python -m pytest -q, then python examples/demo.py. Show the results.
4. Walk me through the code I own, one module at a time: sbp/sampling/informed.py, planners/base.py,
   planners/rrt.py (RRT, RRT-Connect), planners/rrt_star.py (RRT*, Informed RRT*, pruning),
   postprocess/shortcut.py, experiments/run.py, analysis/analyze.py. For each: what it does, the key
   algorithm, its complexity, which test covers it. Ask me one check question per module.
5. git switch -c hong/day1-setup. Review docs/OUTLINE.md (my file) against slides 26–60 in
   slides/content_hong.js and update it so it matches the deck.
6. Show the diff; on my yes, commit, push, open a PR to main with gh pr create
   (title "Day 1: setup and outline (Hong)"). Do not merge it.
Then remind me to review Tan's Day 1 PR (my GitHub account is Honghoangswe47).
```

## Day 2 · Fri 18 Dec: planners, Docker, E3, demo

```text
I am Hong on PC-H. Read docs/PLAN_7DAYS.md and follow §0; touch only Hong's files from §1. Today is Day 2.

1. git switch main; git pull. Branch hong/day2-planners.
2. Review sbp/sampling/*, sbp/planners/*, sbp/postprocess/*, sbp/__init__.py for correctness and clarity:
   informed sampler stays inside the ellipsoid and is uniform there, RRT* radius formula matches the report
   (ch4/ch5), rewiring keeps costs consistent, pruning never removes the best path, time limits are
   respected. Make only small, safe improvements and explain each.
3. Add topic1-sbp/tests/test_shortcut.py: shortcutting never increases cost, keeps endpoints, and every
   new segment is collision-free.
4. python -m pytest -q must pass.
5. Build the Docker image in topic1-sbp/: docker build -t topic1-sbp -f docker/Dockerfile .
   then run the tests inside it: docker run --rm -v "${PWD}:/work" topic1-sbp
6. Re-run E3: docker run --rm -v "${PWD}:/work" topic1-sbp python experiments/e3_informed_probability.py
   and compare results/E3/p_informed.json old vs new (Monte-Carlo vs analytic must still agree).
7. Re-run python examples/demo.py to regenerate examples/demo.png; show me the printed costs.
8. Show the diff; on my yes, commit, push, open PR "Day 2: planners, E3, demo (Hong)".
Then remind me to review Tan's Day 2 PR.
```

## Day 3 · Sat 19 Dec: main experiments on PC-H

```text
I am Hong on PC-H. Read docs/PLAN_7DAYS.md and follow §0; touch only Hong's files from §1. Today is Day 3:
the main timed experiments, all on this PC, in Docker.

1. git switch main; git pull. Branch hong/day3-results.
2. Ask me to close other heavy programs and plug in the laptop. Set WORKERS = number of physical cores
   minus 1 (max 8), and tell me the value. Keep the same value for every experiment today.
3. Move the old results aside so they are not skipped as "done": rename results/E1, E2/runs.jsonl,
   E2/env.json, E4, E5ref, results/instances and results/reference_costs.json into a scratch folder outside
   the repository (keep results/E2/nn_microbench.json and results/E3: they are not part of today's run).
4. In topic1-sbp/, run in the background, one after another, logging to results/run_all.log:
     docker run --rm -v "${PWD}:/work" topic1-sbp python -m experiments.run instances
     ... python -m experiments.run E1 --workers $WORKERS
     ... python -m experiments.run E5ref --workers $WORKERS
     ... python -m experiments.run E4 --workers $WORKERS
     ... python -m experiments.run E2 --workers $WORKERS
   Tell me the progress when I ask. If a run stops, restart the same command (finished runs are skipped).
5. When done: count runs per experiment (E1 2250, E5ref 180, E4 960, E2 198), count failed/errored jobs,
   and show success rates per (planner, class, d) for E1 next to the old ones from the scratch copy.
6. Show the diff summary (not the full jsonl); on my yes, commit results/ (instances, E1, E2 runs/env, E4,
   E5ref, run_all.log), push, open PR "Day 3: experiment results on PC-H (Hong)". Put the machine specs
   (CPU, cores, RAM, WORKERS, Docker version) in the PR description.
Then remind me to tell Tan the PR is ready: Tan's report build depends on it.
```

## Day 4 · Sun 20 Dec: analysis, figures, chapter 7

```text
I am Hong on PC-H. Read docs/PLAN_7DAYS.md and follow §0; touch only Hong's files from §1. Today is Day 4.
Precondition: my Day 3 PR is merged.

1. git switch main; git pull. Branch hong/day4-analysis.
2. Delete results/reference_costs.json (it is a cache built from E1/E5ref) and run the analysis:
   python analysis/analyze.py   (in topic1-sbp/). It writes report/figures/exp_*.pdf and
   report/tables/*.tex. Show me which tables changed and the key numbers old → new.
3. Regenerate my illustrations: python assets/make_figures_rrt.py, and the slide result figures:
   python slides/make_slide_figures.py. Look at each changed image.
4. Update report/chapters/ch7_experiments.tex: every number in the text must match the new tables
   (success rates, first-solution times, gaps to optimum, run-time profile shares, ablation effects,
   statistical test results). List each old → new change. If a conclusion no longer holds, tell me and
   rewrite that paragraph honestly.
5. Show the diff; on my yes, commit, push, open PR "Day 4: analysis, figures, chapter 7 (Hong)".
Then remind me to review Tan's Day 4 PR.
```

### Reproducing the stacked Day 4 analysis

The Day 4 branch is based on Day 3 results at `60755af9c64f20a3efb792b9038baaeac368ac83`,
whose parent is Day 2 at `9b47f19bc5cc4f814f2dd29c208d08b3e816c30d` (the E3 JSON is unchanged from there).
The E2b table and plot use Tan's PR #3 head `68dddeb858d508b68cb22b9bde911e93652623c9`,
blob `1af96fbea587cfc0599a6263610552627d81b350`. The Day 4 branch does **not** include Tan's
updated JSON. Until those inputs land together, run from the Day 4 checkout root in PowerShell:

```powershell
$day3 = '60755af9c64f20a3efb792b9038baaeac368ac83'
$tan = '68dddeb858d508b68cb22b9bde911e93652623c9'
git fetch --no-tags origin refs/heads/hong/day3-results refs/pull/3/head
if ($LASTEXITCODE -ne 0) { throw 'Could not fetch the Day 4 inputs' }
git merge-base --is-ancestor $day3 HEAD
if ($LASTEXITCODE -ne 0) { throw 'Use the Day 4 checkout based on the pinned Day 3 results' }
$mb = New-TemporaryFile
try {
    $spec = "${tan}:topic1-sbp/results/E2/nn_microbench.json"
    python -c "import subprocess, sys; from pathlib import Path; Path(sys.argv[2]).write_bytes(subprocess.check_output(['git', 'cat-file', 'blob', sys.argv[1]]))" $spec $mb.FullName
    if ($LASTEXITCODE -ne 0 -or (git hash-object --no-filters -- $mb.FullName) -ne '1af96fbea587cfc0599a6263610552627d81b350') {
        throw 'E2b input does not match the pinned blob'
    }
    $cache = 'topic1-sbp\results\reference_costs.json'
    if (Test-Path -LiteralPath $cache) { Remove-Item -LiteralPath $cache -ErrorAction Stop }
    $env:SOURCE_DATE_EPOCH = git show -s --format=%ct $day3
    python topic1-sbp\analysis\analyze.py --nn-microbench $mb.FullName
    if ($LASTEXITCODE -ne 0) { throw 'Analysis failed' }
    python assets\make_figures_rrt.py
    if ($LASTEXITCODE -ne 0) { throw 'RRT illustration generation failed' }
    python slides\make_slide_figures.py
    if ($LASTEXITCODE -ne 0) { throw 'Slide figure generation failed' }
} finally {
    Remove-Item -LiteralPath $mb.FullName
}
```

Once Day 3, Tan's E2b input and this analysis are on `main`, the default `analyze.py` invocation
can use the checked-in inputs. Tan's report build should use that combined revision.

## Day 5 · Mon 21 Dec: chapters 4, 5, 8, 9 and my slides

```text
I am Hong on PC-H. Read docs/PLAN_7DAYS.md and follow §0; touch only Hong's files from §1. Today is Day 5.

1. git switch main; git pull. Branch hong/day5-chapters-slides.
2. Review report/chapters/ch4_rrt.tex, ch5_analysis.tex, ch8_extensions.tex, ch9_conclusion.tex: correct
   definitions and proofs, notation consistent with ch2/ch3 (Tan's), every number matching report/tables.
   List the issues, fix them on my yes.
3. Update slides/content_hong.js (slides 26–60): every number on the setup, demo, first-solution, quality,
   gap, time-profile, ablation and conclusion slides must match report/tables and results/. Show each
   old → new value. Narration (notes) must say the same numbers.
4. Proof-read Tan's chapters (ch1, ch2, ch3, ch6, appendix) and write the comments as a list I can paste
   into Tan's Day 5 PR review. Do not edit Tan's files.
5. Prepare me for Q&A on RRT*, Informed RRT* and the experiments: 10 likely examiner questions with short
   answers.
6. Show the diff; on my yes, commit, push, open PR "Day 5: chapters 4, 5, 8, 9 and slides 26–60 (Hong)".
Then remind me that Tan builds the deck tomorrow from my content_hong.js.
```

## Day 6 · Tue 22 Dec: rehearsal and recording part 2

```text
I am Hong on PC-H. Read docs/PLAN_7DAYS.md and follow §0; touch only Hong's files from §1. Today is Day 6.
Precondition: Tan's Day 6 PR (final deck) is open or merged.

1. git switch main; git pull (or check out Tan's branch to look at the deck). Open
   slides/Topic1_Slides.pptx and slides/Transcript.md.
2. Go through slides 26–60 with me: any number, label or narration line that is wrong goes into a review
   comment on Tan's PR (deck build is Tan's) or into a fix of content_hong.js on a new branch
   hong/day6-slide-fixes if the text itself is wrong.
3. Prepare the live demo exactly as the "Before recording" section of Transcript.md says: a PowerShell
   window in topic1-sbp/, font size large, the command python examples/demo.py ready; run it once and check
   the printed costs match the demo slide.
4. Rehearse: give me the slides 26–60 narration in blocks, time each block, tell me where I run long.
5. Remind me how to record (Slide Show → Record → From current slide on slide 26, run the demo when the
   (DEMO) cue comes, File → Export → Create a Video) and to send video/part2_hong.mp4 to Tan
   (not via git).
```

## Day 7 · Wed 23 Dec: final check

```text
I am Hong on PC-H. Read docs/PLAN_7DAYS.md and follow §0; touch only Hong's files from §1. Today is Day 7.

1. Fresh-clone check in a scratch folder outside my working copy: clone main, pip install numpy scipy
   matplotlib pytest, python -m pytest -q, python examples/demo.py, open report/Topic1_Report.pdf and
   check page count and that the experiment chapter shows the Day 3 numbers.
2. Review Tan's Day 7 PR: README video link works, checklist in docs/PLAN_7DAYS.md §4 is complete.
   Approve it if all is fine.
3. Watch the joined video with me in mind: is my part ≥ 5 min, is the demo visible and readable?
4. Give me a one-paragraph summary of what I built and ran, to use if the lecturer asks about my
   contribution.
```
