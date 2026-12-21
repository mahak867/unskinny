"""Monte Carlo fight simulator for D30 against 30 kg opponent archetypes.

MODELLED, NOT MEASURED. Every number here is a model input or a model output.
Opponents are archetypes built from published heavyweight designs (weapon type,
layout, typical weaknesses) scaled to 30 kg by stored-energy-per-kg, not copies
of any real robot's specs. No physical robot has fought.

Model, per match (180 s, Techfest 30 kg rules: 20 s pin limit, 10 s immobile = KO):
  * Engagements arrive every 5-12 s. Each one, a contest decides who lands first:
    ground game (fork/wedge height), drive speed, weapon reach, spin state.
  * A landed hit delivers a fraction (30-70 %) of the attacker's stored weapon
    energy at that moment (spin-up curve after each spin-down) to one armour zone,
    chosen by the attacker's weapon geometry.
  * Zone breach energy = k(material) * t_mm^1.6. A breached zone exposes parts:
    each later hit there can kill drive, weapon or power (battery fire = KO).
  * Weapon-on-weapon clashes: both lose spin; a belt drive can slip or snap
    (probability rises with the other weapon's energy, lower with a guard).
  * Vertical weapons and flippers can turn a bot over: an invertible bot keeps
    driving, a self-righting bot recovers, otherwise it is a KO.
  * Wedges/lifters/flippers that win the ground game can push into the wall
    (control points) and pin (limited to 20 s).
  * At 180 s, judges score damage (5), aggression (3) and control (3).
"""
import math, random, copy, json, os, sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

# Breach energy per material: J per mm^1.6 of plate. Ratios follow the usual
# ballistic ranking (Hardox/AR500 > Ti-6Al-4V > 7075 > UHMW); absolute values are
# calibrated so a 6 mm Hardox plate takes ~2-3 full hits from a 9 kJ weapon.
K_MAT = {"hardox": 1150.0, "ti": 900.0, "al7075": 330.0, "uhmw": 160.0, "steel": 700.0}

def breach_J(mat, t):
    return K_MAT[mat] * t ** 1.6


def d30_config(upgrade=None):
    """D30 as built, read from params.py and the physics summary."""
    import params as P
    from sim.models import summary
    s = summary()
    cfg = {
        "name": "D30", "mass": s["total_mass_g"] / 1000, "weapon": "drum_arm",
        "E": s["weapon_energy_J"], "spin_t90": s["spinup_90pct_s"], "speed": s["drive_top_speed_mps"],
        "accel": s["drive_accel_mps2"], "ground": 0.3 if getattr(P, "FORK_SKIM", False) else 1.0,   # fork tip height above the floor, mm
        "reach": 0.62, "gyro": s["gyro_tilt_ratio_4rad_s_turn"],
        "zones": {"front": ("hardox", P.BULK_T + 4), "side": (getattr(P, "RAIL_MAT", "al7075"), P.RAIL_T),
                  "top": ("ti", P.TOP_T), "bottom": ("al7075", P.BASE_T), "rear": ("hardox", P.REAR_T)},
        "side_strip": getattr(P, "SIDE_STRIP_T", 0.0),       # extra Hardox strike strip over the rail, mm
        "top_guard": getattr(P, "TOP_GUARD_T", 0.0),         # extra Ti over battery/ESC bay, mm
        "belt_guard": getattr(P, "BELT_GUARD", False),
        "drive": "belt", "invertible": True, "self_right": 0.96, "self_right_no_weapon": True,
        "push": 0.9, "pin_ability": 0.35,
        "fork_t": P.FORK_T, "arm_clutch": getattr(P, "ARM_SLIP_CLUTCH", False),
        "spare_forks": getattr(P, "SPARE_FORKS", False),
    }
    return cfg


def pr9_config():
    """D30 after the first fight-sim upgrade (PR 9), before the evidence pass:
    8 mm forks, arm gearbox driven directly with no slip stage."""
    c = d30_config()
    c.update(fork_t=8.0, arm_clutch=False, spare_forks=False, mass=29.467)
    return c


