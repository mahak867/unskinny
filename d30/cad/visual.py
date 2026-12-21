"""Visual (as-built) model of Unskinny D30 for the interactive viewer and the renders.
Takes the engineering solids from build.py, adds edge breaks and laser marking, and replaces the stand-ins of
bought parts with detailed display models. Nothing here changes mass, inertia or clearances: those come from
build.py. Output: showcase/model.json (binary-packed meshes, positions in 0.05 mm steps)."""
import os, sys, json, math, base64
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "cad")]
import numpy as np, trimesh
import cadquery as cq
from scipy.interpolate import CubicSpline
import build
from build import cyl_y, box, slab_y
from params import *

Q = 0.05   # mm per stored integer step (int16 -> +-1638 mm)

def mesh(wp, tol=0.08, ang=0.12):
    shape = wp.val() if isinstance(wp, cq.Workplane) else wp
    if isinstance(wp, cq.Workplane) and len(wp.vals()) > 1:
        shape = cq.Compound.makeCompound(wp.vals())
    v, f = shape.tessellate(tol, ang)
    return trimesh.Trimesh(np.array([(p.x, p.y, p.z) for p in v]), np.array(f), process=False)

def join(*ms): return trimesh.util.concatenate([m for m in ms if m is not None])

def tube(points, r, n=10, samples=40):
    pts = np.array(points, float); t = np.linspace(0, 1, len(pts)); cs = CubicSpline(t, pts)
    u = np.linspace(0, 1, samples); c = cs(u); tan = cs(u, 1); tan /= np.linalg.norm(tan, axis=1)[:, None]
    nrm = np.cross(tan[0], [0, 0, 1.0]); nrm = nrm if np.linalg.norm(nrm) > 1e-6 else np.array([1.0, 0, 0]); nrm /= np.linalg.norm(nrm)
    V, F = [], []
    for i in range(samples):
        nrm = nrm - tan[i] * (nrm @ tan[i]); nrm /= np.linalg.norm(nrm); b = np.cross(tan[i], nrm)
        a = np.linspace(0, 2 * math.pi, n, endpoint=False)
        V.append(c[i] + r * (np.cos(a)[:, None] * nrm + np.sin(a)[:, None] * b))
    V = np.vstack(V)
    for i in range(samples - 1):
        for j in range(n):
            a, b_, c_, d = i*n + j, i*n + (j+1) % n, (i+1)*n + j, (i+1)*n + (j+1) % n
            F += [(a, b_, c_), (b_, d, c_)]
    V = np.vstack([V, c[0], c[-1]]); s, e = len(V) - 2, len(V) - 1
    for j in range(n):
        F += [(s, (j+1) % n, j), (e, (samples-1)*n + j, (samples-1)*n + (j+1) % n)]
    return trimesh.Trimesh(V, np.array(F), process=False)

def rot_copies(wp, n, axis_end, start=0.0, centre=(0, 0, 0)):
    out = None
    for k in range(n):
        c = wp.rotate(centre, tuple(np.add(centre, axis_end)), start + 360.0 * k / n)
        out = c if out is None else out.union(c)
    return out

def finish(solid, size, sel=("|Y",), kind="chamfer"):
    """Break the edges of a cut part (all edges parallel to the cutting direction get the same treatment)."""
    s = solid
    for se in sel:
        try:
            e = s.faces(">Y" if se == "|Y" else ">Z").edges() if se in ("|Y", "|Z") else s.edges(se)
            s2 = e.chamfer(size) if kind == "chamfer" else e.fillet(size)
            s2 = s2.faces("<Y" if se == "|Y" else "<Z").edges().chamfer(size) if kind == "chamfer" else s2.faces("<Y" if se == "|Y" else "<Z").edges().fillet(size)
            s = s2
        except Exception:
            pass
    return s

