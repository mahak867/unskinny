"""Physics models for Unskinny D60 (60 kg drum on a powered arm). All functions are pure so they can be unit tested."""
import json, math, os, sys
import numpy as np
from scipy.integrate import solve_ivp
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from params import *

G = 9.81

def cad_report():
    return json.load(open(os.path.join(ROOT, "out", "cad_report.json")))

def total_mass_g(rep=None):
    rep = rep or cad_report()
    return sum(rep["masses_g"].values()) + sum(BOUGHT.values())

def weapon_inertia(rep=None):
    rep = rep or cad_report()
    return rep["drum_Iyy_kgm2"] + SHAFT_INERTIA

def v_batt(sag=0.9):
    return CELLS * V_CELL * sag

def spinup(I, kv=WEAPON_KV, R=WEAPON_R_OHM, i_lim=WEAPON_I_LIMIT, V=None, drag=WEAPON_DRAG, ratio=WEAPON_RATIO, eff=0.95, t_end=8.0):
    """Brushless weapon through a belt (ratio = motor turns per weapon turn), ESC current limit, aero drag drag*w^2.
    w is the weapon speed; the motor turns at ratio*w."""
    V = V or v_batt()
    kv_rad = kv * 2 * math.pi / 60
    def f(t, y):
        w = y[0]
        i = min(i_lim, max(0.0, (V - w * ratio / kv_rad) / R))
        return [(i / kv_rad * ratio * eff - drag * w * w) / I, i * V]
    sol = solve_ivp(f, (0, t_end), [0.0, 0.0], max_step=0.005)
    return sol.t, sol.y[0], sol.y[1]

def time_to_fraction(t, w, frac=0.9):
    return float(t[np.argmax(w >= frac * w[-1])])

def kinetic_energy(I, w):
    return 0.5 * I * w ** 2

def drum_hoop_stress_mpa(w, tooth_load=1.6, nu=0.29):
    """Peak hoop stress at the bore of a free spinning thick ring, raised for the mass of the teeth."""
    ro, ri = DRUM_OD / 2000, DRUM_ID / 2000
    return RHO["s7"] * 1000 * w ** 2 / 4 * ((3 + nu) * ro ** 2 + (1 - nu) * ri ** 2) * tooth_load / 1e6

def brake_stop_s(I, w0, i_brake=WEAPON_BRAKE_I, kv=WEAPON_KV, drag=WEAPON_DRAG, ratio=WEAPON_RATIO, eff=0.95):
    """Closed form of I dw/dt = -(T_b + drag w^2) with T_b the ESC brake torque at the weapon."""
    Tb = i_brake / (kv * 2 * math.pi / 60) * ratio * eff
    return I / math.sqrt(Tb * drag) * math.atan(w0 * math.sqrt(drag / Tb))

def brake_reaction_nm(i_brake=WEAPON_BRAKE_I, kv=WEAPON_KV, ratio=WEAPON_RATIO, eff=0.95):
    return i_brake / (kv * 2 * math.pi / 60) * ratio * eff

def bite_mm(w, closing_speed=4.0, teeth=2):
    return closing_speed / (teeth * w / (2 * math.pi)) * 1000

def drive_top_speed(eff=0.8):
    return DRIVE_KV * v_batt() * eff / DRIVE_GEAR * math.pi * WHEEL_D / 1000 / 60

def drive_accel(mass_kg, mu=0.9, eff=0.8):
    kt = 60 / (2 * math.pi * DRIVE_KV)
    f_motor = DRIVE_MOTORS * kt * DRIVE_I_LIMIT * DRIVE_GEAR * eff / (WHEEL_D / 2000)
    f = min(f_motor, mu * mass_kg * G)
    return f / mass_kg, f_motor, mu * mass_kg * G

def drive_sim(mass_kg, t_end=2.5):
    vmax = drive_top_speed(); a0, _, _ = drive_accel(mass_kg)
    t = np.linspace(0, t_end, 300)
    v = np.minimum(vmax, vmax * (1 - np.exp(-a0 * t / vmax)))
    return t, v, np.cumsum(v) * (t[1] - t[0])

