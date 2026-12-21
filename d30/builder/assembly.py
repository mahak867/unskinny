"""Exploded isometric assembly drawing for Unskinny D30 (UD30-A01) with numbered balloons and a parts list."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import numpy as np, trimesh, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.lines
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
OUTD = os.path.join(ROOT, "builder", "drawings"); SRC = os.path.join(ROOT, "out")
STEEL, AL, TI, HX, BLK = "#8794a0", "#c9ced3", "#a9b0b8", "#c9a227", "#1c1d1f"
# part file, item no, name, explode offset (mm), colour
P = [("top_plate", 3, "Top plate UD30-004 (Ti)", (0, 0, 330), TI), ("hatch", 4, "Battery hatch UD30-004B", (0, 0, 380), TI),
     ("drum", 1, "Drum halves UD30-001 (S7)", (330, 0, 120), STEEL), ("drum_hubs", 9, "Drum hubs + 6204 bearings", (330, 0, 120), "#555"),
     ("dead_shaft", 10, "Dead shaft Ø20 + M10 lock pin", (330, 0, 120), "#777"), ("pulley", 11, "Drum pulley 32T", (330, 0, 120), "#777"),
     ("belt", 12, "HTD 5M belt 15 mm", (180, 0, 230), "#333"), ("weapon_motor", 13, "6374 motor + 42T pulley", (180, 0, 230), "#2b2f33"),
     ("arm_l", 2, "Weapon arm UD30-002 (L/R)", (180, 120, 120), "#e0662a"), ("arm_r", 2, "", (180, -120, 120), "#e0662a"),
     ("motor_mount", 14, "Motor cradle (7075)", (180, 0, 120), AL), ("pivot_shaft", 15, "Pivot shaft Ø24 + arm gear", (90, 0, 60), "#777"),
     ("arm_gearmotor", 21, "Arm gearmotor 25:1 + slip belt 4:1", (0, 0, 200), "#2b2f33"),
     ("cheek_l", 22, "Pivot cheek UD30-003 (L/R)", (60, 220, 0), "#e0662a"), ("cheek_r", 22, "", (60, -220, 0), "#e0662a"),
     ("bulkhead", 6, "Front bulkhead (Hardox)", (40, 0, 0), HX), ("rails", 7, "Side rails (7075)", (0, 0, 0), AL),
     ("rear_wall", 23, "Rear wall (Hardox)", (-120, 0, 0), HX),
     ("battery_0", 16, "6S 4000 mAh LiPo (×2)", (0, 0, 170), "#2f6fb0"), ("battery_1", 16, "", (0, 0, 170), "#2f6fb0"),
     ("esc_0", 17, "Weapon ESC 200 A", (0, -60, 140), "#3b6e4d"), ("esc_1", 18, "Drive ESC (×2)", (0, 60, 140), "#3b6e4d"),
     ("esc_2", 18, "", (0, -60, 140), "#3b6e4d"),
     ("drive_0", 19, "Drive gearmotor 10:1 (×4)", (0, 150, 0), "#9aa0a6"), ("drive_1", 19, "", (0, -150, 0), "#9aa0a6"),
     ("drive_2", 19, "", (0, 150, 0), "#9aa0a6"), ("drive_3", 19, "", (0, -150, 0), "#9aa0a6"),
     ("wheel_0", 20, "Wheel Ø140 + hub (×4)", (0, 280, 0), BLK), ("wheel_1", 20, "", (0, -280, 0), BLK),
     ("wheel_2", 20, "", (0, 280, 0), BLK), ("wheel_3", 20, "", (0, -280, 0), BLK),
     ("base_plate", 5, "Base plate UD30-005 (7075)", (0, 0, -230), AL),
     ("fork_l", 8, "Wedgelet UD30-006 (×2)", (180, 0, -260), HX), ("fork_r", 8, "", (180, 0, -260), HX)]
QTY = {1: "2", 2: "2", 3: "1", 4: "1", 5: "1", 6: "1", 7: "1 set", 8: "2", 9: "4", 10: "1", 11: "1", 12: "1", 13: "1", 14: "1",
       15: "1", 16: "2", 17: "1", 18: "2", 19: "4", 20: "4", 21: "1", 22: "2", 23: "1"}

fig = plt.figure(figsize=(15, 10), dpi=150); ax = fig.add_axes([0, 0.06, 0.70, 0.92], projection="3d")
TAGS = []
light = np.array([0.4, -0.5, 0.8]); light /= np.linalg.norm(light)
for f, n, name, off, col in P:
    m = trimesh.load(os.path.join(SRC, f + ".stl")); v = m.vertices + np.array(off)
    shade = 0.55 + 0.45 * np.clip(m.face_normals @ light, 0, 1)
    base = np.array(matplotlib.colors.to_rgb(col)); fc = np.clip(base[None, :] * shade[:, None] + 0.08, 0, 1)
    ax.add_collection3d(Poly3DCollection(v[m.faces], facecolors=fc, edgecolors="none"))
    if name: TAGS.append(((v.min(axis=0) + v.max(axis=0)) / 2, n))
ax.set_xlim(-780, 420); ax.set_ylim(-600, 600); ax.set_zlim(-600, 600); ax.set_box_aspect((1, 1, 1)); ax.axis("off"); ax.view_init(22, -58)
# balloons in screen space, pushed outward from the centre so they sit on top of the geometry and do not cover each other
fig.canvas.draw()
from mpl_toolkits.mplot3d import proj3d
M = ax.get_proj(); pts = []
for c, n in TAGS:
    x, y, _ = proj3d.proj_transform(*c, M); pts.append((np.array(ax.transData.transform((x, y))), n))
cen = np.mean([p for p, _ in pts], axis=0); placed = []
for p, n in sorted(pts, key=lambda t: t[1]):
    d = p - cen; d = d / (np.linalg.norm(d) + 1e-9); q = p + d * 95
    for _ in range(40):
        if all(np.linalg.norm(q - o) > 34 for o in placed): break
        q = q + d * 14 + np.array([0, 10])
    placed.append(q)
    a = fig.transFigure.inverted()
    fig.add_artist(matplotlib.lines.Line2D(*zip(a.transform(p), a.transform(q)), color="#1f4e79", lw=.7, zorder=50))
    fig.text(*a.transform(q), f" {n} ", fontsize=8.5, weight="bold", color="white", ha="center", va="center", zorder=51,
             bbox=dict(boxstyle="circle,pad=0.25", fc="#1f4e79", ec="none"))

items = {n: name for f, n, name, off, col in P if name}
tx = fig.add_axes([0.70, 0.1, 0.29, 0.86]); tx.axis("off")
tx.text(0, 1, "ITEM  QTY    DESCRIPTION", fontsize=9, weight="bold", family="monospace", va="top")
for i, n in enumerate(sorted(items)):
    tx.text(0, 0.965 - i * 0.031, f"{n:>3}   {QTY[n]:>5}  {items[n]}", fontsize=8, family="monospace", va="top")
tx.text(0, 0.2, "Assembly order:\n5 + 7 + 6 + 23 frame → 19 → 20 → 8 → 16/17/18 + wiring\n→ 22 → 21 + 15 → 2 + 14 → 9 + 1 on 10 (lock pin in)\n→ 13 + 11 + 12 → 3 + 4.\n"
        "Threadlocker on all metal-metal threads.\nTorques: M5 6 N·m, M6 10 N·m, M8 25 N·m,\nM10 dead-shaft nuts 45 N·m.\nTension the belt to 3 mm deflection at 30 N.",
        fontsize=8.5, va="top")
fig.text(0.01, 0.02, "UD30-A01 · Exploded assembly · Rev A · Unskinny D30, 30 kg class", fontsize=11, weight="bold")
fig.savefig(os.path.join(OUTD, "UD30-A01_exploded_assembly.png")); plt.close(fig); print("ok")
