"""Visual (as-built) model for the interactive viewer.

Takes the engineering solids from build.py, adds finishing detail (edge breaks, laser marking) and
replaces the stand-in shapes of bought parts with detailed display models. Nothing here changes mass,
inertia or clearances: those always come from build.py. Output: showcase/model.json (binary-packed meshes).
"""
import os, sys, json, math, base64
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "cad")]
import numpy as np, trimesh
import cadquery as cq
from scipy.interpolate import CubicSpline
import build
from params import *

ZP = PLATE_GAP / 2
ZT, ZB = ZP + PLATE_T, -ZP - PLATE_T

def mesh(wp, tol=0.04, ang=0.12):
    shape = wp.val() if isinstance(wp, cq.Workplane) else wp
    if isinstance(wp, cq.Workplane) and len(wp.vals()) > 1:
        shape = cq.Compound.makeCompound(wp.vals())
    v, f = shape.tessellate(tol, ang)
    return trimesh.Trimesh(np.array([(p.x, p.y, p.z) for p in v]), np.array(f), process=False)

def tube(points, r, n=10, samples=40):
    """Round wire along a smooth curve through the given 3D points."""
    pts = np.array(points, float); t = np.linspace(0, 1, len(pts)); cs = CubicSpline(t, pts)
    u = np.linspace(0, 1, samples); c = cs(u); tan = cs(u, 1); tan /= np.linalg.norm(tan, axis=1)[:, None]
    nrm = np.cross(tan[0], [0, 0, 1.0]);  nrm = nrm if np.linalg.norm(nrm) > 1e-6 else np.array([1.0, 0, 0]); nrm /= np.linalg.norm(nrm)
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

def join(*ms): return trimesh.util.concatenate(list(ms))
def rot_copies(wp, n, axis_end, start=0.0):
    out = None
    for k in range(n):
        c = wp.rotate((0, 0, 0), axis_end, start + 360.0 * k / n)
        out = c if out is None else out.union(c)
    return out

# ---------------- made parts: engineering solids + finish ----------------
def finish(solid, size, kind="chamfer"):
    try:
        s = solid
        for sel in (">Z", "<Z"):
            e = s.faces(sel).edges()
            s = e.chamfer(size) if kind == "chamfer" else e.fillet(size)
        return s
    except Exception:
        return solid

def engraving():
    t = (cq.Workplane("XY").workplane(offset=ZT).center(-84, 0)
         .text("UNSKINNY", 10, 0.04, halign="center", valign="center", kind="bold"))
    t2 = (cq.Workplane("XY").workplane(offset=ZT).center(-180, 0)
          .text("MK III", 6.5, 0.04, halign="center", valign="center", kind="bold"))
    return join(mesh(t, 0.03), mesh(t2, 0.03))

