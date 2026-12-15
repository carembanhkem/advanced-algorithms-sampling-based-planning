"""Render the deck's display formulas as typeset images (real LaTeX via matplotlib usetex; needs MiKTeX).

    python slides/make_math.py      -> assets/math/<name>_light.png and <name>_dark.png

_light is white ink (for the dark formula band), _dark is navy ink (for light backgrounds).
Edit FORMULAS and rerun; build_deck.js picks the images up by name.
"""
import os
from pathlib import Path

MIKTEX = Path.home() / "AppData/Local/Programs/MiKTeX/miktex/bin/x64"
if MIKTEX.exists():
    os.environ["PATH"] = str(MIKTEX) + os.pathsep + os.environ["PATH"]

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).resolve().parent.parent / "assets" / "math"
plt.rcParams.update({"text.usetex": True, "text.latex.preamble": r"\usepackage{amsmath,amssymb,bm}"})

FORMULAS = {
    "prm_pc": r"$P(\mathrm{failure})\;\leq\;\left\lceil \frac{2L}{\rho} \right\rceil\, e^{-\sigma\,\rho^{d}\,n}$",
    "prm_star": r"$r_n=\gamma\left(\frac{\log n}{n}\right)^{1/d},\qquad "
                r"\gamma>2\left(1+\frac{1}{d}\right)^{1/d}\left(\frac{\mu(\mathcal{C}_{\mathrm{free}})}{\zeta_d}\right)^{1/d}$",
    "rrt_star_cost": r"$g(q_{\mathrm{new}})=g(q_{\mathrm{parent}})+c(q_{\mathrm{parent}},\,q_{\mathrm{new}}),\qquad g(q_{\mathrm{start}})=0$",
    "rrt_star_radius": r"$r_n=\min\left\{\gamma\left(\frac{\log n}{n}\right)^{1/d},\;\eta\right\}$",
    "informed_proof": r"$x\ \mathrm{improves}\;\Rightarrow\;c(\sigma_x)<c_{\mathrm{best}}\;\Rightarrow\;"
                      r"\hat{f}(x)\leq c(\sigma_x)<c_{\mathrm{best}}\;\Rightarrow\;x\in X_{\hat{f}}$",
    "ellipsoid": r"$x=\mathbf{C}\,\mathbf{L}\,x_{\mathrm{ball}}+x_{\mathrm{centre}}$",
    "fhat": r"$\hat{f}(x)=\|x-x_{\mathrm{start}}\|_2+\|x_{\mathrm{goal}}-x\|_2,\qquad "
            r"X_{\hat{f}}=\{x:\hat{f}(x)\leq c_{\mathrm{best}}\}$",
    "informed_volume": r"$\lambda(X_{\hat{f}})=\frac{c_{\mathrm{best}}\,\left(c_{\mathrm{best}}^{2}-c_{\min}^{2}\right)^{(d-1)/2}\,\zeta_d}{2^{d}}$",
    "grid_cells": r"$k^{d}\ \mathrm{cells}$",
    "sphere": r"$\theta\sim\mathcal{U}(-\pi,\pi),\qquad\phi=\arcsin\,\mathcal{U}(-1,1)$",
    "rrt_cost_gap": r"$\mathrm{gap}=\frac{c-c^{*}}{c^{*}}$",
}


def render(name, tex, color, suffix, size=30):
    fig = plt.figure(figsize=(0.01, 0.01))
    fig.text(0, 0, tex.replace("$", "$\\displaystyle ", 1), fontsize=size, color=color)
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}_{suffix}.png", dpi=300, transparent=True, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)


def main():
    for name, tex in FORMULAS.items():
        render(name, tex, "white", "light")
        render(name, tex, "#0B3C49", "dark")
    print(f"{len(FORMULAS)} formulas -> {OUT}")


if __name__ == "__main__":
    main()
