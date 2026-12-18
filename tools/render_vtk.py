"""Studio renders and a turntable GIF straight from a bot's showcase/model.json, using VTK's
physically based renderer offscreen (no browser needed).
Usage: python3 tools/render_vtk.py            (Unskinny Mk III -> out/)
       python3 tools/render_vtk.py h60        (Unskinny H60   -> h60/out/)"""
import base64, json, math, os, sys, importlib.util
import numpy as np, vtk
from vtk.util import numpy_support as ns
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOT = os.path.join(ROOT, sys.argv[1]) if len(sys.argv) > 1 else ROOT
CFG = os.path.join(ROOT, "h60/site/page.py") if len(sys.argv) > 1 else os.path.join(ROOT, "site/mk3_page.py")
OUT = os.path.join(BOT, "out"); os.makedirs(OUT, exist_ok=True)
W, H = 2400, 1800   # supersampled 2x, then downscaled (EGL Mesa has no MSAA)

# same physically based palette as the web viewer: colour, metalness, roughness
PAL = {"steelHard": (0x7d838b, 1, .3), "titanium": (0x9d9a94, 1, .47), "titaniumDark": (0x7b7a7e, 1, .4), "tpu": (0xe2571e, 0, .8),
       "anodBlack": (0x1d1f23, .9, .4), "gunmetal": (0x5a5e67, 1, .32), "copper": (0xc97b3d, 1, .36), "steelBright": (0xbcc0c5, 1, .24),
       "steelDark": (0x585b61, 1, .4), "aluMachined": (0xc6c9cd, 1, .28), "anodOrange": (0xd9591c, .9, .38), "anodRed": (0xb0131a, .9, .36),
       "rubber": (0x0e0e0f, 0, .93), "shrinkDark": (0x17191d, 0, .45), "labelYellow": (0xf0bf2a, 0, .6), "labelWhite": (0xe9e9e4, 0, .7),
       "brass": (0xcaa349, 1, .3), "wireRed": (0xb5191b, 0, .5), "wireBlack": (0x111113, 0, .5), "chip": (0x1a1b1e, .2, .4),
       "capBlue": (0x1f3f7a, .6, .33), "pcbGreen": (0x14532d, .1, .5), "led": (0x35ff6a, 0, .4), "blackOxide": (0x2a2c31, .95, .42),
       "laserMark": (0x2b2c30, .5, .75)}

def load_cfg():
    spec = importlib.util.spec_from_file_location("cfg", CFG); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.config()["bot"]

def srgb(h):
    c = np.array([(h >> 16) & 255, (h >> 8) & 255, h & 255]) / 255.0
    return tuple(c)

def b64(s, dt):
    return np.frombuffer(base64.b64decode(s), dtype=dt)

def polydata(p, q=0.01):
    P = b64(p["p"], "<i2").astype(np.float64).reshape(-1, 3) * q
    N = b64(p["n"], "i1").astype(np.float32).reshape(-1, 3) / 127.0
    I = b64(p["i"], "<u4" if p["w"] == 4 else "<u2").astype(np.int64).reshape(-1, 3)
    pd = vtk.vtkPolyData(); pts = vtk.vtkPoints(); pts.SetData(ns.numpy_to_vtk(P, deep=True)); pd.SetPoints(pts)
    cells = np.hstack([np.full((len(I), 1), 3, np.int64), I]).ravel()
    ca = vtk.vtkCellArray(); ca.ImportLegacyFormat(ns.numpy_to_vtkIdTypeArray(cells, deep=True)); pd.SetPolys(ca)
    pd.GetPointData().SetNormals(ns.numpy_to_vtk(N, deep=True))
    return pd