# ---------------- bought parts: detailed display models ----------------
def hub_motor():
    z0 = -ZP + 0.25
    stator = (cq.Workplane("XY").circle(HUB_D/2).extrude(4.5).faces(">Z").edges().chamfer(0.8).translate((0, 0, z0)))
    windings = cq.Workplane("XY").circle(15.2).circle(6).extrude(10.5).translate((0, 0, z0 + 5.2))
    teeth = rot_copies(cq.Workplane("XY").box(1.2, 31.5, 10.5).translate((0, 0, z0 + 10.45)), 6, (0, 0, 1))
    bell = cq.Workplane("XY").circle(HUB_D/2).circle(HUB_D/2 - 1.6).extrude(12.2).translate((0, 0, z0 + 5.0))
    lid = (cq.Workplane("XY").circle(HUB_D/2).circle(4.4).extrude(1.8).faces(">Z").edges("%CIRCLE").edges(cq.selectors.RadiusNthSelector(1)).chamfer(0.7)
           .translate((0, 0, -4.3)))
    slot = cq.Workplane("XY").box(8, 3.4, 7.0).edges("|X").fillet(1.5).translate((HUB_D/2 - 1, 0, z0 + 10.8))
    bell = bell.cut(rot_copies(slot, 12, (0, 0, 1))).union(lid)
    clamp = (cq.Workplane("XY").circle(20).circle(4.4).extrude(3.0).faces(">Z").edges(cq.selectors.RadiusNthSelector(1)).chamfer(0.8)
             .translate((0, 0, BAR_T/2)))
    shaft = cq.Workplane("XY").circle(4).extrude(ZP - z0 - 0.3).translate((0, 0, z0))
    carrier = (cq.Workplane("XY").circle(9).extrude(ZP - 0.25 - 7.0).translate((0, 0, 7.0))
               .union(cq.Workplane("XY").circle(16).extrude(2.6).faces("<Z").edges().chamfer(0.8).translate((0, 0, ZP - 0.25 - 2.6))))
    return {"hub_motor__stator": (mesh(stator), "anodBlack"), "hub_motor__windings": (join(mesh(windings), mesh(teeth)), "copper"),
            "hub_motor__bell": (mesh(bell), "gunmetal"), "hub_motor__clamp": (mesh(clamp), "gunmetal"),
            "hub_motor__shaft": (join(mesh(shaft), mesh(carrier)), "steelBright")}

def wheel(s):
    y = s * (PLATE_HALF_W - (WHEEL_W + 6) / 2); R, W = WHEEL_D/2, WHEEL_W
    tire = cq.Workplane("XZ").circle(R).circle(R - 8).extrude(W/2, both=True).edges().fillet(2.2)
    groove = cq.Workplane("XY").box(3.4, W + 2, 2.4).translate((R - 0.2, 0, 0))
    tire = tire.cut(rot_copies(groove, 30, (0, 1, 0)))
    tire = tire.cut(cq.Workplane("XZ").circle(R + 1).circle(R - 1.3).extrude(0.9, both=True))
    rim = cq.Workplane("XZ").circle(R - 8).circle(3).extrude(W/2 - 2.5, both=True)
    win = cq.Workplane("XZ").center(14.5, 0).circle(4.6).extrude(W, both=True)
    rim = rim.cut(rot_copies(win, 6, (0, 1, 0)))
    dish = cq.Workplane("XZ").circle(R - 10).circle(8).extrude(1.6).translate((0, s * (W/2 - 2.5), 0)) if s < 0 else \
           cq.Workplane("XZ").circle(R - 10).circle(8).extrude(-1.6).translate((0, s * (W/2 - 2.5), 0))
    rim = rim.cut(dish)
    nut = cq.Workplane("XZ").polygon(6, 9).extrude(3.2, both=True).translate((0, s * (W/2 - 2.0), 0))
    axle = cq.Workplane("XZ").circle(2).extrude(W/2 + 1, both=True)
    mv = lambda wp: mesh(wp.translate((WHEEL_X, y, 0)), 0.06, 0.15)
    i = 0 if s > 0 else 1
    return {f"wheel_{i}__tire": (mv(tire), "rubber"), f"wheel_{i}__rim": (mv(rim), "aluMachined"),
            f"wheel_{i}__nut": (join(mv(nut), mv(axle)), "steelBright")}

