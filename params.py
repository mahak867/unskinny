"""Single source of truth for Unskinny Mk III dimensions and component data (SI units unless noted).
Mk III targets the Techfest IIT Bombay International Robowars 1.5 kg class (see RULES)."""
# Geometry (mm). Origin = weapon axis, bar plane at z=0, +x = front.
BAR_L, BAR_W, BAR_T = 245.0, 40.0, 5.5   # S7 tool steel, 54-56 HRC
BAR_HOLE_PCD, BAR_BOLT_D, BAR_BORE = 30.0, 5.3, 8.0
PLATE_T = 1.2            # grade 5 titanium
PLATE_GAP = 40.0            # inner distance between plates
PLATE_FRONT_X, PLATE_REAR_X, PLATE_HALF_W = 30.0, -230.0, 82.0
TONGUE_HALF_W = 26.0      # narrow plate section that carries the hub motor
POD_FRONT_X = -128.0        # frame starts behind the bar sweep (r=122.5 + 3 mm clearance)
HUB_D, HUB_H = 36.0, PLATE_GAP
WHEEL_D, WHEEL_W, WHEEL_X = 62.0, 18.0, -195.0
DRIVE_D, DRIVE_L = 24.0, 55.0
BATT = (36.0, 74.0, 28.0)   # 4S 850 mAh pack, mounted sideways (x, y, z)
BATT_X = -150.0
ESC_BAYS = [(-150.0, 60.0), (-150.0, -60.0)]  # 30 x 28 mm bays
FORK_T = 1.5
FORK_W = 34.0
FORK_Y = (40.0, -40.0)    # twin wedgelets: an opponent can't slip between them and the bar

# Densities (g/cm^3)
RHO = {"steel": 7.83, "ti": 4.43, "tpu": 1.21, "al7075": 2.81}
FRAME_INFILL = 0.45         # effective density fraction of printed TPU

# Bought-in component masses (g) - manufacturer/typical values, verify on arrival
BOUGHT = {"hub_motor_2820": 210, "drive_motors_x2": 120, "wheels_hubs_x2": 70,
          "lipo_4s_850": 100, "weapon_esc": 38, "drive_esc": 15, "rx_switch": 15,
          "wiring": 42, "fasteners": 30}
WEIGHT_LIMIT_G = 1500        # Techfest Robowars 1.5 kg class

# Electrical / motor models (assumptions - verify against datasheets)
CELLS, V_CELL = 4, 3.7
WEAPON_KV, WEAPON_R_OHM, WEAPON_I_LIMIT = 900.0, 0.035, 100.0   # 2820-class hub, 100 A AM32 ESC
HUB_BELL_INERTIA = 0.36e-4  # kg m^2, rotating bell of 2820 hub (estimate)
WEAPON_BRAKE_I = 35.0       # A, ESC active-brake current (failsafe and kill switch both brake)
DRIVE_KV, DRIVE_GEAR, DRIVE_R_OHM, DRIVE_I_LIMIT = 2100.0, 22.0, 0.12, 30.0
BATT_WH = CELLS * V_CELL * 0.85

# Materials
BAR_MATERIAL = "S7 tool steel, 54-56 HRC"
BAR_YIELD_MPA = 1550.0
AR500_YIELD_MPA = 1250.0    # Mk II bar, kept for comparison

# Event rules this design is checked against (Techfest 2026 International Robowars rulebook).
# The 1.5 kg rule PDF could not be read, so the voltage cap is assumed equal to the 8 kg class (36 V).
RULES = {"event": "Techfest IIT Bombay International Robowars", "class": "1.5 kg",
         "weight_limit_g": WEIGHT_LIMIT_G, "max_voltage_v": 36.0, "voltage_cap_assumed": True,
         "spin_down_max_s": 60.0, "match_s": 180.0, "count_out_s": 10.0, "pin_max_s": 20.0,
         "arena_m": 3.66, "judging": ("aggression", "control", "damage")}
SAFETY = {"failsafe": "weapon brakes to stop, drive stops", "kill": "radio kill switch on its own channel",
          "main_switch": "screw link reachable through the top plate", "terminals": "XT30 in heat-shrink, no bare metal",
          "weapon_lock": "M5 pin through the top plate into the bar bore"}
