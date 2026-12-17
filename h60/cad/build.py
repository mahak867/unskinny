"""Parametric CAD for Unskinny H60 (60 kg vertical bar spinner), built from params.py with CadQuery.
Exports STL for every part, STEP and DXF for the cut parts, a STEP assembly and out/cad_report.json
(masses, bar inertia about the weapon axis, centre of mass)."""
import json, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from scipy.spatial import ConvexHull
import cadquery as cq
from params import *

OUT = os.path.join(ROOT, "out")
XZ = lambda: cq.Workplane("XZ")          # sketches in x/z, extrudes along -y

def slab_y(profile_pts, y0, y1):
    """Extrude a closed x/z polygon between y0 and y1."""
    return XZ().polyline(profile_pts).close().extrude(-(y1 - y0)).translate((0, y0, 0))

def cyl_y(r, y0, y1, x=0.0, z=0.0):
    return XZ().circle(r).extrude(-(y1 - y0)).translate((x, y0, z))

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0).translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))

# ---------------- weapon ----------------
def bar():
    L, W = BAR_L / 2, BAR_W / 2; cx, cz = TOOTH_CHAMFER
    # point-symmetric: the impact corner leads (top at +x, bottom at -x), the trailing corner is relieved
    pts = [(L, W), (-L + cx, W), (-L, W - cz), (-L, -W), (L - cx, -W), (L, -W + cz)]
    b = slab_y(pts, -BAR_T / 2, BAR_T / 2)
    b = b.cut(cyl_y(BAR_BORE / 2, -BAR_T, BAR_T))
    for k in range(BAR_BOLTS):
        a = 2 * math.pi * k / BAR_BOLTS
        b = b.cut(cyl_y(BAR_BOLT_D / 2, -BAR_T, BAR_T, BAR_HOLE_PCD / 2 * math.cos(a), BAR_HOLE_PCD / 2 * math.sin(a)))
    return b

def hubs():
    out = None
    for s in (1, -1):
        y0 = s * BAR_T / 2; y1 = s * (BAR_T / 2 + HUB_T)
        h = cyl_y(HUB_D / 2, min(y0, y1), max(y0, y1)).cut(cyl_y(SHAFT_D / 2, -200, 200))
        for k in range(BAR_BOLTS):
            a = 2 * math.pi * k / BAR_BOLTS
            h = h.cut(cyl_y(BAR_BOLT_D / 2, -200, 200, BAR_HOLE_PCD / 2 * math.cos(a), BAR_HOLE_PCD / 2 * math.sin(a)))
        out = h if out is None else out.union(h)
    return out

def shaft():
    return cyl_y(SHAFT_D / 2, *SHAFT_Y).cut(cyl_y(SHAFT_BORE / 2, SHAFT_Y[0] - 1, SHAFT_Y[1] + 1))

def pulley():
    return cyl_y(PULLEY_W_D / 2, *PULLEY_Y).cut(cyl_y(SHAFT_D / 2, -200, 200))

def upright_profile():
    """x/z outline: a boss around the weapon axis, tapering back into the chassis below the top plate."""
    z0, z1 = CH_BOT_Z + BASE_T + 8, CH_TOP_Z - TOP_T - 8
    pts = [(UPRIGHT_BOSS_R * math.cos(t), UPRIGHT_BOSS_R * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 90, endpoint=False)]
    pts += [(CH_FRONT_X, z0), (CH_FRONT_X, z1)]
    hull = ConvexHull(np.array(pts)); arm = [tuple(map(float, pts[i])) for i in hull.vertices]
    rect = [(UPRIGHT_BACK_X, z0), (CH_FRONT_X + 1, z0), (CH_FRONT_X + 1, z1), (UPRIGHT_BACK_X, z1)]
    return arm, rect, (z0, z1)

def upright(s):
    arm, rect, (z0, z1) = upright_profile()
    y0, y1 = (UPRIGHT_Y0, UPRIGHT_Y0 + UPRIGHT_T) if s > 0 else (-UPRIGHT_Y0 - UPRIGHT_T, -UPRIGHT_Y0)
    u = slab_y(arm, y0, y1).union(slab_y(rect, y0, y1))
    u = u.cut(cyl_y(BEARING_OD / 2, y0 - 1, y1 + 1))
    zc, hz = (z0 + z1) / 2, (z1 - z0) / 2 - 22
    for xc in (-420.0, -330.0):           # lightening pockets inside the chassis
        u = u.cut(XZ().center(xc, zc).slot2D(hz * 2, 50, 90).extrude(-(UPRIGHT_T + 2)).translate((0, y0 - 1, 0)))
    u = u.cut(XZ().center(-150, -95).slot2D(150, 46, 28).extrude(-(UPRIGHT_T + 2)).translate((0, y0 - 1, 0)))
    return u