def drive(s):
    i = 0 if s > 0 else 1
    y_in, y_mid, y_out = 3.0, 30.0, 58.0
    def cyl(r, a, b): return cq.Workplane("XZ").circle(r).extrude(-(b - a)).translate((0, a, 0))  # along +y from a to b
    gear = cyl(DRIVE_D/2, y_mid, y_out)
    for yy in (36, 43, 50):
        gear = gear.cut(cq.Workplane("XZ").circle(DRIVE_D/2 + 1).circle(DRIVE_D/2 - 0.5).extrude(-0.9).translate((0, yy, 0)))
    face = cyl(DRIVE_D/2 - 1.5, y_out, y_out + 1.2).union(cyl(5, y_out + 1.2, y_out + 3)).union(cyl(2, y_out + 3, y_out + 6))
    can = cyl(DRIVE_D/2 - 1.2, y_in + 4, y_mid - 0.6)
    flux = cq.Workplane("XZ").circle(DRIVE_D/2 - 0.9).circle(DRIVE_D/2 - 1.4).extrude(-12).translate((0, y_in + 9, 0))
    endbell = cyl(DRIVE_D/2 - 1.6, y_in, y_in + 4).faces("<Y" if True else ">Y").edges().chamfer(1.0)
    wires = [tube([(WHEEL_X + dx, y_in + 1.5, 5), (WHEEL_X + dx + 3, y_in - 1, 9), (WHEEL_X + 14 + dx, y_in + 4, 13), (WHEEL_X + 30 + dx*1.5, y_in + 22, 14)], 0.8, 8, 24) for dx in (-3, 0, 3)]
    def place(m):
        m = m.copy()
        if s < 0: m.apply_transform(trimesh.transformations.reflection_matrix([0, 0, 0], [0, 1, 0])); m.invert()
        return m
    mv = lambda wp: place(mesh(wp.translate((WHEEL_X, 0, 0)), 0.06, 0.15))
    return {f"drive_{i}__gearbox": (join(mv(gear), mv(face)), "steelDark"), f"drive_{i}__can": (mv(can), "anodBlack"),
            f"drive_{i}__band": (mv(flux), "anodOrange"), f"drive_{i}__endbell": (mv(endbell), "aluMachined"),
            f"drive_{i}__wires": (join(*[place(w) for w in wires]), "wireBlack")}

def battery():
    bx, by, bz = BATT
    body = cq.Workplane("XY").box(bx, by, bz).edges().fillet(3.0).translate((BATT_X, 0, 0))
    label = cq.Workplane("XY").box(bx - 8, by - 18, 0.25).translate((BATT_X, -2, bz/2 + 0.1))
    stripe = cq.Workplane("XY").box(bx - 8, 5, 0.3).translate((BATT_X, by/2 - 12, bz/2 + 0.12))
    xt = cq.Workplane("XY").box(15.5, 10, 5).edges("|X").fillet(1.2).translate((BATT_X + 9, -8, bz/2 + 3.6))
    pins = cq.Workplane("YZ").pushPoints([(-10.5, bz/2 + 3.6), (-5.5, bz/2 + 3.6)]).circle(1.5).extrude(3).translate((BATT_X + 16.5, 0, 0))
    red = tube([(BATT_X - 12, 24, bz/2 - 1), (BATT_X - 13, 22, bz/2 + 3.4), (BATT_X - 6, 8, bz/2 + 4.4), (BATT_X + 1.5, -5.5, bz/2 + 3.6)], 1.25, 10, 36)
    blk = tube([(BATT_X - 8, 26, bz/2 - 1), (BATT_X - 9, 24, bz/2 + 3.2), (BATT_X - 4, 4, bz/2 + 4.0), (BATT_X + 1.5, -10.5, bz/2 + 3.6)], 1.25, 10, 36)
    bal = [tube([(BATT_X + 6 + k*1.4, 30, bz/2 - 1), (BATT_X + 6 + k*1.4, 31, bz/2 + 2.2), (BATT_X + 7 + k*1.4, 20, bz/2 + 2.6)], 0.5, 6, 14) for k in range(5)]
    jst = cq.Workplane("XY").box(9, 5, 3.2).translate((BATT_X + 9.8, 18, bz/2 + 2.4))
    return {"battery__body": (mesh(body, 0.05), "shrinkDark"), "battery__label": (mesh(label), "labelYellow"),
            "battery__stripe": (mesh(stripe), "labelWhite"), "battery__xt30": (mesh(xt), "labelYellow"),
            "battery__pins": (mesh(pins), "brass"), "battery__red": (red, "wireRed"), "battery__black": (blk, "wireBlack"),
            "battery__balance": (join(*bal, mesh(jst)), "labelWhite")}

