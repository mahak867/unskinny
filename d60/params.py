"""Single source of truth for Unskinny D60, the 60 kg drum-on-arm (replaces H60).
A wide, Minotaur-style S7 drum carried on a powered arm: the arm sets attack height, holds the drum
down on hard stops for hits, and flips the robot back over. Targets the Techfest IIT Bombay Robowars 60 kg class.
Geometry in mm. Origin = arm pivot, +x = front, +y = left, z = up. The robot is invertible: wheels stand proud of both faces."""
import math

# ---------------- weapon: wide drum ----------------
ARM_L = 200.0                                # pivot to drum axis
DRUM_X, DRUM_Z = ARM_L, 0.0                  # fighting position: arm level, on the lower hard stops
DRUM_OD, DRUM_ID = 140.0, 108.0              # S7 tube, 54-56 HRC
DRUM_Y = (14.0, 130.0)                       # each half spans |y| 14..130 (232 mm of drum, split by the pulley)
TOOTH_R = 86.0                               # tooth tip radius
TEETH_PER_HALF, TOOTH_ARC, TOOTH_W = 2, 34.0, 96.0   # two block teeth per half, 180 deg apart; halves clocked 90 deg
DRUM_HUB_OD, DRUM_HUB_ID, DRUM_HUB_T = 108.0, 62.0, 12.0   # 7075 hubs pressed in each tube end, 6206 bearings
DEAD_SHAFT_D, DEAD_SHAFT_BORE = 30.0, 14.0   # 4140 dead shaft, clamped in both arm plates
PULLEY_Y = (-12.0, 12.0)
PULLEY_W_D, PULLEY_M_D = 64.0, 85.0          # HTD 8M 25T on the drum, 33T on the motor (pitch diameters)
WEAPON_RATIO = PULLEY_W_D / PULLEY_M_D       # motor turns per weapon turn (0.75: belt steps the drum up)
FLOOR_CLEAR = 4.0
FLOOR_Z = DRUM_Z - TOOTH_R - FLOOR_CLEAR     # -90

# ---------------- arm ----------------
ARM_T, ARM_Y0 = 20.0, 133.0                  # 7075 arm plates at |y| 133..153
ARM_R_PIVOT, ARM_R_DRUM = 28.0, 35.0
PIVOT_D, PIVOT_BORE, PIVOT_Y = 30.0, 16.0, 176.0   # 4140 pivot shaft through arms and cheeks
CHEEK_T, CHEEK_Y0, CHEEK_X = 20.0, 156.0, (-22.0, 35.0)
STOP_X, STOP_Z = (30.0, 60.0), (-60.0, -30.5)  # lower hard stops under each arm plate: hits go into the chassis, not the gearbox
WMOTOR_X, WMOTOR_Z, WMOTOR_D, WMOTOR_L = 65.0, 0.0, 80.0, 100.0   # 80100 outrunner on the arm, axis along y
WMOTOR_Y0 = 15.0
MOUNT_X, MOUNT_Z = (20.0, 108.0), (-56.0, -50.0)    # motor cradle plate between the arm plates
ARM_UP_MAX_DEG = 60.0                        # arm travel above level: attack height, lifting, un-beaching
ARM_GEAR_X, ARM_GEAR_HALF_L = -75.0, 80.0                          # arm gearmotor in the chassis nose, drives the pivot by spur gears

# ---------------- chassis ----------------
CH_FRONT_X, CH_REAR_X, CH_HALF_W = -22.0, -640.0, 280.0
CH_BOT_Z, CH_TOP_Z = -75.0, 75.0             # 15 mm clearance either way up
BASE_T, TOP_T, RAIL_T, REAR_T, BULK_T = 4.0, 2.5, 8.0, 8.0, 8.0     # bulkhead and rear wall are Hardox 500
WHEEL_D, WHEEL_W = 180.0, 50.0
WHEEL_X = (-70.0, -520.0)                    # front wheels stand proud of the nose, flanking the arm: keeps the CoM inside the wheelbase
WHEEL_Y = CH_HALF_W - RAIL_T - 6.0 - WHEEL_W / 2
AXLE_Z = 0.0
DRIVE_D, DRIVE_L = 63.0, 128.0
BATT = (50.0, 160.0, 45.0)                   # one 6S 6000 mAh pack; two in series = 12S
BATT_X = (-555.0, -605.0)                    # packs at the back to balance the drum
ESC_W = (-300.0, 150.0)
ESC_D = ((-300.0, -150.0), (-470.0, 0.0))
RX_XY = (-230.0, 0.0)
HATCH_X = (-628.0, -508.0)
FORK_T, FORK_W, FORK_Y, FORK_TIP_X = 10.0, 30.0, (195.0, -195.0), 300.0  # Hardox forks between cheek and wheel, swappable for a wedge plate

# ---------------- materials ----------------
RHO = {"steel": 7.85, "s7": 7.83, "hardox": 7.85, "al7075": 2.81, "ti": 4.43}   # g/cm^3
DRUM_MATERIAL = "S7 tool steel, 54-56 HRC"
DRUM_YIELD_MPA, HARDOX_YIELD_MPA = 1550.0, 1400.0

BOUGHT = {"weapon_motor_80100": 2050, "weapon_esc_300a": 420, "drive_motors_gearboxes_x4": 4 * 1150,
          "wheels_hubs_x4": 4 * 480, "drive_escs_x2": 2 * 180, "lipo_6s_6000_x2": 2 * 900, "belt_pulleys": 400,
          "bearings_collars": 640, "arm_gearmotors_x2": 2 * 1150, "rx_estop_switch": 320, "wiring": 1100, "fasteners": 1500}

WEIGHT_LIMIT_G = 60000.0
CELLS, V_CELL, BATT_AH = 12, 3.7, 6.0
BATT_WH = CELLS * V_CELL * BATT_AH

WEAPON_KV, WEAPON_R_OHM, WEAPON_I_LIMIT = 150.0, 0.012, 260.0
WEAPON_BRAKE_I = 90.0
WEAPON_DRAG = 6.0e-6                         # aero + bearing drag torque = drag * w^2 (N m); a drum has far less windage than a bar
SHAFT_INERTIA = 0.0008                       # motor bell + small pulley referred to the drum (kg m^2)

DRIVE_MOTORS, DRIVE_KV, DRIVE_GEAR, DRIVE_R_OHM, DRIVE_I_LIMIT = 4, 170.0, 10.0, 0.03, 60.0
HALF_TRACK = WHEEL_Y / 1000

# arm: two brushless gearmotors (one each side of the pivot gear), two-stage planetary
ARM_KV, ARM_I, ARM_GEAR, ARM_EFF, ARM_MOTORS = 270.0, 45.0, 196.0, 0.7, 2

RULES = {"event": "Techfest IIT Bombay International Robowars", "class": "60 kg",
         "weight_limit_g": WEIGHT_LIMIT_G, "max_voltage_v": 72.0, "voltage_cap_assumed": False,
         "spin_down_max_s": 60.0, "match_s": 180.0, "count_out_s": 10.0, "pin_max_s": 20.0,
         "arena_m": 9.75, "size_limit": None, "judging": ("aggression", "control", "damage")}
SAFETY = {"failsafe": "weapon brakes to stop, drive and arm stop", "kill": "radio E-stop on its own channel, second receiver",
          "main_switch": "removable link on the top plate, reachable with the weapon locked", "terminals": "XT90-S anti-spark, covered",
          "weapon_lock": "M12 pin through both arm plates and a drum hub", "brake": "ESC active brake, applied by the failsafe and the E-stop"}
