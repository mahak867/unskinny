"""Electrical wiring diagram for Unskinny D30 (UD30-E01): every wire on its own route, colour-coded."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle
from params import *

OUT = os.path.join(ROOT, "builder", "drawings")
os.makedirs(OUT, exist_ok=True)
RED, BLK, SIG, PH, KILL, INK = "#c62828", "#222222", "#1565c0", "#6a1b9a", "#e65100", "#111"
V_NOM = CELLS * V_CELL

fig, ax = plt.subplots(figsize=(17, 11.5), dpi=150); ax.set_xlim(-1, 26); ax.set_ylim(-3.4, 13.4); ax.axis("off"); ax.set_aspect("equal")

def box(x, y, w, h, title, sub, col="#f4f6f8"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc=col, ec=INK, lw=1.6))
    ax.text(x + w / 2, y + h - 0.3, title, ha="center", va="top", fontsize=11, weight="bold")
    ax.text(x + w / 2, y + h - 0.75, sub, ha="center", va="top", fontsize=8, color="#444", linespacing=1.3)
def pin(x, y, name, side):
    ax.plot(x, y, "o", ms=4, color=INK)
    ax.text(x + (0.12 if side == "L" else -0.12), y, name, ha="left" if side == "L" else "right", va="center", fontsize=8.5, family="monospace")
def wire(pts, col, lw=2.2, label=None, lpos=None):
    xs, ys = zip(*pts); ax.plot(xs, ys, color=col, lw=lw, solid_capstyle="round", zorder=1)
    if label: ax.text(*lpos, label, fontsize=8, color=col, ha="center", va="bottom", weight="bold")
def dot(x, y, col): ax.plot(x, y, "o", ms=6, color=col, zorder=3)
def motor(x, y, label, r=0.55):
    ax.add_patch(Circle((x, y), r, fc="white", ec=PH, lw=2)); ax.text(x, y, "M\n3~", ha="center", va="center", fontsize=8.5, color=PH, weight="bold")
    ax.text(x + r + 0.2, y, label, ha="left", va="center", fontsize=8.5, color=PH)

# --- two 6S packs in series, anti-spark connectors, removable link, E-stop contactor ---
GB = -2.0                                   # ground bus
box(-0.6, 10.4, 2.8, 1.8, "PACK A", f"6S LiPo {BATT_AH * 1000:.0f} mAh\n22.2 V nom", "#fff4e5")
box(-0.6, 7.8, 2.8, 1.8, "PACK B", f"6S LiPo {BATT_AH * 1000:.0f} mAh\n22.2 V nom", "#fff4e5")
pin(2.2, 11.2, "+", "R"); pin(2.2, 10.7, "−", "R"); pin(2.2, 9.2, "+", "R"); pin(2.2, 8.2, "−", "R")
wire([(2.2, 10.7), (2.7, 10.7), (2.7, 9.2), (2.2, 9.2)], RED); ax.text(2.85, 9.95, "series link\nXT90-S", fontsize=7.5, va="center")
wire([(2.2, 11.2), (3.8, 11.2)], RED); ax.text(3.0, 11.32, "XT90-S", fontsize=8, ha="center", va="bottom")
box(3.8, 10.4, 2.6, 1.6, "MAIN LINK", "removable\non the top plate", "#fdecea")
wire([(6.4, 11.2), (7.0, 11.2)], RED)
box(7.0, 10.4, 3.4, 1.6, "E-STOP CONTACTOR", "200 A continuous\nopens on kill or failsafe", "#ffe0b2")
ax.plot(8.0, 10.4, "o", ms=4, color=KILL); ax.text(8.1, 10.25, "coil", fontsize=7.5, color=KILL, va="top")
wire([(10.4, 11.2), (24.0, 11.2)], RED, label=f"+ BUS  {V_NOM:.1f} V nom  8 AWG", lpos=(17.0, 11.3))
wire([(2.2, 8.2), (2.6, 8.2), (2.6, 7.7), (-0.4, 7.7), (-0.4, GB), (24.0, GB)], BLK, label="GND BUS  8 AWG", lpos=(21.5, GB + 0.1))

def esc(x, y, h, title, sub, rows_l, rows_r, plus_x, minus_x):
    box(x, y, 3.8, h, title, sub)
    for n, yy in rows_l: pin(x, yy, n, "L")
    for n, yy in rows_r: pin(x + 3.8, yy, n, "R")
    yp, ym = rows_l[0][1], rows_l[1][1]
    wire([(plus_x, 11.2), (plus_x, yp), (x, yp)], RED); dot(plus_x, 11.2, RED)
    wire([(x, ym), (minus_x, ym), (minus_x, GB)], BLK); dot(minus_x, GB, BLK)

def phases(x0, ys, xm, lw=2.0):
    for y in ys: wire([(x0, y), (xm, y)], PH, lw=lw)
    wire([(xm, ys[0]), (xm, ys[-1])], PH, lw=lw); wire([(xm, ys[1]), (xm + 0.5, ys[1])], PH, lw=lw)

X = 13.0
esc(X, 7.6, 2.8, "WEAPON ESC", f"200 A · 12S · no BEC\nactive brake {WEAPON_BRAKE_I:.0f} A\ncurrent limit {WEAPON_I_LIMIT:.0f} A",
    (("+", 9.6), ("−", 9.2), ("SIG", 8.6), ("S−", 8.2)), (("A", 9.6), ("B", 9.0), ("C", 8.4)), 12.0, 12.8)
phases(X + 3.8, (9.6, 9.0, 8.4), 19.4); ax.text(18.1, 9.75, "3 × 8 AWG", fontsize=8, color=PH, ha="center")
motor(20.45, 9.0, f"WEAPON\n6374 outrunner\n{WEAPON_KV:.0f} kV · belt {WEAPON_RATIO:.2f}:1")

DRIVE = {}
for i, (DY, side, px, mx) in enumerate(((3.8, "LEFT", 11.6, 12.5), (0.0, "RIGHT", 11.2, 12.2))):
    L = (("+", DY + 2.4), ("−", DY + 2.0), ("SIG", DY + 1.4), ("5V", DY + 1.0), ("S−", DY + 0.6))
    R = (("F-A", DY + 2.7), ("F-B", DY + 2.35), ("F-C", DY + 2.0), ("R-A", DY + 1.2), ("R-B", DY + 0.85), ("R-C", DY + 0.5))
    esc(X, DY, 3.2, f"DRIVE ESC {side}", f"dual brushless · 12S\n{DRIVE_I_LIMIT:.0f} A per channel", L, R, px, mx)
    DRIVE[side] = dict(L)
    for grp, lab in ((R[:3], f"{side} FRONT"), (R[3:], f"{side} REAR")):
        ys = [g[1] for g in grp]; phases(X + 3.8, ys, 19.4, lw=1.6)
        motor(20.3, ys[1], f"{lab}\n{DRIVE_KV:.0f} kV · {DRIVE_GEAR:.0f}:1 gearbox", r=0.4)
ax.text(18.1, 6.85, "3 × 12 AWG each", fontsize=8, color=PH, ha="center")

# --- Arm gearmotors (lift + self-right) and their ESC ---
SX, SY = 4.6, -1.6
box(SX, SY, 3.0, 1.8, "ARM ESC (dual)", f"brushless · 12S\nlimit {ARM_I:.0f} A each")
pin(SX + 1.2, SY + 1.8, "+", "L"); pin(SX + 2.0, SY + 1.8, "SIG", "L"); pin(SX + 0.4, SY, "−", "L"); pin(SX + 3.0, SY + 0.9, "ABC", "R")
wire([(10.6, 11.2), (10.6, 0.6), (SX + 1.2, 0.6), (SX + 1.2, SY + 1.8)], RED); dot(10.6, 11.2, RED)
wire([(SX + 0.4, SY), (SX + 0.4, GB)], BLK); dot(SX + 0.4, GB, BLK)
phases(SX + 3.0, (SY + 1.2, SY + 0.9, SY + 0.6), 8.2, lw=1.6)
ax.add_patch(Circle((9.1, SY + 0.9), 0.4, fc="white", ec=PH, lw=2)); ax.text(9.1, SY + 0.9, "M\n3~", ha="center", va="center", fontsize=8, color=PH, weight="bold")
ax.text(9.6, SY + 0.9, f"ARM MOTOR ×{ARM_MOTORS}\n{ARM_KV:.0f} kV · {ARM_GEAR_INTERNAL:.0f}:1 + {ARM_BELT_RATIO:.0f}:1 belt", fontsize=8, color=PH, va="center")

# --- Receivers: drive, weapon and srimech on RX1; kill on RX2 ---
RX = 0.4
box(RX, 1.6, 3.2, 3.8, "RECEIVER 1", "ELRS · failsafe: all stop")
P = {"CH1": 4.0, "CH2": 3.6, "CH3": 3.2, "CH4": 2.8, "5V": 2.4, "GND": 2.0}
for n, y in P.items(): pin(RX + 3.2, y, n, "R")
for t, y in (("left drive", 4.0), ("right drive", 3.6), ("weapon", 3.2), ("arm", 2.8), ("from BEC", 2.4)): ax.text(RX + 0.2, y, t, fontsize=7.5, color="#555", va="center")
X0 = RX + 3.2
wire([(X0, P["CH3"]), (4.2, P["CH3"]), (4.2, 8.6), (X, 8.6)], SIG)
wire([(X0, P["CH1"]), (4.8, P["CH1"]), (4.8, DRIVE["LEFT"]["SIG"]), (X, DRIVE["LEFT"]["SIG"])], SIG)
wire([(X0, P["CH2"]), (5.4, P["CH2"]), (5.4, DRIVE["RIGHT"]["SIG"]), (X, DRIVE["RIGHT"]["SIG"])], SIG)
wire([(X0, P["CH4"]), (6.6, P["CH4"]), (6.6, SY + 1.8)], SIG)
wire([(X0, P["5V"]), (7.4, P["5V"]), (7.4, DRIVE["LEFT"]["5V"]), (X, DRIVE["LEFT"]["5V"])], RED, lw=1.4)
wire([(X0, P["GND"]), (8.0, P["GND"]), (8.0, DRIVE["LEFT"]["S−"]), (X, DRIVE["LEFT"]["S−"])], BLK, lw=1.4)
ax.text(4.3, 8.72, "CH3 weapon signal", fontsize=8, color=SIG)
ax.text(8.2, 5.35, "CH1 / CH2 drive signal\n(arcade mix on the TX)", fontsize=7.5, color=SIG)
ax.text(8.2, 3.1, "5 V + GND from LEFT ESC BEC", fontsize=7.5, color="#444")

box(RX, 5.8, 3.2, 1.6, "RECEIVER 2", "kill only, own failsafe", "#ffe0b2")
pin(RX + 3.2, 6.0, "CH1", "R")
wire([(X0, 6.0), (8.0 - 0.0, 6.0), (8.0, 10.4)], KILL, label="kill → contactor coil", lpos=(6.0, 6.1))
wire([(2.0, 5.8), (2.0, 5.4)], RED, lw=1.4); ax.text(2.1, 5.6, "5 V jumper", fontsize=7, va="center")

for i, (c, t) in enumerate(((RED, "Battery + / 5 V"), (BLK, "Ground"), (SIG, "PWM / CRSF signal"), (PH, "Motor phases"), (KILL, "Kill / E-stop"))):
    ax.plot([21.6, 22.2], [13.1 - i * 0.35] * 2, color=c, lw=3); ax.text(22.35, 13.1 - i * 0.35, t, va="center", fontsize=8.5)
notes = (f"NOTES  1. Packs in series give {V_NOM:.1f} V nom, {CELLS * 4.2:.1f} V full: under the {RULES['max_voltage_v']:.0f} V Techfest limit. Charge each pack on its own balance lead.   "
         "2. The contactor opens on the kill channel AND on RX2 failsafe; the weapon ESC brake is also commanded by RX1 failsafe.\n"
         f"3. Weapon must stop in under {RULES['spin_down_max_s']:.0f} s; model: active brake stops the drum in about 9 s.   "
         "4. All terminals covered; XT90-S at the packs; strain-relief every lead; phase wires as short as the layout allows.   "
         "5. Only drive ESC LEFT feeds 5 V to the receivers; cut the other BEC lead.")
ax.text(-0.6, -2.9, notes, fontsize=8, va="center")
ax.text(-0.6, 13.1, "UD30-E01 · Wiring diagram · Rev A", ha="left", fontsize=11, weight="bold")
fig.savefig(os.path.join(OUT, "UD30-E01_wiring.png"), bbox_inches="tight"); fig.savefig(os.path.join(OUT, "UD30-E01_wiring.svg"), bbox_inches="tight")
print("ok")
