# Daily prompts: Tan (PC-T)

Open Claude Code in the repository folder on PC-T and paste the day's prompt as your first message.
Each prompt is self-contained; the rules and file ownership come from `docs/PLAN_7DAYS.md`.

---

## Day 1 · Thu 17 Dec: repository setup and code walkthrough

```text
I am Nguyen Nhat Tan (Tan), working on PC-T. Read docs/PLAN_7DAYS.md first: follow its rules (§0) and only
create, edit, generate or delete files that §1 lists under "Tan". Today is Day 1.

1. git switch main; git pull. Create branch tan/day1-setup.
2. Create .github/CODEOWNERS giving each path in §1 to its owner (Tan = @carembanhkem; leave Hong's lines with
   a placeholder comment "# Hong: <github-username>" and tell me to fill it in once Hong tells me the username).
3. Walk me through the code I own, one module at a time, in this order: sbp/core/space.py, core/tree.py,
   core/collision.py, nn/kdtree.py, envs/problems.py, baselines/visibility_graph.py, baselines/ompl_runner.py.
   For each: what it does, the key algorithm, its complexity, and which test covers it. Ask me one check
   question per module so I can explain it in the video.
4. Run python -m pytest -q in topic1-sbp/ and show the result.
5. Fix anything wrong you found in my files only (none expected); list any problem in Hong's files as a
   note for Hong instead of changing them.
6. Show me the diff. When I say yes, commit with my identity, push the branch and open a PR to main with
   gh pr create (title "Day 1: setup (Tan)"). Do not merge it.
Then remind me to: add Hong as collaborator (Settings → Collaborators), turn on branch protection for main
(require a PR + 1 approval), and review Hong's Day 1 PR.
```

## Day 2 · Fri 18 Dec: core library, Docker, kd-tree benchmark

```text
I am Tan on PC-T. Read docs/PLAN_7DAYS.md and follow §0; touch only Tan's files from §1. Today is Day 2.

1. git switch main; git pull. Branch tan/day2-core.
2. Review sbp/core/*, sbp/nn/*, sbp/envs/*, sbp/baselines/* for correctness and clarity: docstrings, edge
   cases (degenerate segments, points on box faces, empty kd-tree, k > n), and type hints. Make only small,
   safe improvements and explain each one.
3. Add topic1-sbp/tests/test_core_envs.py: steer() never overshoots, tree path cost equals the sum of edge
   lengths, generated problems have start/goal in free space and are reproducible from the seed, JSON
   round-trip of a problem, visibility-graph cost ≤ any RRT* path cost on C1 d=2.
4. python -m pytest -q must pass.
5. Build the Docker image (docker build -t topic1-sbp -f docker/Dockerfile . in topic1-sbp/) and run the
   tests inside it.
6. Re-run the kd-tree micro-benchmark on PC-T:
   docker run --rm -v "${PWD}:/work" topic1-sbp python experiments/e2_nn_microbench.py
   It rewrites results/E2/nn_microbench.json. Compare old vs new numbers in a short table and tell me if the
   conclusion (kd-tree speed-up vs brute force) still holds.
7. Show the diff; on my yes, commit, push, open PR "Day 2: core library and kd-tree benchmark (Tan)".
Then remind me to review Hong's Day 2 PR.
```

## Day 3 · Sat 19 Dec: PRM illustrations and Tan's chapters

```text
I am Tan on PC-T. Read docs/PLAN_7DAYS.md and follow §0; touch only Tan's files from §1. Today is Day 3
(Hong is running the main experiments on PC-H today; do not run E1/E2-profile/E4/E5ref here).

1. git switch main; git pull. Branch tan/day3-prm-figs.
2. Run python assets/make_figures_prm.py. It regenerates the PRM illustrations in assets/figures/ and
   report/figures/. Open each new PNG and check it still matches what ch2/ch3 and slides 1–25 say about it.
3. Review report/chapters/ch1_introduction.tex, ch2_problem.tex, ch3_prm.tex, README.md and
   topic1-sbp/README.md: correctness of every definition and formula, consistency of notation with the
   slides (content_tan.js), and that every claim is either cited (references.bib) or shown. List the issues,
   then fix them on my yes.
4. Prepare me for Q&A on PRM: 8 likely examiner questions with short answers based on ch3.
5. Show the diff; on my yes, commit, push, open PR "Day 3: PRM figures and chapters 1–3 (Tan)".
```

## Day 4 · Sun 20 Dec: report frame and first PDF with new results

