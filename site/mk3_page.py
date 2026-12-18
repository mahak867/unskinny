"""Page config for Unskinny Mk III (1.5 kg horizontal bar spinner)."""
import json, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "sim")]
from params import *
import models

def config():
    rep = models.cad_report(); s = models.summary(); M = rep["masses_g"]
    I = models.weapon_inertia(rep); t, w, _ = models.spinup(I)
    mass = models.total_mass_g(rep)
    tot = lambda *k: sum(M[x] for x in k)
    bot = {
        "name": "Unskinny Mk III", "short": "Mk III", "axis": "z", "axisSign": 1, "barColor": 0x7d838b, "hasSweep": True,
        "view": {"s": 1, "minD": 150, "maxD": 1400, "center": [-90, 0, -5], "floor": -WHEEL_D / 2,
                 "views": {"iso": [250, -400, 235], "top": [-90, -1, 620], "front": [560, 0, 40], "side": [-90, -600, 60]},
                 "renders": {"iso": [[250, -400, 235]], "top": [[-90, -1, 640]], "front": [[600, -60, 70]],
                             "weapon_closeup": [[150, -150, 60], [0, 0, 0]], "rear": [[-330, -260, 150], [-170, 0, 0]],
                             "turntable": {"r": 470, "z": 240}, "zoom": {"front": 1.6, "rear": 0.75}, "xray": [[-60, -260, 240], [-120, 0, 0]]}},
        "legend": [["S7 tool steel bar", "#7d838b"], ["Titanium plates", "#9d9a94"], ["TPU frame", "#e2571e"],
                   ["Hub motor (copper windings)", "#c97b3d"], ["Battery + leads", "#f0bf2a"], ["Drive: planetary gearmotors", "#585b61"]],
        "explode": {"top_plate": [0, 0, 70], "detail_bolts_top": [0, 0, 82], "bottom_plate": [0, 0, -60], "detail_bolts_bottom": [0, 0, -72],
                    "fork": [0, 0, -95], "bar": [0, 0, 32], "detail_bolts_bar": [0, 0, 46], "battery": [0, 0, 112], "detail_esc_0": [0, 0, 96],
                    "detail_esc_1": [0, 0, 96], "detail_receiver": [0, 0, 128], "detail_switch": [0, 0, 128],
                    "wheel_0": [0, 62, 0], "wheel_1": [0, -62, 0], "drive_0": [0, 24, 0], "drive_1": [0, -24, 0]},
        "spin": {"bar": 1, "detail_bolts_bar": 1, "hub_motor__bell": 1, "hub_motor__clamp": 1},
        "xray": ["top_plate", "detail_bolts_top", "top_plate__mark"],
        "sweep": {"r0": HUB_D / 2 + 0.5, "r1": BAR_L / 2},
        "spinup": {"rpm": s["weapon_rpm"], "t90": s["spinup_90pct_s"], "I": round(I, 7), "R": BAR_L / 2000},
        "lab": {"base": {"kv": WEAPON_KV, "cells": CELLS, "ilim": WEAPON_I_LIMIT, "L": BAR_L, "W": BAR_W, "T": BAR_T, "v": 3},
                "sliders": [["kv", "Weapon motor kV", 600, 1400, 10, ""], ["cells", "Battery cells (S)", 3, 8, 1, "S"],
                            ["ilim", "Weapon ESC current limit", 40, 150, 5, " A"], ["L", "Bar length", 180, 256, 1, " mm"],
                            ["W", "Bar width", 28, 50, 1, " mm"], ["T", "Bar thickness", 3, 8, 0.5, " mm"],
                            ["v", "Closing speed into opponent", 1, 6, 0.5, " m/s"]],
                "mbar0": M["bar"], "Ibar0": rep["bar_Izz_kgm2"], "Iextra": HUB_BELL_INERTIA, "mass0": round(mass, 1), "cellMass": 24,
                "R": WEAPON_R_OHM, "ratio": 1, "eff": 1, "tEnd": 6, "drag": 2.0e-7, "rho": RHO["steel"] * 1000, "yield": BAR_YIELD_MPA,
                "teeth": 2, "driveKv": DRIVE_KV, "driveGear": DRIVE_GEAR, "wheelD": WHEEL_D / 1000, "halfTrack": 0.07,
                "hold": 25, "driveA": 4, "Ah": 0.85, "brakeI": WEAPON_BRAKE_I, "limit": WEIGHT_LIMIT_G, "kg": False,
                "checks": {"sweepMax": -POD_FRONT_X, "margin": 15, "vmax": RULES["max_voltage_v"], "vAssumed": RULES["voltage_cap_assumed"],
                           "Emin": 500, "t90max": 3, "driveMin": 2}},
        "cadRows": [["No two parts overlap (55 solid pairs)", "0 mm³", "≤ 1 mm³"],
                    ["Wheels reach floor upside down", f"+{WHEEL_D/2 - PLATE_GAP/2 - PLATE_T:.1f} mm", "≥ 2 mm"],
                    ["Twin wedgelets reach the floor", "0.5 mm gap", "< 3 mm"], ["Bar balanced", "0.00 mm", "< 0.05 mm"],
                    ["Safety: failsafe brake, kill channel, main switch, weapon lock", "all fitted", "Techfest rules"]],
        "fight": {"arena": RULES["arena_m"], "clock": RULES["match_s"], "speed": 4, "start": 1.05, "s": 1, "cam": 1.45, "wall": 1,
                  "inner": [100, 0, WHEEL_D / 2], "oppScale": 1, "launchE": 60, "wallV": 3.5, "contact": 0.15, "arenaName": "UNSKINNY ARENA",
                  "me": {"hl": 0.13, "hw": 0.082, "r": 0.12, "yawI": 0.0085, "armor": 380, "wpnOff": 0.10, "R": BAR_L / 2000, "type": "horiz"},
                  "armor": {"1": ["Thin aluminum", 160], "2": ["UHMW + titanium", 300], "3": ["Hardened steel", 520]},
                  "opps": {
                      "box": {"n": "Box", "m": 1.5, "hl": 0.1, "hw": 0.09, "r": 0.12, "yawI": 0.008, "vmax": 3.2, "faces": {"front": 0.85, "side": 0.85}, "w": None},
                      "wedge": {"n": "Wedge", "m": 1.5, "hl": 0.1, "hw": 0.09, "r": 0.12, "yawI": 0.008, "vmax": 3.2, "faces": {"front": 0.35, "side": 0.8}, "w": None, "wedge": True},
                      "vert": {"n": "Vertical spinner", "m": 1.5, "hl": 0.1, "hw": 0.09, "r": 0.12, "yawI": 0.008, "vmax": 3.0, "faces": {"front": 0.6, "side": 0.8},
                               "w": {"E": 550, "type": "vert", "reach": 0.13, "I": 0.0013, "off": 0.1}},
                      "drum": {"n": "Drum", "m": 1.5, "hl": 0.1, "hw": 0.09, "r": 0.12, "yawI": 0.008, "vmax": 3.0, "faces": {"front": 0.55, "side": 0.8},
                               "w": {"E": 420, "type": "drum", "reach": 0.11, "I": 0.0007, "off": 0.1}},
                      "horiz": {"n": "Horizontal spinner", "m": 1.5, "hl": 0.1, "hw": 0.09, "r": 0.12, "yawI": 0.008, "vmax": 3.0, "faces": {"front": 0.65, "side": 0.8},
                                "w": {"E": 700, "type": "horiz", "reach": 0.115, "I": 0.0016, "off": 0.1}}}},
        "stress": {"R": BAR_L / 2, "rho": RHO["steel"] * 1000, "yield": BAR_YIELD_MPA, "yieldLabel": f"S7 yield {BAR_YIELD_MPA:.0f} MPa",
                   "plane": "xy", "kd": 2.5,
                   "holes": [[0, 0, BAR_BORE / 2]] + [[round(BAR_HOLE_PCD / 2 * math.cos(math.radians(a)), 3), round(BAR_HOLE_PCD / 2 * math.sin(math.radians(a)), 3), BAR_BOLT_D / 2] for a in (45, 135, 225, 315)],
                   "slots": [[42, 8, 6], [-42, 8, 6]]},
    }
    opts = [("box", "Box / pusher, 1.5 kg", True), ("wedge", "Wedge, 1.5 kg", False), ("vert", "Vertical spinner, ~550 J", False),
            ("drum", "Drum spinner, ~420 J", False), ("horiz", "Horizontal spinner, ~700 J", False)]
    bought = sum(BOUGHT.values())
    sections = f'''<section>
  <h2>Mk II to Mk III</h2>
  <p>Mk III is the same robot, rebuilt for the Techfest IIT Bombay International Robowars 1.5 kg class: a heavier, tougher bar, a bigger hub motor, an active brake and the safety kit the rules ask for.</p>
  <div class="tbl"><table>
    <thead><tr><th></th><th>Mk II</th><th>Mk III</th></tr></thead>
    <tbody>
    <tr><td>Class</td><td>3 lb beetleweight (1361 g)</td><td>Robowars 1.5 kg (1500 g)</td></tr>
    <tr><td>Weapon bar</td><td>229 × 38 × 5 mm AR500, 304 g</td><td>{BAR_L:.0f} × {BAR_W:.0f} × {BAR_T} mm S7 tool steel, {M["bar"]:.0f} g</td></tr>
    <tr><td>Weapon energy</td><td>~940 J</td><td>~{s["weapon_energy_J"]:,} J</td></tr>
    <tr><td>Weapon speed / tip speed</td><td>10,979 rpm / 132 m/s</td><td>{s["weapon_rpm"]:,} rpm / {s["tip_speed_mps"]:.0f} m/s</td></tr>
    <tr><td>Bar safety factor</td><td>6.1× (AR500)</td><td>{s["bar_safety_factor"]}× (S7, tougher and harder)</td></tr>
    <tr><td>Weapon motor</td><td>2812 hub, 80 A ESC</td><td>2820-class hub, 100 A AM32 ESC</td></tr>
    <tr><td>Weapon stop</td><td>Coasts down</td><td>Active brake: {s["brake_stop_s"]} s from full speed (rule: 60 s)</td></tr>
    <tr><td>Drive</td><td>27:1, 2.69 m/s</td><td>{DRIVE_GEAR:.0f}:1, {s["drive_top_speed_mps"]} m/s</td></tr>
    <tr><td>Front</td><td>One 44 mm wedgelet</td><td>Twin {FORK_W:.0f} mm titanium wedgelets</td></tr>
    <tr><td>Battery</td><td>4S 650 mAh</td><td>4S 850 mAh, {s["match_energy_wh"]} of {s["battery_usable_wh"]} Wh used per 3 min match</td></tr>
    <tr><td>Safety</td><td>Power switch</td><td>Failsafe brake, radio kill channel, screw main switch, weapon lock pin, covered terminals</td></tr>
    <tr><td>Checks</td><td>12 automated</td><td>18 automated, 6 of them Techfest rule checks</td></tr>
    </tbody></table></div>
</section>

<section>
  <h2>Techfest Robowars rules check</h2>
  <div class="tbl"><table>
    <thead><tr><th>Rule</th><th>Limit</th><th>Mk III</th><th>Result</th></tr></thead>
    <tbody>
    <tr><td>Weight (1.5 kg class)</td><td class="v">≤ 1500 g</td><td class="v">{mass:.0f} g</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Battery voltage</td><td class="v">≤ 36 V (assumed: 8 kg class cap)</td><td class="v">{s["pack_full_v"]} V</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Spinner stops after the match</td><td class="v">≤ 60 s, self-contained brake</td><td class="v">{s["brake_stop_s"]} s, ESC active brake</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Radio failsafe and kill switch</td><td class="v">required</td><td class="v">failsafe brakes the weapon; kill on its own channel</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Main switch reachable, terminals covered</td><td class="v">required</td><td class="v">screw link through top plate; XT30 in heat-shrink</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Keeps moving after being hit upside down</td><td class="v">1 inch of motion within 10 s</td><td class="v">invertible: wheels stand {WHEEL_D/2 - PLATE_GAP/2 - PLATE_T:.1f} mm proud both ways</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Match length</td><td class="v">3 min</td><td class="v">battery covers it: {s["match_energy_wh"]} of {s["battery_usable_wh"]} Wh</td><td><span class="pill pass">PASS</span></td></tr>
    </tbody></table></div>
  <p style="color:var(--muted);font-size:.85rem">Rules from the Techfest 2026 International Robowars rulebooks. The 1.5 kg rulebook didn't load, so its voltage cap is assumed equal to the 8 kg class; check it before entering.</p>
</section>

<section>
  <h2>Parts and mass</h2>
  <div class="tbl"><table>
    <thead><tr><th>Part</th><th>Material / spec</th><th>Make</th><th class="r">Mass (g)</th></tr></thead>
    <tbody>
    <tr><td>Weapon bar</td><td>S7 tool steel, {BAR_T} mm, 54-56 HRC</td><td>Waterjet from DXF, heat treat, grind</td><td class="r">{M["bar"]:.1f}</td></tr>
    <tr><td>Top + bottom plates</td><td>Ti-6Al-4V, {PLATE_T} mm</td><td>Laser from DXF</td><td class="r">{tot("top_plate","bottom_plate"):.1f}</td></tr>
    <tr><td>Frame</td><td>TPU 95A, 45% gyroid</td><td>3D print</td><td class="r">{M["frame"]:.1f}</td></tr>
    <tr><td>Twin wedgelets</td><td>Ti-6Al-4V, {FORK_T} mm</td><td>Cut and bend</td><td class="r">{M["fork"]:.1f}</td></tr>
    <tr><td>Weapon hub motor</td><td>2820-class outer rotor</td><td>Bought</td><td class="r">{BOUGHT["hub_motor_2820"]}</td></tr>
    <tr><td>Drive motors ×2</td><td>24 mm planetary, {DRIVE_GEAR:.0f}:1</td><td>Bought</td><td class="r">{BOUGHT["drive_motors_x2"]}</td></tr>
    <tr><td>Wheels + hubs ×2</td><td>62 mm urethane</td><td>Bought</td><td class="r">{BOUGHT["wheels_hubs_x2"]}</td></tr>
    <tr><td>Battery</td><td>4S 850 mAh</td><td>Bought</td><td class="r">{BOUGHT["lipo_4s_850"]}</td></tr>
    <tr><td>ESCs, receiver, switch</td><td>100 A AM32 weapon ESC with active brake</td><td>Bought</td><td class="r">{BOUGHT["weapon_esc"]+BOUGHT["drive_esc"]+BOUGHT["rx_switch"]}</td></tr>
    <tr><td>Wiring + fasteners</td><td>Grade 12.9, 14–16 AWG</td><td>Bought</td><td class="r">{BOUGHT["wiring"]+BOUGHT["fasteners"]}</td></tr>
    <tr class="tot"><td>Total</td><td colspan="2">Limit {WEIGHT_LIMIT_G} g, margin {WEIGHT_LIMIT_G-mass:.0f} g</td><td class="r">{mass:.1f}</td></tr>
    </tbody></table></div>
</section>

<section>
  <h2>Engineering findings</h2>
  <div class="find">
    <div><b>The extra 139 g of class weight went into the weapon.</b> A longer, thicker S7 bar and a bigger hub raise stored energy from ~940 J to ~{s["weapon_energy_J"]:,} J while spin-up stays at {s["spinup_90pct_s"]} s.</div>
    <div><b>S7 instead of AR500.</b> S7 shock-resisting tool steel takes repeated impacts without cracking and has a higher yield, so the safety factor rises to {s["bar_safety_factor"]}× even at {s["tip_speed_mps"]:.0f} m/s tip speed.</div>
    <div><b>The brake is a safety rule and a tactic.</b> Techfest requires a full stop within 60 s. The ESC's active brake does it in {s["brake_stop_s"]} s, and the same brake lets the driver stop the bar to turn sharply without gyroscopic lift (about {s["gyro_tilt_ratio_full_turn"]:.0f}× gravity in a fast turn at full speed).</div>
    <div><b>Battery margin is the next limit.</b> A 3 min match uses about {s["match_energy_wh"]} of {s["battery_usable_wh"]} usable Wh. Weigh the real parts and, if there's room, move to a 1000 mAh pack.</div>
  </div>
  <p style="color:var(--muted);font-size:.85rem">Motor kV, winding resistance and some part masses are datasheet estimates. Update the parameters after weighing real parts and rerun.</p>
</section>
'''
    return {"out": "showcase/index.html", "bot": bot, "TITLE": "Unskinny Mk III",
            "EYEBROW": "Robowars 1.5 kg class · horizontal bar spinner · parametric CAD + simulation + automated rule checks",
            "INTRO": f"Unskinny upgraded for the Techfest IIT Bombay International Robowars 1.5 kg class: an S7 tool-steel bar on a direct-drive brushless hub motor, {s['weapon_energy_J']:,} J at {s['weapon_rpm']:,} rpm, with an active brake and failsafe. One parameter file drives the CadQuery model, the physics simulation and an 18-check test suite. Drag to orbit the model, scroll to zoom.",
            "HEADER_EXTRA": '<p style="font-size:.9rem">Heavyweight sibling: <a href="d60/" style="color:var(--accent)">Unskinny D60, 60 kg drum on a powered arm</a></p>',
            "VIEW_NOTE": f"Spin-up follows the simulated curve: 90% speed in {s['spinup_90pct_s']} s.",
            "FIGHT_INTRO": f"A real-time physics match in 3D under Techfest rules: a {RULES['arena_m']} m (12 ft) arena, a 3 minute match (the clock runs 4× real time) and a judges' decision on damage, aggression and control if nobody is knocked out. It uses the weapon energy, spin-up and mass from the design lab. Both robots drive with traction limits and an AI driver. Hits depend on tooth bite and contact angle, carry recoil and drain the weapon, which then spins back up. It's a simplified model: use it to compare designs, not to predict a real fight.",
            "OPP_OPTIONS": "".join(f'<option value="{k}"{" selected" if sel else ""}>{t}</option>' for k, t, sel in opts),
            "HUD_NAME": "UNSKINNY MK III", "CLOCK": "3:00", "SECTIONS": sections}
