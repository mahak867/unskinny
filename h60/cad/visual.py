"""Visual (as-built) model of Unskinny H60 for the interactive viewer and the renders.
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
    bar = mesh(finish(solids["bar"], 1.2), 0.05)
    v, f = trimesh.remesh.subdivide_to_size(bar.vertices, bar.faces, max_edge=16.0)
    parts["bar"] = (trimesh.Trimesh(v, f, process=False), "steelHard")
    parts["hubs"] = (mesh(finish(solids["hubs"], 1.0)), "aluMachined")
    # socket caps both sides + nuts
    caps = []
    for k in range(BAR_BOLTS):
        a = 2 * math.pi * k / BAR_BOLTS; x, z = BAR_HOLE_PCD / 2 * math.cos(a), BAR_HOLE_PCD / 2 * math.sin(a)
        y0 = BAR_T / 2 + HUB_T
        head = cyl_y(8, y0, y0 + 10, x, z).faces(">Y").edges().fillet(1.2)
        sock = cq.Workplane("XZ").polygon(6, 9.2).extrude(-6).translate((x, y0 + 10 - 5.5, z))
        caps.append(mesh(head.cut(sock), 0.15, 0.25))
        nut = cq.Workplane("XZ").polygon(6, 18.5).extrude(-8.4).translate((x, -y0 - 8.4, z)).edges("|Y").fillet(0.8)
        caps.append(mesh(nut, 0.15, 0.25))
    parts["detail_bolts_bar"] = (join(*caps), "blackOxide")
    shaft = cyl_y(SHAFT_D / 2, *SHAFT_Y).faces(">Y or <Y").edges().chamfer(1.5)
    nut = cyl_y(30, SHAFT_Y[0], SHAFT_Y[0] + 12).cut(cyl_y(20, -200, 200)).faces("<Y").edges().chamfer(1.5)
    for k in range(4):
        nut = nut.cut(box(-4, 4, SHAFT_Y[0] - 1, SHAFT_Y[0] + 6, 25, 34).rotate((0, 0, 0), (0, 1, 0), 90 * k))
    parts["shaft"] = (join(mesh(shaft), mesh(nut)), "steelBright")
    # bearing caps on the uprights
    caps = []
    for s in (1, -1):
        yo = s * (UPRIGHT_Y0 + UPRIGHT_T)
        c = cyl_y(BEARING_OD / 2 + 12, min(yo, yo + s * 6), max(yo, yo + s * 6)).cut(cyl_y(SHAFT_D / 2 + 1, -300, 300))
        for k in range(4):
            a = math.radians(45 + 90 * k)
            c = c.union(cyl_y(5.5, min(yo + s * 6, yo + s * 10), max(yo + s * 6, yo + s * 10), (BEARING_OD / 2 + 5) * math.cos(a), (BEARING_OD / 2 + 5) * math.sin(a)))
        caps.append(mesh(c))
    parts["detail_bearings"] = (join(*caps), "steelDark")
    # HTD pulley with teeth, flanges and a lightened web
    teeth = 34; r = PULLEY_W_D / 2 - 1.4
    p = cyl_y(r, PULLEY_Y[0] + 2, PULLEY_Y[1] - 2)
    p = p.cut(rot_copies(cyl_y(2.6, PULLEY_Y[0], PULLEY_Y[1], r + 0.8, 0), teeth, (0, 1, 0)))
    fl = cyl_y(r + 5, PULLEY_Y[0], PULLEY_Y[0] + 2).union(cyl_y(r + 5, PULLEY_Y[1] - 2, PULLEY_Y[1]))
    p = p.union(fl).cut(cyl_y(SHAFT_D / 2, -300, 300))
    p = p.cut(rot_copies(cyl_y(8, PULLEY_Y[1] - 6, PULLEY_Y[1] + 1, 27, 0), 5, (0, 1, 0)))
    parts["pulley"] = (mesh(p, 0.05), "anodRed")
    return parts

def belt_mesh():
    y0, y1 = PULLEY_Y[0] + 3, PULLEY_Y[1] - 3
    b = slab_y(build.belt_profile(5.6), y0, y1).cut(slab_y(build.belt_profile(1.5), y0 - 1, y1 + 1))
    return {"belt": (mesh(b, 0.06), "rubber")}

def weapon_motor():
    x, z = WMOTOR_X, WMOTOR_Z; y0 = PULLEY_Y[1] + 8; y1 = y0 + WMOTOR_L
    R = WMOTOR_D / 2
    bell = cyl_y(R, y0 + 12, y1).cut(cyl_y(R - 2.5, y0 + 10, y1 - 3)).faces(">Y").edges().fillet(2)
    slot = box(-6, 6, y0 + 16, y0 + 50, R - 4, R + 2).edges("|Z").fillet(2.5)
    bell = bell.cut(rot_copies(slot, 12, (0, 1, 0))).translate((x, 0, z))
    bell = bell.cut(rot_copies(cyl_y(6, y1 - 4, y1 + 1, 0, 22), 6, (0, 1, 0)).translate((x, 0, z)))
    stator = cyl_y(R - 3, y0 + 14, y1 - 5, x, z)
    mount = box(-R - 6, R + 6, y0, y0 + 12, -R - 6, R + 6).edges("|Y").fillet(14).translate((x, 0, z)).cut(cyl_y(12, y0 - 1, y0 + 13, x, z))
    stand = box(x - 50, x + 50, y0, y0 + 12, CH_BOT_Z + BASE_T, z - R - 4)
    sh = cyl_y(6, PULLEY_Y[0] - 4, y0, x, z)
    teeth = 26; r = PULLEY_M_D / 2 - 1.4
    p = cyl_y(r, PULLEY_Y[0] + 2, PULLEY_Y[1] - 2, x, z)
    p = p.cut(rot_copies(cyl_y(2.6, PULLEY_Y[0], PULLEY_Y[1], x + r + 0.8, z), teeth, (0, 1, 0), centre=(x, 0, z)))
    p = p.union(cyl_y(r + 4, PULLEY_Y[0], PULLEY_Y[0] + 2, x, z)).union(cyl_y(r + 4, PULLEY_Y[1] - 2, PULLEY_Y[1], x, z))
    leads = [tube([(x - 20 + 12 * i, y1 - 20, z - R + 2), (x - 20 + 12 * i, y1 - 10, z - R - 20), (x - 40 + 20 * i, y1 + 20, CH_BOT_Z + 40)], 2.6) for i in range(3)]
    return {"weapon_motor__bell": (mesh(bell, 0.06), "gunmetal"), "weapon_motor__stator": (mesh(stator, 0.1), "copper"),
            "weapon_motor__mount": (join(mesh(mount), mesh(stand)), "anodBlack"), "weapon_motor__pulley": (join(mesh(sh), mesh(p, 0.05)), "anodRed"),
            "weapon_motor__leads": (join(*leads), "wireBlack")}

# ---------------- chassis and armour ----------------
def chassis(solids):
    parts = {}
    for n, mat, sz in (("upright_l", "anodOrange", 2.0), ("upright_r", "anodOrange", 2.0), ("base_plate", "anodBlack", 1.0),
                       ("top_plate", "titanium", 0.8), ("hatch", "titaniumDark", 0.8), ("rails", "aluMachined", 1.5),
                       ("bulkhead", "steelDark", 1.5), ("fork_l", "steelHard", 1.2), ("fork_r", "steelHard", 1.2),
                       ("srimech_arm", "titaniumDark", 1.2)):
        sel = ("|Y",) if n.startswith(("upright", "fork")) else ("|Z",)
        parts[n] = (mesh(finish(solids[n], sz, sel)), mat)
    # laser marking on the top plate
    t = cq.Workplane("XY").workplane(offset=CH_TOP_Z).center(-500, -95).text("UNSKINNY", 34, 0.15, halign="center", valign="center", kind="bold")
    t2 = cq.Workplane("XY").workplane(offset=CH_TOP_Z).center(-500, -140).text("H60", 28, 0.15, halign="center", valign="center", kind="bold")
    t3 = cq.Workplane("XY").workplane(offset=CH_TOP_Z).center(-500, -180).text("60 KG  ·  12S  ·  12 KJ", 13, 0.15, halign="center", valign="center", kind="bold")
    parts["top_plate__mark"] = (join(mesh(t, 0.05), mesh(t2, 0.05), mesh(t3, 0.05)), "laserMark")
    # warning stripes on the bulkhead face
    stripes = []
    for k in range(-7, 8):
        y = k * 40.0
        if abs(y) < 75: continue
        s = cq.Workplane("YZ").polyline([(y - 8, -200), (y + 8, -200), (y + 30, -110), (y + 14, -110)]).close().extrude(0.4).translate((CH_FRONT_X, 0, 0))
        stripes.append(mesh(s))
    parts["bulkhead__stripes"] = (join(*stripes), "labelYellow")
    # belt guard over the slot
    g = box(-482, CH_FRONT_X, PULLEY_Y[0] - 5, PULLEY_Y[1] + 5, CH_TOP_Z, CH_TOP_Z + 2).union(
        box(-482, CH_FRONT_X, PULLEY_Y[0] - 5, PULLEY_Y[0] - 3, CH_TOP_Z, CH_TOP_Z + 34)).union(
        box(-482, CH_FRONT_X, PULLEY_Y[1] + 3, PULLEY_Y[1] + 5, CH_TOP_Z, CH_TOP_Z + 34))
    g = box(-482, CH_FRONT_X, PULLEY_Y[0] - 5, PULLEY_Y[1] + 5, CH_TOP_Z + 32, CH_TOP_Z + 34).union(
        box(-482, CH_FRONT_X, PULLEY_Y[0] - 5, PULLEY_Y[0] - 3, CH_TOP_Z, CH_TOP_Z + 34)).union(
        box(-482, CH_FRONT_X, PULLEY_Y[1] + 3, PULLEY_Y[1] + 5, CH_TOP_Z, CH_TOP_Z + 34))
    parts["belt_guard"] = (mesh(g), "titaniumDark")
    return parts

def srimech_parts():
    x = SRIMECH_PIVOT_X; L, Wd, T = SRIMECH_ARM
    k = cyl_y(17, -Wd / 2 - 18, -Wd / 2 - 2, x, CH_TOP_Z + 17).union(cyl_y(17, Wd / 2 + 2, Wd / 2 + 18, x, CH_TOP_Z + 17))
    base = box(x - 22, x + 22, -Wd / 2 - 18, -Wd / 2 - 2, CH_TOP_Z, CH_TOP_Z + 17).union(box(x - 22, x + 22, Wd / 2 + 2, Wd / 2 + 18, CH_TOP_Z, CH_TOP_Z + 17))
    pin = cyl_y(6, -Wd / 2 - 22, Wd / 2 + 22, x, CH_TOP_Z + 17)
    m = cyl_y(26, -95, 95, x + 25, CH_TOP_Z - TOP_T - 30).faces("<Y or >Y").edges().chamfer(2)
    return {"srimech_hinge": (join(mesh(k), mesh(base)), "steelDark"), "srimech_hinge__pin": (mesh(pin), "steelBright"),
            "srimech_motor": (mesh(m), "anodBlack")}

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
        leads.append(tube([(x, BATT[1] / 2 - 4, zb + 30), (x, BATT[1] / 2 + 20, zb + 36), (x + 60, 110, zb + 40), (-600, 30, zb + 44)], 4.2))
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
    lx, ly = -640.0, -215.0
    link = cyl_y(18, -6, 6).rotate((0, 0, 0), (1, 0, 0), 90).translate((lx, ly, CH_TOP_Z + 6)).union(
        box(lx - 8, lx + 8, ly - 30, ly + 30, CH_TOP_Z + 6, CH_TOP_Z + 18).edges("|X").fillet(5))
    parts["switch"] = (mesh(link), "anodRed")
    parts["switch__led"] = (mesh(cq.Workplane("XY").sphere(5).translate((lx + 40, ly, CH_TOP_Z + 1)), 0.3, 0.3), "led")
    return parts

def bolts():
    """Button heads along the plate edges, top and bottom."""
    pts = [(x, s * (CH_HALF_W - RAIL_T / 2)) for x in np.arange(CH_REAR_X + 40, CH_FRONT_X - 20, 70) for s in (1, -1)]
    pts += [(CH_REAR_X + REAR_T / 2, y) for y in np.arange(-240, 241, 80)] + [(CH_FRONT_X - BULK_T / 2, y) for y in (-260, -200, -140, -90, 90, 140, 200, 260)]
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
    D = {"bar": ("Weapon bar", f"S7 tool steel 54-56 HRC, {BAR_L:.0f} × {BAR_W:.0f} × {BAR_T:.0f} mm", kg(masses["bar"])),
         "hubs": ("Weapon hubs", "7075-T6, clamp the bar with 6× M10", kg(masses["hubs"])),
         "detail_bolts_bar": ("Weapon bolts", "6× M10 socket cap, grade 12.9, nyloc", ""),
         "shaft": ("Weapon shaft", "4140 steel, 40 mm hollow, live", kg(masses["shaft"])),
         "detail_bearings": ("Bearing caps", "6008-2RS bearings in steel caps", ""),
         "pulley": ("Weapon pulley", "HTD 8M 34T, 7075", kg(masses["pulley"])), "belt": ("Weapon belt", "HTD 8M, 30 mm, Kevlar cord", ""),
         "weapon_motor": ("Weapon motor", "80100-class outrunner, 130 kV, 230 A limit", f"{BOUGHT['weapon_motor_80100'] / 1000:.2f} kg"),
         "upright_l": ("Weapon upright", "7075-T6, 25 mm, anodised", kg(masses["upright_l"])),
         "upright_r": ("Weapon upright", "7075-T6, 25 mm, anodised", kg(masses["upright_r"])),
         "base_plate": ("Base plate", f"7075-T6, {BASE_T:.0f} mm", kg(masses["base_plate"])),
         "top_plate": ("Top plate", f"Ti-6Al-4V, {TOP_T} mm, laser marked", kg(masses["top_plate"])),
         "hatch": ("Battery hatch", f"Ti-6Al-4V, {TOP_T} mm", kg(masses["hatch"])),
         "rails": ("Side and rear rails", f"7075-T6, {RAIL_T:.0f} / {REAR_T:.0f} mm", kg(masses["rails"])),
         "bulkhead": ("Front bulkhead", f"Hardox 500, {BULK_T:.0f} mm", kg(masses["bulkhead"])),
         "fork_l": ("Wedgelet", f"Hardox 500, {FORK_T:.0f} mm, bent", kg(masses["fork_l"])),
         "fork_r": ("Wedgelet", f"Hardox 500, {FORK_T:.0f} mm, bent", kg(masses["fork_r"])),
         "srimech_arm": ("Self-righting arm", f"Ti-6Al-4V, {SRIMECH_ARM[2]:.0f} mm", kg(masses["srimech_arm"])),
         "srimech_hinge": ("Arm hinge", "Steel knuckles, 12 mm pin", ""), "srimech_motor": ("Arm gearmotor", f"Brushless, {SRIMECH_GEAR:.0f}:1 planetary", f"{BOUGHT['srimech_gearmotor'] / 1000:.2f} kg"),
         "belt_guard": ("Belt guard", "Ti-6Al-4V, 2 mm", ""),
         "battery": ("Batteries", "2× 6S 5000 mAh LiPo in series (12S)", f"{BOUGHT['lipo_6s_5000_x2'] / 1000:.2f} kg"),
         "esc_w": ("Weapon ESC", "300 A, 12S, active brake", f"{BOUGHT['weapon_esc_300a'] / 1000:.2f} kg"),
         "esc_d": ("Drive ESCs", "2× dual brushless, 12S", f"{BOUGHT['drive_escs_x2'] / 1000:.2f} kg"),
         "receiver": ("Receivers", "Two 2.4 GHz receivers, failsafe to brake, E-stop channel", ""),
         "switch": ("Main power link", "Removable link, XT90-S anti-spark", ""),
         "detail_bolts_top": ("Fasteners", "M6 button head, grade 12.9", ""), "detail_bolts_bottom": ("Fasteners", "M6 button head, grade 12.9", "")}
    for i in range(4):
        D[f"wheel_{i}"] = ("Drive wheel", f"{WHEEL_D:.0f} mm urethane, machined hub", "0.43 kg")
        D[f"drive_{i}"] = ("Drive gearmotor", f"63 mm brushless, {DRIVE_GEAR:.0f}:1 planetary", "1.15 kg")
    return D

def build_visual():
    solids, masses, _ = build.build_all(export=False)
    parts = {}
    parts.update(weapon(solids)); parts.update(belt_mesh()); parts.update(weapon_motor()); parts.update(chassis(solids))
    parts.update(srimech_parts()); parts.update(electronics()); parts.update(bolts())
    i = 0
    for x in WHEEL_X:
        for s in (1, -1):
            parts.update(wheel(i, x, s)); parts.update(drive_motor(i, x, s)); i += 1
    INFO = info(masses)
    out, tris = [], 0
    for pid, (m, mat) in parts.items():
        g = pid.split("__")[0]; name, spec, mass = INFO[g]
        d = pack(m, 25.0 if g == "bar" else 32.0)
        d.update(id=pid, group=g, material=mat, name=name, mat=spec, mass=mass); out.append(d); tris += d["nt"]
    path = os.path.join(ROOT, "showcase", "model.json")
    json.dump({"version": 2, "units": "0.05 mm", "q": Q, "parts": out}, open(path, "w"), separators=(",", ":"))
    print(f"{len(out)} meshes, {tris:,} triangles, {os.path.getsize(path)//1024} KB")

if __name__ == "__main__":
    build_visual()