# ---------------- weapon ----------------
def weapon(solids):
    parts = {}
    d = mesh(finish(solids["drum"], 1.0), 0.05)
    v, f = trimesh.remesh.subdivide_to_size(d.vertices, d.faces, max_edge=16.0)
    parts["drum"] = (trimesh.Trimesh(v, f, process=False), "steelHard")
    parts["drum_hubs"] = (mesh(solids["drum_hubs"]), "aluMachined")
    # retaining bolts on the drum end faces
    caps = []
    for s in (1, -1):
        y = s * DRUM_Y[1]
        for k in range(6):
            a = math.radians(30 + 60 * k); x, z = DRUM_X + 44 * math.cos(a), DRUM_Z + 44 * math.sin(a)
            h = cyl_y(5, min(y, y + s * 5), max(y, y + s * 5), x, z)
            caps.append(mesh(h, 0.2, 0.3))
    parts["detail_bolts_drum"] = (join(*caps), "blackOxide")
    sh = solids["dead_shaft"].faces(">Y or <Y").edges().chamfer(1.0)
    nuts = []
    for s in (1, -1):
        y = s * (ARM_Y0 + ARM_T)
        nuts.append(mesh(cq.Workplane("XZ").polygon(6, 36).extrude(-7).translate((DRUM_X, min(y, y + s * 7), DRUM_Z)).cut(cyl_y(12, -300, 300, DRUM_X, DRUM_Z)), 0.15, 0.2))
    parts["dead_shaft"] = (join(mesh(sh), *nuts), "steelBright")
    parts["pivot_shaft"] = (mesh(solids["pivot_shaft"].faces(">Y or <Y").edges().chamfer(1.0)), "steelBright")
    teeth = 25; r = PULLEY_W_D / 2 - 1.4
    p = cyl_y(r, PULLEY_Y[0] + 2, PULLEY_Y[1] - 2, DRUM_X, DRUM_Z)
    p = p.cut(rot_copies(cyl_y(2.6, PULLEY_Y[0], PULLEY_Y[1], DRUM_X + r + 0.8, DRUM_Z), teeth, (0, 1, 0), centre=(DRUM_X, 0, DRUM_Z)))
    p = p.union(cyl_y(r + 4, PULLEY_Y[0] + 0.5, PULLEY_Y[0] + 2, DRUM_X, DRUM_Z)).union(cyl_y(r + 4, PULLEY_Y[1] - 2, PULLEY_Y[1] - 0.5, DRUM_X, DRUM_Z))
    parts["pulley"] = (mesh(p.cut(cyl_y(DEAD_SHAFT_D / 2 + 1, -300, 300, DRUM_X, DRUM_Z)), 0.05), "anodRed")
    for n in ("arm_l", "arm_r"):
        parts[n] = (mesh(finish(solids[n], 2.0, ("|Y",))), "anodOrange")
    parts["motor_mount"] = (mesh(finish(solids["motor_mount"], 1.0, ("|Y",))), "anodBlack")
    return parts

def belt_mesh():
    y0, y1 = PULLEY_Y[0] + 3, PULLEY_Y[1] - 3
    b = slab_y(build.belt_profile(5.6), y0, y1).cut(slab_y(build.belt_profile(1.5), y0 - 1, y1 + 1))
    return {"belt": (mesh(b, 0.06), "rubber")}