def baseline_config():
    """D30 as merged before the fight-sim upgrade (PR 8): 6 mm 7075 rails, fixed forks
    1 mm off the floor, no top guard, unguarded belt, 28.76 kg."""
    c = d30_config()
    c.update(name="D30", mass=28.761, ground=1.0, side_strip=0.0, top_guard=0.0, belt_guard=False,
             fork_t=8.0, arm_clutch=False, spare_forks=False)
    c["zones"] = dict(c["zones"]); c["zones"]["side"] = ("al7075", 6.0)
    return c


# ---- opponent archetypes, 30 kg ----
# E from J/kg of the heavyweight they are modelled on (Ask Aaron guide: 60 J/kg is the
# floor for a competitive spinner; class leaders run 300-600 J/kg). Spin-up, drive and
# armour are typical of the type. Weak points come from published fight losses.
OPPONENTS = [
    dict(name="Horizontal bar (Tombstone-type)", weapon="hbar", E=15000, spin_t90=4.5, speed=3.4, ground=6.0,
         reach=0.75, zones={"front": ("hardox", 10), "side": ("al7075", 8), "top": ("al7075", 4),
         "bottom": ("al7075", 4), "rear": ("al7075", 6)}, drive="direct", invertible=False, self_right=0.0,
         push=0.5, pin_ability=0.05, gyro=2.2, src="Tombstone listed as horizontal bar spinner [6]; energy density from [4]"),
    dict(name="Vertical drum (Minotaur-type)", weapon="drum", E=8000, spin_t90=3.0, speed=4.2, ground=4.0,
         reach=0.55, zones={"front": ("hardox", 8), "side": ("al7075", 6), "top": ("ti", 2.5),
         "bottom": ("al7075", 3), "rear": ("al7075", 6)}, drive="belt", invertible=True, self_right=0.6,
         push=0.8, pin_ability=0.2, gyro=1.6, src="Minotaur record and failures [2]"),
    dict(name="Vertical disc + wedge (Bite Force-type)", weapon="vdisc", E=10000, spin_t90=2.6, speed=4.6, ground=2.0,
         reach=0.55, zones={"front": ("hardox", 8), "side": ("ti", 6), "top": ("ti", 3),
         "bottom": ("al7075", 4), "rear": ("ti", 6)}, drive="belt", invertible=False, self_right=0.8,
         push=1.0, pin_ability=0.3, gyro=1.4, src="Bite Force vertical spinner redesign (2018) [7]"),
    dict(name="Pneumatic flipper (Bronco-type)", weapon="flipper", E=1800, spin_t90=0.0, speed=4.4, ground=0.8,
         reach=0.45, zones={"front": ("hardox", 10), "side": ("hardox", 5), "top": ("al7075", 5),
         "bottom": ("hardox", 4), "rear": ("al7075", 6)}, drive="direct", invertible=False, self_right=0.95,
         push=1.1, pin_ability=0.5, gyro=0.0, src="flipper archetype (Bombshell flipped Minotaur [2]); no specs opened"),
    dict(name="Lifter / control wedge", weapon="lifter", E=0, spin_t90=0.0, speed=5.6, ground=0.5,
         reach=0.4, zones={"front": ("hardox", 12), "side": ("hardox", 6), "top": ("ti", 4),
         "bottom": ("hardox", 4), "rear": ("hardox", 6)}, drive="direct", invertible=False, self_right=0.95,
         push=1.4, pin_ability=0.75, gyro=0.0, src="control-bot archetype"),
    dict(name="Hammer saw + wedge (SawBlaze-type)", weapon="hammersaw", E=2500, spin_t90=1.0, speed=4.4, ground=1.0,
         reach=0.5, zones={"front": ("hardox", 8), "side": ("ti", 5), "top": ("ti", 3),
         "bottom": ("al7075", 4), "rear": ("ti", 5)}, drive="direct", invertible=False, self_right=0.9,
         push=1.1, pin_ability=0.6, gyro=0.0, src="SawBlaze listed as overhead saw, hammer or cutting [9]; beat Minotaur [2]"),
    dict(name="Top rotor, Indian Techfest-type", weapon="toprotor", E=6000, spin_t90=5.0, speed=3.0, ground=8.0,
         reach=0.7, zones={"front": ("steel", 6), "side": ("steel", 5), "top": ("steel", 3),
         "bottom": ("steel", 3), "rear": ("steel", 5)}, drive="direct", invertible=False, self_right=0.0,
         push=0.6, pin_ability=0.05, gyro=2.5, src="Bramhaputra, Techfest 2019: top rotor, e-bike motor, steel armour [8]"),
    dict(name="Vertical disc, DC drive, Indian Techfest-type", weapon="vdisc", E=4500, spin_t90=4.0, speed=2.8, ground=6.0,
         reach=0.5, zones={"front": ("steel", 6), "side": ("steel", 4), "top": ("steel", 3),
         "bottom": ("steel", 3), "rear": ("steel", 4)}, drive="belt", invertible=False, self_right=0.0,
         push=0.8, pin_ability=0.1, gyro=1.8, src="inferred: brushed DC drive, mild steel, common at Indian events; no published specs"),
]
for o in OPPONENTS:
    o.setdefault("mass", 30.0)
    o.setdefault("accel", 6.0 + o["speed"])
    o.setdefault("side_strip", 0.0); o.setdefault("top_guard", 0.0); o.setdefault("belt_guard", False)
    o.setdefault("self_right_no_weapon", o["weapon"] in ("flipper", "lifter"))
    o.setdefault("fork_t", 10.0); o.setdefault("arm_clutch", True)

