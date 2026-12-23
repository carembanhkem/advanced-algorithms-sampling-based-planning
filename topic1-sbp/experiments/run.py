"""Experiment runner (resumable, parallel). Run inside the Docker image:

    python -m experiments.run instances           # write instance JSON files
    python -m experiments.run E1 --workers 12     # main comparison
    python -m experiments.run E2 | E4 | E5ref

Each run appends one JSON line to results/<EXP>/runs.jsonl; finished job ids are
skipped on restart. Environment info goes to results/<EXP>/env.json only when
there are pending jobs. Replaying a completed experiment leaves its files intact.
"""
from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import os
import platform
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sbp import PLANNERS  # noqa: E402
from sbp.envs import problems  # noqa: E402

RESULTS = ROOT / "results"
INSTANCES = RESULTS / "instances"
CLASSES = ["C1", "C2", "C3"]
DIMS = [2, 3, 4]
BUDGET = {2: 2.0, 3: 5.0, 4: 10.0}          # seconds, equal for every planner
TUNING_SEEDS = list(range(0, 10))          # used only for pilots / parameter choices
REPORT_SEEDS = list(range(100, 110))       # used for every reported number
RUNS_PER_INSTANCE = 5                       # 10 instances x 5 runs = 50 runs per cell


def instance_path(cls, d, seed):
    return INSTANCES / f"{cls}_d{d}_s{seed}.json"


def make_instances():
    INSTANCES.mkdir(parents=True, exist_ok=True)
    for cls in CLASSES:
        for d in DIMS:
            for seed in TUNING_SEEDS + REPORT_SEEDS:
                p = instance_path(cls, d, seed)
                if not p.exists():
                    problems.save(problems.make_problem(cls, d, seed), p)
    print("instances in", INSTANCES)


# ---------------------------------------------------------------- job lists
def jobs_E1():
    planners = ["OMPL RRTConnect", "RRT-Connect", "RRT", "RRT*", "Informed RRT*"]
    for cls in CLASSES:
        for d in DIMS:
            for inst in REPORT_SEEDS:
                for r in range(RUNS_PER_INSTANCE):
                    run_seed = 1000 + 100 * (inst - 100) + r
                    for pl in planners:
                        yield dict(id=f"{pl}|{cls}|{d}|{inst}|{r}", planner=pl, cls=cls, d=d,
                                   inst=inst, seed=run_seed, budget=BUDGET[d], params={})


def jobs_E2():
    """Scaling: fixed iteration counts, kd-tree vs brute force, on C1."""
    for d in DIMS:
        for n in [1000, 2000, 4000, 8000, 16000, 32000]:
            for nn in ["kdtree", "brute"]:
                if nn == "brute" and n > 16000:
                    continue
                for pl in ["RRT*", "Informed RRT*"]:
                    for r in range(3):
                        inst = REPORT_SEEDS[r]
                        yield dict(id=f"{pl}|{nn}|{d}|{n}|{r}", planner=pl, cls="C1", d=d,
                                   inst=inst, seed=5000 + r, budget=1e9,
                                   params={"max_iterations": n, "nn": nn})


ABLATIONS = {
    "Informed RRT* (default)": ("Informed RRT*", {}),
    "(a) uniform sampling = RRT*": ("RRT*", {}),
    "(b) rejection informed sampling": ("Informed RRT*", {"informed_mode": "rejection"}),
    "(c) no pruning": ("Informed RRT*", {"prune": False}),
    "(d) gamma x0.5": ("Informed RRT*", {"gamma_factor": 0.55}),
    "(d) gamma x2": ("Informed RRT*", {"gamma_factor": 2.2}),
    "(d) gamma x4": ("Informed RRT*", {"gamma_factor": 4.4}),
    "(e) k-nearest": ("Informed RRT*", {"neighbours": "knn"}),
    "(f) eta x0.25": ("Informed RRT*", {"eta_scale": 0.25}),
    "(f) eta x0.5": ("Informed RRT*", {"eta_scale": 0.5}),
    "(g) discrete CC (res 0.01)": ("Informed RRT*", {"cc_mode": "discrete"}),
    "(h) brute-force NN": ("Informed RRT*", {"nn": "brute"}),
}


