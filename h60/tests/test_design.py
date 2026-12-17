"""Design verification for Unskinny H60: geometry, weight, physics and Techfest Robowars 60 kg rule checks.
Run on its own (its params module shares a name with Mk III's): python3 -m pytest -q h60/tests"""
import os, sys, math, itertools
import pytest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "cad"), os.path.join(ROOT, "sim")]
import cadquery as cq
import build, models
from params import *

ROTATING = {"bar", "hubs", "shaft", "pulley", "belt"}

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
    belt_ok = {frozenset(("pulley", "belt")), frozenset(("weapon_motor", "belt"))}
    clashes = []
    for a, b in itertools.combinations(solids, 2):
        v = vol(solids[a], solids[b])
        if v > (50.0 if frozenset((a, b)) in belt_ok else 1.0):
            clashes.append((a, b, round(v, 1)))
    assert not clashes, clashes

def test_weapon_sweep_clears_everything(solids):
    """The bar's full vertical sweep, grown by 3 mm, must not touch any part that doesn't spin with it."""
    sweep = (cq.Workplane("XZ").circle(BAR_L / 2 + 3).circle(HUB_D / 2 + 0.5).extrude(BAR_T + 6)
             .translate((0, BAR_T / 2 + 3, 0)))
    hits = [n for n, s in solids.items() if n not in ROTATING and vol(sweep, s) > 1.0]
    assert not hits, hits

def test_weapon_clears_the_floor():
    assert AXIS_H - BAR_L / 2 >= 5.0

def test_nothing_below_the_floor(solids):
    low = {n: round(bb(s).zmin, 2) for n, s in solids.items() if bb(s).zmin < FLOOR_Z - 0.1}
    assert not low, low

def test_all_four_wheels_on_the_floor(solids):
    for i in range(4):
        assert bb(solids[f"wheel_{i}"]).zmin == pytest.approx(FLOOR_Z, abs=0.5)

def test_wedgelets_reach_the_floor(solids):
    for n in ("fork_l", "fork_r"):
        assert FLOOR_Z - 0.1 <= bb(solids[n]).zmin < FLOOR_Z + 3

def test_bar_is_balanced(solids):
    c = solids["bar"].val().Center()
    assert math.hypot(c.x, c.z) < 0.05

def test_belt_runs_on_its_pulleys(solids):
    b = bb(solids["belt"])
    assert PULLEY_Y[0] - 1 <= b.ymin and b.ymax <= PULLEY_Y[1] + 1

def test_centre_of_mass_between_axles(summary):
    assert summary["com_behind_front_axle_mm"] > 0 and summary["com_ahead_of_rear_axle_mm"] > 0

# ---------- weight and physics ----------
def test_weight_with_margin(summary):
    assert summary["total_mass_g"] <= WEIGHT_LIMIT_G - 1000, "keep >= 1 kg for wiring, paint and armour changes"

def test_weapon_energy_and_spinup(summary):
    assert summary["weapon_energy_J"] >= 10000
    assert summary["spinup_90pct_s"] < 4.0

def test_bar_survives_centrifugal_load(summary):
    assert summary["bar_safety_factor"] >= 3.0

def test_bite_is_deep(summary):
    assert summary["bite_mm_at_4mps"] >= 15.0

def test_drive_is_competitive(summary):
    assert summary["drive_top_speed_mps"] >= 4.0 and summary["drive_traction_limited"]

def test_battery_lasts_a_match(summary):
    assert summary["match_energy_wh"] < summary["battery_usable_wh"]

def test_self_righting_has_margin(summary):
    assert summary["srimech_torque_nm"] >= 1.5 * summary["srimech_needed_nm"]

def test_gyro_turn_limit_is_drivable(summary):
    """The driver must be able to turn at full weapon speed without tipping, at least 2 rad/s."""
    assert summary["max_flat_turn_rate_rad_s"] >= 2.0

def test_spinup_converges_to_no_load_speed():
    I = models.weapon_inertia()
    t, w, _ = models.spinup(I, drag=0.0, t_end=40)
    ideal = WEAPON_KV * 2 * math.pi / 60 * models.v_batt() / WEAPON_RATIO
    assert abs(w[-1] - ideal) / ideal < 0.01

# ---------- Techfest Robowars 60 kg rule checks ----------
def test_class_weight_limit(summary):
    assert RULES["weight_limit_g"] == 60000 and summary["total_mass_g"] <= RULES["weight_limit_g"]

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