def environment():
    """Procedural studio HDR (equirectangular): dim room plus soft boxes, like the web viewer's environment."""
    h, w = 256, 512
    v, u = np.mgrid[0:h, 0:w]
    th = (u + .5) / w * 2 * np.pi; ph = (v + .5) / h * np.pi          # azimuth, polar from +y (VTK env up is +y)
    d = np.stack([np.sin(ph) * np.cos(th), np.cos(ph), np.sin(ph) * np.sin(th)], -1)
    img = np.full((h, w, 3), 0.055) * (0.6 + 0.4 * np.clip(d[..., 1:2] + 0.3, 0, 1))
    def box(dir_, size, col, k):
        dd = np.array(dir_, float); dd /= np.linalg.norm(dd)
        a = np.arccos(np.clip((d * dd).sum(-1), -1, 1))
        m = np.clip((size - a) / 0.05, 0, 1)[..., None]
        img[:] = img * (1 - m) + m * np.array(col) * k
    box((0, 1, 0.1), 0.45, (1, 1, 1), 4.5); box((0.7, 0.35, -0.6), 0.32, (1, .94, .86), 2.8)
    box((-0.75, 0.3, 0.4), 0.3, (.86, .9, 1), 2.0); box((0.0, 0.1, 1.0), 0.18, (1, 1, 1), 1.6); box((-0.4, 0.15, -0.9), 0.2, (1, .7, .48), 1.3)
    tex = vtk.vtkTexture(); imd = vtk.vtkImageData(); imd.SetDimensions(w, h, 1)
    # 8-bit sRGB: Mesa's EGL driver mis-samples float environment maps (everything came out red)
    ldr = (np.clip(img / 2.2, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)
    arr = ns.numpy_to_vtk(np.ascontiguousarray(ldr[::-1].reshape(-1, 3)), deep=True)
    imd.GetPointData().SetScalars(arr); tex.SetInputData(imd); tex.MipmapOn(); tex.InterpolateOn()
    return tex

def scene(bot):
    data = json.load(open(os.path.join(BOT, "showcase", "model.json")))
    S = bot["view"]["s"]; floor = bot["view"]["floor"]
    ren = vtk.vtkRenderer(); win = vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.AddRenderer(ren); win.SetSize(W, H); win.SetMultiSamples(0)
    ren.GradientBackgroundOn(); ren.SetBackground(0.05, 0.055, 0.06); ren.SetBackground2(0.17, 0.185, 0.2)
    try:
        ren.SetGradientMode(vtk.vtkViewport.GradientModes.VTK_GRADIENT_RADIAL_VIEWPORT_FARTHEST_CORNER)
    except Exception:
        pass
    ren.UseImageBasedLightingOn(); ren.SetEnvironmentTexture(environment(), True)
    ren.SetEnvironmentUp(0, 0, 1); ren.SetEnvironmentRight(1, 0, 0)
    ren.UseSSAOOn(); ren.SetSSAORadius(6 * S); ren.SetSSAOBias(0.05 * S); ren.SetSSAOKernelSize(64); ren.SetSSAOBlur(True)
    ren.UseFXAAOn()
    key = vtk.vtkLight(); key.SetLightTypeToSceneLight(); key.SetPosition(bot["view"]["center"][0] + 350 * S, -320 * S, 560 * S)
    key.SetFocalPoint(*bot["view"]["center"]); key.SetColor(1, .96, .92); key.SetIntensity(1.6); ren.AddLight(key)
    rim = vtk.vtkLight(); rim.SetLightTypeToSceneLight(); rim.SetPosition(-420 * S, 380 * S, 160 * S); rim.SetFocalPoint(*bot["view"]["center"])
    rim.SetColor(.75, .83, 1); rim.SetIntensity(0.6); ren.AddLight(rim)
    actors = {}
    pal = dict(PAL); pal.update({k: tuple(v) for k, v in bot.get("pal", {}).items()})
    for p in data["parts"]:
        m = vtk.vtkPolyDataMapper(); m.SetInputData(polydata(p, data.get("q", 0.01)))
        a = vtk.vtkActor(); a.SetMapper(m); pr = a.GetProperty(); pr.SetInterpolationToPBR()
        c, met, rough = pal.get(p["material"], (0x555555, .3, .5))[:3]
        pr.SetColor(*srgb(c)); pr.SetMetallic(met); pr.SetRoughness(rough)
        if p["material"] == "led":
            pr.SetEmissiveFactor(0.3, 1, 0.4)
        ren.AddActor(a); actors[p["id"]] = a
    # floor: matte plane just under the wheels (catches the SSAO contact shadow)
    pl = vtk.vtkPlaneSource(); c = bot["view"]["center"]; R = 900 * S
    pl.SetOrigin(c[0] - R, -R, floor - 0.2); pl.SetPoint1(c[0] + R, -R, floor - 0.2); pl.SetPoint2(c[0] - R, R, floor - 0.2)
    pm = vtk.vtkPolyDataMapper(); pm.SetInputConnection(pl.GetOutputPort()); fa = vtk.vtkActor(); fa.SetMapper(pm)
    # radial alpha fade so the floor melts into the backdrop instead of ending in a hard horizon
    n = 256; yy, xx = np.mgrid[0:n, 0:n]; r = np.hypot(xx - n / 2 + .5, yy - n / 2 + .5) / (n / 2)
    rgba = np.zeros((n, n, 4), np.uint8); rgba[..., :3] = 255; rgba[..., 3] = (np.clip((1.0 - r) / 0.55, 0, 1) ** 1.6 * 255).astype(np.uint8)
    fimg = vtk.vtkImageData(); fimg.SetDimensions(n, n, 1)
    farr = ns.numpy_to_vtk(rgba.reshape(-1, 4), deep=True); fimg.GetPointData().SetScalars(farr)
    ftex = vtk.vtkTexture(); ftex.SetInputData(fimg); ftex.InterpolateOn(); ftex.UseSRGBColorSpaceOn(); fa.GetProperty().SetBaseColorTexture(ftex); fa.ForceTranslucentOn()
    fp = fa.GetProperty(); fp.SetInterpolationToPBR(); fp.SetColor(.07, .075, .08); fp.SetMetallic(0); fp.SetRoughness(.6); ren.AddActor(fa)
    ren.SetUseDepthPeeling(1); ren.SetMaximumNumberOfPeels(4)
    cam = ren.GetActiveCamera(); cam.SetViewAngle(32)
    return ren, win, cam, actors

def spin(actors, bot, angle):
    ax = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[bot["axis"]]
    for pid, a in actors.items():
        if bot["spin"].get(pid):
            if bot.get("spinC"): a.SetOrigin(*bot["spinC"])   # spin about the weapon axis, not the model origin
            a.SetOrientation(0, 0, 0); a.RotateWXYZ(math.degrees(angle) * bot.get("axisSign", 1), *ax)

def shot(ren, win, cam, pos, tgt, path, size=None, zoom=1.0):
    cam.SetViewAngle(32); cam.SetPosition(*pos); cam.SetFocalPoint(*tgt); cam.SetViewUp(0, 0, 1)
    if zoom != 1.0: cam.Zoom(zoom)
    ren.ResetCameraClippingRange()
    win.Render(); f = vtk.vtkWindowToImageFilter(); f.SetInput(win); f.ReadFrontBufferOff(); f.Update()
    a = ns.vtk_to_numpy(f.GetOutput().GetPointData().GetScalars()).reshape(H, W, -1)[::-1, :, :3]
    im = Image.fromarray(np.ascontiguousarray(a))
    if size: im = im.resize(size, Image.LANCZOS)
    if path: im.save(path)
    return im

def main():
    bot = load_cfg(); R = bot["view"]["renders"]; C = bot["view"]["center"]
    ren, win, cam, actors = scene(bot)
    spin(actors, bot, 0.55)
    for k in ("iso", "top", "front", "weapon_closeup", "rear"):
        pos = R[k][0]; tgt = R[k][1] if len(R[k]) > 1 else C
        shot(ren, win, cam, pos, tgt, os.path.join(OUT, f"render_{k}.png"), (1200, 900), R.get("zoom", {}).get(k, 1.0))
    if os.environ.get("NOGIF"): return
    T = R["turntable"]; frames = []
    for i in range(36):
        a = -1.0 + i / 36 * 2 * math.pi
        spin(actors, bot, 0.55 + i * 0.349)
        frames.append(shot(ren, win, cam, (C[0] + T["r"] * math.cos(a), C[1] + T["r"] * math.sin(a), T["z"]), C, None, (640, 480)))
    pal = frames[0].quantize(colors=220, method=Image.MEDIANCUT)
    q = [f.quantize(palette=pal, dither=Image.FLOYDSTEINBERG) for f in frames]
    q[0].save(os.path.join(OUT, "demo_spin.gif"), save_all=True, append_images=q[1:], duration=90, loop=0, optimize=True)
    print("renders + GIF written to", os.path.relpath(OUT, ROOT))

if __name__ == "__main__":
    main()