# Unforced failures: radio, ESC, wiring, driver error. Same for every robot, so it
# shifts the field rather than any one matchup. CALIBRATED, not measured: chosen so
# the archetype win rates below land in the band of real NHRL 30 lb records
# (top-30 robots 511-298, 63 %; best, MegatRON, 52-13, 80 %), see REAL_RECORDS.
UNFORCED_PER_FIGHT = 0.07

# Public 30 lb (13.6 kg) records used to check the model, NHRL all-time stats wiki.
REAL_RECORDS = {
    "Hammer saw + wedge (SawBlaze-type)": ("MegatRON, articulated hammer saw", 52, 13),
    "Vertical drum (Minotaur-type)": ("ARES, S7 vertical beater, belt drive", 34, 16),
    "Lifter / control wedge": ("Red Storm, grappler / control", 25, 12),
    "Vertical disc + wedge (Bite Force-type)": ("Synthesis 30, vertical spinner", 36, 36),
}

SPINNERS = ("drum_arm", "drum", "vdisc", "hbar", "toprotor")
# where an attacker's weapon lands on the target: zone weights
HIT_ZONES = {
    "drum_arm": {"front": .45, "side": .25, "bottom": .2, "rear": .1},
    "drum": {"front": .6, "side": .2, "bottom": .15, "rear": .05},
    "vdisc": {"front": .6, "side": .2, "bottom": .15, "rear": .05},
    "hbar": {"front": .35, "side": .45, "rear": .2},
    "toprotor": {"front": .35, "side": .45, "rear": .2},
    "hammersaw": {"top": .8, "rear": .1, "side": .1},
    "flipper": {"bottom": 1.0}, "lifter": {"bottom": 1.0},
}


class Bot:
    def __init__(self, cfg, rng):
        self.c, self.rng = cfg, rng
        self.dmg = Counter(); self.breached = set()
        self.weapon_ok, self.drive_ok, self.alive = True, 1.0, True
        self.arm_ok, self.fork_ok = True, True
        self.spin_t = 0.0        # seconds of spin since last spin-down
        self.upside = False; self.score = Counter(); self.why = None

    def stored(self):
        c = self.c
        if not self.weapon_ok or c["weapon"] not in SPINNERS and c["weapon"] != "hammersaw":
            return 0.0
        if c["spin_t90"] <= 0:
            return c["E"]
        tau = c["spin_t90"] / math.log(10)
        frac = (1 - math.exp(-self.spin_t / tau)) ** 2     # energy ~ w^2
        return c["E"] * frac

    def zone_hp(self, z):
        mat, t = self.c["zones"][z]
        hp = breach_J(mat, t)
        if z == "side" and self.c.get("side_strip"):
            hp += breach_J("hardox", self.c["side_strip"]) * 0.8   # strip covers ~80 % of the face
        if z == "top" and self.c.get("top_guard"):
            hp += breach_J("ti", self.c["top_guard"]) * 0.6        # guard over the hot bay only
        return hp