def weapon_motor():
    x, z = WMOTOR_X, WMOTOR_Z; y0 = WMOTOR_Y0; y1 = y0 + WMOTOR_L
    R = WMOTOR_D / 2
    bell = cyl_y(R, y0 + 12, y1).cut(cyl_y(R - 2.5, y0 + 10, y1 - 3)).faces(">Y").edges().fillet(2)
    slot = box(-6, 6, y0 + 16, y0 + 50, R - 4, R + 2).edges("|Z").fillet(2.5)
    bell = bell.cut(rot_copies(slot, 12, (0, 1, 0))).translate((x, 0, z))
    bell = bell.cut(rot_copies(cyl_y(6, y1 - 4, y1 + 1, 0, 22), 6, (0, 1, 0)).translate((x, 0, z)))
    stator = cyl_y(R - 3, y0 + 14, y1 - 5, x, z)
    mount = box(-R - 4, R + 4, y0, y0 + 12, -R - 4, R + 4).edges("|Y").fillet(12).translate((x, 0, z)).cut(cyl_y(12, y0 - 1, y0 + 13, x, z))
    sh = cyl_y(6, PULLEY_Y[0] - 2, y0, x, z)
    teeth = 33; r = PULLEY_M_D / 2 - 1.4
    p = cyl_y(r, PULLEY_Y[0] + 2, PULLEY_Y[1] - 2, x, z)
    p = p.cut(rot_copies(cyl_y(2.6, PULLEY_Y[0], PULLEY_Y[1], x + r + 0.8, z), teeth, (0, 1, 0), centre=(x, 0, z)))
    p = p.union(cyl_y(r + 1, PULLEY_Y[0] + 0.5, PULLEY_Y[0] + 2, x, z)).union(cyl_y(r + 1, PULLEY_Y[1] - 2, PULLEY_Y[1] - 0.5, x, z))
    leads = [tube([(x - 10 + 10 * i, y1 - 20, z - R + 2), (x - 30, y1 - 10 + 4 * i, z - R - 8), (-8.0, 60 + 8 * i, -8.0)], 2.6) for i in range(3)]
    return {"weapon_motor__bell": (mesh(bell, 0.06), "gunmetal"), "weapon_motor__stator": (mesh(stator, 0.1), "copper"),
            "weapon_motor__mount": (mesh(mount), "anodBlack"), "weapon_motor__pulley": (join(mesh(sh), mesh(p, 0.05)), "anodRed"),
            "weapon_motor__leads": (join(*leads), "wireBlack")}

# ---------------- chassis and armour ----------------
def chassis(solids):
    parts = {}
    for n, mat, sz in (("cheek_l", "anodOrange", 2.0), ("cheek_r", "anodOrange", 2.0), ("base_plate", "anodBlack", 1.0),
                       ("top_plate", "titanium", 0.8), ("hatch", "titaniumDark", 0.8), ("rails", "titanium", 1.5), ("top_guard", "titaniumDark", 0.8),
                       ("rear_wall", "steelDark", 1.5), ("bulkhead", "steelDark", 1.5), ("fork_l", "steelHard", 1.2), ("fork_r", "steelHard", 1.2)):
        sel = ("|Y",) if n.startswith(("cheek", "fork")) else ("|Z",)
        parts[n] = (mesh(finish(solids[n], sz, sel)), mat)
    t = cq.Workplane("XY").workplane(offset=CH_TOP_Z).center(-257, 74).text("UNSKINNY", 26, 0.15, halign="center", valign="center", kind="bold")
    t2 = cq.Workplane("XY").workplane(offset=CH_TOP_Z).center(-257, 109).text("D30", 22, 0.15, halign="center", valign="center", kind="bold")
    t3 = cq.Workplane("XY").workplane(offset=CH_TOP_Z).center(-257, 140).text("30 KG  ·  12S  ·  9 KJ DRUM", 10, 0.15, halign="center", valign="center", kind="bold")
    parts["top_plate__mark"] = (join(mesh(t, 0.05), mesh(t2, 0.05), mesh(t3, 0.05)), "laserMark")
    stripes = []
    for k in range(-5, 6):
        y = k * 40.0
        if abs(y) < 47 or abs(y) > 140: continue
        st = cq.Workplane("YZ").polyline([(y - 8, -60), (y + 8, -60), (y + 30, 20), (y + 14, 20)]).close().extrude(0.4).translate((CH_FRONT_X, 0, 0))
        stripes.append(mesh(st))
    parts["bulkhead__stripes"] = (join(*stripes), "labelYellow")
    return parts

def arm_parts():
    m = cyl_y(26, -ARM_GEAR_HALF_L, ARM_GEAR_HALF_L, ARM_GEAR_X, 0.0).faces("<Y or >Y").edges().chamfer(2)
    gear = cyl_y(40, -8, 8, 0.0, 0.0).cut(cyl_y(PIVOT_D / 2, -20, 20))
    gear = gear.cut(rot_copies(cyl_y(3.2, -10, 10, 41, 0), 40, (0, 1, 0)))
    pin = cyl_y(14, -8, 8, ARM_GEAR_X + 46, 0.0)
    return {"arm_gearmotor": (mesh(m), "anodBlack"), "arm_gearmotor__gear": (join(mesh(gear, 0.06), mesh(pin)), "steelBright")}