def jobs_E4():
    for name, (pl, params) in ABLATIONS.items():
        for cls in ["C1", "C2"]:
            for d in [2, 4]:
                for inst in REPORT_SEEDS[:5]:
                    for r in range(4):
                        yield dict(id=f"{name}|{cls}|{d}|{inst}|{r}", planner=pl, variant=name,
                                   cls=cls, d=d, inst=inst, seed=2000 + 10 * (inst - 100) + r,
                                   budget=BUDGET[d], params=params)


def jobs_E5ref():
    """Long reference runs for 3D/4D (best known cost; 2D uses the exact optimum)."""
    for cls in CLASSES:
        for d in [3, 4]:
            for inst in REPORT_SEEDS:
                for r in range(3):
                    yield dict(id=f"ref|{cls}|{d}|{inst}|{r}", planner="Informed RRT*", cls=cls,
                               d=d, inst=inst, seed=9000 + r, budget=10 * BUDGET[d], params={})


JOBS = {"E1": jobs_E1, "E2": jobs_E2, "E4": jobs_E4, "E5ref": jobs_E5ref}


# ---------------------------------------------------------------- one run
def run_job(job: dict) -> dict:
    params = dict(job["params"])
    cc_mode = params.pop("cc_mode", "exact")
    eta_scale = params.pop("eta_scale", None)
    pb = problems.load(instance_path(job["cls"], job["d"], job["inst"]), mode=cc_mode,
                       resolution=0.01)
    if eta_scale is not None:
        import numpy as np
        params["eta"] = eta_scale * 0.2 * float(np.linalg.norm(pb.space.hi - pb.space.lo))
    t0 = time.time()
    if job["planner"].startswith("OMPL"):
        from sbp.baselines.ompl_runner import run_ompl
        res = run_ompl(pb, job["seed"], job["budget"], planner=job["planner"].split()[1])
    else:
        P = PLANNERS[job["planner"]]
        res = P(pb, seed=job["seed"], time_limit=job["budget"], **params).solve()
    out = {k: v for k, v in job.items()}
    out.update(res.to_dict())
    out["planner"] = job["planner"]
    out["wall"] = time.time() - t0
    out["c_min"] = pb.c_min
    return out


def env_info(workers: int) -> dict:
    import numpy as np
    info = {"python": sys.version, "numpy": np.__version__, "platform": platform.platform(),
            "processor": platform.processor(), "cpu_count": os.cpu_count(), "workers": workers,
            "budget_s": BUDGET, "time": time.strftime("%Y-%m-%d %H:%M:%S")}
    try:
        import ompl  # noqa: F401
        from importlib.metadata import version
        info["ompl"] = version("ompl")
    except Exception:
        info["ompl"] = None
    try:
        with open("/proc/cpuinfo") as f:
            info["cpu_model"] = next(line.split(":")[1].strip() for line in f if "model name" in line)
    except Exception:
        pass
    return info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("exp")
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--limit", type=int, default=None, help="run only the first N jobs (pilot)")
    a = ap.parse_args()
    if a.exp == "instances":
        make_instances(); return
    out_dir = RESULTS / a.exp
    out_dir.mkdir(parents=True, exist_ok=True)
    runs = out_dir / "runs.jsonl"
    done = set()
    if runs.exists():
        for line in runs.read_text().splitlines():
            try:
                done.add(json.loads(line)["id"])
            except Exception:
                pass
    jobs = [j for j in JOBS[a.exp]() if j["id"] not in done]
    if a.limit:
        jobs = jobs[: a.limit]
    print(f"{a.exp}: {len(jobs)} jobs to run ({len(done)} done), {a.workers} workers", flush=True)
    if not jobs:
        return
    (out_dir / "env.json").write_text(json.dumps(env_info(a.workers), indent=1))
    t0 = time.time()
    with mp.get_context("spawn").Pool(a.workers, maxtasksperchild=50) as pool, open(runs, "a") as f:
        for k, out in enumerate(pool.imap_unordered(run_job, jobs), 1):
            out.pop("path", None)
            f.write(json.dumps(out) + "\n"); f.flush()
            if k % 50 == 0 or k == len(jobs):
                print(f"  {k}/{len(jobs)}  {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
