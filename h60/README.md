# Unskinny H60 — 60 kg heavyweight

**A 60 kg vertical bar spinner for the Techfest IIT Bombay International Robowars heavyweight class, designed in code, simulated and checked automatically.** It is the heavyweight partner to [Unskinny Mk III](../README.md), the team's lightweight horizontal spinner.

**Live page (3D viewer, animations, weapon lab and 3D fight simulator):** https://mahak867.github.io/unskinny/h60/ · offline copy: [`unskinny-h60.html`](unskinny-h60.html) (download the raw file and open it).

![H60 isometric render](out/render_iso.png)

## Headline numbers

| | |
|---|---|
| Mass | 58,433 g (limit 60,000 g, 1,567 g margin) |
| Weapon | 500 × 80 × 25 mm S7 tool steel bar, 7.02 kg, belt-driven by an 80100 outrunner at 34:26 |
| Weapon speed and energy | 3,896 rpm, 12,165 J, 102 m/s at the tips |
| Spin-up and brake | 90% speed in 2.78 s; active brake stops it in 6.0 s (rule: under 60 s) |
| Bar strength | 122 MPa peak at full speed, safety factor 12.7 |
| Bite | 30.8 mm at 4 m/s closing speed |
| Drive | 4 brushless gearmotors at 9:1, 4.74 m/s, 8.8 m/s² (traction limited) |
| Power | 2 × 6S 5000 mAh in series (12S, 50.4 V full, limit 72 V); a match uses 142.5 of 177.6 Wh |
| Self-righting | Titanium arm, 218 N·m against 102 N·m needed |
| Gyro | 1.59× weight on one side when turning at 4 rad/s; flat-turn limit 2.51 rad/s |

## Why a vertical spinner

- **The floor is the anvil.** The bar hits upward, so the opponent can't move away from the hit and more of the energy goes into it.
- **The recoil goes into the floor.** A horizontal spinner this size throws itself across the arena; a vertical one pushes itself down and keeps driving.
- **It suits the 60 kg rules:** no size limit, 72 V, and 3-minute matches judged on aggression, control and damage.
- **Wedges are the usual counter**, so twin Hardox wedgelets sit 1 mm off the floor and lift wedges into the bar.
- **The cost is gyro and invertibility.** The bar resists turning, so it drives at opponents rather than around them, and a self-righting arm puts it back on its wheels.

## What's here

| Path | What it is |
|---|---|
| [`params.py`](params.py) | Every dimension, material, part mass, motor constant and rule in one file |
| [`cad/build.py`](cad/build.py) | CadQuery model: 30 solids, STEP/STL/DXF export, mass and CoM |
| [`sim/models.py`](sim/models.py), [`sim/plots.py`](sim/plots.py) | Spin-up, energy, stress, brake, bite, drive, battery, gyro, balance, self-righting |
| [`tests/test_design.py`](tests/test_design.py) | 23 automated checks: clashes, geometry, performance and Techfest rules |
| [`site/page.py`](site/page.py) | Page config for the shared template (viewer, lab, fight sim, rules check) |
| [`out/`](out) | Manufacturing files, renders, the spin GIF and the simulation plots |
| [`builder/`](builder) | Builder package: 6 part drawings, wiring diagram, exploded assembly, 16-page PDF |

## Running it

From the repo root:

```
make h60            # CAD, simulations and the 23 checks
make h60-renders    # renders and the spin GIF
make h60-page       # page and the offline single-file copy
make h60-builder    # drawings, wiring, assembly and the PDF
```

## Assumptions

The arena size (9.75 m) and the bought-part masses are estimates; weigh the real parts and update `BOUGHT` in `params.py`. The physics are first-order models, good for comparing designs, not for predicting exact match results.
