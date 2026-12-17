"""Dimensioned 2D manufacturing drawings for Unskinny H60, traced from the exact CadQuery edges."""
import os, sys, math, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "cad")]
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import build
from params import *

OUT = os.path.join(ROOT, "builder", "drawings")
INK, DIM, CL = "#111", "#1f4e79", "#999"

def outline(solid, face, axes):
    """Edges of one face as polylines in drawing coordinates. axes picks the two model axes, e.g. ('x', 'z')."""
    polys = []
    sel = solid
    for f in face.split("|"):
        sel = sel.faces(f)
    for e in sel.edges().vals():
        n = max(8, int(e.Length() / 1.5))
        pts = [e.positionAt(i / n) for i in range(n + 1)]
        polys.append([(getattr(p, axes[0]), getattr(p, axes[1])) for p in pts])
    return polys

def hdim(ax, x1, x2, y, text):
    ax.annotate("", (x1, y), (x2, y), arrowprops=dict(arrowstyle="<->", color=DIM, lw=.8, shrinkA=0, shrinkB=0))
    ax.text((x1 + x2) / 2, y, text + "\n", ha="center", va="center", color=DIM, fontsize=8)

def vdim(ax, x, y1, y2, text):
    ax.annotate("", (x, y1), (x, y2), arrowprops=dict(arrowstyle="<->", color=DIM, lw=.8, shrinkA=0, shrinkB=0))
    ax.text(x, (y1 + y2) / 2, text + "\n", ha="center", va="center", color=DIM, fontsize=8, rotation=90)

def note(ax, at, to, text):
    ax.annotate(text, at, to, fontsize=8, color=DIM, arrowprops=dict(arrowstyle="-", color=DIM, lw=.6))

def title_block(fig, part, no, material, thk, qty, process, notes):
    tb = fig.add_axes([0.0, 0.0, 1.0, 0.16]); tb.axis("off")
    tb.add_patch(Rectangle((0.01, 0.05), 0.98, 0.9, fill=False, lw=1.2, color=INK, transform=tb.transAxes))
    cells = [("PART", part, .01, .30), ("DWG NO.", no, .31, .12), ("MATERIAL", material, .43, .22), ("THICKNESS", thk, .65, .10),
             ("QTY", qty, .75, .11), ("UNITS / SCALE", "mm / fit", .86, .13)]
    for lab, val, x, w in cells:
        tb.add_patch(Rectangle((x, .5), w, .45, fill=False, lw=.6, color=INK, transform=tb.transAxes))
        tb.text(x + .005, .88, lab, fontsize=6, color="#555", transform=tb.transAxes, va="top")
        tb.text(x + .005, .58, val, fontsize=9, weight="bold", transform=tb.transAxes)
    tb.add_patch(Rectangle((.01, .05), .98, .45, fill=False, lw=.6, color=INK, transform=tb.transAxes))
    tb.text(.015, .42, "PROCESS: " + process, fontsize=7.5, transform=tb.transAxes, va="top")
    tb.text(.015, .26, "NOTES: " + notes, fontsize=7, transform=tb.transAxes, va="top", wrap=True)
    tb.text(.985, .1, f"UNSKINNY H60 · REV A · {datetime.date.today():%Y-%m-%d} · Drawn: Mahak · Master geometry: STEP/DXF in h60/out/",
            fontsize=6.5, ha="right", transform=tb.transAxes, color="#444")

def sheet():
    fig = plt.figure(figsize=(11.69, 8.27), dpi=150)   # A4 landscape
    ax = fig.add_axes([0.04, 0.2, 0.92, 0.76]); ax.set_aspect("equal"); ax.axis("off")
    return fig, ax

def draw(ax, polys, lw=1.2):
    for p in polys:
        xs, ys = zip(*p); ax.plot(xs, ys, color=INK, lw=lw)

def centre(ax, x, y, r):
    for d in ((r, 0), (0, r)):
        ax.plot([x - d[0], x + d[0]], [y - d[1], y + d[1]], color=CL, lw=.6, ls=(0, (12, 3, 2, 3)))