def take_hit(t, E, zone, rng, log):
    """Apply E joules to a zone of bot t. Returns a KO reason or None."""
    if zone not in t.c["zones"]:
        zone = "front"
    t.dmg[zone] += E
    if zone not in t.breached and t.dmg[zone] > t.zone_hp(zone):
        t.breached.add(zone)
    if zone in t.breached:
        r = rng.random()
        hot = {"side": .30, "rear": .35, "top": .40, "bottom": .30, "front": .15}[zone]
        if r < hot * min(1.0, E / 4000):
            # what gets hit inside
            p = rng.random()
            if p < 0.30:
                t.alive = False; return f"{zone} armour breached: battery or power hit"
            if p < 0.65:
                t.drive_ok -= 0.5
                if t.drive_ok <= 0:
                    t.alive = False; return f"{zone} armour breached: drive destroyed"
            else:
                t.weapon_ok = False; log["weapon_lost"] += 1
    return None


def resolve_flip(t, rng):
    """t was turned over. Returns KO reason or None."""
    c = t.c
    if c["invertible"]:
        t.upside = not t.upside
        if c["weapon"] in ("drum_arm",):     # arm self-rights to keep the drum the right way up
            if t.arm_ok and rng.random() < (c["self_right"] if (t.weapon_ok or c["self_right_no_weapon"]) else 0.0):
                t.upside = False
        return None
    ok = c["self_right"] if (t.weapon_ok or c["self_right_no_weapon"]) else 0.0
    if rng.random() < ok:
        return None
    return "flipped, could not self-right"


def gnd(bot):
    return bot.c["ground"] if bot.fork_ok else max(bot.c["ground"], 3.0)


def engagement(a, b, rng, log):
    """One exchange between a (D30) and b. Returns KO reason for the loser or None."""
    ca, cb = a.c, b.c
    # ground game: lower leading edge gets under the other (logistic on mm difference)
    g = 1 / (1 + math.exp(-(gnd(b) - gnd(a)) / 1.2))   # P(a's edge under b's)
    spd = ca["speed"] / (ca["speed"] + cb["speed"])
    ea, eb = a.stored(), b.stored()
    wa = (ea / (ea + eb + 1)) if (ea + eb) > 0 else 0.5
    reach = ca["reach"] / (ca["reach"] + cb["reach"])
    # horizontal spinners and top rotors hit from any side; a slow-turning gyro bot loses aim
    p_a_first = 0.30 * g + 0.20 * spd + 0.30 * wa + 0.20 * reach
    if cb["weapon"] in ("hbar", "toprotor"):
        p_a_first -= 0.08            # 360 degree threat: D30 has to come to it
    p_a_first -= 0.05 * max(0, ca.get("gyro", 0) - 1.0)
    p_a_first += 0.05 * max(0, cb.get("gyro", 0) - 1.0)
    p_a_first = min(0.92, max(0.08, p_a_first))
    first, second = (a, b) if rng.random() < p_a_first else (b, a)
    ko = strike(first, second, rng, log)
    if ko:
        return ko, second
    if rng.random() < 0.45:
        ko = strike(second, first, rng, log)
        if ko:
            return ko, first
    return None