def wheel(i, x, s):
    y = s * WHEEL_Y; R, W = WHEEL_D / 2, WHEEL_W
    tire = cq.Workplane("XZ").circle(R).circle(R - 22).extrude(W / 2, both=True).edges().fillet(5)
    groove = box(-3.5, 3.5, -W / 2 - 2, W / 2 + 2, R - 6, R + 2).rotate((0, 0, 0), (1, 0, 0), 0)
    chev = box(-3.5, 3.5, -W / 2 - 2, W / 2 + 2, R - 5, R + 2)
    tire = tire.cut(rot_copies(chev, 36, (0, 1, 0)))
    rim = cq.Workplane("XZ").circle(R - 22).circle(8).extrude(W / 2 - 4, both=True)
    rim = rim.cut(rot_copies(cq.Workplane("XZ").center(34, 0).circle(10).extrude(W, both=True), 5, (0, 1, 0)))
    dish = cq.Workplane("XZ").circle(R - 26).circle(16).extrude(4 * s).translate((0, s * (W / 2 - 4) - (0 if s > 0 else 0), 0))
    rim = rim.cut(dish)
    bolts = rot_copies(cq.Workplane("XZ").polygon(6, 10).extrude(5 * -s).translate((12, s * (W / 2 - 6), 0)), 5, (0, 1, 0))
    mv = lambda wp: mesh(wp.translate((x, y, AXLE_Z)), 0.18, 0.2)
    return {f"wheel_{i}__tire": (mv(tire), "rubber"), f"wheel_{i}__rim": (mv(rim), "aluMachined"), f"wheel_{i}__nut": (mv(bolts), "steelBright")}

def drive_motor(i, x, s):
    yi = s * (WHEEL_Y - WHEEL_W / 2 - 2); yo = yi - s * DRIVE_L
    a, b = sorted((yi, yo)); g0, g1 = (a, a + 62) if s < 0 else (b - 62, b)
    gear = cyl_y(DRIVE_D / 2 - 3, g0, g1, x, AXLE_Z)
    for k in range(3):
        yy = g0 + 12 + 18 * k
        gear = gear.cut(cyl_y(DRIVE_D / 2, yy, yy + 1.5, x, AXLE_Z).cut(cyl_y(DRIVE_D / 2 - 4.5, yy - 1, yy + 3, x, AXLE_Z)))
    m0, m1 = (g1 + 2, b) if s < 0 else (a, g0 - 2)
    can = cyl_y(DRIVE_D / 2, m0, m1, x, AXLE_Z).faces("<Y or >Y").edges().chamfer(2)
    fins = rot_copies(box(-1.2, 1.2, m0 + 8, m1 - 8, DRIVE_D / 2 - 1, DRIVE_D / 2 + 2), 18, (0, 1, 0)).translate((x, 0, AXLE_Z))
    clamp = box(x - 40, x + 40, g0 + 20, g0 + 34, CH_BOT_Z + BASE_T, AXLE_Z + 4).cut(cyl_y(DRIVE_D / 2 - 3, g0, g1, x, AXLE_Z))
    return {f"drive_{i}__gear": (mesh(gear, 0.08), "gunmetal"), f"drive_{i}__can": (join(mesh(can, 0.08), mesh(fins)), "anodBlack"),
            f"drive_{i}__clamp": (mesh(clamp), "aluMachined")}