def save(fig, name):
    fig.savefig(os.path.join(OUT, name + ".png")); fig.savefig(os.path.join(OUT, name + ".svg")); plt.close(fig)

def mass_g(s, n, mat):
    return s[n].val().Volume() / 1000 * RHO[mat]

def bar_drawing(s):
    fig, ax = sheet(); L, W = BAR_L / 2, BAR_W / 2
    draw(ax, outline(s["bar"], ">Y", ("x", "z"))); centre(ax, 0, 0, L + 15)
    hdim(ax, -L, L, W + 30, f"{BAR_L:.0f}"); vdim(ax, -L - 22, -W, W, f"{BAR_W:.0f}")
    hdim(ax, L - TOOTH_CHAMFER[0], L, -W - 18, f"{TOOTH_CHAMFER[0]:.0f}"); vdim(ax, L + 18, -W, -W + TOOTH_CHAMFER[1], f"{TOOTH_CHAMFER[1]:.0f}")
    note(ax, (0, -BAR_BORE / 2), (-150, -W - 45), f"Ø{BAR_BORE:.0f} H7 bore (shaft locates, hubs clamp)")
    note(ax, (BAR_HOLE_PCD / 2, 0), (-60, W + 55), f"{BAR_BOLTS}× Ø{BAR_BOLT_D} THRU, equally spaced on Ø{BAR_HOLE_PCD:.0f} PCD\nM10 grade 12.9 through both hubs")
    note(ax, (L, W - 4), (L - 60, W + 70), "Impact tooth (2 places, point-symmetric)\nleading corner sharp, 15° relief on face")
    ax.text(-L, -W - 80, "Rotation: the tooth at +x moves UP (counter-clockwise viewed from the left, +y). Trailing corners are relieved to save mass.", fontsize=8)
    ax.set_xlim(-L - 60, L + 60); ax.set_ylim(-W - 95, W + 90)
    title_block(fig, "Weapon bar", "UH60-001", BAR_MATERIAL, f"{BAR_T:.0f} mm", "2 (1 spare)",
                "Waterjet from bar.dxf, leave 1 mm; vacuum harden and double temper to 54-56 HRC; grind faces flat to 0.05; finish bore and bolt holes.",
                f"General tol ±0.2; bore H7; bolt holes +0.1/-0 true position Ø0.05 to bore. Balance to < 2 g·mm. Mass {mass_g(s, 'bar', 's7') / 1000:.2f} kg.")
    save(fig, "UH60-001_weapon_bar")

def upright_drawing(s):
    fig, ax = sheet(); arm, rect, (z0, z1) = build.upright_profile()
    draw(ax, outline(s["upright_l"], ">Y", ("x", "z"))); centre(ax, 0, 0, UPRIGHT_BOSS_R + 15)
    hdim(ax, UPRIGHT_BACK_X, UPRIGHT_BOSS_R, UPRIGHT_BOSS_R + 25, f"{UPRIGHT_BOSS_R - UPRIGHT_BACK_X:.0f} overall")
    hdim(ax, CH_FRONT_X, 0, z0 - 25, f"{-CH_FRONT_X:.0f} (chassis front to weapon axis)")
    vdim(ax, UPRIGHT_BACK_X - 20, z0, z1, f"{z1 - z0:.0f}")
    vdim(ax, UPRIGHT_BOSS_R + 25, z1, 0, f"{-z1:.0f}")
    note(ax, (BEARING_OD / 2 * .7, BEARING_OD / 2 * .7), (60, 110), f"Ø{BEARING_OD:.0f} H7 bearing bore (6008-2RS)\nshoulder on inner face, circlip groove outer")
    note(ax, (-420, (z0 + z1) / 2), (-470, z1 + 50), "2× lightening slot, 50 wide, R25 ends")
    note(ax, (-300, z0), (-420, z0 - 60), "Bolts to base plate, rails and bulkhead: 8× M8 tapped 16 deep (pattern on STEP)")
    ax.set_xlim(UPRIGHT_BACK_X - 50, UPRIGHT_BOSS_R + 120); ax.set_ylim(z0 - 80, UPRIGHT_BOSS_R + 130)
    title_block(fig, "Weapon upright (left, right is mirrored)", "UH60-002", "7075-T6 aluminium", f"{UPRIGHT_T:.0f} mm", "2 + 1 spare",
                "CNC mill from 25 mm plate using upright_l.step / upright_l.dxf; bore bearing seat last in one setup with its pair.",
                f"Both uprights bored together so the weapon axis is true; bore concentricity 0.02. Break edges 0.5. Mass {mass_g(s, 'upright_l', 'al7075') / 1000:.2f} kg each.")
    save(fig, "UH60-002_upright")