def strike(att, tgt, rng, log):
    ca, ct = att.c, tgt.c
    w = ca["weapon"]
    att.score["aggr"] += 1
    if not att.weapon_ok and w != "lifter":
        w = "push"
    if w in ("flipper", "lifter", "push"):
        # gets under, then flips/lifts and pushes
        under = 1 / (1 + math.exp(-(gnd(tgt) - gnd(att)) / 1.0))
        if rng.random() < under:
            att.score["ctrl"] += 2
            if w == "flipper" and rng.random() < 0.55:
                log["flipped_by_" + ca["name"]] += 1
                ko = resolve_flip(tgt, rng)
                if ko:
                    return ko
                take_hit(tgt, ca["E"] * 0.25, "bottom", rng, log)    # landing
            # wall push and pin; hazard / KO zone risk is small in a walled arena
            if rng.random() < ca["pin_ability"] * 0.25:
                att.score["ctrl"] += 3
                if tgt.c["weapon"] in SPINNERS:
                    tgt.spin_t = 0.0     # pinned spinner spins down
            if rng.random() < 0.04 * ca["push"]:
                return "pushed into arena hazard"
        else:
            tgt.score["ctrl"] += 1
        return None
    # spinner / hammer hit
    E = att.stored() * rng.uniform(0.30, 0.70)
    if w == "hammersaw":
        E = ca["E"] * rng.uniform(0.5, 1.0)
    if E < 50:
        return None
    zones = HIT_ZONES[w]
    if tgt.upside and "bottom" in zones:
        zones = dict(zones); zones["top"] = zones.pop("bottom")
    z = rng.choices(list(zones), weights=list(zones.values()))[0]
    # weapon-on-weapon: front hits between two spinners meet weapons
    if z == "front" and ct["weapon"] in SPINNERS and tgt.weapon_ok:
        Eo = tgt.stored()
        log["clash"] += 1
        att.spin_t *= 0.3; tgt.spin_t *= 0.3
        for bot, other_E in ((att, Eo), (tgt, E)):
            if bot.c.get("drive") == "belt" and bot.weapon_ok:
                p = 0.10 * (other_E / 8000) * (0.4 if bot.c.get("belt_guard") else 1.0)
                if rng.random() < p:
                    bot.weapon_ok = False; log["belt_" + bot.c["name"]] += 1
        # gyro bounce can flip the lighter-armed side
        if w in ("drum_arm", "drum", "vdisc") and rng.random() < 0.12 * E / 8000:
            ko = resolve_flip(tgt, rng)
            if ko:
                return ko
        E *= 0.35
    att.score["dmg"] += E / 1000
    if z == "front" and ct["weapon"] == "drum_arm":
        # shock through the drum into the arm gearbox: Colossal Avian (UIUC) broke its arm
        # chain and gearboxes this way; a slipping stage limits the torque that gets through
        if tgt.arm_ok and rng.random() < 0.20 * E / 8000 * (0.25 if ct.get("arm_clutch") else 1.0):
            tgt.arm_ok = False; log["arm_drive_broken"] += 1
    if z in ("front", "bottom") and tgt.fork_ok and ct.get("ground", 9) < 2:
        # bent forks lose the ground game (Colossal Avian thickened its forks after V1)
        if rng.random() < 0.12 * E / 8000 * (8.0 / ct.get("fork_t", 8.0)) ** 2:
            tgt.fork_ok = False; log["forks_bent"] += 1
    ko = take_hit(tgt, E, z, rng, log)
    if ko:
        return ko
    if w in ("drum_arm", "drum", "vdisc") and z in ("front", "bottom") and rng.random() < 0.18 * E / 8000:
        log["flipped_by_" + ca["name"]] += 1
        return resolve_flip(tgt, rng)
    return None


def fight(cfg_a, cfg_b, seed, state=None):
    rng = random.Random(seed)
    a, b = Bot(cfg_a, rng), Bot(cfg_b, rng)
    if state:                      # damage carried in from the previous fight
        a.arm_ok, a.fork_ok = state["arm_ok"], state["fork_ok"]
    log = Counter()
    t = 0.0
    while t < 180:
        dt = rng.uniform(5, 12)
        t += dt
        for bot in (a, b):
            bot.spin_t += dt
            # random stuck / high-centred chance, lower with an arm to unbeach
            if rng.random() < (0.004 if bot.c["weapon"] == "drum_arm" and bot.arm_ok else 0.012):
                return (b if bot is a else a), "stuck / high-centred", log, t
            if rng.random() < 1 - (1 - bot.c.get("unforced", UNFORCED_PER_FIGHT)) ** (dt / 180):
                return (b if bot is a else a), "unforced failure: radio, ESC, wiring or driver", log, t
        res = engagement(a, b, rng, log)
        if res:
            reason, loser = res
            return (b if loser is a else a), reason, log, t
    # judges
    sa = 5 * a.score["dmg"] / (a.score["dmg"] + b.score["dmg"] + 1e-9) + \
         3 * a.score["aggr"] / (a.score["aggr"] + b.score["aggr"] + 1e-9) + \
         3 * a.score["ctrl"] / (a.score["ctrl"] + b.score["ctrl"] + 1e-9)
    return (a if sa >= 5.5 else b), "judges decision", log, t


