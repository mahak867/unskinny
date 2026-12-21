"""Parametric CAD for Unskinny D30 (30 kg drum on a powered arm), built from params.py with CadQuery.
Exports STL for every part, STEP and DXF for the cut parts, a STEP assembly and out/cad_report.json
(masses, drum inertia about its axis, centre of mass)."""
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
def _ring(r_out, r_in, y0, y1, x=DRUM_X, z=DRUM_Z):
    return cyl_y(r_out, y0, y1, x, z).cut(cyl_y(r_in, y0 - 1, y1 + 1, x, z))

def drum():
    """Two S7 halves either side of the pulley; each has two block teeth 180 deg apart, the halves clocked 90 deg."""
    out = None
    for s, clock in ((1, 0.0), (-1, 90.0)):
        y0, y1 = sorted((s * DRUM_Y[0], s * DRUM_Y[1]))
        h = _ring(DRUM_OD / 2, DRUM_ID / 2, y0, y1)
        yc = (y0 + y1) / 2
        for k in range(TEETH_PER_HALF):
            a = math.radians(clock + 180.0 * k)
            r0, r1 = DRUM_OD / 2 - 5, TOOTH_R
            t = box(r0, r1, yc - TOOTH_W / 2, yc + TOOTH_W / 2, -TOOTH_ARC / 2, TOOTH_ARC / 2)
            # leading face radial, back of the tooth ramps down into the tube
            t = t.cut(slab_y([(r0, -TOOTH_ARC / 2 - 1), (r1 + 1, -TOOTH_ARC / 2 - 1), (r0 - 1, TOOTH_ARC / 2 - 11)], yc - 47, yc + 47))
            t = t.rotate((0, 0, 0), (0, 1, 0), -math.degrees(a)).translate((DRUM_X, 0, DRUM_Z))
            h = h.union(t)
        out = h if out is None else out.union(h)
    return out

def drum_hubs():
    out = None
    for s in (1, -1):
        for e in (DRUM_Y[0], DRUM_Y[1] - DRUM_HUB_T):
            y0 = s * e; y1 = s * (e + DRUM_HUB_T)
            h = _ring(DRUM_HUB_OD / 2 - 0.05, DRUM_HUB_ID / 2, min(y0, y1), max(y0, y1))
            out = h if out is None else out.union(h)
    return out

def drum_bearings():
    out = None
    for s in (1, -1):
        for e in (DRUM_Y[0], DRUM_Y[1] - BRG_W):
            y0 = s * e; y1 = s * (e + BRG_W)
            b = _ring(DRUM_HUB_ID / 2 - 0.05, DEAD_SHAFT_D / 2 + 0.05, min(y0, y1), max(y0, y1))
            out = b if out is None else out.union(b)
    return out

def dead_shaft():
    y = ARM_Y0 + ARM_T
    return _ring(DEAD_SHAFT_D / 2, DEAD_SHAFT_BORE / 2, -y, y)

def pulley():
    return _ring(PULLEY_W_D / 2, DEAD_SHAFT_D / 2 + 0.1, PULLEY_Y[0] + 0.5, PULLEY_Y[1] - 0.5)

def arm_profile():
    pts = []
    for (x, r) in ((0.0, ARM_R_PIVOT), (ARM_L, ARM_R_DRUM)):
        pts += [(x + r * math.cos(t), r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 90, endpoint=False)]
    h = ConvexHull(np.array(pts)); return [tuple(map(float, pts[i])) for i in h.vertices]

def arm(s):
    y0, y1 = sorted((s * ARM_Y0, s * (ARM_Y0 + ARM_T)))
    a = slab_y(arm_profile(), y0, y1)
    a = a.cut(cyl_y(PIVOT_D / 2 + 0.1, y0 - 1, y1 + 1)).cut(cyl_y(DEAD_SHAFT_D / 2 + 0.1, y0 - 1, y1 + 1, DRUM_X, DRUM_Z))
    a = a.cut(XZ().center(101, 0).slot2D(55, 23, 0).extrude(-(ARM_T + 2)).translate((0, y0 - 1, 0)))   # lightening slot
    a = a.cut(cyl_y(WMOTOR_D / 2 - 14, y0 - 1, y1 + 1, WMOTOR_X, WMOTOR_Z))                            # motor spigot bore
    return a

def motor_mount():
    return box(MOUNT_X[0], MOUNT_X[1], -ARM_Y0 + 0.1, ARM_Y0 - 0.1, *MOUNT_Z)