def plate_drawing(s, top):
    fig, ax = sheet(); n = "top_plate" if top else "base_plate"
    draw(ax, outline(s[n], ">Z", ("x", "y")))
    if top: draw(ax, outline(s["hatch"], ">Z", ("x", "y")), lw=.8)
    hdim(ax, CH_REAR_X, CH_FRONT_X, CH_HALF_W + 30, f"{CH_FRONT_X - CH_REAR_X:.0f}")
    vdim(ax, CH_REAR_X - 25, -CH_HALF_W, CH_HALF_W, f"{2 * CH_HALF_W:.0f}")
    if top:
        note(ax, (HATCH_X[0] + 20, 0), (HATCH_X[0] - 20, -CH_HALF_W - 45), f"Battery hatch cut-out {HATCH_X[1] - HATCH_X[0]:.0f} × 140, R20 corners; lid UH60-003B is 4 mm smaller all round")
        note(ax, (-400, PULLEY_Y[1]), (-460, CH_HALF_W + 60), f"Belt exit slot {CH_FRONT_X + 1 - (-480):.0f} × {PULLEY_Y[1] - PULLEY_Y[0] + 6:.0f} (covered by the belt guard)")
        note(ax, (-640, -215), (-620, -CH_HALF_W - 75), "Main switch link hole, Ø22 (position on STEP)")
    else:
        note(ax, (WHEEL_X[0], WHEEL_Y), (WHEEL_X[0] + 10, CH_HALF_W + 60), f"4× wheel window 110 × {WHEEL_W + 8:.0f}")
        note(ax, (-560, 0), (-620, -CH_HALF_W - 45), "Weapon motor, ESC and battery tray holes: drill from base_plate.step")
    ax.text(CH_REAR_X, -CH_HALF_W - 95, "x measured from the weapon axis (datum A), +x forward. Perimeter screws: M5 at 60 mm pitch into the rails, 8 mm from the edge.", fontsize=8)
    ax.set_xlim(CH_REAR_X - 60, CH_FRONT_X + 40); ax.set_ylim(-CH_HALF_W - 105, CH_HALF_W + 80)
    if top:
        title_block(fig, "Top plate + battery hatch", "UH60-003", "Ti-6Al-4V (grade 5)", f"{TOP_T} mm", "1 + 1 spare",
                    "Laser or waterjet from top_plate.dxf; deburr; laser-mark name and class.",
                    f"Tol ±0.2. The hatch is the self-righting arm's landing pad, so keep it flat. Mass {(mass_g(s, 'top_plate', 'ti') + mass_g(s, 'hatch', 'ti')) / 1000:.2f} kg with hatch.")
        save(fig, "UH60-003_top_plate")
    else:
        title_block(fig, "Base plate", "UH60-004", "7075-T6 aluminium", f"{BASE_T:.0f} mm", "1",
                    "Waterjet from base_plate.dxf; drill and countersink perimeter holes.",
                    f"Tol ±0.2; flat within 0.5 over the whole plate. Ground clearance 14 mm. Mass {mass_g(s, 'base_plate', 'al7075') / 1000:.2f} kg.")
        save(fig, "UH60-004_base_plate")

