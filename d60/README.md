# Unskinny D60 — 60 kg heavyweight

**A 60 kg wide drum on a powered arm for the Techfest IIT Bombay International Robowars heavyweight class, designed in code, simulated and checked automatically.** It replaces [Unskinny H60](../h60/README.md) as the heavyweight partner to [Unskinny Mk III](../README.md), the team's lightweight.

**Live page (3D viewer, animations, weapon lab and 3D fight simulator):** https://mahak867.github.io/unskinny/d60/ · offline copy: [`unskinny-d60.html`](unskinny-d60.html) (download the raw file and open it).

![D60 isometric render](out/render_iso.png)

## Headline numbers

| | |
|---|---|
| Mass | 57,565 g (limit 60,000 g, 2,435 g margin) |
| Weapon | Ø140 S7 drum, 260 mm wide in two halves clocked 90°, 4 block teeth, 12.66 kg, on a dead shaft |
| Weapon speed and energy | 7,753 rpm, 18,173 J, 70 m/s at the teeth |
| Spin-up and brake | 90% speed in 3.78 s; active brake stops it in 8.6 s (rule: under 60 s) |
| Drum strength | 37.6 MPa peak hoop stress, safety factor 41 |
| Bite | 15.5 mm at 4 m/s closing speed; drum 4 mm off the floor |
| Arm | 2 gearmotors at 196:1, 437 N·m, lifts 156 kg at the drum, 0–60° |
| Self-righting | Invertible, and the arm alone gives 437 N·m against 89 N·m needed |
| Drive | 4 brushless gearmotors at 10:1, Ø180 wheels, 5.12 m/s, 8.8 m/s² (traction limited) |
| Power | 2 × 6S 6000 mAh in series (12S, 50.4 V full, limit 72 V); a match uses 164.7 of 213.1 Wh |
| Gyro | 1.32× weight on one side when turning at 4 rad/s; flat-turn limit 3.04 rad/s |

## Why a drum on an arm

Minotaur-style wide drums hit very hard but have never won the BattleBots championship. D60 keeps the drum and fixes what beat them:

- **Hammer saws and flippers went over or under the drum.** The powered arm lifts the drum up to 60° to hit high, and can pin or lift an opponent.
- **The drum was the only way to self-right.** D60 is invertible and the arm rights it with the drum stopped.
- **Drums lost power on hits and batteries got punctured.** Dead shaft with bearings inside the drum, belt on the arm away from hits, Hardox bulkhead and rear wall, foam-mounted packs.

## What's here

| Path | What it is |
|---|---|
| [`params.py`](params.py) | Every dimension, material, part mass, motor constant and rule in one file |
| [`cad/build.py`](cad/build.py) | CadQuery model: STEP/STL/DXF export, mass and CoM |
| [`sim/models.py`](sim/models.py), [`sim/plots.py`](sim/plots.py) | Spin-up, energy, hoop stress, brake, bite, drive, battery, gyro, balance, arm torque and lift |
| [`tests/test_design.py`](tests/test_design.py) | 27 automated checks: clashes (arm swing at 15–60° too), geometry, invertibility, performance and Techfest rules |
| [`site/page.py`](site/page.py) | Page config for the shared template (viewer, lab, fight sim, rules check) |
| [`out/`](out) | Manufacturing files, renders, the spin GIF and the simulation plots |
| [`builder/`](builder) | Builder package: 6 part drawings, wiring diagram, exploded assembly, 17-page PDF |

## Running it

From the repo root:

```
make d60            # CAD, simulations and the 27 checks
make d60-renders    # renders and the spin GIF
make d60-page       # page and the offline single-file copy
make d60-builder    # drawings, wiring, assembly and the PDF
```

## Assumptions

The arena size and the bought-part masses are estimates; weigh the real parts and update `BOUGHT` in `params.py`. The physics are first-order models, good for comparing designs, not for predicting exact match results.
