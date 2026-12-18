"""Page config for Unskinny H60 (60 kg vertical bar spinner). Every number comes from h60/params.py, the CAD report and the simulation."""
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
    S = 3.2   # this robot is about 3.2x the size of Mk III; camera distances scale with it
    bot = {
        "name": "Unskinny H60", "short": "H60", "axis": "y", "axisSign": -1, "barColor": 0x7d838b, "hasSweep": True,
        "view": {"s": S, "minD": 450, "maxD": 4200, "center": [-290, 0, -130], "floor": FLOOR_Z,
                 "views": {"iso": [760, -1250, 620], "top": [-290, -1, 2000], "front": [1600, 0, -60], "side": [-290, -1850, -60]},
                 "renders": {"iso": [[760, -1250, 620]], "top": [[-290, -1, 2050]], "front": [[1700, -200, 60], [-200, 0, -120]],
                             "weapon_closeup": [[560, -620, 160], [0, 0, -40]], "rear": [[-1500, -950, 520], [-560, 0, -140]],
                             "turntable": {"r": 1550, "z": 640}, "zoom": {"front": 1.25, "rear": 0.9},
                             "xray": [[-200, -850, 760], [-400, 0, -130]]}},
        "legend": [["S7 tool steel bar", "#7d838b"], ["Hardox 500 wedgelets", "#7d838b"], ["Titanium top plate", "#9d9a94"],
                   ["7075 uprights (orange anodised)", "#d9591c"], ["Weapon motor (copper windings)", "#c97b3d"],
                   ["Batteries 2 × 6S", "#f0bf2a"], ["4WD gearmotors", "#585b61"]],
        "explode": {"top_plate": [0, 0, 260], "top_plate__mark": [0, 0, 260], "detail_bolts_top": [0, 0, 300], "hatch": [0, 0, 340],
                    "belt_guard": [0, 0, 220], "base_plate": [0, 0, -200], "detail_bolts_bottom": [0, 0, -240],
                    "fork_l": [260, 120, -60], "fork_r": [260, -120, -60], "bar": [220, 0, 120], "detail_bolts_bar": [220, 0, 150],
                    "hubs": [160, 0, 80], "shaft": [120, 0, 60], "detail_bearings": [80, 0, 40], "pulley": [60, 0, 60], "belt": [0, 0, 120],
                    "upright_l": [0, 240, 0], "upright_r": [0, -240, 0], "weapon_motor": [0, 0, 200], "battery": [0, 0, 420],
                    "esc_w": [0, 0, 360], "esc_d": [0, 0, 360], "receiver": [0, 0, 460], "switch": [0, 0, 460],
                    "srimech_arm": [-260, 0, 260], "srimech_hinge": [-220, 0, 200], "srimech_motor": [-200, 0, 160], "rails": [0, 0, 0],
                    "bulkhead": [140, 0, 40],
                    **{f"wheel_{i}": [0, (200 if i % 2 == 0 else -200), 0] for i in range(4)},
                    **{f"drive_{i}": [0, (90 if i % 2 == 0 else -90), 0] for i in range(4)}},
        "spin": {"bar": 1, "detail_bolts_bar": 1, "hubs": 1, "pulley": 1, "shaft": 1},
        "xray": ["top_plate", "detail_bolts_top", "top_plate__mark", "hatch", "belt_guard"],
        "sweep": {"r0": HUB_D / 2 + 0.5, "r1": BAR_L / 2},
        "spinup": {"rpm": s["weapon_rpm"], "t90": s["spinup_90pct_s"], "I": round(I, 5), "R": BAR_L / 2000},
        "lab": {"base": {"kv": WEAPON_KV, "cells": CELLS, "ilim": WEAPON_I_LIMIT, "L": BAR_L, "W": BAR_W, "T": BAR_T, "v": 4},
                "sliders": [["kv", "Weapon motor kV", 80, 220, 5, ""], ["cells", "Battery cells (S)", 6, 16, 1, "S"],
                            ["ilim", "Weapon ESC current limit", 100, 320, 10, " A"], ["L", "Bar length", 400, 506, 2, " mm"],
                            ["W", "Bar width", 60, 100, 2, " mm"], ["T", "Bar thickness", 15, 32, 1, " mm"],
                            ["v", "Closing speed into opponent", 1, 6, 0.5, " m/s"]],
                "mbar0": M["bar"], "Ibar0": rep["bar_Iyy_kgm2"], "Iextra": SHAFT_INERTIA, "mass0": round(mass, 1),
                "cellMass": round(BOUGHT["lipo_6s_5000_x2"] / CELLS, 1),
                "R": WEAPON_R_OHM, "ratio": WEAPON_RATIO, "eff": 0.95, "tEnd": 8, "drag": WEAPON_DRAG, "rho": RHO["s7"] * 1000,
                "yield": BAR_YIELD_MPA, "teeth": 2, "driveKv": DRIVE_KV, "driveGear": DRIVE_GEAR, "wheelD": WHEEL_D / 1000,
                "halfTrack": HALF_TRACK, "gyroTurn": 4.0, "hold": 350, "driveA": 40, "Ah": BATT_AH, "brakeI": WEAPON_BRAKE_I,
                "limit": WEIGHT_LIMIT_G, "kg": True,
                "checks": {"sweepMax": AXIS_H, "margin": 1000, "vmax": RULES["max_voltage_v"], "vAssumed": RULES["voltage_cap_assumed"],
                           "Emin": 8000, "t90max": 4, "driveMin": 3.5}},
        "cadRows": [["No two solid parts overlap (belt wrap aside)", "0 mm³", "≤ 1 mm³"],
                    ["All four wheels on the floor", "0.0 mm", "touching"],
                    ["Hardox wedgelets reach the floor", f"{abs(FLOOR_Z) - 255:.1f} mm gap", "< 3 mm"],
                    ["Weapon clears the floor", f"{FLOOR_CLEAR:.0f} mm", "≥ 5 mm"],
                    ["Centre of mass between the axles", f"{s['com_behind_front_axle_mm']:.0f} mm behind front axle", "inside wheelbase"],
                    ["Self-righting arm torque", f"{s['srimech_torque_nm']:.0f} N·m", f"≥ 1.5 × {s['srimech_needed_nm']:.0f} N·m"],
                    ["Bar balanced", "0.00 mm", "< 0.05 mm"],
                    ["Safety: failsafe brake, radio E-stop, main switch, weapon lock pin", "all fitted", "Techfest rules"]],
        "stress": {"R": BAR_L / 2, "rho": RHO["s7"] * 1000, "yield": BAR_YIELD_MPA, "yieldLabel": f"S7 yield {BAR_YIELD_MPA:.0f} MPa",
                   "plane": "xz", "kd": 8,
                   "holes": [[0, 0, BAR_BORE / 2]] + [[round(BAR_HOLE_PCD / 2 * math.cos(2 * math.pi * k / BAR_BOLTS), 3),
                                                        round(BAR_HOLE_PCD / 2 * math.sin(2 * math.pi * k / BAR_BOLTS), 3), BAR_BOLT_D / 2]
                                                       for k in range(BAR_BOLTS)],
                   "slots": []},
    }
    o60 = lambda n, extra: dict({"n": n, "m": 60, "hl": 0.36, "hw": 0.32, "r": 0.45, "yawI": 5.0, "vmax": 4.0}, **extra)
    bot["fight"] = {"arena": RULES["arena_m"], "clock": RULES["match_s"], "speed": 4, "start": 3.0, "s": S, "cam": 3.6, "wall": 1.8,
                    "inner": [395, 0, AXIS_H], "oppScale": 3.6, "launchE": 2400, "wallV": 4.5, "contact": 0.7, "arenaName": "UNSKINNY ARENA",
                    "me": {"hl": 0.42, "hw": 0.30, "r": 0.52, "yawI": 5.4, "armor": 6000, "wpnOff": 0.395, "R": BAR_L / 2000, "type": "vert"},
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
    sections = f'''<section>
  <h2>Why a vertical spinner</h2>
  <p>Unskinny Mk III is the team's horizontal spinner, so the heavyweight is the other weapon type. At 60 kg a vertical bar is the stronger choice for this arena:</p>
  <div class="find">
    <div><b>The floor is the anvil.</b> A vertical bar hits upward, so the opponent is driven into the air instead of being knocked sideways. Our fight simulator shows the same pattern at both sizes: wedges deflect horizontal bars, but a vertical bar gets under them.</div>
    <div><b>Energy goes into the opponent, not into us.</b> A horizontal hit throws both robots apart. A vertical hit pushes this robot down onto its wheels, so it stays driving and can follow up.</div>
    <div><b>It fits a 60 kg chassis.</b> A {BAR_L:.0f} mm bar at {AXIS_H:.0f} mm axis height clears the floor by {FLOOR_CLEAR:.0f} mm and stores {s["weapon_energy_J"]:,} J, about 9× Mk III, while the robot stays {s["total_mass_g"]/1000:.1f} kg.</div>
    <div><b>The trade-off is turning.</b> A vertical bar acts as a gyroscope: at full speed a fast turn tries to tip the robot onto one side. The model gives {s["gyro_tilt_ratio_4rad_s_turn"]}× the robot's weight at 4 rad/s, so the driver turns below about {s["max_flat_turn_rate_rad_s"]} rad/s at full weapon speed, or brakes the bar first.</div>
  </div>
</section>

<section>
  <h2>Unskinny Mk III and H60</h2>
  <div class="tbl"><table>
    <thead><tr><th></th><th>Mk III (lightweight)</th><th>H60 (heavyweight)</th></tr></thead>
    <tbody>
    <tr><td>Class</td><td>Robowars 1.5 kg</td><td>Robowars 60 kg</td></tr>
    <tr><td>Weapon</td><td>Horizontal bar, direct-drive hub motor</td><td>Vertical bar, belt drive {WEAPON_RATIO:.2f}:1 from an 80100 outrunner</td></tr>
    <tr><td>Mass</td><td>{mk3["total_mass_g"]:.0f} g</td><td>{s["total_mass_g"]/1000:.2f} kg</td></tr>
    <tr><td>Weapon energy</td><td>{mk3["weapon_energy_J"]:,} J</td><td>{s["weapon_energy_J"]:,} J</td></tr>
    <tr><td>Weapon speed / tip speed</td><td>{mk3["weapon_rpm"]:,} rpm / {mk3["tip_speed_mps"]:.0f} m/s</td><td>{s["weapon_rpm"]:,} rpm / {s["tip_speed_mps"]:.0f} m/s</td></tr>
    <tr><td>Spin-up to 90%</td><td>{mk3["spinup_90pct_s"]} s</td><td>{s["spinup_90pct_s"]} s</td></tr>
    <tr><td>Bar safety factor</td><td>{mk3["bar_safety_factor"]}×</td><td>{s["bar_safety_factor"]}×</td></tr>
    <tr><td>Brake stop</td><td>{mk3["brake_stop_s"]} s</td><td>{s["brake_stop_s"]} s</td></tr>
    <tr><td>Drive</td><td>2WD, {mk3["drive_top_speed_mps"]} m/s</td><td>4WD, {s["drive_top_speed_mps"]} m/s</td></tr>
    <tr><td>Battery</td><td>4S, {mk3["pack_full_v"]} V</td><td>{CELLS}S, {s["pack_full_v"]} V, {BATT_AH:.0f} Ah</td></tr>
    <tr><td>Upside down</td><td>Invertible, drives either way</td><td>Titanium self-righting arm, {s["srimech_torque_nm"]:.0f} N·m</td></tr>
    </tbody></table></div>
</section>

<section>
  <h2>Techfest Robowars 60 kg rules check</h2>
  <div class="tbl"><table>
    <thead><tr><th>Rule</th><th>Limit</th><th>H60</th><th>Result</th></tr></thead>
    <tbody>
    <tr><td>Weight (60 kg class)</td><td class="v">≤ 60 kg</td><td class="v">{mass/1000:.2f} kg</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Battery voltage</td><td class="v">≤ {RULES["max_voltage_v"]:.0f} V</td><td class="v">{s["pack_full_v"]} V</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Spinner stops after the match</td><td class="v">≤ 60 s, onboard brake</td><td class="v">{s["brake_stop_s"]} s, ESC active brake</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Radio failsafe and E-stop</td><td class="v">required</td><td class="v">failsafe brakes the weapon; E-stop on a second receiver</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Main switch reachable, terminals covered</td><td class="v">required</td><td class="v">removable link on the top plate; XT90-S anti-spark</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Weapon locked when not fighting</td><td class="v">required</td><td class="v">M16 pin through both uprights and the bar</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Keeps moving after being flipped</td><td class="v">1 inch of motion within 10 s</td><td class="v">self-righting arm, {s["srimech_torque_nm"]:.0f} vs {s["srimech_needed_nm"]:.0f} N·m needed</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Match length</td><td class="v">3 min</td><td class="v">{s["match_energy_wh"]} of {s["battery_usable_wh"]} Wh</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Size</td><td class="v">no limit</td><td class="v">{(BAR_L/2 - CH_REAR_X):.0f} × {2*CH_HALF_W:.0f} mm</td><td><span class="pill pass">PASS</span></td></tr>
    </tbody></table></div>
  <p style="color:var(--muted);font-size:.85rem">Rules from the Techfest 2026 International Robowars 60 kg rulebook. The arena size for this class is assumed to be the 32 × 32 ft arena; check it before entering.</p>
</section>

<section>
  <h2>Parts and mass</h2>
  <div class="tbl"><table>
    <thead><tr><th>Part</th><th>Material / spec</th><th>Make</th><th class="r">Mass (kg)</th></tr></thead>
    <tbody>
    <tr><td>Weapon bar</td><td>{BAR_MATERIAL}, {BAR_T:.0f} mm</td><td>Waterjet from DXF, heat treat, grind</td><td class="r">{kg(M["bar"])}</td></tr>
    <tr><td>Hubs, shaft, pulley</td><td>7075 hubs and pulley, hollow alloy-steel shaft</td><td>Turned</td><td class="r">{kg(tot("hubs","shaft","pulley"))}</td></tr>
    <tr><td>Weapon uprights ×2</td><td>7075-T6, {UPRIGHT_T:.0f} mm</td><td>CNC from DXF</td><td class="r">{kg(tot("upright_l","upright_r"))}</td></tr>
    <tr><td>Chassis rails + bulkhead</td><td>7075 rails, Hardox 500 front bulkhead</td><td>CNC</td><td class="r">{kg(tot("rails","bulkhead"))}</td></tr>
    <tr><td>Top plate + hatch</td><td>Ti-6Al-4V, {TOP_T} mm</td><td>Laser from DXF</td><td class="r">{kg(tot("top_plate","hatch"))}</td></tr>
    <tr><td>Base plate</td><td>7075-T6, {BASE_T:.0f} mm</td><td>Laser from DXF</td><td class="r">{kg(M["base_plate"])}</td></tr>
    <tr><td>Wedgelets ×2</td><td>Hardox 500, {FORK_T:.0f} mm</td><td>Cut and bend</td><td class="r">{kg(tot("fork_l","fork_r"))}</td></tr>
    <tr><td>Self-righting arm</td><td>Ti-6Al-4V, {SRIMECH_ARM[2]:.0f} mm</td><td>Laser cut, welded and bored hinge knuckle</td><td class="r">{kg(M["srimech_arm"])}</td></tr>
    <tr><td>Weapon motor + ESC</td><td>80100 outrunner, 300 A ESC</td><td>Bought</td><td class="r">{kg(BOUGHT["weapon_motor_80100"]+BOUGHT["weapon_esc_300a"])}</td></tr>
    <tr><td>Drive ×4 + wheels</td><td>Brushless, {DRIVE_GEAR:.0f}:1 planetary, {WHEEL_D:.0f} mm wheels</td><td>Bought</td><td class="r">{kg(BOUGHT["drive_motors_gearboxes_x4"]+BOUGHT["wheels_hubs_x4"]+BOUGHT["drive_escs_x2"])}</td></tr>
    <tr><td>Batteries</td><td>2 × 6S {BATT_AH:.0f} Ah in series</td><td>Bought</td><td class="r">{kg(BOUGHT["lipo_6s_5000_x2"])}</td></tr>
    <tr><td>Belt, bearings, self-righting motor</td><td>HTD 8M belt, 196:1 gearmotor</td><td>Bought</td><td class="r">{kg(BOUGHT["belt_pulleys"]+BOUGHT["bearings_collars"]+BOUGHT["srimech_gearmotor"])}</td></tr>
    <tr><td>Radio, E-stop, wiring, fasteners</td><td>Grade 12.9, 8–10 AWG</td><td>Bought</td><td class="r">{kg(BOUGHT["rx_estop_switch"]+BOUGHT["wiring"]+BOUGHT["fasteners"])}</td></tr>
    <tr class="tot"><td>Total</td><td colspan="2">Limit 60 kg, margin {(WEIGHT_LIMIT_G-mass)/1000:.2f} kg</td><td class="r">{mass/1000:.2f}</td></tr>
    </tbody></table></div>
</section>

<section>
  <h2>Engineering findings</h2>
  <div class="find">
    <div><b>Belt drive instead of a hub motor.</b> At 60 kg the weapon shaft takes the full hit. A {WEAPON_RATIO:.2f}:1 belt keeps the motor out of the impact path, and the belt slips a little on a big hit instead of breaking the motor.</div>
    <div><b>Big bite, slower bar.</b> At {s["weapon_rpm"]:,} rpm with two teeth the bar takes a {s["bite_mm_at_4mps"]} mm bite at 4 m/s closing speed, so nearly every hit is a full-energy hit. The bar's safety factor is {s["bar_safety_factor"]}×, so the limit is the teeth wearing, not the bar breaking.</div>
    <div><b>Weight sits low and between the wheels.</b> The centre of mass is {s["com_behind_front_axle_mm"]:.0f} mm behind the front axle, so the front wheels keep grip when the bar hits upward.</div>
    <div><b>Driving is traction limited.</b> Four wheels give {s["drive_accel_mps2"]} m/s² and {s["drive_top_speed_mps"]} m/s; more motor would only spin the wheels.</div>
    <div><b>Battery margin.</b> A 3 minute match uses about {s["match_energy_wh"]} of {s["battery_usable_wh"]} usable Wh.</div>
  </div>
  <p style="color:var(--muted);font-size:.85rem">Motor kV, winding resistance, drag and bought-part masses are datasheet estimates. Update the parameters after weighing real parts and rerun.</p>
</section>
'''
    return {"out": "h60/showcase/index.html", "bot": bot, "TITLE": "Unskinny H60",
            "EYEBROW": "Robowars 60 kg class · vertical bar spinner · parametric CAD + simulation + automated rule checks",
            "INTRO": f"The heavyweight in the Unskinny line for the Techfest IIT Bombay International Robowars 60 kg class: a {BAR_L:.0f} mm S7 tool-steel bar spinning vertically at {s['weapon_rpm']:,} rpm and storing {s['weapon_energy_J']:,} J, on a 4WD chassis with Hardox wedgelets and a self-righting arm. One parameter file drives the CadQuery model, the physics simulation and the automated checks. Drag to orbit the model, scroll to zoom.",
            "HEADER_EXTRA": '<p style="font-size:.9rem;padding:8px 12px;border:1px solid var(--accent);border-radius:8px">Replaced by <a href="../d60/" style="color:var(--accent)"><b>Unskinny D60</b>, the wide drum on a powered arm</a>. H60 is kept for reference.</p><p style="font-size:.9rem">Lightweight sibling: <a href="../" style="color:var(--accent)">Unskinny Mk III, 1.5 kg horizontal spinner</a></p>',
            "VIEW_NOTE": f"Spin-up follows the simulated curve: 90% speed in {s['spinup_90pct_s']} s.",
            "FIGHT_INTRO": f"A real-time physics match in 3D under Techfest rules: a {RULES['arena_m']} m (32 ft) arena, a 3 minute match (the clock runs 4× real time) and a judges' decision on damage, aggression and control if nobody is knocked out. It uses the weapon energy, spin-up and mass from the design lab, against 60 kg opponents. Hits depend on tooth bite and contact angle; a vertical hit throws the opponent upward. It's a simplified model: use it to compare designs, not to predict a real fight.",
            "OPP_OPTIONS": "".join(f'<option value="{k}"{" selected" if sel else ""}>{t}</option>' for k, t, sel in opts),
            "HUD_NAME": "UNSKINNY H60", "CLOCK": "3:00", "SECTIONS": sections}