def electronics():
    zb = CH_BOT_Z + BASE_T; parts = {}
    packs, labels, leads = [], [], []
    for j, x in enumerate(BATT_X):
        p = box(x - BATT[0] / 2, x + BATT[0] / 2, -BATT[1] / 2, BATT[1] / 2, zb + 2, zb + 2 + BATT[2]).edges().fillet(4)
        packs.append(mesh(p)); labels.append(mesh(box(x - BATT[0] / 2 + 6, x + BATT[0] / 2 - 6, -60, 60, zb + 2 + BATT[2], zb + 2.4 + BATT[2])))
        leads.append(tube([(x, BATT[1] / 2 - 4, zb + 30), (x, BATT[1] / 2 + 20, zb + 36), (x + 47, 86, zb + 32), (-367, 23, zb + 34)], 4.2))
    parts["battery"] = (join(*packs), "shrinkDark"); parts["battery__label"] = (join(*labels), "labelYellow")
    parts["battery__leads"] = (join(*leads), "wireRed")
    # weapon ESC: finned heatsink
    x, y = ESC_W; e = box(x - 55, x + 55, y - 32, y + 32, zb + 2, zb + 26).edges("|Z").fillet(4)
    fins = None
    for k in range(9):
        f = box(x - 52, x + 52, y - 28 + 7 * k, y - 26 + 7 * k, zb + 26, zb + 40)
        fins = f if fins is None else fins.union(f)
    parts["esc_w"] = (join(mesh(e), mesh(fins)), "anodRed")
    parts["esc_w__caps"] = (join(*[mesh(cq.Workplane("XY").circle(6).extrude(22).translate((x + 62, y - 20 + 13 * k, zb + 2))) for k in range(4)]), "capBlue")
    ds = []
    for (x, y) in ESC_D:
        ds.append(mesh(box(x - 40, x + 40, y - 28, y + 28, zb + 2, zb + 27).edges("|Z").fillet(5)))
    parts["esc_d"] = (join(*ds), "anodBlack")
    # receivers + E-stop relay board
    x, y = RX_XY
    parts["receiver"] = (join(mesh(box(x - 22, x + 22, y - 40, y - 10, zb + 2, zb + 14)), mesh(box(x - 22, x + 22, y + 10, y + 40, zb + 2, zb + 14))), "chip")
    parts["receiver__board"] = (mesh(box(x + 30, x + 80, y - 30, y + 30, zb + 2, zb + 4)), "pcbGreen")
    parts["receiver__ant"] = (join(tube([(x, y - 25, zb + 14), (x - 20, y - 60, zb + 80), (x - 30, y - 70, CH_TOP_Z - 6)], 1.2),
                                   tube([(x, y + 25, zb + 14), (x - 20, y + 60, zb + 80), (x - 30, y + 70, CH_TOP_Z - 6)], 1.2)), "wireBlack")
    # main power link + status LED on the top plate (rear right)
    lx, ly = -499.0, -168.0
    link = cyl_y(18, -6, 6).rotate((0, 0, 0), (1, 0, 0), 90).translate((lx, ly, CH_TOP_Z + 6)).union(
        box(lx - 8, lx + 8, ly - 30, ly + 30, CH_TOP_Z + 6, CH_TOP_Z + 18).edges("|X").fillet(5))
    parts["switch"] = (mesh(link), "anodRed")
    parts["switch__led"] = (mesh(cq.Workplane("XY").sphere(5).translate((lx + 40, ly, CH_TOP_Z + 1)), 0.3, 0.3), "led")
    return parts

def bolts():
    """Button heads along the plate edges, top and bottom."""
    pts = [(x, s * (CH_HALF_W - RAIL_T / 2)) for x in np.arange(CH_REAR_X + 40, CH_FRONT_X - 20, 70) for s in (1, -1)]
    pts += [(CH_REAR_X + REAR_T / 2, y) for y in np.arange(-187, 188, 62)] + [(CH_FRONT_X - BULK_T / 2, y) for y in (-140, -94, -47, 47, 94, 140)]
    h_up = mesh(cq.Workplane("XY").circle(7).extrude(4).faces(">Z").edges().fillet(2.4), 0.25, 0.3)
    h_dn = mesh(cq.Workplane("XY").circle(7).extrude(-4).faces("<Z").edges().fillet(2.4), 0.25, 0.3)
    up = [h_up.copy().apply_translation((x, y, CH_TOP_Z)) for x, y in pts]
    dn = [h_dn.copy().apply_translation((x, y, CH_BOT_Z)) for x, y in pts]
    return {"detail_bolts_top": (join(*up), "blackOxide"), "detail_bolts_bottom": (join(*dn), "blackOxide")}