def esc(idx, x, y, big):
    z = -ZP + 1.0
    L, Wd, H = (27, 22, 6.5) if big else (25, 20, 5.0)
    body = cq.Workplane("XY").box(L, Wd, H).edges().fillet(1.6).translate((x, y, z + H/2))
    fets = cq.Workplane("XY").rarray(5.2, 6.5, 4 if big else 3, 2).rect(4.0, 4.6).extrude(0.9).translate((x - 2, y, z + H))
    cap = cq.Workplane("XZ").circle(4.2 if big else 3.2).extrude(13, both=False).edges().fillet(0.6).translate((x + L/2 - 5, y + 6.5, z + H + 4.6))
    lab = cq.Workplane("XY").box(9, 14, 0.2).translate((x - L/2 + 6.5, y, z + H + 0.05))
    sgn = 1 if y > 0 else -1
    ph = [tube([(x - L/2 + 1, y + d, z + H/2), (x - L/2 - 4, y + d, z + H/2 + 2), (x - L/2 - 9, y + d*1.4 - sgn*3, z + 9)], 1.0 if big else 0.75, 8, 16) for d in (-5, 0, 5)]
    pw = tube([(x + L/2 - 1, y - 3, z + H/2), (x + L/2 + 2.5, y - 3 - sgn*2, z + 8), (x + L/2 - 2, y - sgn*9, z + 13)], 1.15, 8, 18)
    pb = tube([(x + L/2 - 1, y + 3, z + H/2), (x + L/2 + 3, y + 3 - sgn*2, z + 9), (x + L/2 - 5, y - sgn*8, z + 14.5)], 1.15, 8, 18)
    k = f"detail_esc_{idx}"
    return {k + "__body": (mesh(body), "shrinkDark"), k + "__fets": (mesh(fets), "chip"), k + "__cap": (mesh(cap), "capBlue" if big else "anodBlack"),
            k + "__label": (mesh(lab), "labelWhite"), k + "__phase": (join(*ph), "wireBlack"), k + "__pos": (pw, "wireRed"), k + "__neg": (pb, "wireBlack")}

def receiver():
    x, y, z = -150, 60, 7
    pcb = cq.Workplane("XY").box(19, 12, 1.2).translate((x, y, z))
    shield = cq.Workplane("XY").box(8, 8, 1.6).edges("|Z").fillet(0.6).translate((x - 3, y, z + 1.4))
    hdr = cq.Workplane("XY").box(3, 10, 3.2).translate((x + 8, y, z + 2.2))
    ant = tube([(x - 8, y - 2, z + 1), (x - 10, y - 6, z + 6), (x - 2, y - 10, z + 9), (x + 9, y - 6, z + 9.5), (x + 11, y + 4, z + 9.5)], 0.45, 6, 30)
    led = cq.Workplane("XY").box(1.2, 1.2, 0.8).translate((x + 3, y + 3.5, z + 1.0))
    return {"detail_receiver__pcb": (mesh(pcb), "pcbGreen"), "detail_receiver__shield": (mesh(shield), "steelBright"),
            "detail_receiver__hdr": (mesh(hdr), "chip"), "detail_receiver__ant": (ant, "wireBlack"), "detail_receiver__led": (mesh(led), "led")}

def switch():
    x, y, z = -150, -60, 7
    body = cq.Workplane("XY").box(11, 17, 9).edges("|Z").fillet(1.2).translate((x, y, z))
    boss = cq.Workplane("XY").circle(3.4).extrude(2.2).translate((x, y, z + 4.5))
    screw = cq.Workplane("XY").circle(2.4).extrude(1.4).cut(cq.Workplane("XY").polygon(6, 2.6).extrude(1.4)).translate((x, y, z + 6.7))
    tabs = cq.Workplane("XY").pushPoints([(x - 2.5, y + 9.5), (x + 2.5, y + 9.5)]).rect(2.4, 3).extrude(0.6).translate((0, 0, z - 2))
    return {"detail_switch__body": (mesh(body), "anodRed"), "detail_switch__boss": (mesh(boss), "anodBlack"),
            "detail_switch__screw": (mesh(screw), "brass"), "detail_switch__tabs": (mesh(tabs), "brass")}