def run(cfg, n=2000, seed0=0, field=None):
    out = {}
    for o in (field or OPPONENTS):
        wins, causes, how = 0, Counter(), Counter()
        for i in range(n):
            w, reason, log, t = fight(cfg, o, seed0 + i)
            if w.c is cfg:
                wins += 1; how[reason] += 1
            else:
                causes[reason] += 1
        out[o["name"]] = {"win_rate": round(wins / n, 3), "wins_by": dict(how.most_common()),
                          "losses_by": dict(causes.most_common()), "source": o["src"]}
    allw = sum(v["win_rate"] for v in out.values()) / len(out)
    loss = Counter()
    for v in out.values():
        for k, c in v["losses_by"].items():
            loss[k] += c
    return {"mean_win_rate": round(allw, 3), "n_per_opponent": n, "by_opponent": out,
            "loss_causes_total": dict(loss.most_common())}


def ci95(p, n):
    return round(1.96 * math.sqrt(p * (1 - p) / n), 3)


def tournament(cfg, n=4000, rounds=5, seed0=90000):
    """Knockout run of `rounds` fights against random opponents. Arm-drive and fork damage
    carry over unless fixed in the pit: a spare fork pair is a 10-minute swap; a broken arm
    gearbox is rarely fixed between rounds (MODELLED repair odds)."""
    rng = random.Random(seed0)
    wins, broke = 0, Counter()
    for k in range(n):
        st = {"arm_ok": True, "fork_ok": True}
        for r in range(rounds):
            o = rng.choice(OPPONENTS)
            w, reason, log, t = fight(cfg, o, seed0 + k * 10 + r, st)
            if w.c is not cfg:
                break
            a_bot = w
            st = {"arm_ok": a_bot.arm_ok or rng.random() < 0.3,
                  "fork_ok": a_bot.fork_ok or rng.random() < (0.95 if cfg.get("spare_forks") else 0.5)}
            if not a_bot.arm_ok: broke["arm"] += 1
            if not a_bot.fork_ok: broke["fork"] += 1
        else:
            wins += 1
    return {"rounds": rounds, "n": n, "p_win_all": round(wins / n, 3), "damage_carried": dict(broke)}


def reliability_sensitivity(n=1000):
    """What a well-tested robot gains: D30 with unforced failures cut from the field rate
    to 3 % per fight (only D30 changes). MODELLED."""
    cfg = d30_config(); cfg["unforced"] = 0.03
    r, t = run(cfg, n, seed0=70000), tournament(cfg, n=2000)
    return {"unforced_per_fight": 0.03, "mean_win_rate": r["mean_win_rate"], "p_win_5": t["p_win_all"]}


def benchmark(n=1000):
    """Run four opponent archetypes as the subject against the field and set the model's
    win rate beside the real 30 lb record of a robot of that type."""
    import copy
    rows = []
    for o in OPPONENTS:
        if o["name"] not in REAL_RECORDS:
            continue
        r = run(copy.deepcopy(o), n, seed0=50000)
        bot, w, l = REAL_RECORDS[o["name"]]
        rows.append({"type": o["name"], "model_win_rate": r["mean_win_rate"], "real_robot": bot,
                     "real_record": f"{w}-{l}", "real_win_rate": round(w / (w + l), 3)})
    return rows


