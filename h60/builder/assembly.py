"""Exploded isometric assembly drawing for Unskinny H60 (UH60-A01) with numbered balloons and a parts list."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
import numpy as np, trimesh, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, matplotlib.lines
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
OUTD = os.path.join(ROOT, "builder", "drawings"); SRC = os.path.join(ROOT, "out")
STEEL, AL, TI, HX, BLK = "#8794a0", "#c9ced3", "#a9b0b8", "#c9a227", "#1c1d1f"
# part file, item no, name, explode offset (mm), colour
P = [("top_plate", 3, "Top plate UH60-003 (Ti)", (0, 0, 330), TI), ("hatch", 4, "Battery hatch UH60-003B", (0, 0, 380), TI),
     ("srimech_arm", 14, "Self-righting arm UH60-006", (0, 0, 470), TI), ("srimech_motor", 15, "Srimech gearmotor 196:1", (0, 0, 250), "#2b2f33"),
     ("bar", 1, "Weapon bar UH60-001 (S7)", (220, 0, 160), STEEL), ("hubs", 9, "Clamp hubs + 6× M10 12.9", (220, 0, 160), "#555"),
     ("shaft", 10, "Weapon shaft Ø40 + 6008 bearings", (220, 0, 160), "#777"), ("pulley", 11, "Weapon pulley 34T", (220, 120, 160), "#777"),
     ("belt", 12, "HTD belt 30 mm", (0, 210, 100), "#333"), ("weapon_motor", 13, "80100 motor + 26T pulley", (0, 210, 100), "#2b2f33"),
     ("upright_l", 2, "Weapon upright UH60-002 (L/R)", (110, 140, 60), "#e0662a"), ("upright_r", 2, "", (110, -140, 60), "#e0662a"),
     ("bulkhead", 6, "Front bulkhead (Hardox)", (150, 0, 0), HX), ("rails", 7, "Side and rear rails (7075)", (0, 0, 0), AL),
     ("battery_0", 16, "6S 5000 mAh LiPo (×2)", (0, 0, 170), "#2f6fb0"), ("battery_1", 16, "", (0, 0, 170), "#2f6fb0"),
     ("esc_0", 17, "Weapon ESC 300 A", (0, -60, 140), "#3b6e4d"), ("esc_1", 18, "Drive ESC (×2)", (0, 60, 140), "#3b6e4d"),
     ("esc_2", 18, "", (0, -60, 140), "#3b6e4d"),
     ("drive_0", 19, "Drive gearmotor 9:1 (×4)", (0, 150, 0), "#9aa0a6"), ("drive_1", 19, "", (0, -150, 0), "#9aa0a6"),
     ("drive_2", 19, "", (0, 150, 0), "#9aa0a6"), ("drive_3", 19, "", (0, -150, 0), "#9aa0a6"),
     ("wheel_0", 20, "Wheel Ø150 + hub (×4)", (0, 280, 0), BLK), ("wheel_1", 20, "", (0, -280, 0), BLK),
     ("wheel_2", 20, "", (0, 280, 0), BLK), ("wheel_3", 20, "", (0, -280, 0), BLK),
     ("base_plate", 5, "Base plate UH60-004 (7075)", (0, 0, -230), AL),
     ("fork_l", 8, "Wedgelet UH60-005 (×2)", (180, 0, -260), HX), ("fork_r", 8, "", (180, 0, -260), HX)]
QTY = {1: "1", 2: "2", 3: "1", 4: "1", 5: "1", 6: "1", 7: "1 set", 8: "2", 9: "2", 10: "1", 11: "1", 12: "1", 13: "1", 14: "1",
       15: "1", 16: "2", 17: "1", 18: "2", 19: "4", 20: "4"}

fig = plt.figure(figsize=(15, 10), dpi=150); ax = fig.add_axes([0, 0.06, 0.70, 0.92], projection="3d")
TAGS = []
light = np.array([0.4, -0.5, 0.8]); light /= np.linalg.norm(light)
for f, n, name, off, col in P:
    m = trimesh.load(os.path.join(SRC, f + ".stl")); v = m.vertices + np.array(off)
    shade = 0.55 + 0.45 * np.clip(m.face_normals @ light, 0, 1)
    base = np.array(matplotlib.colors.to_rgb(col)); fc = np.clip(base[None, :] * shade[:, None] + 0.08, 0, 1)
    ax.add_collection3d(Poly3DCollection(v[m.faces], facecolors=fc, edgecolors="none"))
    if name: TAGS.append(((v.min(axis=0) + v.max(axis=0)) / 2, n))
ax.set_xlim(-820, 260); ax.set_ylim(-540, 540); ax.set_zlim(-540, 540); ax.set_box_aspect((1, 1, 1)); ax.axis("off"); ax.view_init(22, -58)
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
    tx.text(0, 0.965 - i * 0.034, f"{n:>3}   {QTY[n]:>5}  {items[n]}", fontsize=8, family="monospace", va="top")
tx.text(0, 0.24, "Assembly order:\n5 + 7 + 6 frame → 19 → 20 → 8 → 16/17/18 + wiring\n→ 2 → 10 + 9 + 1 (weapon pin in) → 13 + 12 + 11\n→ 15 → 3 + 4 → 14.\n"
        "Threadlocker on all metal-metal threads.\nTorques: M5 6 N·m, M6 10 N·m, M8 25 N·m,\nM10 12.9 through the hubs 60 N·m.\nTension the belt to 3 mm deflection at 30 N.",
        fontsize=8.5, va="top")
fig.text(0.01, 0.02, "UH60-A01 · Exploded assembly · Rev A · Unskinny H60 heavyweight", fontsize=11, weight="bold")
fig.savefig(os.path.join(OUTD, "UH60-A01_exploded_assembly.png")); plt.close(fig); print("ok")