# ---------------- chassis ----------------
def base_plate():
    p = box(CH_REAR_X, CH_FRONT_X, -CH_HALF_W, CH_HALF_W, CH_BOT_Z, CH_BOT_Z + BASE_T)
    for x in WHEEL_X:
        for y in (WHEEL_Y, -WHEEL_Y):
            p = p.cut(box(x - 55, x + 55, y - WHEEL_W / 2 - 4, y + WHEEL_W / 2 + 4, CH_BOT_Z - 1, CH_BOT_Z + BASE_T + 1))
    return p

def top_plate():
    p = box(CH_REAR_X, CH_FRONT_X, -CH_HALF_W, CH_HALF_W, CH_TOP_Z - TOP_T, CH_TOP_Z)
    p = p.cut(box(HATCH_X[0], HATCH_X[1], -70, 70, CH_TOP_Z - 10, CH_TOP_Z + 1).edges("|Z").fillet(20))  # battery hatch (lid is separate)
    p = p.cut(box(-480, CH_FRONT_X + 1, PULLEY_Y[0] - 3, PULLEY_Y[1] + 3, CH_TOP_Z - 10, CH_TOP_Z + 1))    # belt exit slot (guarded)
    return p

def hatch():
    return box(HATCH_X[0] + 4, HATCH_X[1] - 4, -66, 66, CH_TOP_Z - TOP_T, CH_TOP_Z).edges("|Z").fillet(16)

def rails():
    zi0, zi1 = CH_BOT_Z + BASE_T, CH_TOP_Z - TOP_T
    l = box(CH_REAR_X + REAR_T, CH_FRONT_X - BULK_T, CH_HALF_W - RAIL_T, CH_HALF_W, zi0, zi1)
    r = box(CH_REAR_X + REAR_T, CH_FRONT_X - BULK_T, -CH_HALF_W, -CH_HALF_W + RAIL_T, zi0, zi1)
    rear = box(CH_REAR_X, CH_REAR_X + REAR_T, -CH_HALF_W, CH_HALF_W, zi0, zi1)
    for x in (-390, -560, -690):            # lightening windows in the side rails (clear of the axles)
        for rail in ("l", "r"):
            cut = XZ().center(x, (zi0 + zi1) / 2 + 12).slot2D(110, 70, 0).extrude(-30).translate((0, CH_HALF_W + 10, 0))
            cut = cut if rail == "l" else cut.mirror("XZ")
            if rail == "l": l = l.cut(cut)
            else: r = r.cut(cut)
    return l.union(r).union(rear)

def bulkhead():
    zi0, zi1 = CH_BOT_Z + BASE_T, CH_TOP_Z - TOP_T
    b = box(CH_FRONT_X - BULK_T, CH_FRONT_X, -CH_HALF_W, CH_HALF_W, zi0, zi1)
    for s in (1, -1):
        b = b.cut(box(CH_FRONT_X - BULK_T - 1, CH_FRONT_X + 1, min(s * UPRIGHT_Y0, s * (UPRIGHT_Y0 + UPRIGHT_T)) - 0.5,
                      max(s * UPRIGHT_Y0, s * (UPRIGHT_Y0 + UPRIGHT_T)) + 0.5, zi0 - 1, zi1 + 1))
    b = b.cut(box(CH_FRONT_X - BULK_T - 1, CH_FRONT_X + 1, PULLEY_Y[0] - 2, PULLEY_Y[1] + 4, -175, zi1 + 1))  # belt slot
    return b

def fork(y):
    """Hardox wedgelet: a bent plate, ramp from the floor up to the bulkhead plus a bolting flange."""
    A, B = np.array([FORK_TIP_X, FLOOR_Z + 1.0]), np.array([CH_FRONT_X, -132.0])
    d = (B - A) / np.linalg.norm(B - A); n = np.array([d[1], -d[0]])          # points down/back
    if n[1] > 0: n = -n
    A2, B2 = A + n * FORK_T, B + n * FORK_T
    lift = (FLOOR_Z + 1.0) - min(A[1], A2[1]); A, A2, B, B2 = A + [0, lift], A2 + [0, lift], B + [0, lift], B2 + [0, lift]
    ramp = slab_y([tuple(A), tuple(B), tuple(B2), tuple(A2)], y - FORK_W / 2, y + FORK_W / 2)
    flange = box(CH_FRONT_X, CH_FRONT_X + FORK_T, y - FORK_W / 2, y + FORK_W / 2, CH_BOT_Z + 2, B[1])
    return ramp.union(flange).intersect(box(CH_FRONT_X, 400, y - FORK_W, y + FORK_W, -400, 0))