def pivot_shaft():
    return _ring(PIVOT_D / 2, PIVOT_BORE / 2, -PIVOT_Y, PIVOT_Y, 0.0, 0.0)

def cheek(s):
    y0, y1 = sorted((s * CHEEK_Y0, s * (CHEEK_Y0 + CHEEK_T)))
    pts = [(CHEEK_X[0], -47), (CHEEK_X[0], 47), (0, 47), (CHEEK_X[1], 25), (CHEEK_X[1], STOP_Z[1]), (STOP_X[1], STOP_Z[1]),
           (STOP_X[1], STOP_Z[0]), (0, -47)]
    c = slab_y(pts, y0, y1).cut(cyl_y(PIVOT_D / 2 + 0.1, y0 - 1, y1 + 1))
    sy0, sy1 = sorted((s * (ARM_Y0 + 0.5), s * CHEEK_Y0))     # stop tab reaches in under the arm plate
    tab = box(STOP_X[0], STOP_X[1], min(sy0, sy1), max(sy0, sy1) + (0.0), STOP_Z[0], STOP_Z[1])
    return c.union(tab)

# ---------------- chassis ----------------
def _wells(p, z0, z1):
    for x in WHEEL_X:
        for y in (WHEEL_Y, -WHEEL_Y):
            p = p.cut(box(x - WHEEL_D / 2 - 6, x + WHEEL_D / 2 + 6, y - WHEEL_W / 2 - 4, y + WHEEL_W / 2 + 4, z0 - 1, z1 + 1))
    return p

def base_plate():
    return _wells(box(CH_REAR_X, CH_FRONT_X, -CH_HALF_W, CH_HALF_W, CH_BOT_Z, CH_BOT_Z + BASE_T), CH_BOT_Z, CH_BOT_Z + BASE_T)

def top_plate():
    p = _wells(box(CH_REAR_X, CH_FRONT_X, -CH_HALF_W, CH_HALF_W, CH_TOP_Z - TOP_T, CH_TOP_Z), CH_TOP_Z - TOP_T, CH_TOP_Z)
    return p.cut(box(HATCH_X[0], HATCH_X[1], -55, 55, CH_TOP_Z - 8, CH_TOP_Z + 1).edges("|Z").fillet(16))

def hatch():
    return box(HATCH_X[0] + 3, HATCH_X[1] - 3, -52, 52, CH_TOP_Z - TOP_T, CH_TOP_Z).edges("|Z").fillet(12)

def top_guard():
    """Fight-sim upgrade: Ti doubler over the ESC bay, plus one bonded to the hatch (both bolt on top)."""
    z0, z1 = CH_TOP_Z, CH_TOP_Z + TOP_GUARD_T
    bay = box(-385.0, -215.0, -130.0, 130.0, z0, z1).edges("|Z").fillet(10)
    dbl = box(HATCH_X[0] + 6, HATCH_X[1] - 6, -46, 46, z0, z1).edges("|Z").fillet(10)
    return bay.union(dbl)

def rails():
    zi0, zi1 = CH_BOT_Z + BASE_T, CH_TOP_Z - TOP_T
    l = box(CH_REAR_X + REAR_T, CH_FRONT_X - BULK_T, CH_HALF_W - RAIL_T, CH_HALF_W, zi0, zi1)
    r = box(CH_REAR_X + REAR_T, CH_FRONT_X - BULK_T, -CH_HALF_W, -CH_HALF_W + RAIL_T, zi0, zi1)
    for x in (-257.0,):                      # window between the axles
        cut = XZ().center(x, 0).slot2D(125, 62, 0).extrude(-(2 * CH_HALF_W + 20)).translate((0, CH_HALF_W + 10, 0))
        l, r = l.cut(cut), r.cut(cut)
    for x in WHEEL_X:                       # axle holes
        ax = cyl_y(9, -CH_HALF_W - 1, CH_HALF_W + 1, x, AXLE_Z)
        l, r = l.cut(ax), r.cut(ax)
    return l.union(r)

def rear_wall():
    return box(CH_REAR_X, CH_REAR_X + REAR_T, -CH_HALF_W, CH_HALF_W, CH_BOT_Z + BASE_T, CH_TOP_Z - TOP_T)

