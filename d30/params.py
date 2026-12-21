"""Single source of truth for Unskinny D30, the 30 kg drum-on-arm (the D60 concept rethought for the 30 kg class).
A wide, Minotaur-style S7 drum carried on a powered arm: the arm sets attack height, holds the drum
down on hard stops for hits, and flips the robot back over. Targets the Techfest IIT Bombay Robowars 30 kg class.
Geometry in mm. Origin = arm pivot, +x = front, +y = left, z = up. The robot is invertible: wheels stand proud of both faces."""
import math

# ---------------- weapon: wide drum ----------------
ARM_L = 156.0                                # pivot to drum axis
DRUM_X, DRUM_Z = ARM_L, 0.0                  # fighting position: arm level, on the lower hard stops
DRUM_OD, DRUM_ID = 110.0, 80.0              # S7 tube, 54-56 HRC
DRUM_Y = (11.0, 101.0)                       # each half spans |y| 11..101 (180 mm of drum, split by the pulley)
TOOTH_R = 67.0                               # tooth tip radius
TEETH_PER_HALF, TOOTH_ARC, TOOTH_W = 2, 27.0, 75.0   # two block teeth per half, 180 deg apart; halves clocked 90 deg
DRUM_HUB_OD, DRUM_HUB_ID, DRUM_HUB_T = 80.0, 47.0, 10.0    # 7075 hubs pressed in each tube end, 6204 bearings
BRG_W = 14.0                                 # 6204 width
DEAD_SHAFT_D, DEAD_SHAFT_BORE = 20.0, 10.0   # 4140 dead shaft, clamped in both arm plates
PULLEY_Y = (-10.0, 10.0)
PULLEY_W_D, PULLEY_M_D = 50.9, 66.8          # HTD 5M 32T on the drum, 42T on the motor (pitch diameters)
WEAPON_RATIO = PULLEY_W_D / PULLEY_M_D       # motor turns per weapon turn (0.75: belt steps the drum up)
FLOOR_CLEAR = 3.0
FLOOR_Z = DRUM_Z - TOOTH_R - FLOOR_CLEAR     # -70

# ---------------- arm ----------------
ARM_T, ARM_Y0 = 16.0, 104.0                  # 7075 arm plates at |y| 104..120
ARM_R_PIVOT, ARM_R_DRUM = 22.0, 27.0
PIVOT_D, PIVOT_BORE, PIVOT_Y = 24.0, 12.0, 137.0   # 4140 pivot shaft through arms and cheeks
CHEEK_T, CHEEK_Y0, CHEEK_X = 16.0, 122.0, (-17.0, 27.0)
STOP_X, STOP_Z = (23.0, 47.0), (-47.0, -23.8)  # lower hard stops under each arm plate: hits go into the chassis, not the gearbox
WMOTOR_X, WMOTOR_Z, WMOTOR_D, WMOTOR_L = 51.0, 0.0, 63.0, 74.0    # 6374 outrunner on the arm, axis along y
WMOTOR_Y0 = 12.0
MOUNT_X, MOUNT_Z = (16.0, 84.0), (-44.0, -39.0)    # motor cradle plate between the arm plates
ARM_UP_MAX_DEG = 60.0                        # arm travel above level: attack height, lifting, un-beaching
ARM_GEAR_X, ARM_GEAR_HALF_L = -58.0, 62.0                          # arm gearmotor in the chassis nose, drives the pivot by spur gears

# ---------------- chassis ----------------
CH_FRONT_X, CH_REAR_X, CH_HALF_W = -17.0, -500.0, 218.0
CH_BOT_Z, CH_TOP_Z = -58.0, 58.0             # 12 mm clearance either way up
BASE_T, TOP_T, RAIL_T, REAR_T, BULK_T = 3.5, 2.0, 4.5, 6.0, 6.0     # bulkhead and rear wall are Hardox 500
# fight-sim upgrade (sim/fights.py): Ti rails beat 6 mm 7075 for the same weight class of hit,
# hinged forks skim the floor, Ti guard over the ESC bay and hatch, guarded Kevlar-cord belt
RAIL_MAT = "ti"                              # Ti-6Al-4V side rails (were 6 mm 7075)
SPARE_FORKS = True                           # spare fork pair in the pit kit: 10-minute swap between rounds
FORK_SKIM = True                             # forks hinge on the bulkhead and rest on UHMW skids, tips 0.3 mm off the floor
TOP_GUARD_T = 1.0                            # extra Ti over the ESC bay and on the hatch
BELT_GUARD = True                            # 7075 belt guard + Kevlar-cord belt
WHEEL_D, WHEEL_W = 140.0, 40.0
WHEEL_X = (-55.0, -405.0)                    # front wheels stand proud of the nose, flanking the arm: keeps the CoM inside the wheelbase
WHEEL_Y = CH_HALF_W - RAIL_T - 5.0 - WHEEL_W / 2
AXLE_Z = 0.0
DRIVE_D, DRIVE_L = 50.0, 88.0
BATT = (38.0, 148.0, 42.0)                   # one 6S 4000 mAh pack; two in series = 12S
BATT_X = (-432.0, -471.0)                    # packs at the back to balance the drum
ESC_W = (-234.0, 117.0)
ESC_D = ((-234.0, -117.0), (-367.0, 0.0))
RX_XY = (-180.0, 0.0)
HATCH_X = (-490.0, -396.0)
FORK_T, FORK_W, FORK_Y, FORK_TIP_X = 10.0, 24.0, (152.0, -152.0), 234.0  # Hardox forks between cheek and wheel, swappable for a wedge plate
FORK_T_TIP = 6.0                             # forks taper 10 mm at the root (most bending) to 6 mm at the tip: 1.56x root strength of the old 8 mm fork for the same mass