# ---------------- smooth shading + binary packing ----------------
def smooth(m, angle_deg=32.0):
    m = trimesh.Trimesh(m.vertices, m.faces, process=True); m.merge_vertices()
    m.update_faces(m.nondegenerate_faces()); m.remove_unreferenced_vertices()
    fn, area, F = m.face_normals, m.area_faces, m.faces
    VF = m.vertex_faces[F]
    valid = VF >= 0; VFc = np.where(valid, VF, 0)
    dots = np.einsum("fkac,fc->fka", fn[VFc], fn)
    w = area[VFc] * valid * (dots > math.cos(math.radians(angle_deg)))
    N = (w[..., None] * fn[VFc]).sum(axis=2); ln = np.linalg.norm(N, axis=2, keepdims=True)
    N = np.where(ln > 1e-12, N / np.maximum(ln, 1e-12), fn[:, None, :])
    P = m.vertices[F].reshape(-1, 3); N = N.reshape(-1, 3)
    key = np.hstack([np.round(P / Q).astype(np.int64), np.round(N * 60).astype(np.int64)])
    _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return P[idx], N[idx], inv.reshape(-1, 3)

def pack(m, angle=32.0):
    P, N, I = smooth(m, angle)
    assert np.abs(P).max() / Q < 32767, "mesh exceeds int16 range"
    big = len(P) > 65535
    b = lambda a: base64.b64encode(a.tobytes()).decode()
    return {"p": b(np.round(P / Q).astype("<i2")), "n": b(np.clip(np.round(N * 127), -127, 127).astype("i1")),
            "i": b(I.astype("<u4" if big else "<u2")), "w": 4 if big else 2, "nv": int(len(P)), "nt": int(len(I))}