def bulkhead():
    zi0, zi1 = CH_BOT_Z + BASE_T, CH_TOP_Z - TOP_T
    b = _wells(box(CH_FRONT_X - BULK_T, CH_FRONT_X, -CH_HALF_W, CH_HALF_W, zi0, zi1), zi0, zi1)
    for s in (1, -1):                       # relief for the arm bosses swinging past the nose
        y0, y1 = sorted((s * (ARM_Y0 - 2), s * (ARM_Y0 + ARM_T + 2)))
        b = b.cut(cyl_y(ARM_R_PIVOT + 3, y0, y1))
    return b

def fork(y):
    A, B = np.array([FORK_TIP_X, FLOOR_Z + (0.3 if FORK_SKIM else 1.0)]), np.array([CH_FRONT_X, CH_BOT_Z + 23.0])
    d = (B - A) / np.linalg.norm(B - A); n = np.array([d[1], -d[0]])
    if n[1] > 0: n = -n
    A2, B2 = A + n * FORK_T_TIP, B + n * FORK_T
    lift = (FLOOR_Z + (0.3 if FORK_SKIM else 1.0)) - min(A[1], A2[1]); A, A2, B, B2 = A + [0, lift], A2 + [0, lift], B + [0, lift], B2 + [0, lift]
    ramp = slab_y([tuple(A), tuple(B), tuple(B2), tuple(A2)], y - FORK_W / 2, y + FORK_W / 2)
    flange = box(CH_FRONT_X, CH_FRONT_X + FORK_T, y - FORK_W / 2, y + FORK_W / 2, CH_BOT_Z + 2, B[1] + 8)
    return ramp.union(flange).intersect(box(CH_FRONT_X, 400, y - FORK_W, y + FORK_W, -400, 0))

def belt_profile(r_extra=0.0):
    pts = []
    for (x, z, r) in ((DRUM_X, DRUM_Z, PULLEY_W_D / 2 + r_extra), (WMOTOR_X, WMOTOR_Z, PULLEY_M_D / 2 + r_extra)):
        pts += [(x + r * math.cos(t), z + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 120, endpoint=False)]
    h = ConvexHull(np.array(pts)); return [tuple(map(float, pts[i])) for i in h.vertices]

def belt():
    y0, y1 = PULLEY_Y[0] + 1, PULLEY_Y[1] - 1
    return slab_y(belt_profile(3.8), y0, y1).cut(slab_y(belt_profile(0.0), y0 - 1, y1 + 1))

# ---------------- bought-in stand-ins ----------------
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
    y0 = WMOTOR_Y0
    return cyl_y(WMOTOR_D / 2, y0, y0 + WMOTOR_L, WMOTOR_X, WMOTOR_Z).union(cyl_y(5, PULLEY_Y[0], y0, WMOTOR_X, WMOTOR_Z)) \
        .union(cyl_y(PULLEY_M_D / 2, PULLEY_Y[0] + 0.5, PULLEY_Y[1] - 0.5, WMOTOR_X, WMOTOR_Z))

def batteries():
    zb = CH_BOT_Z + BASE_T
    return [box(x - BATT[0] / 2, x + BATT[0] / 2, -BATT[1] / 2, BATT[1] / 2, zb + 2, zb + 2 + BATT[2]) for x in BATT_X]

def escs():
    zb = CH_BOT_Z + BASE_T
    w = box(ESC_W[0] - 43, ESC_W[0] + 43, ESC_W[1] - 25, ESC_W[1] + 25, zb + 2, zb + 32)
    return [w] + [box(x - 31, x + 31, y - 22, y + 22, zb + 2, zb + 22) for x, y in ESC_D]

def arm_gearmotor():
    return cyl_y(20, -ARM_GEAR_HALF_L, ARM_GEAR_HALF_L, ARM_GEAR_X, 0.0)

