"""Simulation plots and the weight budget for Unskinny D30, into out/ (renders and the GIF come from tools/render_vtk.py d60)."""
import os, sys, math, json
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from models import *

OUT = os.path.join(ROOT, "out")

def sim_plots():
    rep = cad_report(); I = weapon_inertia(rep); m = total_mass_g(rep) / 1000
    t, w, e = spinup(I)
    fig, axs = plt.subplots(2, 2, figsize=(11, 8), dpi=110)
    ax = axs[0, 0]; ax.plot(t, w * 60 / (2 * math.pi), color="#c2410c"); ax.set(title="Weapon spin-up (12S, belt 34:26)", xlabel="time (s)", ylabel="rpm"); ax.grid(alpha=.3)
    ax = axs[0, 1]; ax.plot(t, kinetic_energy(I, w) / 1000, color="#3f5a66"); ax.set(title="Stored weapon energy", xlabel="time (s)", ylabel="kJ"); ax.grid(alpha=.3)
    td, v, x = drive_sim(m)
    ax = axs[1, 0]; ax.plot(td, v, color="#2f7d4f"); ax.set(title="Drive acceleration from standstill (4WD)", xlabel="time (s)", ylabel="m/s"); ax.grid(alpha=.3)
    ws = np.linspace(80, w[-1], 50)
    ax = axs[1, 1]; ax.plot(ws * 60 / (2 * math.pi), [bite_mm(x) for x in ws], color="#7a5195")
    ax.set(title="Bite depth at 4 m/s closing", xlabel="weapon rpm", ylabel="mm"); ax.set_ylim(0, 120); ax.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "sim_results.png")); plt.close(fig)

    names = list(rep["masses_g"]) + list(BOUGHT); vals = [v / 1000 for v in list(rep["masses_g"].values()) + list(BOUGHT.values())]
    fig, ax = plt.subplots(figsize=(9, 7), dpi=110)
    ax.barh(names, vals, color="#3f5a66"); ax.invert_yaxis()
    ax.set(title=f"Weight budget: {sum(vals):.2f} kg of {WEIGHT_LIMIT_G / 1000:.0f} kg", xlabel="kg"); ax.grid(axis="x", alpha=.3)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "weight_budget.png")); plt.close(fig)

if __name__ == "__main__":
    sim_plots()
    json.dump(summary(), open(os.path.join(OUT, "sim_summary.json"), "w"), indent=2)
    print("done")