def bolts():
    heads = [(x, y) for x in (POD_FRONT_X - 6, PLATE_REAR_X + 8) for y in (-45, 0, 45)]
    motor = [(12.5 * math.cos(math.radians(a)), 12.5 * math.sin(math.radians(a))) for a in (0, 90, 180, 270)]
    def button(pts, z, up, d, hexd):
        h = d * 0.5; sg = 1 if up else -1
        w = cq.Workplane("XY").pushPoints(pts).circle(d / 2).extrude(h * sg)
        w = w.faces(">Z" if up else "<Z").edges("%CIRCLE").fillet(h * 0.55)
        w = w.cut(cq.Workplane("XY").workplane(offset=h * sg).pushPoints(pts).polygon(6, hexd).extrude(-h * 0.6 * sg))
        return mesh(w.translate((0, 0, z)), 0.05, 0.3)
    def cap(pts, z, d, h, hexd):
        w = cq.Workplane("XY").pushPoints(pts).circle(d / 2).extrude(h).faces(">Z").edges("%CIRCLE").chamfer(0.35)
        w = w.cut(cq.Workplane("XY").workplane(offset=h).pushPoints(pts).polygon(6, hexd).extrude(-h * 0.6))
        return mesh(w.translate((0, 0, z)), 0.05, 0.3)
    barp = [(15 * math.cos(math.radians(a)), 15 * math.sin(math.radians(a))) for a in (45, 135, 225, 315)]
    forkp = [(-5, -12), (-5, 12)]
    return {"detail_bolts_top": (join(button(heads, ZT, True, 5.7, 2.3), button(motor, ZT, True, 7.6, 2.9)), "blackOxide"),
            "detail_bolts_bottom": (join(button(heads, ZB, False, 5.7, 2.3), button(motor, ZB, False, 7.6, 2.9)), "blackOxide"),
            "detail_bolts_bar": (cap(barp, BAR_T/2 + 3.0, 8.5, 5.0, 4.6), "blackOxide")}

# ---------------- smooth shading + binary packing ----------------
def smooth(m, angle_deg=32.0):
    m = trimesh.Trimesh(m.vertices, m.faces, process=True); m.merge_vertices()
    m.update_faces(m.nondegenerate_faces()); m.remove_unreferenced_vertices()
    fn, area, F = m.face_normals, m.area_faces, m.faces
    VF = m.vertex_faces[F]                                   # (F,3,K) incident faces per corner, -1 padded
    valid = VF >= 0; VFc = np.where(valid, VF, 0)
    dots = np.einsum("fkac,fc->fka", fn[VFc], fn)
    w = area[VFc] * valid * (dots > math.cos(math.radians(angle_deg)))
    N = (w[..., None] * fn[VFc]).sum(axis=2); ln = np.linalg.norm(N, axis=2, keepdims=True)
    N = np.where(ln > 1e-12, N / np.maximum(ln, 1e-12), fn[:, None, :])
    P = m.vertices[F].reshape(-1, 3); N = N.reshape(-1, 3)
    key = np.hstack([np.round(P * 100).astype(np.int64), np.round(N * 60).astype(np.int64)])
    _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return P[idx], N[idx], inv.reshape(-1, 3)

def pack(m, angle=32.0):
    P, N, I = smooth(m, angle)
    big = len(P) > 65535
    b = lambda a: base64.b64encode(a.tobytes()).decode()
    return {"p": b(np.round(P * 100).astype("<i2")), "n": b(np.clip(np.round(N * 127), -127, 127).astype("i1")),
            "i": b(I.astype("<u4" if big else "<u2")), "w": 4 if big else 2, "nv": int(len(P)), "nt": int(len(I))}

