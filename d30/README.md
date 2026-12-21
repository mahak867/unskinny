# Unskinny D30 — 30 kg class

**The D60 idea, a wide drum on a powered arm, rethought for the Techfest IIT Bombay International Robowars 30 kg class. Designed in code, simulated and checked automatically.** Siblings: [Unskinny Mk III](../README.md) (1.5 kg) and [Unskinny D60](../d60/README.md) (60 kg).

**Live page (3D viewer, animations, weapon lab and 3D fight simulator):** https://mahak867.github.io/unskinny/d30/ · offline copy: [`unskinny-d30.html`](unskinny-d30.html) (download the raw file and open it).

![D30 isometric render](out/render_iso.png)

## Headline numbers

| | |
|---|---|
| Mass | 29,467 g (limit 30,000 g, 533 g margin) |
| Weapon | Ø110 S7 drum, 180 mm of drum in two halves clocked 90°, 15 mm wall, 4 block teeth, 6.94 kg, on a dead shaft |
| Weapon speed and energy | 9,682 rpm, 9,114 J, 68 m/s at the teeth |
| Spin-up and brake | 90% speed in 3.11 s; active brake stops it in 6.5 s (rule: under 60 s) |
| Drum strength | 35.7 MPa peak hoop stress, safety factor 43 |
| Bite | 12.4 mm at 4 m/s closing speed; drum 3 mm off the floor |
| Arm | 1 gearmotor at 100:1, 111 N·m, lifts 51 kg at the drum, 0–60° |
| Self-righting | Invertible, and the arm alone gives 111 N·m against 35 N·m needed |
| Drive | 4 brushless gearmotors at 10:1, Ø140 wheels, 4.8 m/s, 8.8 m/s² (traction limited) |
| Power | 2 × 6S 4000 mAh in series (12S, 50.4 V full, limit 72 V); a match uses 93.7 of 142.1 Wh |
| Gyro | 1.36× weight on one side when turning at 4 rad/s; flat-turn limit 2.93 rad/s |

## What the 30 kg research found

- **Rules (Techfest 2026 30 kg problem statement):** 30 kg with batteries, no size limit, 72 V DC max, pneumatics and hydraulics 50 bar max, spinners must stop within 60 s, 3-minute matches, 10 s count-out, 20 s pin limit, radio E-stop and reachable main switch. Prize pool Rs 1.3 lakh (50/30/20). Video abstract was due 8 Nov 2026 for the 2026 edition.
- **Arena:** the rulebook lists a 12 × 12 ft and a 32 × 32 ft arena without saying which the 30 kg class uses. The fight simulator assumes 32 ft; ask the organisers.
- **Opponents:** no public design files or specs for past Techfest 30 kg winners were found, so the fight simulator uses generic 30 kg boxes, wedges and spinners.

## The research behind each choice

The live page and section 13 of the builder PDF list every main decision with its evidence (Minotaur's record and losses, Tantrum and SawBlaze's championships, the Techfest 30 kg rules, spinner rules of thumb), the equations and assumptions behind each number, and where the evidence is thin. Source text: [`site/research.html`](site/research.html).

## Why D30 is not just a half-size D60

- **Energy falls with the fifth power of size.** A straight 0.78× D60 would store about 5 kJ. D30 runs a 190 kV 6374 motor so the teeth still move at 68 m/s, and stores 9.1 kJ: half of D60 at half the weight.
- **One arm motor is enough.** At 30 kg a single 100:1 gearmotor gives 3.2× what self-righting needs; the mass saved went into a 15 mm drum wall.
- **Faster spin-up** (3.1 s vs 3.8 s for D60), which matters most in a 12 ft arena.
- **Same 12S packs as D60**, so chargers, ESC families and the wiring plan carry over.

## What's here

| Path | What it is |
|---|---|
| [`params.py`](params.py) | Every dimension, material, part mass, motor constant and rule in one file |
| [`cad/build.py`](cad/build.py) | CadQuery model: STEP/STL/DXF export, mass and CoM |
| [`sim/models.py`](sim/models.py), [`sim/plots.py`](sim/plots.py) | Spin-up, energy, hoop stress, brake, bite, drive, battery, gyro, balance, arm torque and lift |
| [`tests/test_design.py`](tests/test_design.py) | 27 automated checks: clashes (arm swing at 15–60° too), geometry, invertibility, performance and Techfest rules |
| [`site/page.py`](site/page.py) | Page config for the shared template (viewer, lab, fight sim, rules check) |
| [`out/`](out) | Manufacturing files, renders, the spin GIF and the simulation plots |
| [`builder/`](builder) | Builder package: 6 part drawings, wiring diagram, exploded assembly, 19-page PDF |

## Running it

From the repo root:

```
make d30            # CAD, simulations and the 27 checks
make d30-renders    # renders and the spin GIF
make d30-page       # page and the offline single-file copy
make d30-builder    # drawings, wiring, assembly and the PDF
```

## Assumptions

The arena size and the bought-part masses are estimates; weigh the real parts and update `BOUGHT` in `params.py`. The physics are first-order models, good for comparing designs, not for predicting exact match results.

## Fight simulation and upgrade (modelled, not a physical test)

`sim/fights.py` runs 2,000 seeded three-minute fights against each of eight 30 kg opponent archetypes (horizontal bar, vertical drum, vertical disc + wedge, pneumatic flipper, lifter/control wedge, hammer saw, and two Indian Techfest-style bots), built from published designs and scaled to 30 kg. Round 1: the first-draft D30 won 70%; four upgrades (4.5 mm Ti rails, hinged floor-skimming forks, a 1 mm Ti guard over the ESC bay and hatch, a belt guard and Kevlar belt) took it to 76%. Round 2, the evidence pass: public NHRL 30 lb records and builder write-ups added two real failure modes (arm gearbox shock, bent forks) and an unforced-failure rate (7% per fight) calibrated so D30 sits inside the real top-robot band (63-80%). Fixes: a 25:1 arm gearmotor plus a 4:1 poly-V stage that slips under shock, and forks tapered 10 to 6 mm with a spare pair. Single-fight win rate 76%; chance of winning a five-fight knockout 16% (first draft), 24% (round 1), 25% (now), 27% if testing cuts unforced failures to 3%. `sim/report.py` writes the page and builder sections. No D30 has been built or fought; treat these as rankings of weaknesses, not predictions.

## Team pitch

`pitch/Unskinny_D30_Team_Pitch.pdf` (built by `pitch/make_deck.py`): the event, the robot, why it wins, the fight simulation, cost (four checked prices, the rest estimates), a 16-week build plan, five team roles, risks, what is already done and a draft Techfest abstract.