def belt_profile(r_extra=0.0):
    """Closed x/z outline around both pulleys (convex hull of two circles)."""
    pts = []
    for (x, z, r) in ((0.0, 0.0, PULLEY_W_D / 2 + r_extra), (WMOTOR_X, WMOTOR_Z, PULLEY_M_D / 2 + r_extra)):
        pts += [(x + r * math.cos(t), z + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 120, endpoint=False)]
    h = ConvexHull(np.array(pts)); return [tuple(map(float, pts[i])) for i in h.vertices]

def belt():
    y0, y1 = PULLEY_Y[0] + 1, PULLEY_Y[1] - 1
    return slab_y(belt_profile(5.6), y0, y1).cut(slab_y(belt_profile(0.0), y0 - 1, y1 + 1))

# ---------------- bought-in stand-ins (exact envelopes for clearance checks) ----------------
def wheels():
    return [cyl_y(WHEEL_D / 2, y - WHEEL_W / 2, y + WHEEL_W / 2, x, AXLE_Z) for x in WHEEL_X for y in (WHEEL_Y, -WHEEL_Y)]

def drive_motors():
    out = []
    for x in WHEEL_X:
        for s in (1, -1):
            yi = s * (WHEEL_Y - WHEEL_W / 2 - 2); yo = yi - s * DRIVE_L
            out.append(cyl_y(DRIVE_D / 2, min(yi, yo), max(yi, yo), x, AXLE_Z))
    return out

def weapon_motor():
    y0 = PULLEY_Y[1] + 8
    return cyl_y(WMOTOR_D / 2, y0, y0 + WMOTOR_L, WMOTOR_X, WMOTOR_Z).union(cyl_y(6, PULLEY_Y[0], y0, WMOTOR_X, WMOTOR_Z)) \
        .union(cyl_y(PULLEY_M_D / 2, *PULLEY_Y, WMOTOR_X, WMOTOR_Z))

def batteries():
    zb = CH_BOT_Z + BASE_T
    return [box(x - BATT[0] / 2, x + BATT[0] / 2, -BATT[1] / 2, BATT[1] / 2, zb + 2, zb + 2 + BATT[2]) for x in BATT_X]

def escs():
    zb = CH_BOT_Z + BASE_T
    w = box(ESC_W[0] - 55, ESC_W[0] + 55, ESC_W[1] - 32, ESC_W[1] + 32, zb + 2, zb + 40)
    d = [box(x - 40, x + 40, y - 28, y + 28, zb + 2, zb + 27) for x, y in ESC_D]
    return [w] + d

def srimech():
    L, Wd, T = SRIMECH_ARM; zt = CH_TOP_Z
    arm = box(SRIMECH_PIVOT_X + 18, SRIMECH_PIVOT_X + L, -Wd / 2, Wd / 2, zt + 4, zt + 4 + T).edges("|Z").fillet(30)
    knuckle = cyl_y(17, -Wd / 2, Wd / 2, SRIMECH_PIVOT_X, zt + 17)
    motor = cyl_y(26, -95, 95, SRIMECH_PIVOT_X + 25, CH_TOP_Z - TOP_T - 30)
    return arm.union(knuckle), motor

PARTS = {  # made parts: name -> (builder, material)
    "bar": (bar, "s7"), "hubs": (hubs, "al7075"), "shaft": (shaft, "steel"), "pulley": (pulley, "al7075"),
    "upright_l": (lambda: upright(1), "al7075"), "upright_r": (lambda: upright(-1), "al7075"),
    "base_plate": (base_plate, "al7075"), "top_plate": (top_plate, "ti"), "hatch": (hatch, "ti"),
    "rails": (rails, "al7075"), "bulkhead": (bulkhead, "hardox"),
    "fork_l": (lambda: fork(FORK_Y[0]), "hardox"), "fork_r": (lambda: fork(FORK_Y[1]), "hardox"),
    "srimech_arm": (lambda: srimech()[0], "ti"),
}
COLORS = {"bar": (0.55, 0.6, 0.65), "top_plate": (0.62, 0.6, 0.58), "hatch": (0.62, 0.6, 0.58), "rails": (0.78, 0.79, 0.8),
          "base_plate": (0.6, 0.62, 0.64), "upright_l": (0.85, 0.35, 0.1), "upright_r": (0.85, 0.35, 0.1),
          "bulkhead": (0.3, 0.32, 0.34), "fork_l": (0.3, 0.32, 0.34), "fork_r": (0.3, 0.32, 0.34)}