```text
I am Tan on PC-T. Read docs/PLAN_7DAYS.md and follow §0; touch only Tan's files from §1. Today is Day 4.
Precondition: Hong's Day 3 PR (new results) is merged. If not, stop and tell me.

1. git switch main; git pull. Branch tan/day4-report-frame.
2. Review report/chapters/ch6_implementation.tex and appendix.tex against the code as it is now (module
   names, complexity claims, test counts from pytest, Docker/OMPL versions in results/*/env.json, the
   reproduction commands in topic1-sbp/README.md). Update them. Keep the AI-use declaration accurate.
3. Update ch6 numbers that come from results/E2/nn_microbench.json (my benchmark).
4. Build the PDF from report/ (pdflatex main.tex twice, with bibtex in between) — the tables and figures
   are whatever is on main; if Hong's Day 4 analysis PR is not merged yet, say so: today's PDF is a draft.
5. Check: no "??" references, no overfull boxes that run into the margin, page count.
6. Show the diff; on my yes, commit, push, open PR "Day 4: chapter 6, appendix, draft PDF (Tan)".
   Do not commit main.pdf or build files.
Then remind me to review Hong's Day 4 PR (analysis + ch7) carefully: every number in ch7 against the tables.
```

## Day 5 · Mon 21 Dec: final report build (PDF + Word)

```text
I am Tan on PC-T. Read docs/PLAN_7DAYS.md and follow §0; touch only Tan's files from §1. Today is Day 5.
Precondition: Hong's Day 4 PR is merged (new tables/figures, ch7). Hong's Day 5 PR (ch4, 5, 8, 9 numbers)
may land later today: build after it is merged, or tell me what is missing.

1. git switch main; git pull. Branch tan/day5-report-build.
2. Update every hand-typed number in report/main.tex (abstract/summary) and ch1 to match report/tables/*.tex
   and results/. Show me each old → new value.
3. Build the PDF and copy it to report/Topic1_Report.pdf and to Report.pdf at the repository root.
4. Build the Word version: python report/word/build_docx.py → report/Topic1_Report.docx. Open it in Word
   only if I ask; otherwise check headings, captions and table count with python-docx.
5. Update numbers on my slides (slides/content_tan.js), mainly the kd-tree result slide, from
   results/E2/nn_microbench.json. Do not touch content_hong.js.
6. git rm report/main.pdf (superseded by Topic1_Report.pdf) and add report/main.pdf to .gitignore.
7. Show the diff; on my yes, commit, push, open PR "Day 5: final report PDF and DOCX (Tan)".
```

## Day 6 · Tue 22 Dec: deck, transcript, rehearsal, recording part 1

```text
I am Tan on PC-T. Read docs/PLAN_7DAYS.md and follow §0; touch only Tan's files from §1. Today is Day 6.
Precondition: Hong's Day 5 PR (content_hong.js, slide figures) is merged.

1. git switch main; git pull. Branch tan/day6-deck. Ask me to close slides/Topic1_Slides.pptx in
   PowerPoint if it is open (never close my PowerPoint windows yourself).
2. Rebuild the deck: python slides/make_math.py, then node slides/build_deck.js, then
   python slides/animate.py, then python slides/make_transcript_docx.py. (Needs pptxgenjs; install it in a
   scratch folder and set NODE_PATH if require fails.)
3. Check: deck validates; the number of click animations per slide equals the (CLICK) cues in
   Transcript.md; total talk ≤ 20 min, Tan ≥ 5 min, Hong ≥ 5 min. Render the slides to images and look at
   every slide for overflow or overlap; fix layout issues in build_deck.js only.
4. Cross-check every number on slides 26–60 against report/tables; if one is wrong, write it in the PR
   description for Hong instead of editing content_hong.js.
5. Show the diff; on my yes, commit, push, open PR "Day 6: final deck and transcript (Tan)".
6. Rehearse with me: give me slides 1–25 narration from Transcript.md in blocks, time each block, and tell
   me where I run long. Then remind me how to record (Slide Show → Record → From beginning, stop at slide 25,
   File → Export → Create a Video) and to save it as video/part1_tan.mp4 outside git.
```

## Day 7 · Wed 23 Dec: video, release, submission

```text
I am Tan on PC-T. Read docs/PLAN_7DAYS.md and follow §0; touch only Tan's files from §1. Today is Day 7.

1. git switch main; git pull. Branch tan/day7-release.
2. Help me join video/part1_tan.mp4 and Hong's part2_hong.mp4 into Topic1_Video.mp4 with ffmpeg (same
   resolution/frame rate; re-encode if they differ). Report the duration (must be 15–20 min) and each part's
   length (each ≥ 5 min). The video is not committed.
3. Add the video link I give you to README.md (Deliverables section).
4. Fresh-clone check in a scratch folder: clone main, pip install the requirements, python -m pytest -q,
   python examples/demo.py, open the PDF page count. Report the results.
5. Walk through the §4 checklist of docs/PLAN_7DAYS.md and tick what is done.
6. Show the diff; on my yes, commit, push, open PR "Day 7: release (Tan)". After Hong approves and it is
   merged: git tag v1.0; git push origin v1.0; gh release create v1.0 report/Topic1_Report.pdf
   --title "Topic 1 final submission" (ask me before each of these three commands).
Then remind me to submit the PDF, the repository link and the video link on the course site myself.
```