def gyro_tilt_ratio(I, w, turn_rate=4.0, mass_kg=58.0, half_track=HALF_TRACK):
    """Gyroscopic roll torque in a turn (I w Omega) over the gravity torque that keeps the robot flat."""
    return (I * w * turn_rate) / (mass_kg * G * half_track)

def max_turn_rate(I, w, mass_kg, half_track=HALF_TRACK):
    """Fastest turn (rad/s) at full weapon speed before one side lifts."""
    return mass_kg * G * half_track / (I * w)

def match_energy_wh(I, w_full, spinups=8, weapon_eff=0.6, drive_avg_a=40.0, weapon_hold_w=350.0, t=180.0):
    weapon = spinups * kinetic_energy(I, w_full) / weapon_eff + weapon_hold_w * t
    drive = drive_avg_a * v_batt() * t
    return (weapon + drive) / 3600

def arm_torque_nm():
    """Stall-limited torque of both arm gearmotors at the pivot."""
    return ARM_MOTORS * 60 / (2 * math.pi * ARM_KV) * ARM_I * ARM_GEAR * ARM_EFF

def arm_reach_m():
    return (ARM_L + TOOTH_R) / 1000

def srimech_needed_nm(mass_kg, com_x, rear_x=CH_REAR_X):
    """Worst case: stuck on its back or side, tipping about the rear corner. The arm, level, pushes the floor
    with its drum: tip force x (tip to rear corner) must beat weight x (CoM to rear corner)."""
    tip = ARM_L + TOOTH_R
    force = mass_kg * G * (com_x - rear_x) / (tip - rear_x)
    return force * tip / 1000

def arm_lift_kg():
    """Mass the arm can lift at the drum teeth (an opponent caught on the drum)."""
    return arm_torque_nm() / arm_reach_m() / G

def summary():
    rep = cad_report(); I = weapon_inertia(rep); m = total_mass_g(rep)
    t, w, e = spinup(I); wf = w[-1]
    a, fmot, ftrac = drive_accel(m / 1000)
    com = rep["com_mm"]
    return {
        "total_mass_g": round(m, 1), "weight_margin_g": round(WEIGHT_LIMIT_G - m, 1),
        "weapon_inertia_kgm2": round(I, 5),
        "weapon_rpm": round(wf * 60 / (2 * math.pi)),
        "spinup_90pct_s": round(time_to_fraction(t, w), 2),
        "weapon_energy_J": round(kinetic_energy(I, wf)),
        "tip_speed_mps": round(wf * TOOTH_R / 1000, 1),
        "drum_peak_stress_mpa": round(drum_hoop_stress_mpa(wf), 1),
        "drum_safety_factor": round(DRUM_YIELD_MPA / drum_hoop_stress_mpa(wf), 1),
        "brake_stop_s": round(brake_stop_s(I, wf), 1),
        "pack_full_v": round(CELLS * 4.2, 1),
        "bite_mm_at_4mps": round(bite_mm(wf), 1),
        "drive_top_speed_mps": round(drive_top_speed(), 2),
        "drive_accel_mps2": round(a, 1), "drive_traction_limited": fmot > ftrac,
        "gyro_tilt_ratio_4rad_s_turn": round(gyro_tilt_ratio(I, wf, mass_kg=m / 1000), 2),
        "max_flat_turn_rate_rad_s": round(max_turn_rate(I, wf, m / 1000), 2),
        "match_energy_wh": round(match_energy_wh(I, wf), 1),
        "battery_usable_wh": round(BATT_WH * 0.8, 1),
        "com_mm": com, "com_ahead_of_rear_axle_mm": round(com[0] - WHEEL_X[1], 1),
        "com_behind_front_axle_mm": round(WHEEL_X[0] - com[0], 1),
        "arm_torque_nm": round(arm_torque_nm(), 1), "srimech_needed_nm": round(srimech_needed_nm(m / 1000, com[0]), 1),
        "arm_lift_kg": round(arm_lift_kg(), 1), "drum_width_mm": 2 * DRUM_Y[1], "floor_clear_mm": FLOOR_CLEAR,
    }

if __name__ == "__main__":
    print(json.dumps(summary(), indent=2))
