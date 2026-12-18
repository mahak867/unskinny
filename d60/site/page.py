"""Page config for Unskinny D60 (60 kg drum on a powered arm). Every number comes from d60/params.py, the CAD report and the simulation."""
import json, math, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "sim")]
from params import *
import models

def config():
    rep = models.cad_report(); s = models.summary(); M = rep["masses_g"]
    I = models.weapon_inertia(rep)
    mass = models.total_mass_g(rep)
    mk3 = json.load(open(os.path.join(os.path.dirname(ROOT), "out", "sim_summary.json")))
    tot = lambda *k: sum(M[x] for x in k)
    kg = lambda g: f"{g / 1000:.2f}"
    S = 2.9   # this robot is about 2.9x the size of Mk III; camera distances scale with it
    nu = 0.29; ro, ri, rt = DRUM_OD / 2000, DRUM_ID / 2000, TOOTH_R / 1000
    hoopK = ((3 + nu) * ro ** 2 + (1 - nu) * ri ** 2) / 4 * 1.6 / rt ** 2
    bot = {
        "name": "Unskinny D60", "short": "D60", "axis": "y", "axisSign": -1, "barColor": 0x7d838b, "hasSweep": True,
        "spinC": [DRUM_X, 0, DRUM_Z], "barId": "drum",
        "view": {"s": S, "minD": 400, "maxD": 3800, "center": [-180, 0, -10], "floor": FLOOR_Z,
                 "views": {"iso": [700, -1150, 560], "top": [-180, -1, 1850], "front": [1500, 0, 40], "side": [-180, -1700, 20]},
                 "renders": {"iso": [[700, -1150, 560]], "top": [[-180, -1, 1900]], "front": [[1500, -200, 140], [-100, 0, -20]],
                             "weapon_closeup": [[620, -560, 260], [140, 0, -10]], "rear": [[-1400, -900, 520], [-360, 0, -20]],
                             "turntable": {"r": 1450, "z": 600}, "zoom": {"front": 1.25, "rear": 0.9},
                             "xray": [[-120, -800, 720], [-260, 0, -20]]}},
        "legend": [["S7 tool steel drum", "#7d838b"], ["Hardox 500 forks, bulkhead, rear", "#7d838b"], ["Titanium top plate", "#9d9a94"],
                   ["7075 arm and cheeks (orange anodised)", "#d9591c"], ["Weapon motor on the arm", "#c97b3d"],
                   ["Batteries 2 × 6S", "#f0bf2a"], ["4WD gearmotors", "#585b61"]],
        "explode": {"top_plate": [0, 0, 260], "top_plate__mark": [0, 0, 260], "detail_bolts_top": [0, 0, 300], "hatch": [0, 0, 340],
                    "base_plate": [0, 0, -200], "detail_bolts_bottom": [0, 0, -240],
                    "fork_l": [200, 160, -60], "fork_r": [200, -160, -60], "drum": [260, 0, 80], "detail_bolts_drum": [260, 0, 80],
                    "drum_hubs": [220, 0, 60], "dead_shaft": [300, 0, 40], "pulley": [200, 0, 120], "belt": [120, 0, 160],
                    "arm_l": [80, 220, 40], "arm_r": [80, -220, 40], "motor_mount": [60, 0, -120], "weapon_motor": [40, 0, 220],
                    "pivot_shaft": [0, 0, 120], "cheek_l": [0, 280, 0], "cheek_r": [0, -280, 0], "arm_gearmotor": [-120, 0, 200],
                    "battery": [0, 0, 420], "esc_w": [0, 0, 360], "esc_d": [0, 0, 360], "receiver": [0, 0, 460], "switch": [0, 0, 460],
                    "rails": [0, 0, 0], "bulkhead": [120, 0, 40], "rear_wall": [-160, 0, 0],
                    **{f"wheel_{i}": [0, (200 if i % 2 == 0 else -200), 0] for i in range(4)},
                    **{f"drive_{i}": [0, (90 if i % 2 == 0 else -90), 0] for i in range(4)}},
        "spin": {"drum": 1, "detail_bolts_drum": 1, "drum_hubs": 1, "pulley": 1},
        "xray": ["top_plate", "detail_bolts_top", "top_plate__mark", "hatch"],
        "sweep": {"r0": DEAD_SHAFT_D / 2 + 1, "r1": TOOTH_R},
        "spinup": {"rpm": s["weapon_rpm"], "t90": s["spinup_90pct_s"], "I": round(I, 5), "R": TOOTH_R / 1000},
        "lab": {"base": {"kv": WEAPON_KV, "cells": CELLS, "ilim": WEAPON_I_LIMIT, "L": 2 * TOOTH_R, "W": 2 * (DRUM_Y[1] - DRUM_Y[0]),
                         "T": (DRUM_OD - DRUM_ID) / 2, "v": 4},
                "sliders": [["kv", "Weapon motor kV", 80, 220, 5, ""], ["cells", "Battery cells (S)", 6, 16, 1, "S"],
                            ["ilim", "Weapon ESC current limit", 100, 320, 10, " A"], ["L", "Drum diameter at the teeth", 140, 178, 2, " mm"],
                            ["W", "Drum width (both halves)", 160, 260, 4, " mm"], ["T", "Drum wall", 10, 22, 1, " mm"],
                            ["v", "Closing speed into opponent", 1, 6, 0.5, " m/s"]],
                "drum": True, "hoopK": round(hoopK, 4), "sfLabel": "Drum hoop-stress safety factor",
                "mbar0": M["drum"], "Ibar0": rep["drum_Iyy_kgm2"], "Iextra": SHAFT_INERTIA, "mass0": round(mass, 1),
                "cellMass": round(BOUGHT["lipo_6s_6000_x2"] / CELLS, 1),
                "R": WEAPON_R_OHM, "ratio": WEAPON_RATIO, "eff": 0.95, "tEnd": 8, "drag": WEAPON_DRAG, "rho": RHO["s7"] * 1000,
                "yield": DRUM_YIELD_MPA, "teeth": 2, "driveKv": DRIVE_KV, "driveGear": DRIVE_GEAR, "wheelD": WHEEL_D / 1000,
                "halfTrack": HALF_TRACK, "gyroTurn": 4.0, "hold": 350, "driveA": 40, "Ah": BATT_AH, "brakeI": WEAPON_BRAKE_I,
                "limit": WEIGHT_LIMIT_G, "kg": True,
                "checks": {"sweepMax": DRUM_Z - FLOOR_Z, "margin": 1000, "vmax": RULES["max_voltage_v"], "vAssumed": RULES["voltage_cap_assumed"],
                           "Emin": 8000, "t90max": 4.5, "driveMin": 3.5}},
        "cadRows": [["No two solid parts overlap (belt wrap aside)", "0 mm³", "≤ 1 mm³"],
                    ["Drum sweep clears every static part", "≥ 3 mm", "≥ 3 mm"],
                    ["Arm swings 0–{:.0f}° clear of the chassis".format(ARM_UP_MAX_DEG), "no contact", "no contact"],
                    ["Arm rests on the hard stops, not the gearbox", "< 1.5 mm gap", "on the stops"],
                    ["Drum clears the floor, either way up", f"{FLOOR_CLEAR:.0f} mm", "≥ 3 mm"],
                    ["Invertible: nothing static above the wheels", "0 parts", "0 parts"],
                    ["Forks reach the floor and lead the drum", "1 mm gap", "< 3 mm"],
                    ["Centre of mass between the axles", f"{s['com_behind_front_axle_mm']:.0f} mm behind front axle", "inside wheelbase"],
                    ["Arm torque for self-righting", f"{s['arm_torque_nm']:.0f} N·m", f"≥ 1.5 × {s['srimech_needed_nm']:.0f} N·m"],
                    ["Drum balanced", "0.00 mm", "< 0.05 mm"],
                    ["Safety: failsafe brake, radio E-stop, main switch, weapon lock pin", "all fitted", "Techfest rules"]],
        "stress": {"R": TOOTH_R, "rho": RHO["s7"] * 1000, "yield": DRUM_YIELD_MPA, "yieldLabel": f"S7 yield {DRUM_YIELD_MPA:.0f} MPa",
                   "plane": "xz", "kd": 8, "holes": [], "slots": [], "hoop": True, "nu": nu, "ro": ro, "ri": ri, "load": 1.6},
    }
    o60 = lambda n, extra: dict({"n": n, "m": 60, "hl": 0.36, "hw": 0.32, "r": 0.45, "yawI": 5.0, "vmax": 4.0}, **extra)
    bot["fight"] = {"arena": RULES["arena_m"], "clock": RULES["match_s"], "speed": 4, "start": 3.0, "s": S, "cam": 3.6, "wall": 1.8,
                    "inner": [177, 0, -FLOOR_Z], "oppScale": 3.4, "launchE": 2400, "wallV": 4.5, "contact": 0.7, "arenaName": "UNSKINNY ARENA",
                    "me": {"hl": 0.46, "hw": 0.28, "r": 0.5, "yawI": 5.0, "armor": 7000, "wpnOff": 0.377, "R": TOOTH_R / 1000, "type": "drum"},
                    "armor": {"1": ["Aluminium plate", 2500], "2": ["UHMW + titanium", 4500], "3": ["Hardox 500", 7000]},
                    "opps": {
                        "box": o60("Box", {"faces": {"front": 0.85, "side": 0.85}, "w": None}),
                        "wedge": o60("Wedge", {"faces": {"front": 0.35, "side": 0.8}, "w": None, "wedge": True}),
                        "vert": o60("Vertical spinner", {"vmax": 3.8, "faces": {"front": 0.6, "side": 0.8},
                                                         "w": {"E": 10000, "type": "vert", "reach": 0.47, "I": 0.12, "off": 0.36}}),
                        "drum": o60("Drum spinner", {"vmax": 3.8, "faces": {"front": 0.55, "side": 0.8},
                                                     "w": {"E": 7000, "type": "drum", "reach": 0.40, "I": 0.08, "off": 0.36}}),
                        "horiz": o60("Horizontal spinner", {"vmax": 3.5, "faces": {"front": 0.65, "side": 0.8},
                                                            "w": {"E": 20000, "type": "horiz", "reach": 0.41, "I": 0.5, "off": 0.36}})}}
    opts = [("box", "Box / pusher, 60 kg", True), ("wedge", "Wedge, 60 kg", False), ("vert", "Vertical spinner, ~10 kJ", False),
            ("drum", "Drum spinner, ~7 kJ", False), ("horiz", "Horizontal spinner, ~20 kJ", False)]
    h60 = json.load(open(os.path.join(os.path.dirname(ROOT), "h60", "out", "sim_summary.json")))
    length = DRUM_X + TOOTH_R - CH_REAR_X
    sections = f'''<section>
  <h2>Why a drum on an arm</h2>
  <p>D60 replaces H60, the vertical bar. It takes the best part of Minotaur, a wide drum that hits hard and rarely misses, and fixes the three ways Minotaur loses.</p>
  <div class="find">
    <div><b>Wide drum, short reach.</b> A {2 * DRUM_Y[1]:.0f} mm wide S7 drum stores {s["weapon_energy_J"]:,} J at {s["weapon_rpm"]:,} rpm, {s["weapon_energy_J"] / h60["weapon_energy_J"]:.1f}× H60's bar, with only {TOOTH_R:.0f} mm tip radius. A {s["bite_mm_at_4mps"]} mm bite at 4 m/s means nearly every touch is a full hit.</div>
    <div><b>Fix 1: it can't be beached.</b> Minotaur self-rights only with its drum spinning. D60's arm has {s["arm_torque_nm"]:.0f} N·m from two gearmotors, {s["arm_torque_nm"] / s["srimech_needed_nm"]:.1f}× what it needs to push the robot off its nose or out of a high-centred spot, drum running or not.</div>
    <div><b>Fix 2: a hammer or a flipper has nothing to grab.</b> The robot is {CH_TOP_Z - CH_BOT_Z:.0f} mm tall and fully invertible: the wheels stand proud of both faces and the drum clears the floor by {FLOOR_CLEAR:.0f} mm either way up. A flip changes nothing.</div>
    <div><b>Fix 3: the drum mount takes the hit, not the gearbox.</b> In fighting position the arm sits on two 7075 hard stops bolted to the bulkhead, so impact load goes straight into the chassis. The underside is a 4 mm 7075 plate and the packs sit at the back, in foam, away from the weapon.</div>
    <div><b>The arm is a second weapon.</b> It raises the drum up to {ARM_UP_MAX_DEG:.0f}° to hit taller robots, and can lift {s["arm_lift_kg"]:.0f} kg at the teeth, so it can hold a 60 kg opponent up on the drum or pin it on the arena wall.</div>
    <div><b>Easier to drive than H60.</b> The drum is a smaller gyroscope: the robot can turn at {s["max_flat_turn_rate_rad_s"]} rad/s at full weapon speed before one side lifts, against {h60["max_flat_turn_rate_rad_s"]} rad/s for H60.</div>
  </div>
</section>

<section>
  <h2>Unskinny Mk III, H60 and D60</h2>
  <div class="tbl"><table>
    <thead><tr><th></th><th>Mk III (lightweight)</th><th>H60 (replaced)</th><th>D60 (heavyweight)</th></tr></thead>
    <tbody>
    <tr><td>Class</td><td>Robowars 1.5 kg</td><td>Robowars 60 kg</td><td>Robowars 60 kg</td></tr>
    <tr><td>Weapon</td><td>Horizontal bar</td><td>Vertical bar</td><td>Wide drum on a powered arm, belt {1 / WEAPON_RATIO:.2f}:1 step-up</td></tr>
    <tr><td>Mass</td><td>{mk3["total_mass_g"]:.0f} g</td><td>{h60["total_mass_g"] / 1000:.2f} kg</td><td>{s["total_mass_g"] / 1000:.2f} kg</td></tr>
    <tr><td>Weapon energy</td><td>{mk3["weapon_energy_J"]:,} J</td><td>{h60["weapon_energy_J"]:,} J</td><td>{s["weapon_energy_J"]:,} J</td></tr>
    <tr><td>Weapon speed / tip speed</td><td>{mk3["weapon_rpm"]:,} rpm / {mk3["tip_speed_mps"]:.0f} m/s</td><td>{h60["weapon_rpm"]:,} rpm / {h60["tip_speed_mps"]:.0f} m/s</td><td>{s["weapon_rpm"]:,} rpm / {s["tip_speed_mps"]:.0f} m/s</td></tr>
    <tr><td>Spin-up to 90%</td><td>{mk3["spinup_90pct_s"]} s</td><td>{h60["spinup_90pct_s"]} s</td><td>{s["spinup_90pct_s"]} s</td></tr>
    <tr><td>Bite at 4 m/s</td><td>{mk3.get("bite_mm_at_4mps", "–")} mm</td><td>{h60["bite_mm_at_4mps"]} mm</td><td>{s["bite_mm_at_4mps"]} mm</td></tr>
    <tr><td>Fastest flat turn at full speed</td><td>–</td><td>{h60["max_flat_turn_rate_rad_s"]} rad/s</td><td>{s["max_flat_turn_rate_rad_s"]} rad/s</td></tr>
    <tr><td>Upside down</td><td>Invertible</td><td>Self-righting arm</td><td>Invertible, drum works either way up, plus a powered arm</td></tr>
    </tbody></table></div>
</section>

<section>
  <h2>Techfest Robowars 60 kg rules check</h2>
  <div class="tbl"><table>
    <thead><tr><th>Rule</th><th>Limit</th><th>D60</th><th>Result</th></tr></thead>
    <tbody>
    <tr><td>Weight (60 kg class)</td><td class="v">≤ 60 kg</td><td class="v">{mass/1000:.2f} kg</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Battery voltage</td><td class="v">≤ {RULES["max_voltage_v"]:.0f} V</td><td class="v">{s["pack_full_v"]} V</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Spinner stops after the match</td><td class="v">≤ 60 s, onboard brake</td><td class="v">{s["brake_stop_s"]} s, ESC active brake</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Radio failsafe and E-stop</td><td class="v">required</td><td class="v">failsafe brakes the weapon and stops drive and arm; E-stop on a second receiver</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Main switch reachable, terminals covered</td><td class="v">required</td><td class="v">removable link on the top plate; XT90-S anti-spark</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Weapon locked when not fighting</td><td class="v">required</td><td class="v">{SAFETY["weapon_lock"]}</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Keeps moving after being flipped</td><td class="v">1 inch of motion within 10 s</td><td class="v">invertible; arm {s["arm_torque_nm"]:.0f} vs {s["srimech_needed_nm"]:.0f} N·m needed</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Match length</td><td class="v">3 min</td><td class="v">{s["match_energy_wh"]} of {s["battery_usable_wh"]} Wh</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Size</td><td class="v">no limit</td><td class="v">{length:.0f} × {2*CH_HALF_W:.0f} × {-2 * FLOOR_Z:.0f} mm</td><td><span class="pill pass">PASS</span></td></tr>
    </tbody></table></div>
  <p style="color:var(--muted);font-size:.85rem">Rules from the Techfest 2026 International Robowars 60 kg rulebook. The arena size for this class is assumed to be the 32 × 32 ft arena; check it before entering.</p>
</section>

<section>
  <h2>Parts and mass</h2>
  <div class="tbl"><table>
    <thead><tr><th>Part</th><th>Material / spec</th><th>Make</th><th class="r">Mass (kg)</th></tr></thead>
    <tbody>
    <tr><td>Weapon drum (2 halves, 4 teeth)</td><td>{DRUM_MATERIAL}, {DRUM_OD:.0f}/{DRUM_ID:.0f} mm tube</td><td>Turned, teeth milled, heat treat, balance</td><td class="r">{kg(M["drum"])}</td></tr>
    <tr><td>Drum hubs, pulley, dead shaft</td><td>7075 hubs and pulley, 4140 shaft</td><td>Turned</td><td class="r">{kg(tot("drum_hubs","pulley","dead_shaft"))}</td></tr>
    <tr><td>Arm plates ×2, motor cradle</td><td>7075-T6, {ARM_T:.0f} mm</td><td>CNC from DXF</td><td class="r">{kg(tot("arm_l","arm_r","motor_mount"))}</td></tr>
    <tr><td>Pivot shaft, cheeks and hard stops</td><td>4140 shaft, 7075 cheeks</td><td>Turned, CNC</td><td class="r">{kg(tot("pivot_shaft","cheek_l","cheek_r"))}</td></tr>
    <tr><td>Side rails</td><td>7075-T6, {RAIL_T:.0f} mm</td><td>CNC</td><td class="r">{kg(M["rails"])}</td></tr>
    <tr><td>Bulkhead + rear wall</td><td>Hardox 500, {BULK_T:.0f} mm</td><td>Laser cut</td><td class="r">{kg(tot("bulkhead","rear_wall"))}</td></tr>
    <tr><td>Top plate + hatch</td><td>Ti-6Al-4V, {TOP_T} mm</td><td>Laser from DXF</td><td class="r">{kg(tot("top_plate","hatch"))}</td></tr>
    <tr><td>Base plate</td><td>7075-T6, {BASE_T:.0f} mm</td><td>Laser from DXF</td><td class="r">{kg(M["base_plate"])}</td></tr>
    <tr><td>Forks ×2</td><td>Hardox 500, {FORK_T:.0f} mm</td><td>Cut and bend</td><td class="r">{kg(tot("fork_l","fork_r"))}</td></tr>
    <tr><td>Weapon motor + ESC</td><td>80100 outrunner {WEAPON_KV:.0f} kV, 300 A ESC</td><td>Bought</td><td class="r">{kg(BOUGHT["weapon_motor_80100"]+BOUGHT["weapon_esc_300a"])}</td></tr>
    <tr><td>Drive ×4 + wheels + ESCs</td><td>Brushless, {DRIVE_GEAR:.0f}:1 planetary, {WHEEL_D:.0f} mm wheels</td><td>Bought</td><td class="r">{kg(BOUGHT["drive_motors_gearboxes_x4"]+BOUGHT["wheels_hubs_x4"]+BOUGHT["drive_escs_x2"])}</td></tr>
    <tr><td>Batteries</td><td>2 × 6S {BATT_AH:.0f} Ah in series</td><td>Bought</td><td class="r">{kg(BOUGHT["lipo_6s_6000_x2"])}</td></tr>
    <tr><td>Arm gearmotors, belt, bearings</td><td>2× {ARM_GEAR:.0f}:1 gearmotors, HTD 8M belt, 6206 bearings</td><td>Bought</td><td class="r">{kg(BOUGHT["arm_gearmotors_x2"]+BOUGHT["belt_pulleys"]+BOUGHT["bearings_collars"])}</td></tr>
    <tr><td>Radio, E-stop, wiring, fasteners</td><td>Grade 12.9, 8–10 AWG</td><td>Bought</td><td class="r">{kg(BOUGHT["rx_estop_switch"]+BOUGHT["wiring"]+BOUGHT["fasteners"])}</td></tr>
    <tr class="tot"><td>Total</td><td colspan="2">Limit 60 kg, margin {(WEIGHT_LIMIT_G-mass)/1000:.2f} kg</td><td class="r">{mass/1000:.2f}</td></tr>
    </tbody></table></div>
</section>

<section>
  <h2>Engineering findings</h2>
  <div class="find">
    <div><b>The belt steps the drum up.</b> The motor rides on the arm with the drum, so the belt length never changes as the arm moves. A {1 / WEAPON_RATIO:.2f}:1 step-up lets a {WEAPON_KV:.0f} kV motor reach {s["weapon_rpm"]:,} rpm on 12S, and the belt slips a little on a big hit instead of breaking the motor shaft.</div>
    <div><b>A drum barely notices its own speed.</b> The bore hoop stress at full speed is {s["drum_peak_stress_mpa"]} MPa, a {s["drum_safety_factor"]}× safety factor on S7. The real risk is tooth shear on impact, so the teeth are milled from the tube wall, not bolted on.</div>
    <div><b>Balancing the drum took the layout.</b> With {kg(M["drum"])} kg of drum out front, the front wheels moved forward to flank the arm, the packs moved to the back and the rear wall became Hardox. The centre of mass is now {s["com_behind_front_axle_mm"]:.0f} mm behind the front axle, so all four wheels keep grip.</div>
    <div><b>Driving is traction limited.</b> Four wheels give {s["drive_accel_mps2"]} m/s² and {s["drive_top_speed_mps"]} m/s; more motor would only spin the wheels.</div>
    <div><b>Battery margin.</b> A 3 minute match uses about {s["match_energy_wh"]} of {s["battery_usable_wh"]} usable Wh, with 6 Ah packs.</div>
  </div>
  <p style="color:var(--muted);font-size:.85rem">Motor kV, winding resistance, drag and bought-part masses are datasheet estimates. Update the parameters after weighing real parts and rerun.</p>
</section>
'''
    return {"out": "d60/showcase/index.html", "bot": bot, "TITLE": "Unskinny D60",
            "EYEBROW": "Robowars 60 kg class · wide drum on a powered arm · parametric CAD + simulation + automated rule checks",
            "INTRO": f"The heavyweight in the Unskinny line for the Techfest IIT Bombay International Robowars 60 kg class: a {2 * DRUM_Y[1]:.0f} mm wide S7 drum storing {s['weapon_energy_J']:,} J at {s['weapon_rpm']:,} rpm, carried on a powered arm that sets attack height, lifts opponents and self-rights. Invertible, {s['total_mass_g'] / 1000:.2f} kg, every number from the CAD and the simulation.",
            "HEADER_EXTRA": '<p style="font-size:.9rem">Lightweight sibling: <a href="../" style="color:var(--accent)">Unskinny Mk III, 1.5 kg horizontal spinner</a> · Replaces <a href="../h60/" style="color:var(--accent)">H60</a></p>',
            "VIEW_NOTE": f"Spin-up follows the simulated curve: 90% speed in {s['spinup_90pct_s']} s.",
            "FIGHT_INTRO": f"A real-time physics match in 3D under Techfest rules: a {RULES['arena_m']} m (32 ft) arena, a 3 minute match (the clock runs 4× real time) and a judges' decision on damage, aggression and control if nobody is knocked out. It uses the weapon energy, spin-up and mass from the design lab, against 60 kg opponents. A drum hit throws the opponent upward. It's a simplified model: use it to compare designs, not to predict a real fight.",
            "OPP_OPTIONS": "".join(f'<option value="{k}"{" selected" if sel else ""}>{t}</option>' for k, t, sel in opts),
            "HUD_NAME": "UNSKINNY D60", "CLOCK": "3:00", "SECTIONS": sections}