def before_after(n=2000):
    b, m, a = run(baseline_config(), n), run(pr9_config(), n), run(d30_config(), n)
    for r in (b, m, a):
        for v in r["by_opponent"].values():
            v["ci95"] = ci95(v["win_rate"], n)
    return {"label": "MODELLED: Monte Carlo simulation, not a physical test",
            "before": b, "pr9": m, "after": a, "benchmark": benchmark(),
            "tournament": {"before": tournament(baseline_config()), "pr9": tournament(pr9_config()),
                           "after": tournament(d30_config())},
            "well_tested": reliability_sensitivity(),
            "unforced_per_fight": UNFORCED_PER_FIGHT, "mass_g": round(d30_config()["mass"] * 1000),
            "evidence_upgrades": ["arm drive: 25:1 gearmotor plus a 4:1 belt stage set to slip (was 100:1 gearmotor straight onto the pivot)",
                                  "Hardox forks tapered 10 mm at the root to 6 mm at the tip (were 8 mm flat): 1.56x the root strength for the same mass, with a spare pair in the pit kit"],
            "upgrades": ["Ti-6Al-4V side rails 4.5 mm (were 7075 6 mm)",
                         "hinged floor-skimming forks on UHMW skids, tips 0.3 mm (were fixed, 1 mm)",
                         "Ti doubler 1.0 mm over the ESC bay and on the hatch",
                         "7075 belt guard and Kevlar-cord belt"]}


def plot(res, path):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    names = list(res["before"]["by_opponent"])
    short = [n.split(" (")[0].replace(", Indian Techfest-type", " (IN)") for n in names]
    bw = [res["before"]["by_opponent"][n]["win_rate"] * 100 for n in names]
    aw = [res["after"]["by_opponent"][n]["win_rate"] * 100 for n in names]
    fig, ax = plt.subplots(1, 2, figsize=(13, 5), gridspec_kw={"width_ratios": [1.6, 1]})
    y = range(len(names))
    ax[0].barh([i + 0.2 for i in y], bw, 0.38, color="#9aa3ad", label="first draft")
    ax[0].barh([i - 0.2 for i in y], aw, 0.38, color="#e2632a", label="now")
    ax[0].set_yticks(list(y)); ax[0].set_yticklabels(short, fontsize=9); ax[0].invert_yaxis()
    ax[0].axvline(50, color="#444", lw=0.8, ls=":"); ax[0].set_xlim(0, 100)
    ax[0].set_xlabel("D30 win rate, % of 2,000 simulated fights"); ax[0].legend(loc="lower right", fontsize=9)
    ax[0].set_title("Win rate by opponent (modelled)")
    lb, la = res["before"]["loss_causes_total"], res["after"]["loss_causes_total"]
    keys = [k for k in lb][:7]
    tot = len(names) * res["before"]["n_per_opponent"]
    ax[1].barh([i + 0.2 for i in range(len(keys))], [lb.get(k, 0) / tot * 100 for k in keys], 0.38, color="#9aa3ad")
    ax[1].barh([i - 0.2 for i in range(len(keys))], [la.get(k, 0) / tot * 100 for k in keys], 0.38, color="#e2632a")
    ax[1].set_yticks(range(len(keys))); ax[1].set_yticklabels([k.replace("armour breached: ", "breach: ") for k in keys], fontsize=8)
    ax[1].invert_yaxis(); ax[1].set_xlabel("% of all fights lost this way"); ax[1].set_title("Why D30 loses")
    fig.suptitle("D30 fight simulation: modelled, not a physical test", fontsize=11)
    fig.tight_layout(); fig.savefig(path, dpi=160); plt.close(fig)


if __name__ == "__main__":
    res = before_after(n=int(os.environ.get("N", 2000)))
    out = os.path.join(ROOT, "out")
    json.dump(res, open(os.path.join(out, "fight_results.json"), "w"), indent=1)
    plot(res, os.path.join(out, "fight_results.png"))
    print("before", res["before"]["mean_win_rate"], "pr9", res["pr9"]["mean_win_rate"], "after", res["after"]["mean_win_rate"])
    for r in res["benchmark"]:
        print(r)
    print(res["tournament"]); print(res["well_tested"])
    for n in res["before"]["by_opponent"]:
        print(f'{res["before"]["by_opponent"][n]["win_rate"]:.3f} -> {res["after"]["by_opponent"][n]["win_rate"]:.3f}  {n}')
    print(list(res["after"]["loss_causes_total"].items())[:6])