def fork_drawing(s):
    fig, ax = sheet()
    draw(ax, outline(s["fork_l"], ">Y", ("x", "z")))
    ax.plot([CH_FRONT_X - 30, FORK_TIP_X + 40], [FLOOR_Z, FLOOR_Z], color=CL, lw=.8, ls="--"); ax.text(FORK_TIP_X + 42, FLOOR_Z, "floor", fontsize=8, color=CL, va="center")
    bbx = s["fork_l"].val().BoundingBox()
    hdim(ax, CH_FRONT_X, bbx.xmax, bbx.zmax + 25, f"{bbx.xmax - CH_FRONT_X:.0f}")
    vdim(ax, CH_FRONT_X - 20, bbx.zmin, bbx.zmax, f"{bbx.zmax - bbx.zmin:.0f}")
    ang = math.degrees(math.atan2(-132.0 - (FLOOR_Z + 1), CH_FRONT_X - FORK_TIP_X))
    note(ax, (-110, -190), (-60, -120), f"Ramp ≈ {abs(180 - abs(ang)):.0f}° to the floor; tip sharpened to 30°")
    note(ax, (CH_FRONT_X + 4, -180), (CH_FRONT_X + 30, -90), "Flange: 3× M8 through the bulkhead")
    ax.text(CH_FRONT_X - 20, FLOOR_Z - 40, f"Width {FORK_W:.0f} mm. Two per robot at y = {FORK_Y[0]:+.0f} and {FORK_Y[1]:+.0f} mm. Tip 1 mm above the floor with the robot on its wheels.", fontsize=8)
    ax.set_xlim(CH_FRONT_X - 60, FORK_TIP_X + 90); ax.set_ylim(FLOOR_Z - 55, bbx.zmax + 50)
    title_block(fig, "Front wedgelet (side profile)", "UH60-005", "Hardox 500 wear plate", f"{FORK_T:.0f} mm", "2 + 2 spares",
                "Laser cut flat pattern, brake bend (R ≥ 3t), weld gussets optional; do not heat the edge more than needed.",
                f"Shim at the flange to set the tip height. Mass {mass_g(s, 'fork_l', 'hardox') / 1000:.2f} kg each.")
    save(fig, "UH60-005_wedgelet")

def srimech_drawing(s):
    fig, ax = sheet(); L, Wd, T = SRIMECH_ARM
    draw(ax, outline(s["srimech_arm"], "+Z|>Z", ("x", "y")))
    k = SRIMECH_PIVOT_X
    ax.add_patch(Rectangle((k - 17, -Wd / 2), 34, Wd, fill=False, lw=1.2, color=INK)); centre(ax, k, 0, Wd / 2 + 15)
    hdim(ax, SRIMECH_PIVOT_X - 17, SRIMECH_PIVOT_X + L, Wd / 2 + 30, f"{L + 17:.0f}")
    vdim(ax, SRIMECH_PIVOT_X - 40, -Wd / 2, Wd / 2, f"{Wd:.0f}")
    note(ax, (SRIMECH_PIVOT_X, 0), (SRIMECH_PIVOT_X + 40, -Wd / 2 - 45), "Hinge knuckle Ø34, Ø20 bore, keyed to the gearmotor output")
    note(ax, (SRIMECH_PIVOT_X + L - 30, Wd / 2 - 10), (SRIMECH_PIVOT_X + L - 160, Wd / 2 + 60), "R30 corners")
    ax.set_xlim(SRIMECH_PIVOT_X - 70, SRIMECH_PIVOT_X + L + 40); ax.set_ylim(-Wd / 2 - 70, Wd / 2 + 80)
    title_block(fig, "Self-righting arm", "UH60-006", "Ti-6Al-4V (grade 5)", f"{T:.0f} mm", "1 + 1 spare",
                "Laser cut plate from srimech_arm.step; TIG weld the turned knuckle under argon; ream the bore after welding.",
                f"Arm swings up to 160° from the top plate; limit switch or ESC current limit stops it. Mass {mass_g(s, 'srimech_arm', 'ti') / 1000:.2f} kg.")
    save(fig, "UH60-006_srimech_arm")

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    s, _, _ = build.build_all(export=False)
    bar_drawing(s); upright_drawing(s); plate_drawing(s, True); plate_drawing(s, False); fork_drawing(s); srimech_drawing(s)
    print(sorted(f for f in os.listdir(OUT) if f.endswith(".png")))