PARTS = {  # made parts: name -> (builder, material)
    "drum": (drum, "s7"), "drum_hubs": (drum_hubs, "al7075"), "dead_shaft": (dead_shaft, "steel"), "pulley": (pulley, "al7075"),
    "arm_l": (lambda: arm(1), "al7075"), "arm_r": (lambda: arm(-1), "al7075"), "motor_mount": (motor_mount, "al7075"),
    "pivot_shaft": (pivot_shaft, "steel"), "cheek_l": (lambda: cheek(1), "al7075"), "cheek_r": (lambda: cheek(-1), "al7075"),
    "base_plate": (base_plate, "al7075"), "top_plate": (top_plate, "ti"), "hatch": (hatch, "ti"),
    "rails": (rails, RAIL_MAT), "top_guard": (top_guard, "ti"), "rear_wall": (rear_wall, "hardox"), "bulkhead": (bulkhead, "hardox"),
    "fork_l": (lambda: fork(FORK_Y[0]), "hardox"), "fork_r": (lambda: fork(FORK_Y[1]), "hardox"),
}
ROTATING = ("drum", "drum_hubs", "pulley")
COLORS = {"drum": (0.55, 0.6, 0.65), "top_plate": (0.62, 0.6, 0.58), "hatch": (0.62, 0.6, 0.58), "rails": (0.78, 0.79, 0.8),
          "base_plate": (0.6, 0.62, 0.64), "arm_l": (0.85, 0.35, 0.1), "arm_r": (0.85, 0.35, 0.1), "cheek_l": (0.85, 0.35, 0.1),
          "cheek_r": (0.85, 0.35, 0.1), "bulkhead": (0.3, 0.32, 0.34), "rear_wall": (0.3, 0.32, 0.34), "fork_l": (0.3, 0.32, 0.34), "fork_r": (0.3, 0.32, 0.34)}

def bought_positions():
    zb = CH_BOT_Z + BASE_T
    return {"weapon_motor_6374": (WMOTOR_X, WMOTOR_Y0 + WMOTOR_L / 2, WMOTOR_Z), "weapon_esc_200a": (ESC_W[0], ESC_W[1], zb + 20),
            "drive_motors_gearboxes_x4": (sum(WHEEL_X) / 2, 0, AXLE_Z), "wheels_hubs_x4": (sum(WHEEL_X) / 2, 0, AXLE_Z),
            "drive_escs_x2": ((ESC_D[0][0] + ESC_D[1][0]) / 2, 0, zb + 14), "lipo_6s_4000_x2": (sum(BATT_X) / 2, 0, zb + 24),
            "belt_pulleys": ((DRUM_X + WMOTOR_X) / 2, 0, 0), "bearings_collars": (DRUM_X * 0.7, 0, 0),
            "arm_gearmotor": (ARM_GEAR_X, 0, 0), "rx_estop_switch": (RX_XY[0], RX_XY[1], zb + 15),
            "wiring": (-234, 0, zb + 24), "fasteners": (-195, 0, 0)}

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
    solids["arm_gearmotor"] = arm_gearmotor(); solids["belt"] = belt(); solids["drum_bearings"] = drum_bearings()
    for k, p in bought_positions().items():
        com += BOUGHT[k] * np.array(p)
    total = sum(masses.values()) + sum(BOUGHT.values()); com /= total
    if export:
        for n, s in solids.items():
            cq.exporters.export(s, os.path.join(OUT, f"{n}.stl"), tolerance=0.1, angularTolerance=0.15)
        for n in ("drum", "arm_l", "cheek_l", "fork_l", "base_plate", "top_plate", "bulkhead", "motor_mount"):
            cq.exporters.export(solids[n], os.path.join(OUT, f"{n}.step"))
        for n, plane in (("arm_l", "XZ"), ("cheek_l", "XZ"), ("base_plate", "XY"), ("top_plate", "XY")):
            sec = solids[n].section() if plane == "XY" else cq.Workplane("XZ").add(solids[n].val()).section()
            try: cq.exporters.export(sec, os.path.join(OUT, f"{n}.dxf"))
            except Exception: pass
        asm = cq.Assembly(name="unskinny_d60")
        for n, s in solids.items():
            asm.add(s, name=n, color=cq.Color(*COLORS.get(n, (0.2, 0.2, 0.22))))
        asm.export(os.path.join(OUT, "unskinny_d60_assembly.step"))
    Iyy, parts_I = 0.0, {}
    for n in ROTATING:        # about the drum axis (each rotating part is centred on it)
        v = solids[n].val() if len(solids[n].vals()) == 1 else cq.Compound.makeCompound(solids[n].vals())
        i = cq.Shape.matrixOfInertia(v)[1][1] * RHO[PARTS[n][1]] * 1e-12; parts_I[n] = round(i, 6); Iyy += i
    rep = {"masses_g": masses, "drum_Iyy_kgm2": Iyy, "rotating_I_kgm2": parts_I, "com_mm": [round(float(c), 1) for c in com], "total_g": round(total, 1)}
    json.dump(rep, open(os.path.join(OUT, "cad_report.json"), "w"), indent=2)
    return solids, masses, Iyy

if __name__ == "__main__":
    _, m, I = build_all()
    print(json.dumps(json.load(open(os.path.join(OUT, "cad_report.json"))), indent=2))
