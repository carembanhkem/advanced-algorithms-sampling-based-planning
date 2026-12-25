# Informed and Batch Sampling-Based Motion Planning

Advanced Algorithms (CO5115), course project, Topic 1. HCMUT.

Members: Nguyen Nhat Tan (2470892), Hoang Phi Hong (2570753).

| Folder | Content |
|---|---|
| [`topic1-sbp/`](topic1-sbp/) | Code: RRT, RRT-Connect, RRT*, Informed RRT*, kd-tree, collision checker, problem generators, OMPL baseline, experiments, analysis, tests. See its README for how to run. |
| [`report/`](report/) | Report: LaTeX sources (`main.tex`, `chapters/`), compiled PDF and an editable Word version (`Topic1_Report.docx`, built by `report/word/build_docx.py`). |
| [`slides/`](slides/) | 60-slide deck and the scripts that build it. |
| [`docs/`](docs/) | Outline and code plan. |
| [`assets/`](assets/) | Illustrative figures used by the slides and report. |

Deliverables:

- Report: [`report/Topic1_Report.pdf`](report/Topic1_Report.pdf) and [`report/Topic1_Report.docx`](report/Topic1_Report.docx)
- Slides: [`slides/Topic1_Slides.pptx`](slides/Topic1_Slides.pptx)
- Video: https://youtu.be/4gALeRJcMls

Quick start (Python 3.10 or newer; OMPL and Docker are not needed for this):

```
git clone https://github.com/carembanhkem/advanced-algorithms-sampling-based-planning.git
cd advanced-algorithms-sampling-based-planning/topic1-sbp
python -m pip install numpy scipy matplotlib pytest
python examples/demo.py      # one 2D problem, all four planners, saves examples/demo.png
python -m pytest -q          # unit tests (85 tests, about 5 minutes)
python analysis/analyze.py   # rebuilds the report's experiment figures and tables from the saved results
```

Full reproduction with Docker (includes OMPL): see [`topic1-sbp/README.md`](topic1-sbp/README.md#reproducing-the-experiments-docker).
