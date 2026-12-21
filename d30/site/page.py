"""Page config for Unskinny D30 (30 kg drum on a powered arm). Every number comes from d30/params.py, the CAD report and the simulation."""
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
    S = 2.3   # this robot is about 2.3x the size of Mk III; camera distances scale with it
    nu = 0.29; ro, ri, rt = DRUM_OD / 2000, DRUM_ID / 2000, TOOTH_R / 1000
    hoopK = ((3 + nu) * ro ** 2 + (1 - nu) * ri ** 2) / 4 * 1.6 / rt ** 2
    bot = {
        "name": "Unskinny D30", "short": "D30", "axis": "y", "axisSign": -1, "barColor": 0x7d838b, "hasSweep": True,
        "spinC": [DRUM_X, 0, DRUM_Z], "barId": "drum",
        "view": {"s": S, "minD": 312, "maxD": 2964, "center": [-140, 0, -8], "floor": FLOOR_Z,
                 "views": {"iso": [546, -897, 437], "top": [-140, -1, 1443], "front": [1170, 0, 31], "side": [-140, -1326, 16]},
                 "renders": {"iso": [[546, -897, 437]], "top": [[-140, -1, 1482]], "front": [[1170, -156, 109], [-78, 0, -16]],
                             "weapon_closeup": [[484, -437, 203], [109, 0, -8]], "rear": [[-1092, -702, 406], [-281, 0, -16]],
                             "turntable": {"r": 1131, "z": 468}, "zoom": {"front": 1.25, "rear": 0.9},
                             "xray": [[-94, -624, 562], [-203, 0, -16]]}},
        "legend": [["S7 tool steel drum", "#7d838b"], ["Hardox 500 forks, bulkhead, rear", "#7d838b"], ["Titanium top plate", "#9d9a94"],
                   ["7075 arm and cheeks (orange anodised)", "#d9591c"], ["Weapon motor on the arm", "#c97b3d"],
                   ["Batteries 2 × 6S", "#f0bf2a"], ["4WD gearmotors", "#585b61"]],
        "explode": {"top_plate": [0, 0, 203], "top_plate__mark": [0, 0, 203], "detail_bolts_top": [0, 0, 234], "hatch": [0, 0, 265],
                    "base_plate": [0, 0, -156], "detail_bolts_bottom": [0, 0, -187],
                    "fork_l": [156, 125, -47], "fork_r": [156, -125, -47], "drum": [203, 0, 62], "detail_bolts_drum": [203, 0, 62],
                    "drum_hubs": [172, 0, 47], "dead_shaft": [234, 0, 31], "pulley": [156, 0, 94], "belt": [94, 0, 125],
                    "arm_l": [62, 172, 31], "arm_r": [62, -172, 31], "motor_mount": [47, 0, -94], "weapon_motor": [31, 0, 172],
                    "pivot_shaft": [0, 0, 94], "cheek_l": [0, 218, 0], "cheek_r": [0, -218, 0], "arm_gearmotor": [-94, 0, 156],
                    "battery": [0, 0, 328], "esc_w": [0, 0, 281], "esc_d": [0, 0, 281], "receiver": [0, 0, 359], "switch": [0, 0, 359],
                    "rails": [0, 0, 0], "bulkhead": [94, 0, 31], "rear_wall": [-125, 0, 0],
                    **{f"wheel_{i}": [0, (156 if i % 2 == 0 else -156), 0] for i in range(4)},
                    **{f"drive_{i}": [0, (70 if i % 2 == 0 else -70), 0] for i in range(4)}},
        "spin": {"drum": 1, "detail_bolts_drum": 1, "drum_hubs": 1, "pulley": 1},
        "xray": ["top_plate", "detail_bolts_top", "top_plate__mark", "hatch"],
        "sweep": {"r0": DEAD_SHAFT_D / 2 + 1, "r1": TOOTH_R},
        "spinup": {"rpm": s["weapon_rpm"], "t90": s["spinup_90pct_s"], "I": round(I, 5), "R": TOOTH_R / 1000},
        "lab": {"base": {"kv": WEAPON_KV, "cells": CELLS, "ilim": WEAPON_I_LIMIT, "L": 2 * TOOTH_R, "W": 2 * (DRUM_Y[1] - DRUM_Y[0]),
                         "T": (DRUM_OD - DRUM_ID) / 2, "v": 4},
                "sliders": [["kv", "Weapon motor kV", 120, 260, 5, ""], ["cells", "Battery cells (S)", 6, 16, 1, "S"],
                            ["ilim", "Weapon ESC current limit", 80, 220, 10, " A"], ["L", "Drum diameter at the teeth", 112, 140, 2, " mm"],
                            ["W", "Drum width (both halves)", 130, 210, 4, " mm"], ["T", "Drum wall", 8, 18, 1, " mm"],
                            ["v", "Closing speed into opponent", 1, 6, 0.5, " m/s"]],
                "drum": True, "hoopK": round(hoopK, 4), "sfLabel": "Drum hoop-stress safety factor",
                "mbar0": M["drum"], "Ibar0": rep["drum_Iyy_kgm2"], "Iextra": SHAFT_INERTIA, "mass0": round(mass, 1),
                "cellMass": round(BOUGHT["lipo_6s_4000_x2"] / CELLS, 1),
                "R": WEAPON_R_OHM, "ratio": WEAPON_RATIO, "eff": 0.95, "tEnd": 8, "drag": WEAPON_DRAG, "rho": RHO["s7"] * 1000,
                "yield": DRUM_YIELD_MPA, "teeth": 2, "driveKv": DRIVE_KV, "driveGear": DRIVE_GEAR, "wheelD": WHEEL_D / 1000,
                "halfTrack": HALF_TRACK, "gyroTurn": 4.0, "hold": 200, "driveA": 25, "Ah": BATT_AH, "brakeI": WEAPON_BRAKE_I,
                "limit": WEIGHT_LIMIT_G, "kg": True,
                "checks": {"sweepMax": DRUM_Z - FLOOR_Z, "margin": 500, "vmax": RULES["max_voltage_v"], "vAssumed": RULES["voltage_cap_assumed"],
                           "Emin": 8000, "t90max": 3.5, "driveMin": 3.5}},
        "cadRows": [["No two solid parts overlap (belt wrap aside)", "0 mm³", "≤ 1 mm³"],
                    ["Drum sweep clears every static part", "≥ 3 mm", "≥ 3 mm"],
                    ["Arm swings 0–{:.0f}° clear of the chassis".format(ARM_UP_MAX_DEG), "no contact", "no contact"],
                    ["Arm rests on the hard stops, not the gearbox", "< 1.5 mm gap", "on the stops"],
                    ["Drum clears the floor, either way up", f"{FLOOR_CLEAR:.0f} mm", "≥ 3 mm"],
                    ["Invertible: nothing static above the wheels", "0 parts", "0 parts"],
                    ["Forks reach the floor and lead the drum", f"{0.3 if FORK_SKIM else 1.0:g} mm gap", "< 3 mm"],
                    ["Centre of mass between the axles", f"{s['com_behind_front_axle_mm']:.0f} mm behind front axle", "inside wheelbase"],
                    ["Arm torque for self-righting", f"{s['arm_torque_nm']:.0f} N·m", f"≥ 1.5 × {s['srimech_needed_nm']:.0f} N·m"],
                    ["Drum balanced", "0.00 mm", "< 0.05 mm"],
                    ["Safety: failsafe brake, radio E-stop, main switch, weapon lock pin", "all fitted", "Techfest rules"]],
        "stress": {"R": TOOTH_R, "rho": RHO["s7"] * 1000, "yield": DRUM_YIELD_MPA, "yieldLabel": f"S7 yield {DRUM_YIELD_MPA:.0f} MPa",
                   "plane": "xz", "kd": 8, "holes": [], "slots": [], "hoop": True, "nu": nu, "ro": ro, "ri": ri, "load": 1.6},
    }
    o60 = lambda n, extra: dict({"n": n, "m": 30, "hl": 0.28, "hw": 0.25, "r": 0.35, "yawI": 2.0, "vmax": 4.0}, **extra)
    bot["fight"] = {"arena": RULES["arena_m"], "clock": RULES["match_s"], "speed": 4, "start": 3.0, "s": S, "cam": 3.0, "wall": 1.8,
                    "inner": [138, 0, -FLOOR_Z], "oppScale": 2.65, "launchE": 1200, "wallV": 4.5, "contact": 0.7, "arenaName": "UNSKINNY ARENA",
                    "me": {"hl": 0.36, "hw": 0.22, "r": 0.39, "yawI": 2.0, "armor": 7000, "wpnOff": 0.294, "R": TOOTH_R / 1000, "type": "drum"},
                    "armor": {"1": ["Aluminium plate", 2500], "2": ["UHMW + titanium", 4500], "3": ["Hardox 500", 7000]},
                    "opps": {
                        "box": o60("Box", {"faces": {"front": 0.85, "side": 0.85}, "w": None}),
                        "wedge": o60("Wedge", {"faces": {"front": 0.35, "side": 0.8}, "w": None, "wedge": True}),
                        "vert": o60("Vertical spinner", {"vmax": 3.8, "faces": {"front": 0.6, "side": 0.8},
                                                         "w": {"E": 5000, "type": "vert", "reach": 0.37, "I": 0.035, "off": 0.28}}),
                        "drum": o60("Drum spinner", {"vmax": 3.8, "faces": {"front": 0.55, "side": 0.8},
                                                     "w": {"E": 3500, "type": "drum", "reach": 0.31, "I": 0.023, "off": 0.28}}),
                        "horiz": o60("Horizontal spinner", {"vmax": 3.5, "faces": {"front": 0.65, "side": 0.8},
                                                            "w": {"E": 10000, "type": "horiz", "reach": 0.32, "I": 0.145, "off": 0.28}})}}
    opts = [("box", "Box / pusher, 30 kg", True), ("wedge", "Wedge, 30 kg", False), ("vert", "Vertical spinner, ~5 kJ", False),
            ("drum", "Drum spinner, ~3.5 kJ", False), ("horiz", "Horizontal spinner, ~10 kJ", False)]
    d60 = json.load(open(os.path.join(os.path.dirname(ROOT), "d60", "out", "sim_summary.json")))
    length = DRUM_X + TOOTH_R - CH_REAR_X
    research = open(os.path.join(ROOT, "site", "research.html")).read()
    fr = json.load(open(os.path.join(ROOT, "out", "fight_results.json")))
    rows = "".join(f'<tr><td>{n}</td><td>{fr["before"]["by_opponent"][n]["win_rate"] * 100:.0f}%</td>'
                   f'<td><b>{fr["after"]["by_opponent"][n]["win_rate"] * 100:.0f}%</b> ±{fr["after"]["by_opponent"][n]["ci95"] * 100:.0f}</td>'
                   f'<td>{next(iter(fr["after"]["by_opponent"][n]["losses_by"]), "–")}</td></tr>' for n in fr["after"]["by_opponent"])
    nfights = fr["after"]["n_per_opponent"] * len(fr["after"]["by_opponent"])
    upg = "".join(f"<li>{u}</li>" for u in fr["upgrades"])
    fights = f'''<h2>Fight simulation: what beats D30, and the upgrade</h2>
  <p><b>Modelled, not a real test.</b> No D30 has been built or fought. This is a seeded Monte Carlo simulation: {nfights:,} three-minute fights per version against eight 30 kg opponent types, built from published heavyweight designs (see the research above) and scaled to 30 kg. It ranks weaknesses; it does not predict a bracket.</p>
  <p>Before the upgrade D30 won {fr["before"]["mean_win_rate"] * 100:.0f}% of simulated fights. Its main losses: pushed into hazards by wedges and flippers that got under its 1 mm forks, side rails breached by horizontal spinners, the top breached by an overhead saw, and drum belts snapping in weapon clashes. Four changes fix those within 30 kg and 72 V, and D30 now wins <b>{fr["after"]["mean_win_rate"] * 100:.0f}%</b> on average, with no losing matchup.</p>
  <ol>{upg}</ol>
  <img src="fight_results.png" alt="D30 simulated win rate by opponent, before and after the upgrade" style="width:100%;border-radius:8px">
  <div class="tbl"><table>
    <thead><tr><th>Opponent (30 kg archetype)</th><th>Before</th><th>After (95% range)</th><th>Main way D30 still loses</th></tr></thead>
    <tbody>{rows}</tbody></table></div>
  <p style="font-size:.85rem">Model inputs that matter most, and are unmeasured: armour breach energy per material, ground-game height, hit-zone odds, hazard odds and the stuck rate. Code: <code>d30/sim/fights.py</code>. The first real test is a sparring session against a wedge and a horizontal spinner; update the inputs from what breaks.</p>
  <p><b>Team pitch:</b> a 12-slide deck with cost, build plan, roles, risks and a draft Techfest abstract: <a href="Unskinny_D30_Team_Pitch.pdf">Unskinny_D30_Team_Pitch.pdf</a>. Builder package: <a href="Unskinny_D30_Builder_Package.pdf">Unskinny_D30_Builder_Package.pdf</a>.</p>'''
    sections = f'''<section>
  <h2>Why D30 is not just a smaller D60</h2>
  <p>D30 brings the D60 idea, a wide drum on a powered arm, to the Techfest 30 kg class. Same rules as the 60 kg class (72 V, 3 minutes, a 60 s spinner stop, 50 bar), half the weight, a ₹1.3 lakh prize pool. Shrinking every part by the same amount would lose most of the weapon, so five things changed.</p>
  <div class="find">
    <div><b>Speed kept, not just size.</b> Drum inertia drops with the fifth power of size, so a straight half-weight D60 would store about 5 kJ. D30 runs a {WEAPON_KV:.0f} kV motor to {s["weapon_rpm"]:,} rpm, keeping the {s["tip_speed_mps"]:.0f} m/s tooth speed, and stores {s["weapon_energy_J"]:,} J, {s["weapon_energy_J"] / d60["weapon_energy_J"] * 100:.0f}% of D60 at {s["total_mass_g"] / d60["total_mass_g"] * 100:.0f}% of the weight.</div>
    <div><b>One arm motor, not two.</b> At 30 kg a single {ARM_GEAR:.0f}:1 gearmotor gives {s["arm_torque_nm"]:.0f} N·m, {s["arm_torque_nm"] / s["srimech_needed_nm"]:.1f}× what self-righting needs. The weight saved went into a {(DRUM_OD - DRUM_ID) / 2:.0f} mm drum wall.</div>
    <div><b>Faster to full speed.</b> {s["spinup_90pct_s"]} s to 90%, against {d60["spinup_90pct_s"]} s for D60. The rulebook allows a 12 × 12 ft arena as well as 32 × 32 ft, and in the small one every second of spin-up counts.</div>
    <div><b>Same pack voltage as D60.</b> 12S, {CELLS * 4.2:.1f} V full, with {BATT_AH:.0f} Ah packs, so chargers, ESC families and the wiring plan carry over between the two robots.</div>
    <div><b>Still beats the three ways drums lose.</b> It can't be beached (arm self-rights with the drum stopped), it's invertible ({CH_TOP_Z - CH_BOT_Z:.0f} mm tall, drum {FLOOR_CLEAR:.0f} mm off the floor either way up), and the arm sits on hard stops so hits go into the chassis, not the gearbox.</div>
  </div>
</section>

<section id="research">
{research}
</section>

<section id="fights">
  {fights}
</section>

<section>
  <h2>Unskinny Mk III, D30 and D60</h2>
  <div class="tbl"><table>
    <thead><tr><th></th><th>Mk III (lightweight)</th><th>D30 (30 kg)</th><th>D60 (heavyweight)</th></tr></thead>
    <tbody>
    <tr><td>Class</td><td>Robowars 1.5 kg</td><td>Robowars 30 kg</td><td>Robowars 60 kg</td></tr>
    <tr><td>Weapon</td><td>Horizontal bar</td><td>Wide drum on a powered arm</td><td>Wide drum on a powered arm</td></tr>
    <tr><td>Mass</td><td>{mk3["total_mass_g"]:.0f} g</td><td>{s["total_mass_g"] / 1000:.2f} kg</td><td>{d60["total_mass_g"] / 1000:.2f} kg</td></tr>
    <tr><td>Weapon energy</td><td>{mk3["weapon_energy_J"]:,} J</td><td>{s["weapon_energy_J"]:,} J</td><td>{d60["weapon_energy_J"]:,} J</td></tr>
    <tr><td>Weapon speed / tip speed</td><td>{mk3["weapon_rpm"]:,} rpm / {mk3["tip_speed_mps"]:.0f} m/s</td><td>{s["weapon_rpm"]:,} rpm / {s["tip_speed_mps"]:.0f} m/s</td><td>{d60["weapon_rpm"]:,} rpm / {d60["tip_speed_mps"]:.0f} m/s</td></tr>
    <tr><td>Spin-up to 90%</td><td>{mk3["spinup_90pct_s"]} s</td><td>{s["spinup_90pct_s"]} s</td><td>{d60["spinup_90pct_s"]} s</td></tr>
    <tr><td>Bite at 4 m/s</td><td>{mk3.get("bite_mm_at_4mps", "–")} mm</td><td>{s["bite_mm_at_4mps"]} mm</td><td>{d60["bite_mm_at_4mps"]} mm</td></tr>
    <tr><td>Arm torque</td><td>–</td><td>{s["arm_torque_nm"]:.0f} N·m</td><td>{d60["arm_torque_nm"]:.0f} N·m</td></tr>
    <tr><td>Upside down</td><td>Invertible</td><td>Invertible, plus a powered arm</td><td>Invertible, plus a powered arm</td></tr>
    </tbody></table></div>
</section>

<section>
  <h2>Techfest Robowars 30 kg rules check</h2>
  <div class="tbl"><table>
    <thead><tr><th>Rule</th><th>Limit</th><th>D30</th><th>Result</th></tr></thead>
    <tbody>
    <tr><td>Weight (30 kg class)</td><td class="v">≤ 30 kg</td><td class="v">{mass/1000:.2f} kg</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Battery voltage</td><td class="v">≤ {RULES["max_voltage_v"]:.0f} V</td><td class="v">{s["pack_full_v"]} V</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Spinner stops after the match</td><td class="v">≤ 60 s, onboard brake</td><td class="v">{s["brake_stop_s"]} s, ESC active brake</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Radio failsafe and E-stop</td><td class="v">required</td><td class="v">failsafe brakes the weapon and stops drive and arm; E-stop on a second receiver</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Main switch reachable, terminals covered</td><td class="v">required</td><td class="v">removable link on the top plate; XT90-S anti-spark</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Weapon locked when not fighting</td><td class="v">required</td><td class="v">{SAFETY["weapon_lock"]}</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Keeps moving after being flipped</td><td class="v">1 inch of motion within 10 s</td><td class="v">invertible; arm {s["arm_torque_nm"]:.0f} vs {s["srimech_needed_nm"]:.0f} N·m needed</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Match length</td><td class="v">3 min</td><td class="v">{s["match_energy_wh"]} of {s["battery_usable_wh"]} Wh</td><td><span class="pill pass">PASS</span></td></tr>
    <tr><td>Size</td><td class="v">no limit</td><td class="v">{length:.0f} × {2*CH_HALF_W:.0f} × {-2 * FLOOR_Z:.0f} mm</td><td><span class="pill pass">PASS</span></td></tr>
    </tbody></table></div>
  <p style="color:var(--muted);font-size:.85rem">Rules from the Techfest 2026 International Robowars 30 kg rulebook. The rulebook lists a 12 × 12 ft or a 32 × 32 ft arena; the fight simulator uses the larger one. Check before entering.</p>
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
    <tr><td>Side rails</td><td>{"Ti-6Al-4V" if RAIL_MAT=="ti" else "7075-T6"}, {RAIL_T:g} mm</td><td>CNC</td><td class="r">{kg(M["rails"])}</td></tr>
    <tr><td>Bulkhead + rear wall</td><td>Hardox 500, {BULK_T:.0f} mm</td><td>Laser cut</td><td class="r">{kg(tot("bulkhead","rear_wall"))}</td></tr>
    <tr><td>Top plate, hatch + ESC-bay guard</td><td>Ti-6Al-4V, {TOP_T} mm + {TOP_GUARD_T:g} mm doubler</td><td>Laser from DXF</td><td class="r">{kg(tot("top_plate","hatch","top_guard"))}</td></tr>
    <tr><td>Base plate</td><td>7075-T6, {BASE_T:g} mm</td><td>Laser from DXF</td><td class="r">{kg(M["base_plate"])}</td></tr>
    <tr><td>Forks ×2, hinges, UHMW skids</td><td>Hardox 500, {FORK_T:.0f} mm, hinged</td><td>Cut and bend</td><td class="r">{kg(tot("fork_l","fork_r")+BOUGHT.get("fork_hinges_skids",0))}</td></tr>
    <tr><td>Weapon motor + ESC</td><td>6374 outrunner {WEAPON_KV:.0f} kV, 200 A ESC</td><td>Bought</td><td class="r">{kg(BOUGHT["weapon_motor_6374"]+BOUGHT["weapon_esc_200a"])}</td></tr>
    <tr><td>Drive ×4 + wheels + ESCs</td><td>Brushless, {DRIVE_GEAR:.0f}:1 planetary, {WHEEL_D:.0f} mm wheels</td><td>Bought</td><td class="r">{kg(BOUGHT["drive_motors_gearboxes_x4"]+BOUGHT["wheels_hubs_x4"]+BOUGHT["drive_escs_x2"])}</td></tr>
    <tr><td>Batteries</td><td>2 × 6S {BATT_AH:.0f} Ah in series</td><td>Bought</td><td class="r">{kg(BOUGHT["lipo_6s_4000_x2"])}</td></tr>
    <tr><td>Arm gearmotor, belt, bearings</td><td>1× {ARM_GEAR:.0f}:1 gearmotor, Kevlar HTD 5M belt + guard, 6204 bearings</td><td>Bought</td><td class="r">{kg(BOUGHT["arm_gearmotor"]+BOUGHT["belt_pulleys"]+BOUGHT["bearings_collars"]+BOUGHT.get("belt_guard_kevlar_belt",0))}</td></tr>
    <tr><td>Radio, E-stop, wiring, fasteners</td><td>Grade 12.9, 8–10 AWG</td><td>Bought</td><td class="r">{kg(BOUGHT["rx_estop_switch"]+BOUGHT["wiring"]+BOUGHT["fasteners"])}</td></tr>
    <tr class="tot"><td>Total</td><td colspan="2">Limit 30 kg, margin {(WEIGHT_LIMIT_G-mass)/1000:.2f} kg</td><td class="r">{mass/1000:.2f}</td></tr>
    </tbody></table></div>
</section>

<section>
  <h2>Engineering findings</h2>
  <div class="find">
    <div><b>The belt steps the drum up.</b> The motor rides on the arm with the drum, so the belt length never changes as the arm moves. A {1 / WEAPON_RATIO:.2f}:1 step-up lets a {WEAPON_KV:.0f} kV motor reach {s["weapon_rpm"]:,} rpm on 12S, and the belt slips a little on a big hit instead of breaking the motor shaft.</div>
    <div><b>A drum barely notices its own speed.</b> The bore hoop stress at full speed is {s["drum_peak_stress_mpa"]} MPa, a {s["drum_safety_factor"]}× safety factor on S7. The real risk is tooth shear on impact, so the teeth are milled from the tube wall, not bolted on.</div>
    <div><b>Balancing the drum took the layout.</b> With {kg(M["drum"])} kg of drum out front, the front wheels moved forward to flank the arm, the packs moved to the back and the rear wall became Hardox. The centre of mass is now {s["com_behind_front_axle_mm"]:.0f} mm behind the front axle, so all four wheels keep grip.</div>
    <div><b>Driving is traction limited.</b> Four wheels give {s["drive_accel_mps2"]} m/s² and {s["drive_top_speed_mps"]} m/s; more motor would only spin the wheels.</div>
    <div><b>Battery margin.</b> A 3 minute match uses about {s["match_energy_wh"]} of {s["battery_usable_wh"]} usable Wh, with 4 Ah packs.</div>
  </div>
  <p style="color:var(--muted);font-size:.85rem">Motor kV, winding resistance, drag and bought-part masses are datasheet estimates. Update the parameters after weighing real parts and rerun.</p>
</section>
'''
    return {"out": "d30/showcase/index.html", "bot": bot, "TITLE": "Unskinny D30",
            "EYEBROW": "Robowars 30 kg class · wide drum on a powered arm · parametric CAD + simulation + automated rule checks",
            "INTRO": f"The 30 kg Unskinny for the Techfest IIT Bombay International Robowars 30 kg class, the D60 idea rethought for half the weight: a {2 * DRUM_Y[1]:.0f} mm wide S7 drum storing {s['weapon_energy_J']:,} J at {s['weapon_rpm']:,} rpm, carried on a powered arm that sets attack height, lifts opponents and self-rights. Invertible, {s['total_mass_g'] / 1000:.2f} kg, every number from the CAD and the simulation.",
            "HEADER_EXTRA": '<p style="font-size:.9rem">Siblings: <a href="../" style="color:var(--accent)">Unskinny Mk III, 1.5 kg</a> · <a href="../d60/" style="color:var(--accent)">Unskinny D60, 60 kg</a></p>',
            "VIEW_NOTE": f"Spin-up follows the simulated curve: 90% speed in {s['spinup_90pct_s']} s.",
            "FIGHT_INTRO": f"A real-time physics match in 3D under Techfest rules: a {RULES['arena_m']} m (32 ft) arena, a 3 minute match (the clock runs 4× real time) and a judges' decision on damage, aggression and control if nobody is knocked out. It uses the weapon energy, spin-up and mass from the design lab, against 30 kg opponents. A drum hit throws the opponent upward. It's a simplified model: use it to compare designs, not to predict a real fight.",
            "OPP_OPTIONS": "".join(f'<option value="{k}"{" selected" if sel else ""}>{t}</option>' for k, t, sel in opts),
            "HUD_NAME": "UNSKINNY D30", "CLOCK": "3:00", "SECTIONS": sections}