# ---------------- materials ----------------
RHO = {"steel": 7.85, "s7": 7.83, "hardox": 7.85, "al7075": 2.81, "ti": 4.43}   # g/cm^3
DRUM_MATERIAL = "S7 tool steel, 54-56 HRC"
DRUM_YIELD_MPA, HARDOX_YIELD_MPA = 1550.0, 1400.0

BOUGHT = {"weapon_motor_6374": 860, "weapon_esc_200a": 200, "drive_motors_gearboxes_x4": 4 * 560,
          "wheels_hubs_x4": 4 * 260, "drive_escs_x2": 2 * 120, "lipo_6s_4000_x2": 2 * 600, "belt_pulleys": 220,
          "bearings_collars": 320, "fork_hinges_skids": 90, "belt_guard_kevlar_belt": 70, "arm_gearmotor": 760, "arm_belt_slip_stage": 140, "rx_estop_switch": 300, "wiring": 650, "fasteners": 800}

WEIGHT_LIMIT_G = 30000.0
CELLS, V_CELL, BATT_AH = 12, 3.7, 4.0
BATT_WH = CELLS * V_CELL * BATT_AH

WEAPON_KV, WEAPON_R_OHM, WEAPON_I_LIMIT = 190.0, 0.02, 160.0
WEAPON_BRAKE_I = 60.0
WEAPON_DRAG = 2.0e-6                         # aero + bearing drag torque = drag * w^2 (N m); a drum has far less windage than a bar
SHAFT_INERTIA = 0.0003                       # motor bell + small pulley referred to the drum (kg m^2)

DRIVE_MOTORS, DRIVE_KV, DRIVE_GEAR, DRIVE_R_OHM, DRIVE_I_LIMIT = 4, 205.0, 10.0, 0.04, 40.0
HALF_TRACK = WHEEL_Y / 1000

# arm: one brushless gearmotor driving the pivot gear, two-stage planetary
# Evidence pass: 25:1 gearmotor + external 4:1 poly-V belt stage set to slip (Ask Aaron lifter FAQ:
# an external 4:1 stage cuts the shock reaching the gearbox 4x, a slipping belt is the torque limiter;
# Colossal Avian (UIUC) broke its arm gearboxes without one). Total still 100:1.
ARM_SLIP_CLUTCH, ARM_GEAR_INTERNAL, ARM_BELT_RATIO = True, 25.0, 4.0
ARM_KV, ARM_I, ARM_GEAR, ARM_EFF, ARM_MOTORS = 270.0, 45.0, ARM_GEAR_INTERNAL * ARM_BELT_RATIO, 0.7 * 0.95, 1

RULES = {"event": "Techfest IIT Bombay International Robowars", "class": "30 kg",
         "weight_limit_g": WEIGHT_LIMIT_G, "max_voltage_v": 72.0, "voltage_cap_assumed": False,
         "spin_down_max_s": 60.0, "match_s": 180.0, "count_out_s": 10.0, "pin_max_s": 20.0,
         "arena_m": 9.75, "size_limit": None, "judging": ("aggression", "control", "damage")}
SAFETY = {"failsafe": "weapon brakes to stop, drive and arm stop", "kill": "radio E-stop on its own channel, second receiver",
          "main_switch": "removable link on the top plate, reachable with the weapon locked", "terminals": "XT90-S anti-spark, covered",
          "weapon_lock": "M10 pin through both arm plates and a drum hub", "brake": "ESC active brake, applied by the failsafe and the E-stop"}