# where the bought mass sits (x, y, z in mm), for the centre of mass
def bought_positions():
    zb = CH_BOT_Z + BASE_T
    return {"weapon_motor_80100": (WMOTOR_X, PULLEY_Y[1] + 58, WMOTOR_Z), "weapon_esc_300a": (ESC_W[0], ESC_W[1], zb + 20),
            "drive_motors_gearboxes_x4": (sum(WHEEL_X) / 2, 0, AXLE_Z), "wheels_hubs_x4": (sum(WHEEL_X) / 2, 0, AXLE_Z),
            "drive_escs_x2": ((ESC_D[0][0] + ESC_D[1][0]) / 2, 0, zb + 14), "lipo_6s_5000_x2": (sum(BATT_X) / 2, 0, zb + 24),
            "belt_pulleys": (WMOTOR_X / 2, 78, WMOTOR_Z / 2), "bearings_collars": (0, 0, 0),
            "srimech_gearmotor": (SRIMECH_PIVOT_X + 25, 0, CH_TOP_Z - 33), "rx_estop_switch": (RX_XY[0], RX_XY[1], zb + 15),
            "wiring": (-520, 0, zb + 30), "fasteners": (-450, 0, -150)}

def build_all(export=True):
    os.makedirs(OUT, exist_ok=True)
    solids, masses, com = {}, {}, np.zeros(3)
    for name, (fn, mat) in PARTS.items():
        s = fn(); solids[name] = s
        v = s.val() if len(s.vals()) == 1 else cq.Compound.makeCompound(s.vals())
        g = abs(v.Volume()) / 1000 * RHO[mat]; masses[name] = round(g, 1)
        c = cq.Shape.centerOfMass(v); com += g * np.array([c.x, c.y, c.z])
    for i, w in enumerate(wheels()): solids[f"wheel_{i}"] = w
    for i, m in enumerate(drive_motors()): solids[f"drive_{i}"] = m
    solids["weapon_motor"] = weapon_motor()
    for i, b in enumerate(batteries()): solids[f"battery_{i}"] = b
    for i, e in enumerate(escs()): solids[f"esc_{i}"] = e
    solids["srimech_motor"] = srimech()[1]; solids["belt"] = belt()
    for k, p in bought_positions().items():
        com += BOUGHT[k] * np.array(p)
    total = sum(masses.values()) + sum(BOUGHT.values()); com /= total
    if export:
        for n, s in solids.items():
            cq.exporters.export(s, os.path.join(OUT, f"{n}.stl"), tolerance=0.1, angularTolerance=0.15)
        for n in ("bar", "upright_l", "fork_l", "base_plate", "top_plate", "bulkhead", "srimech_arm"):
            cq.exporters.export(solids[n], os.path.join(OUT, f"{n}.step"))
        for n, plane in (("bar", "XZ"), ("upright_l", "XZ"), ("base_plate", "XY"), ("top_plate", "XY")):
            sec = solids[n].section() if plane == "XY" else cq.Workplane("XZ").add(solids[n].val()).section()
            try: cq.exporters.export(sec, os.path.join(OUT, f"{n}.dxf"))
            except Exception: pass
        asm = cq.Assembly(name="unskinny_h60")
        for n, s in solids.items():
            asm.add(s, name=n, color=cq.Color(*COLORS.get(n, (0.2, 0.2, 0.22))))
        asm.export(os.path.join(OUT, "unskinny_h60_assembly.step"))
    I = cq.Shape.matrixOfInertia(solids["bar"].val())   # about the bar's centre of mass = weapon axis
    Iyy = I[1][1] * RHO["s7"] * 1e3 * 1e-15
    rep = {"masses_g": masses, "bar_Iyy_kgm2": Iyy, "com_mm": [round(float(c), 1) for c in com], "total_g": round(total, 1)}
    json.dump(rep, open(os.path.join(OUT, "cad_report.json"), "w"), indent=2)
    return solids, masses, Iyy

if __name__ == "__main__":
    _, m, I = build_all()
    print(json.dumps(json.load(open(os.path.join(OUT, "cad_report.json"))), indent=2))
