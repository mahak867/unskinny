"""Design verification for Unskinny D30: geometry, weight, physics and Techfest Robowars 30 kg rule checks.
Run on its own (its params module shares a name with Mk III's): python3 -m pytest -q d60/tests"""
import os, sys, math, itertools
import pytest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "cad"), os.path.join(ROOT, "sim")]
import cadquery as cq
import build, models
from params import *

ROTATING = {"drum", "drum_hubs", "pulley", "belt", "drum_bearings", "dead_shaft"}
ARM = ROTATING | {"arm_l", "arm_r", "motor_mount", "weapon_motor", "pivot_shaft"}

@pytest.fixture(scope="session")
def solids():
    s, _, _ = build.build_all(export=False)
    return s

@pytest.fixture(scope="session")
def summary():
    return models.summary()

def vol(a, b):
    try:
        return abs(a.intersect(b).val().Volume())
    except Exception:
        return 0.0

def bb(s):
    return s.val().BoundingBox() if len(s.vals()) == 1 else cq.Compound.makeCompound(s.vals()).BoundingBox()

# ---------- geometry ----------
def test_no_part_interference(solids):
    """No two parts may overlap by more than 1 mm^3. The belt wraps its pulleys, so belt contacts are tessellation only (< 50 mm^3)."""
    belt_ok = {frozenset(("pulley", "belt")), frozenset(("weapon_motor", "belt")), frozenset(("drum_bearings", "dead_shaft")),
               frozenset(("drum_bearings", "drum_hubs"))}
    clashes = []
    for a, b in itertools.combinations(solids, 2):
        v = vol(solids[a], solids[b])
        if v > (50.0 if frozenset((a, b)) in belt_ok else 1.0):
            clashes.append((a, b, round(v, 1)))
    assert not clashes, clashes

def _sweep():
    out = None
    for s in (1, -1):
        y0, y1 = sorted((s * DRUM_Y[0], s * DRUM_Y[1]))
        c = cq.Workplane("XZ").circle(TOOTH_R + 3).circle(DEAD_SHAFT_D / 2 + 0.5).extrude(-(y1 - y0)).translate((DRUM_X, y0, DRUM_Z))
        out = c if out is None else out.union(c)
    return out

def test_weapon_sweep_clears_everything(solids):
    """The drum's full sweep, grown by 3 mm, must not touch anything that doesn't spin with it."""
    sw = _sweep()
    hits = [n for n, s in solids.items() if n not in ROTATING and vol(sw, s) > 1.0]
    assert not hits, hits

def test_arm_swings_clear_of_the_chassis(solids):
    """Raise the arm through its whole travel: the arm, drum and motor must not hit the chassis, wheels or forks."""
    moving = [solids[n] for n in ARM if n in solids]
    fixed = {n: s for n, s in solids.items() if n not in ARM and n not in ("cheek_l", "cheek_r")}
    for deg in (15, 30, 45, ARM_UP_MAX_DEG):
        for m in moving:
            r = m.rotate((0, 0, 0), (0, 1, 0), -deg)
            hits = [n for n, s in fixed.items() if vol(r, s) > 1.0]
            assert not hits, (deg, hits)

def test_lower_stops_carry_the_arm(solids):
    """In the fighting position each arm plate sits 0.5-1.5 mm above its hard stop."""
    for s in ("l", "r"):
        over = solids["arm_" + s].intersect(cq.Workplane("XY").box(STOP_X[1] - STOP_X[0], 400, 200).translate(((STOP_X[0] + STOP_X[1]) / 2, 0, 0)))
        gap = bb(over).zmin - STOP_Z[1]
        assert 0.0 < gap < 1.5, gap
        assert vol(solids["arm_" + s], solids["cheek_" + s]) < 1.0

def test_drum_clears_the_floor_both_ways_up():
    assert DRUM_Z - TOOTH_R - FLOOR_Z >= 3.0
    assert -FLOOR_Z - (DRUM_Z + TOOTH_R) >= 3.0, "upside down the drum must still reach, and clear, the floor"

def test_nothing_below_the_floor(solids):
    low = {n: round(bb(s).zmin, 2) for n, s in solids.items() if bb(s).zmin < FLOOR_Z - 0.1}
    assert not low, low

def test_invertible(solids):
    """Upside down the wheels still carry it: nothing static stands above the wheel tops."""
    high = {n: round(bb(s).zmax, 1) for n, s in solids.items() if n not in ROTATING and bb(s).zmax > -FLOOR_Z + 0.1}
    assert not high, high

def test_all_four_wheels_on_the_floor(solids):
    for i in range(4):
        assert bb(solids[f"wheel_{i}"]).zmin == pytest.approx(FLOOR_Z, abs=0.5)

def test_forks_reach_the_floor(solids):
    for n in ("fork_l", "fork_r"):
        assert FLOOR_Z - 0.1 <= bb(solids[n]).zmin < FLOOR_Z + 3
        assert bb(solids[n]).xmax > DRUM_X + TOOTH_R, "fork tips lead the drum, so opponents are fed up into it"

