"""Single source of truth for Unskinny H60, the 60 kg vertical bar spinner.
Targets the Techfest IIT Bombay International Robowars 60 kg class (see RULES).
Geometry in mm. Origin = weapon axis (it runs along y), +x = front, +y = left, z = up."""
import math

# ---------------- weapon ----------------
BAR_L, BAR_W, BAR_T = 500.0, 80.0, 25.0     # S7 tool steel bar, spins in the XZ plane
BAR_BORE, BAR_HOLE_PCD, BAR_BOLT_D, BAR_BOLTS = 40.0, 72.0, 10.5, 6   # 6x M10 grade 12.9 to the hubs
TOOTH_CHAMFER = (70.0, 34.0)                # trailing-corner relief (along x, along z): lighter, keeps the tips
FLOOR_CLEAR = 6.0                           # bar tip to floor at the bottom of its swing
AXIS_H = BAR_L / 2 + FLOOR_CLEAR            # weapon axis height above the floor
FLOOR_Z = -AXIS_H
SHAFT_D, SHAFT_BORE, SHAFT_Y = 40.0, 20.0, (-82.0, 100.0)  # 4140 hollow live shaft
HUB_D, HUB_T = 92.0, 16.0                   # 7075 clamp hubs either side of the bar
UPRIGHT_T, UPRIGHT_Y0 = 25.0, 34.0          # 7075-T6 weapon uprights, inner face at |y| = 34
UPRIGHT_BOSS_R, UPRIGHT_BACK_X = 62.0, -470.0
BEARING_OD = 68.0                           # 6008-2RS, 40 mm bore
PULLEY_Y = (63.0, 93.0)                     # weapon pulley outboard of the left upright
PULLEY_W_D, PULLEY_M_D = 86.6, 66.2         # HTD 8M 34T and 26T pitch diameters
WEAPON_RATIO = 34 / 26                      # motor turns per weapon turn

# ---------------- chassis ----------------
CH_FRONT_X, CH_REAR_X, CH_HALF_W = -262.0, -830.0, 300.0
CH_BOT_Z = FLOOR_Z + 14.0                   # 14 mm ground clearance
CH_TOP_Z = -72.0
BASE_T, TOP_T, RAIL_T, REAR_T, BULK_T = 4.0, 2.5, 8.0, 10.0, 8.0
WHEEL_D, WHEEL_W = 150.0, 50.0
WHEEL_X = (-352.0, -738.0)
WHEEL_Y = CH_HALF_W - RAIL_T - 6.0 - WHEEL_W / 2
AXLE_Z = FLOOR_Z + WHEEL_D / 2
DRIVE_D, DRIVE_L = 63.0, 128.0              # 6374-class brushless + planetary, along y, inboard of each wheel
WMOTOR_D, WMOTOR_L = 80.0, 100.0            # 80100-class outrunner
WMOTOR_X, WMOTOR_Z = -560.0, -152.0
BATT = (50.0, 160.0, 45.0)                  # one 6S 5000 mAh pack (x, y, z); two in series = 12S
BATT_X = (-705.0, -760.0)
ESC_W = (-600.0, -150.0)                    # weapon ESC bay (x, y)
ESC_D = ((-600.0, 190.0), (-470.0, -180.0)) # dual drive ESCs
FORK_T, FORK_W, FORK_Y = 8.0, 80.0, (205.0, -205.0)   # Hardox 500 wedgelets
FORK_TIP_X = 40.0
SRIMECH_ARM = (380.0, 150.0, 5.0)           # Ti-6Al-4V self-righting arm (length, width, thickness)
SRIMECH_PIVOT_X = -800.0
HATCH_X = (-795.0, -665.0)                  # battery hatch, under the self-righting arm
RX_XY = (-560.0, 0.0)                       # receivers, E-stop relay

# ---------------- materials ----------------
RHO = {"steel": 7.85, "s7": 7.83, "hardox": 7.85, "al7075": 2.81, "ti": 4.43}   # g/cm^3
BAR_MATERIAL = "S7 tool steel, 54-56 HRC"
BAR_YIELD_MPA, HARDOX_YIELD_MPA = 1550.0, 1400.0

# bought parts (g), with placement in the CAD for the centre of mass
BOUGHT = {"weapon_motor_80100": 2050, "weapon_esc_300a": 420, "drive_motors_gearboxes_x4": 4 * 1150,
          "wheels_hubs_x4": 4 * 430, "drive_escs_x2": 2 * 180, "lipo_6s_5000_x2": 2 * 760, "belt_pulleys": 520,
          "bearings_collars": 640, "srimech_gearmotor": 1150, "rx_estop_switch": 320, "wiring": 1100, "fasteners": 1500}

WEIGHT_LIMIT_G = 60000.0
CELLS, V_CELL, BATT_AH = 12, 3.7, 5.0
BATT_WH = CELLS * V_CELL * BATT_AH

# weapon drive: 80100 outrunner through an HTD 8M belt
WEAPON_KV, WEAPON_R_OHM, WEAPON_I_LIMIT = 130.0, 0.012, 230.0
WEAPON_BRAKE_I = 90.0
WEAPON_DRAG = 3.5e-5                         # aero + bearing drag torque = drag * w^2 (N m)
SHAFT_INERTIA = 0.0035                       # shaft, hubs, pulley, motor bell referred to the weapon (kg m^2)

# drive: four brushless gearmotors, skid steer
DRIVE_MOTORS, DRIVE_KV, DRIVE_GEAR, DRIVE_R_OHM, DRIVE_I_LIMIT = 4, 170.0, 9.0, 0.03, 60.0
HALF_TRACK = WHEEL_Y / 1000

# self-righting arm: brushless gearmotor, two-stage planetary
SRIMECH_KV, SRIMECH_I, SRIMECH_GEAR, SRIMECH_EFF = 270.0, 45.0, 196.0, 0.7

RULES = {"event": "Techfest IIT Bombay International Robowars", "class": "60 kg",
         "weight_limit_g": WEIGHT_LIMIT_G, "max_voltage_v": 72.0, "voltage_cap_assumed": False,
         "spin_down_max_s": 60.0, "match_s": 180.0, "count_out_s": 10.0, "pin_max_s": 20.0,
         "arena_m": 9.75, "size_limit": None, "judging": ("aggression", "control", "damage")}
SAFETY = {"failsafe": "weapon brakes to stop, drive stops", "kill": "radio E-stop on its own channel, second receiver",
          "main_switch": "removable link on the top plate, reachable with the weapon locked", "terminals": "XT90-S anti-spark, covered",
          "weapon_lock": "M16 pin through both uprights and the bar", "brake": "ESC active brake, applied by the failsafe and the E-stop"}