INFO = {  # group: (display name, spec line, mass text)
    "bar": ("Weapon bar", "S7 tool steel 54-56 HRC, 5.5 mm, ground edges", "{bar} g"), "top_plate": ("Top plate", "Ti-6Al-4V, 1.2 mm, laser marked", "{top_plate} g"),
    "bottom_plate": ("Bottom plate", "Ti-6Al-4V, 1.2 mm", "{bottom_plate} g"), "frame": ("Frame", "TPU 95A, 45% gyroid", "{frame} g"),
    "fork": ("Twin wedgelets", "Ti-6Al-4V, 1.5 mm, 2 × 34 mm", "{fork} g"), "hub_motor": ("Weapon hub motor", "2820-class brushless outer-rotor", "210 g"),
    "battery": ("Battery", "4S 850 mAh LiPo, XT30", "100 g"), "wheel_0": ("Drive wheel", "62 mm urethane tyre, machined hub", "35 g"),
    "wheel_1": ("Drive wheel", "62 mm urethane tyre, machined hub", "35 g"), "drive_0": ("Drive motor", "24 mm brushless planetary, 22:1", "60 g"),
    "drive_1": ("Drive motor", "24 mm brushless planetary, 22:1", "60 g"), "detail_bolts_top": ("Fasteners", "M3 / M4 button head, grade 12.9", ""),
    "detail_bolts_bottom": ("Fasteners", "M3 / M4 button head, grade 12.9", ""), "detail_bolts_bar": ("Weapon bolts", "4× M5 socket cap, grade 12.9", ""),
    "detail_esc_0": ("Weapon ESC", "100 A, 4S, AM32, active brake", "38 g"), "detail_esc_1": ("Drive ESC", "Dual brushless, 4S, 5 V BEC", "15 g"),
    "detail_receiver": ("Receiver", "2.4 GHz, failsafe to brake + kill channel", "5 g"), "detail_switch": ("Power switch", "Screw-type link", "10 g")}

def build_visual():
    solids, masses, _ = build.build_all()
    parts = {}
    bar = mesh(finish(solids["bar"], 0.45), 0.03)
    v, f = trimesh.remesh.subdivide_to_size(bar.vertices, bar.faces, max_edge=6.0)
    parts["bar"] = (trimesh.Trimesh(v, f, process=False), "steelHard")
    parts["top_plate"] = (mesh(finish(solids["top_plate"], 0.25)), "titanium")
    parts["top_plate__mark"] = (engraving(), "laserMark")
    parts["bottom_plate"] = (mesh(finish(solids["bottom_plate"], 0.25)), "titanium")
    parts["frame"] = (mesh(finish(solids["frame"], 1.2), 0.06), "tpu")
    parts["fork"] = (mesh(solids["fork"]), "titaniumDark")
    parts.update(hub_motor())
    for s in (1, -1): parts.update(wheel(s)); parts.update(drive(s))
    parts.update(battery()); parts.update(esc(0, ESC_BAYS[0][0], ESC_BAYS[0][1], True)); parts.update(esc(1, ESC_BAYS[1][0], ESC_BAYS[1][1], False))
    parts.update(receiver()); parts.update(switch()); parts.update(bolts())
    out, tris = [], 0
    for pid, (m, mat) in parts.items():
        g = pid.split("__")[0]; name, spec, mass = INFO[g]
        d = pack(m, 25.0 if g == "bar" else 32.0)
        d.update(id=pid, group=g, material=mat, name=name, mat=spec, mass=mass.format(**masses)); out.append(d); tris += d["nt"]
    path = os.path.join(ROOT, "showcase", "model.json")
    json.dump({"version": 2, "units": "0.01 mm", "parts": out}, open(path, "w"), separators=(",", ":"))
    print(f"{len(out)} meshes, {tris:,} triangles, {os.path.getsize(path)//1024} KB")

if __name__ == "__main__":
    build_visual()