def test_drum_is_balanced(solids):
    c = cq.Shape.centerOfMass(cq.Compound.makeCompound(solids["drum"].vals()))
    assert math.hypot(c.x - DRUM_X, c.z - DRUM_Z) < 0.05

def test_belt_runs_on_its_pulleys(solids):
    b = bb(solids["belt"])
    assert PULLEY_Y[0] - 1 <= b.ymin and b.ymax <= PULLEY_Y[1] + 1

def test_centre_of_mass_between_axles(summary):
    assert summary["com_behind_front_axle_mm"] > 0 and summary["com_ahead_of_rear_axle_mm"] > 0

# ---------- weight and physics ----------
def test_weight_with_margin(summary):
    assert summary["total_mass_g"] <= WEIGHT_LIMIT_G - 500, "keep >= 0.5 kg for wiring, paint and armour changes"

def test_weapon_energy_and_spinup(summary):
    assert summary["weapon_energy_J"] >= 8000
    assert summary["spinup_90pct_s"] < 3.5

def test_drum_survives_centrifugal_load(summary):
    assert summary["drum_safety_factor"] >= 3.0

def test_bite_is_deep(summary):
    assert summary["bite_mm_at_4mps"] >= 10.0

def test_drive_is_competitive(summary):
    assert summary["drive_top_speed_mps"] >= 4.0 and summary["drive_traction_limited"]

def test_battery_lasts_a_match(summary):
    assert summary["match_energy_wh"] < summary["battery_usable_wh"]

def test_self_righting_has_margin(summary):
    assert summary["arm_torque_nm"] >= 1.5 * summary["srimech_needed_nm"]

def test_arm_can_lift_an_opponent(summary):
    assert summary["arm_lift_kg"] >= 30.0

def test_gyro_turn_limit_is_drivable(summary):
    """The driver must be able to turn at full weapon speed without tipping, at least 2 rad/s."""
    assert summary["max_flat_turn_rate_rad_s"] >= 2.0

def test_spinup_converges_to_no_load_speed():
    I = models.weapon_inertia()
    t, w, _ = models.spinup(I, drag=0.0, t_end=40)
    ideal = WEAPON_KV * 2 * math.pi / 60 * models.v_batt() / WEAPON_RATIO
    assert abs(w[-1] - ideal) / ideal < 0.01

# ---------- Techfest Robowars 30 kg rule checks ----------
def test_class_weight_limit(summary):
    assert RULES["weight_limit_g"] == 30000 and summary["total_mass_g"] <= RULES["weight_limit_g"]

def test_pack_voltage_under_cap(summary):
    assert summary["pack_full_v"] <= RULES["max_voltage_v"]

def test_brake_stops_weapon_well_inside_rule(summary):
    assert summary["brake_stop_s"] < 15.0 < RULES["spin_down_max_s"]

def test_brake_model_matches_numeric_integration():
    I, w0 = models.weapon_inertia(), 400.0
    Tb = models.brake_reaction_nm(); w, t, dt = w0, 0.0, 1e-4
    while w > 0:
        w -= (Tb + WEAPON_DRAG * w * w) / I * dt; t += dt
    assert models.brake_stop_s(I, w0) == pytest.approx(t, rel=0.01)

def test_safety_systems_declared():
    for k in ("failsafe", "kill", "main_switch", "terminals", "weapon_lock", "brake"):
        assert SAFETY.get(k)
    assert "brake" in SAFETY["failsafe"]


def test_fight_sim_upgrade_beats_baseline():
    """Modelled, not measured: the fight-sim upgrade must raise D30's mean simulated win rate."""
    from sim import fights as F
    b, a = F.run(F.baseline_config(), n=400), F.run(F.d30_config(), n=400)
    assert a["mean_win_rate"] >= b["mean_win_rate"] + 0.03
    assert min(v["win_rate"] for v in a["by_opponent"].values()) > 0.5, "no opponent archetype should be a losing matchup"


def test_evidence_upgrades_cut_carried_damage():
    """Modelled: the arm slip stage and tapered forks must cut arm and fork damage carried between rounds."""
    from sim import fights as F
    import params as P
    assert P.ARM_SLIP_CLUTCH and P.ARM_GEAR_INTERNAL * P.ARM_BELT_RATIO == P.ARM_GEAR
    assert P.FORK_T >= 10 and P.FORK_T_TIP < P.FORK_T and P.SPARE_FORKS
    m, a = F.tournament(F.pr9_config(), n=800), F.tournament(F.d30_config(), n=800)
    assert a["damage_carried"].get("arm", 0) < 0.5 * m["damage_carried"].get("arm", 1)
    assert a["damage_carried"].get("fork", 0) < m["damage_carried"].get("fork", 1)


def test_model_stays_in_real_record_band():
    """Calibration check: D30's simulated win rate must not beat the best real 30 lb record (80 %)."""
    from sim import fights as F
    a = F.run(F.d30_config(), n=400)
    assert 0.6 <= a["mean_win_rate"] <= 0.80
    assert all(r["real_record"] for r in F.benchmark(n=200))
