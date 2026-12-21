"""Dimensioned 2D manufacturing drawings for Unskinny D30, traced from the exact CadQuery edges."""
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
    tb.text(.985, .1, f"UNSKINNY D30 · REV A · {datetime.date.today():%Y-%m-%d} · Drawn: Mahak · Master geometry: STEP/DXF in d30/out/",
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

def drum_drawing(s):
    fig, ax = sheet(); R = DRUM_OD / 2
    yc = (DRUM_Y[0] + DRUM_Y[1]) / 2; sec = s["drum"].intersect(build.box(DRUM_X - 120, DRUM_X + 120, yc - 0.5, yc + 0.5, DRUM_Z - 120, DRUM_Z + 120))
    draw(ax, outline(sec, ">Y", ("x", "z"))); centre(ax, DRUM_X, DRUM_Z, TOOTH_R + 15)
    hdim(ax, DRUM_X - R, DRUM_X + R, DRUM_Z + TOOTH_R + 30, f"Ø{DRUM_OD:.0f} tube")
    vdim(ax, DRUM_X + TOOTH_R + 25, DRUM_Z, DRUM_Z + TOOTH_R, f"R{TOOTH_R:.0f} tooth tip")
    note(ax, (DRUM_X, DRUM_Z - DRUM_ID / 2), (DRUM_X - 150, DRUM_Z - TOOTH_R - 40), f"Ø{DRUM_ID:.0f} bore, hubs Ø{DRUM_HUB_OD:.0f} pressed in each end (6204 bearings on a Ø{DEAD_SHAFT_D:.0f} dead shaft)")
    note(ax, (DRUM_X + R, DRUM_Z + 10), (DRUM_X + 120, DRUM_Z + TOOTH_R + 40), f"{TEETH_PER_HALF} block teeth per half, {TOOTH_W:.0f} wide, {TOOTH_ARC:.0f}° arc; leading face radial, back ramped")
    ax.text(DRUM_X - TOOTH_R, DRUM_Z - TOOTH_R - 80, f"Section through one half at mid-length. Two halves, {DRUM_Y[1] - DRUM_Y[0]:.0f} long each, either side of the pulley; the second half is clocked 90°. Teeth move UP at the front.", fontsize=8)
    ax.set_xlim(DRUM_X - TOOTH_R - 70, DRUM_X + TOOTH_R + 200); ax.set_ylim(DRUM_Z - TOOTH_R - 95, DRUM_Z + TOOTH_R + 70)
    title_block(fig, "Drum half (×2, clocked 90°)", "UD30-001", DRUM_MATERIAL, f"{DRUM_Y[1] - DRUM_Y[0]:.0f} mm long", "2 + 1 spare",
                "Turn from S7 bar stock; mill teeth from the solid; vacuum harden and double temper; grind bore for the hub press fit.",
                f"Bore H7 for the hub; teeth true to the axis within 0.05. Balance the assembled drum to < 3 g·mm. Mass {mass_g(s, 'drum', 's7') / 1000:.2f} kg both halves.")
    save(fig, "UD30-001_drum")

def arm_drawing(s):
    fig, ax = sheet()
    draw(ax, outline(s["arm_l"], ">Y", ("x", "z"))); centre(ax, 0, 0, ARM_R_PIVOT + 15); centre(ax, ARM_L, 0, ARM_R_DRUM + 15)
    hdim(ax, 0, ARM_L, ARM_R_DRUM + 30, f"{ARM_L:.0f} pivot to drum axis")
    vdim(ax, ARM_L + ARM_R_DRUM + 20, -ARM_R_DRUM, ARM_R_DRUM, f"{2 * ARM_R_DRUM:.0f}")
    note(ax, (0, 0), (-40, -ARM_R_DRUM - 45), f"Ø{PIVOT_D:.0f} H7 pivot bore, keyed to the arm gear")
    note(ax, (ARM_L, 0), (ARM_L - 40, -ARM_R_DRUM - 45), f"Ø{DEAD_SHAFT_D:.0f} H7 dead-shaft bore, M10 lock-pin hole beside it")
    note(ax, (WMOTOR_X, 0), (WMOTOR_X - 60, ARM_R_DRUM + 60), "Weapon motor spigot bore; 4× M6 to the motor face")
    ax.set_xlim(-ARM_R_PIVOT - 60, ARM_L + ARM_R_DRUM + 70); ax.set_ylim(-ARM_R_DRUM - 70, ARM_R_DRUM + 80)
    title_block(fig, "Weapon arm (left, right is mirrored)", "UD30-002", "7075-T6 aluminium", f"{ARM_T:.0f} mm", "2 + 1 spare",
                "CNC mill from 25 mm plate using arm_l.step / arm_l.dxf; bore both arms together in one setup.",
                f"Bores parallel within 0.02. Arm swings 0° to {ARM_UP_MAX_DEG:.0f}° up; lower stops on the cheeks. Mass {mass_g(s, 'arm_l', 'al7075') / 1000:.2f} kg each.")
    save(fig, "UD30-002_arm")

def cheek_drawing(s):
    fig, ax = sheet()
    draw(ax, outline(s["cheek_l"], ">Y", ("x", "z"))); centre(ax, 0, 0, PIVOT_D / 2 + 15)
    hdim(ax, CHEEK_X[0], STOP_X[1], 85, f"{STOP_X[1] - CHEEK_X[0]:.0f}")
    vdim(ax, CHEEK_X[0] - 20, -60, 60, "120")
    note(ax, (0, 0), (-60, 100), f"Ø{PIVOT_D:.0f} H7 pivot bore, flanged bush")
    note(ax, ((STOP_X[0] + STOP_X[1]) / 2, STOP_Z[0]), (90, -110), "Lower stop tab reaches in under the arm plate (gap < 1.5 mm)")
    ax.set_xlim(CHEEK_X[0] - 60, STOP_X[1] + 140); ax.set_ylim(-130, 120)
    title_block(fig, "Pivot cheek (left, right is mirrored)", "UD30-003", "7075-T6 aluminium", f"{CHEEK_T:.0f} mm", "2",
                "CNC mill from cheek_l.step; bolt through the bulkhead with 6× M8 12.9.",
                f"Pivot bores of both cheeks line-reamed after assembly. Mass {mass_g(s, 'cheek_l', 'al7075') / 1000:.2f} kg each.")
    save(fig, "UD30-003_cheek")

def plate_drawing(s, top):
    fig, ax = sheet(); n = "top_plate" if top else "base_plate"
    draw(ax, outline(s[n], ">Z", ("x", "y")))
    if top: draw(ax, outline(s["hatch"], ">Z", ("x", "y")), lw=.8)
    hdim(ax, CH_REAR_X, CH_FRONT_X, CH_HALF_W + 30, f"{CH_FRONT_X - CH_REAR_X:.0f}")
    vdim(ax, CH_REAR_X - 25, -CH_HALF_W, CH_HALF_W, f"{2 * CH_HALF_W:.0f}")
    if top:
        note(ax, (HATCH_X[0] + 20, 0), (HATCH_X[0] - 20, -CH_HALF_W - 45), f"Battery hatch cut-out {HATCH_X[1] - HATCH_X[0]:.0f} × 140, R20 corners; lid UD30-004B is 4 mm smaller all round")
        note(ax, (WHEEL_X[1], WHEEL_Y), (WHEEL_X[1] + 40, CH_HALF_W + 60), f"4× wheel well {WHEEL_D + 12:.0f} × {WHEEL_W + 8:.0f} (wheels stand proud both ways up)")
        note(ax, (-640, -215), (-620, -CH_HALF_W - 75), "Main switch link hole, Ø22 (position on STEP)")
    else:
        note(ax, (WHEEL_X[0], WHEEL_Y), (WHEEL_X[0] + 10, CH_HALF_W + 60), f"4× wheel well {WHEEL_D + 12:.0f} × {WHEEL_W + 8:.0f}")
        note(ax, (-560, 0), (-620, -CH_HALF_W - 45), "Weapon motor, ESC and battery tray holes: drill from base_plate.step")
    ax.text(CH_REAR_X, -CH_HALF_W - 95, "x measured from the arm pivot (datum A), +x forward. Perimeter screws: M5 at 60 mm pitch into the rails, 8 mm from the edge.", fontsize=8)
    ax.set_xlim(CH_REAR_X - 60, CH_FRONT_X + 40); ax.set_ylim(-CH_HALF_W - 105, CH_HALF_W + 80)
    if top:
        title_block(fig, "Top plate + battery hatch", "UD30-004", "Ti-6Al-4V (grade 5)", f"{TOP_T} mm", "1 + 1 spare",
                    "Laser or waterjet from top_plate.dxf; deburr; laser-mark name and class.",
                    f"Tol ±0.2. Keep the hatch flush; nothing above it may stand proud (invertible). Mass {(mass_g(s, 'top_plate', 'ti') + mass_g(s, 'hatch', 'ti')) / 1000:.2f} kg with hatch.")
        save(fig, "UD30-004_top_plate")
    else:
        title_block(fig, "Base plate", "UD30-005", "7075-T6 aluminium", f"{BASE_T:.0f} mm", "1",
                    "Waterjet from base_plate.dxf; drill and countersink perimeter holes.",
                    f"Tol ±0.2; flat within 0.5 over the whole plate. Ground clearance {-FLOOR_Z+CH_BOT_Z:.0f} mm. Mass {mass_g(s, 'base_plate', 'al7075') / 1000:.2f} kg.")
        save(fig, "UD30-005_base_plate")

def fork_drawing(s):
    fig, ax = sheet()
    draw(ax, outline(s["fork_l"], ">Y", ("x", "z")))
    ax.plot([CH_FRONT_X - 30, FORK_TIP_X + 40], [FLOOR_Z, FLOOR_Z], color=CL, lw=.8, ls="--"); ax.text(FORK_TIP_X + 42, FLOOR_Z, "floor", fontsize=8, color=CL, va="center")
    bbx = s["fork_l"].val().BoundingBox()
    hdim(ax, CH_FRONT_X, bbx.xmax, bbx.zmax + 25, f"{bbx.xmax - CH_FRONT_X:.0f}")
    vdim(ax, CH_FRONT_X - 20, bbx.zmin, bbx.zmax, f"{bbx.zmax - bbx.zmin:.0f}")
    ang = math.degrees(math.atan2(CH_BOT_Z - (FLOOR_Z + 1), CH_FRONT_X - FORK_TIP_X))
    note(ax, (-110, -190), (-60, -120), f"Ramp ≈ {abs(180 - abs(ang)):.0f}° to the floor; tip sharpened to 30°")
    note(ax, (CH_FRONT_X + 4, -180), (CH_FRONT_X + 30, -90), "Flange: 3× M8 through the bulkhead")
    ax.text(CH_FRONT_X - 20, FLOOR_Z - 40, f"Width {FORK_W:.0f} mm. Two per robot at y = {FORK_Y[0]:+.0f} and {FORK_Y[1]:+.0f} mm. Hinged; tip rides 0.3 mm above the floor on UHMW skids.", fontsize=8)
    ax.set_xlim(CH_FRONT_X - 60, FORK_TIP_X + 90); ax.set_ylim(FLOOR_Z - 55, bbx.zmax + 50)
    title_block(fig, "Front wedgelet (side profile)", "UD30-006", "Hardox 500 wear plate", f"{FORK_T:.0f}→{FORK_T_TIP:.0f} mm taper", "2 + 2 spares",
                f"Water-jet from {FORK_T:.0f} mm plate, grind the ramp face to taper to {FORK_T_TIP:.0f} mm at the tip (keep full thickness at the root, where it bends); do not heat the edge more than needed.",
                f"Shim at the flange to set the tip height. Mass {mass_g(s, 'fork_l', 'hardox') / 1000:.2f} kg each.")
    save(fig, "UD30-006_wedgelet")

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    s, _, _ = build.build_all(export=False)
    drum_drawing(s); arm_drawing(s); cheek_drawing(s); plate_drawing(s, True); plate_drawing(s, False); fork_drawing(s)
    print(sorted(f for f in os.listdir(OUT) if f.endswith(".png")))