def info(masses):
    kg = lambda g: f"{g / 1000:.2f} kg"
    D = {"drum": ("Weapon drum", f"S7 tool steel 54-56 HRC, {DRUM_OD:.0f} mm OD, {2 * DRUM_Y[1]:.0f} mm wide, 4 teeth", kg(masses["drum"])),
         "drum_hubs": ("Drum hubs", "7075-T6, pressed into each tube end, 6204 bearings", kg(masses["drum_hubs"])),
         "detail_bolts_drum": ("Drum end bolts", "12× M5 socket cap, grade 12.9", ""),
         "dead_shaft": ("Dead shaft", f"4140 steel, {DEAD_SHAFT_D:.0f} mm hollow, clamped in both arm plates", kg(masses["dead_shaft"])),
         "pivot_shaft": ("Arm pivot shaft", f"4140 steel, {PIVOT_D:.0f} mm hollow", kg(masses["pivot_shaft"])),
         "pulley": ("Drum pulley", "HTD 5M 32T, 7075", kg(masses["pulley"])), "belt": ("Weapon belt", "HTD 5M, 15 mm, Kevlar cord", ""),
         "weapon_motor": ("Weapon motor", f"6374 outrunner on the arm, {WEAPON_KV:.0f} kV, {WEAPON_I_LIMIT:.0f} A limit", f"{BOUGHT['weapon_motor_6374'] / 1000:.2f} kg"),
         "arm_l": ("Weapon arm", f"7075-T6, {ARM_T:.0f} mm, anodised", kg(masses["arm_l"])),
         "arm_r": ("Weapon arm", f"7075-T6, {ARM_T:.0f} mm, anodised", kg(masses["arm_r"])),
         "motor_mount": ("Motor cradle", "7075-T6, ties the arm plates together", kg(masses["motor_mount"])),
         "cheek_l": ("Pivot cheek and hard stop", "7075-T6, 20 mm: impacts go into the chassis, not the gearbox", kg(masses["cheek_l"])),
         "cheek_r": ("Pivot cheek and hard stop", "7075-T6, 20 mm: impacts go into the chassis, not the gearbox", kg(masses["cheek_r"])),
         "arm_gearmotor": ("Arm gearmotor", f"1× brushless, {ARM_GEAR_INTERNAL:.0f}:1 planetary + {ARM_BELT_RATIO:.0f}:1 poly-V stage that slips under shock, to the pivot", f"{(BOUGHT['arm_gearmotor'] + BOUGHT.get('arm_belt_slip_stage', 0)) / 1000:.2f} kg"),
         "base_plate": ("Base plate", f"7075-T6, {BASE_T:.0f} mm", kg(masses["base_plate"])),
         "top_plate": ("Top plate", f"Ti-6Al-4V, {TOP_T} mm, laser marked", kg(masses["top_plate"])),
         "hatch": ("Battery hatch", f"Ti-6Al-4V, {TOP_T} mm", kg(masses["hatch"])),
         "rails": ("Side rails", f"Ti-6Al-4V, {RAIL_T:g} mm", kg(masses["rails"])),
         "top_guard": ("ESC bay + hatch guard", f"Ti-6Al-4V, {TOP_GUARD_T:g} mm doubler", kg(masses["top_guard"])),
         "rear_wall": ("Rear wall", f"Hardox 500, {REAR_T:.0f} mm (also ballast to balance the drum)", kg(masses["rear_wall"])),
         "bulkhead": ("Front bulkhead", f"Hardox 500, {BULK_T:.0f} mm", kg(masses["bulkhead"])),
         "fork_l": ("Fork", f"Hardox 500, {FORK_T:.0f} mm, swappable", kg(masses["fork_l"])),
         "fork_r": ("Fork", f"Hardox 500, {FORK_T:.0f} mm, swappable", kg(masses["fork_r"])),
         "battery": ("Batteries", "2× 6S 4000 mAh LiPo in series (12S)", f"{BOUGHT['lipo_6s_4000_x2'] / 1000:.2f} kg"),
         "esc_w": ("Weapon ESC", "200 A, 12S, active brake", f"{BOUGHT['weapon_esc_200a'] / 1000:.2f} kg"),
         "esc_d": ("Drive ESCs", "2× dual brushless, 12S", f"{BOUGHT['drive_escs_x2'] / 1000:.2f} kg"),
         "receiver": ("Receivers", "Two 2.4 GHz receivers, failsafe to brake, E-stop channel", ""),
         "switch": ("Main power link", "Removable link, XT90-S anti-spark", ""),
         "detail_bolts_top": ("Fasteners", "M6 button head, grade 12.9", ""), "detail_bolts_bottom": ("Fasteners", "M6 button head, grade 12.9", "")}
    for i in range(4):
        D[f"wheel_{i}"] = ("Drive wheel", f"{WHEEL_D:.0f} mm urethane, machined hub", "0.48 kg")
        D[f"drive_{i}"] = ("Drive gearmotor", f"63 mm brushless, {DRIVE_GEAR:.0f}:1 planetary", "1.15 kg")
    return D

def build_visual():
    solids, masses, _ = build.build_all(export=False)
    parts = {}
    parts.update(weapon(solids)); parts.update(belt_mesh()); parts.update(weapon_motor()); parts.update(chassis(solids))
    parts.update(arm_parts()); parts.update(electronics()); parts.update(bolts())
    i = 0
    for x in WHEEL_X:
        for s in (1, -1):
            parts.update(wheel(i, x, s)); parts.update(drive_motor(i, x, s)); i += 1
    INFO = info(masses)
    out, tris = [], 0
    for pid, (m, mat) in parts.items():
        g = pid.split("__")[0]; name, spec, mass = INFO[g]
        d = pack(m, 25.0 if g == "drum" else 32.0)
        d.update(id=pid, group=g, material=mat, name=name, mat=spec, mass=mass); out.append(d); tris += d["nt"]
    path = os.path.join(ROOT, "showcase", "model.json")
    json.dump({"version": 2, "units": "0.05 mm", "q": Q, "parts": out}, open(path, "w"), separators=(",", ":"))
    print(f"{len(out)} meshes, {tris:,} triangles, {os.path.getsize(path)//1024} KB")

if __name__ == "__main__":
    build_visual()
