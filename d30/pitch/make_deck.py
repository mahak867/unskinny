"""Builds the D30 team pitch deck (16:9 PDF) from the live design numbers.

Run from the repo root:  python3 d30/pitch/make_deck.py
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from sim.models import summary  # noqa: E402

s = summary()
fr = json.load(open(os.path.join(ROOT, "out", "fight_results.json")))
B, A = fr["before"], fr["after"]
pct = lambda x: f"{x * 100:.0f}%"
kg = s["total_mass_g"] / 1000

# ---- cost: checked prices (with source and date) and rough estimates (to be quoted) ----
CHECKED = [  # item, qty note, low, high, source
    ("Weapon motor, 12S ~190 kV, 6 kW class (+1 spare)", "2", 57168, 57168,
     "T-Motor AT7224 KV190, ₹28,584 incl. GST, zbotic.in, 22 Dec 2026 (backorder)"),
    ("LiPo 6S 4000 mAh, 40C (2 in the robot + 2 spare)", "4", 33036, 33036,
     "CNHL 6S 4000, ₹8,259 incl. GST, zbotic.in, 22 Dec 2026 (out of stock)"),
    ("Ti-6Al-4V sheet, ~8 kg stock for 3.9 kg of parts", "8 kg", 16000, 22400,
     "₹2,000–2,800/kg, machinemfg.com price list (June 2025)"),
    ("Weapon ESC, Flipsky 75200 (+1 spare), incl. shipping and duty", "2", 25000, 40000,
     "US$142–181 each on flipsky.net; rupee total is my estimate"),
]
ESTIMATES = [
    ("Drive gearmotors, brushless 10:1 (+1 spare)", "5", 40000, 75000),
    ("Drive ESCs, dual channel (+1 spare)", "3", 15000, 30000),
    ("Arm gearmotor 25:1 (+1 spare)", "2", 15000, 30000),
    ("Arm slip stage: 4:1 poly-V belt, pulleys, tensioner", "1 set", 1500, 3000),
    ("Wheels Ø140 + hubs", "6", 6000, 12000),
    ("S7 drum: stock, CNC, heat treatment", "1", 20000, 40000),
    ("Hardox 500 laser cutting (bulkhead, rear wall, forks)", "1 set", 8000, 15000),
    ("7075 CNC: arms, cheeks, base plate, hubs", "1 set", 25000, 50000),
    ("Ti waterjet cutting", "1 set", 6000, 12000),
    ("Radio, 2 receivers, E-stop contactor, main link", "1 set", 10000, 20000),
    ("Wire, connectors, bearings, belts, fasteners", "1 set", 10000, 18000),
    ("Balance charger for 12S (or two 6S)", "1", 10000, 20000),
]
clo = sum(r[2] for r in CHECKED) + sum(r[2] for r in ESTIMATES)
chi = sum(r[3] for r in CHECKED) + sum(r[3] for r in ESTIMATES)
tlo, thi = round(clo * 1.15, -3), round(chi * 1.15, -3)
def inr(x):
    """Indian digit grouping: 3,41,000."""
    n = f"{int(round(x))}"
    head, tail = n[:-3], n[-3:]
    while len(head) > 2:
        tail = head[-2:] + "," + tail; head = head[:-2]
    return "₹" + (head + "," + tail if head else tail)


def lakh(x):
    return f"₹{x / 1e5:.1f} lakh"


opp_rows = "".join(
    f'<tr><td>{n.replace(", Indian Techfest-type", " (Indian Techfest-type)")}</td><td class="n">{pct(B["by_opponent"][n]["win_rate"])}</td>'
    f'<td class="n hi">{pct(A["by_opponent"][n]["win_rate"])}</td></tr>' for n in A["by_opponent"])
hard = sorted(A["by_opponent"].items(), key=lambda kv: kv[1]["win_rate"])[:3]

cost_rows = "".join(f'<tr><td>{i}</td><td class="n">{q}</td><td class="n">{inr(lo)}{"" if lo == hi else "–" + inr(hi)}</td><td class="src">{src}</td></tr>'
                    for i, q, lo, hi, src in CHECKED)
cost_rows += "".join(f'<tr><td>{i}</td><td class="n">{q}</td><td class="n">{inr(lo)}–{inr(hi)}</td><td class="src">estimate, get a quote</td></tr>'
                     for i, q, lo, hi in ESTIMATES)

slides = []
slides.append(f'''<section class="title">
<div class="l"><div class="kicker">Team pitch · Techfest Robowars 2027 · 30 kg</div>
<h1>Unskinny D30</h1><p class="sub">A wide drum on a powered arm. It hits hard, rights itself, can't be beached, and everything needed to build it is already designed and tested in software.</p>
<div class="stats"><div><b>{s["weapon_energy_J"] / 1000:.1f} kJ</b><span>weapon energy</span></div><div><b>{s["spinup_90pct_s"]} s</b><span>to 90% speed</span></div>
<div><b>{kg:.2f} kg</b><span>of 30 kg allowed</span></div><div><b>{pct(A["mean_win_rate"])}</b><span>simulated win rate*</span></div></div>
<p class="foot">* Modelled: {A["n_per_opponent"] * len(A["by_opponent"]):,} simulated fights against 8 opponent types. Not a physical test. Live page: mahak867.github.io/unskinny/d30</p></div>
<div class="r"><img src="../out/render_iso.png"></div></section>''')

slides.append(f'''<section><h2>The event: Techfest Robowars, IIT Bombay, 30 kg</h2>
<div class="cols"><div><ul>
<li><b>₹1,30,000 prize pool</b>, split 5:3:2 between first, second and third.</li>
<li><b>Up to 5 people per team.</b> This pitch fills exactly five roles.</li>
<li><b>3-minute fights</b>, scored on aggression, damage and control. Also resurrection matches and rumbles.</li>
<li><b>Shortlisted by a written and a video abstract.</b> For 2026 the deadline was 8 Nov 2026, so D30 targets <b>Techfest 2027</b>.</li>
<li><b>Rules D30 meets:</b> 30 kg including batteries, up to 72 V, spinner stopped within 60 s, radio E-stop, 20 s pin limit.</li>
</ul></div><div><ul>
<li><b>Indian teams place in this class.</b> RCPIT came second runner-up in the 30 kg class at Techfest 2025.</li>
<li><b>Only 30 kg event I could confirm.</b> Technex'26 lists 3 lb, 8 kg and 15 kg. AIT Pune's Robo War 2K26 lists 15 kg. A 15 kg version of D30 would open those too.</li>
<li><b>Arena not fixed:</b> the rulebook lists 12 × 12 ft or 32 × 32 ft. D30's 3.1 s spin-up is chosen for the small one.</li>
</ul></div></div>
<p class="foot">Sources: Techfest 2026 30 kg problem statement; RCPIT news, 23 Dec 2025; Technex'26 and AIT pages on Internshala and Unstop.</p></section>''')

slides.append(f'''<section><h2>The robot</h2><div class="cols c2"><div><img class="big" src="../out/render_front.png"></div><div>
<table class="spec">
<tr><td>Weapon</td><td>Ø110 mm S7 tool-steel drum, 202 mm wide, on a powered arm</td></tr>
<tr><td>Energy, speed</td><td>{s["weapon_energy_J"]:,} J at {s["weapon_rpm"]:,} rpm, teeth at {s["tip_speed_mps"]:.0f} m/s</td></tr>
<tr><td>Spin-up</td><td>{s["spinup_90pct_s"]} s to 90%; brake stop in {s["brake_stop_s"]} s (rule: 60 s)</td></tr>
<tr><td>Bite</td><td>{s["bite_mm_at_4mps"]:.1f} mm at 4 m/s closing speed</td></tr>
<tr><td>Arm</td><td>{s["arm_torque_nm"]:.0f} N·m, {s["arm_torque_nm"] / s["srimech_needed_nm"]:.1f}× what self-righting needs; lifts {s["arm_lift_kg"]:.0f} kg</td></tr>
<tr><td>Drive</td><td>4WD brushless, {s["drive_top_speed_mps"]} m/s; invertible, 12 mm clearance either way up</td></tr>
<tr><td>Armour</td><td>Hardox 500 bulkhead, rear wall and forks; Ti-6Al-4V rails, top and guards</td></tr>
<tr><td>Power</td><td>12S LiPo, 50.4 V full (rule: up to 72 V)</td></tr>
<tr><td>Size, mass</td><td>723 × 436 × 140 mm, {s["total_mass_g"]:,.0f} g</td></tr></table></div></div></section>''')

slides.append('''<section><h2>Why this design wins: it fixes how drums lose</h2>
<div class="cards">
<div><b>Drums get flipped and stuck</b><p>Minotaur, a 26–10 wide drum, lost when flipped by Bombshell and when left stuck by DeathRoll. D30 is invertible, and its arm rights it even with the drum stopped.</p></div>
<div><b>Drums get hit from above</b><p>SawBlaze's overhead saw stopped Minotaur, then won the championship. D30's arm raises the drum to meet a hammer, and a Ti guard covers the electronics.</p></div>
<div><b>Drum drives fail</b><p>Minotaur's belt slipped or its drum stopped after hits in at least four fights. D30 has a dead shaft, keyed pulleys, a belt guard and a Kevlar-cord belt.</p></div>
<div><b>Thin undersides catch fire</b><p>A hit to Minotaur's base burst a LiPo. D30 foam-mounts its packs behind a Hardox bulkhead and rear wall.</p></div>
<div><b>Speed, not just size</b><p>A plain scaled-down D60 would store about 5 kJ. A 190 kV motor keeps the teeth at 68 m/s: 304 J per kg, well past the 60 J/kg guide.</p></div>
<div><b>One battery standard</b><p>12S, the same as our 60 kg D60, so chargers, ESCs and wiring are shared if the team builds both.</p></div>
</div><p class="foot">Sources: Minotaur, Tantrum and World Championship VII pages (BattleBots Wiki); Ask Aaron spinner FAQ. Full table on the live page and in the builder PDF.</p></section>''')

slides.append(f'''<section><h2>Simulated fights: what beat D30, and the fix</h2>
<div class="cols c2"><div><img class="big" src="../out/fight_results.png"></div><div>
<p class="lead">D30 won <b>{pct(B["mean_win_rate"])}</b> of simulated fights before the upgrade, and wins <b>{pct(A["mean_win_rate"])}</b> after it, with no losing matchup.</p>
<table class="mini"><tr><th>Opponent type (30 kg)</th><th class="n">Before</th><th class="n">After</th></tr>{opp_rows}</table>
<p class="foot">Modelled, not measured: seeded Monte Carlo, {A["n_per_opponent"]:,} fights per opponent, ±2 points. Opponents are archetypes built from published designs, not copies of real robots.</p></div></div></section>''')

upg = "".join(f"<li>{u}</li>" for u in fr["upgrades"])
T, BM, WT = fr["tournament"], fr["benchmark"], fr["well_tested"]
bench_rows = "".join(f'<tr><td>{r["real_robot"].split(",")[0]}</td><td>{r["type"].split(" (")[0]}</td><td class="n">{r["real_record"]}</td><td class="n">{pct(r["model_win_rate"])}</td></tr>' for r in BM)
slides.append(f'''<section><h2>Checked against real robots</h2>
<div class="cols c2"><div>
<p class="lead">The best real 30 lb robot ever is 52–13 (80%). The top 30 average 63%. D30's simulated <b>{pct(A["mean_win_rate"])}</b> sits inside that band, not above it.</p>
<table class="mini"><tr><th>Real robot</th><th>Type in our model</th><th class="n">Real record</th><th class="n">Model</th></tr>{bench_rows}</table>
<p>The model gets the order of threats right: a hammer saw is D30's hardest fight, and a hammer saw holds the best real record.</p></div><div>
<div class="cards">
<div style="width:100%"><b>Two fixes from real failures</b><p>UIUC's Colossal Avian broke its arm gearbox and bent its forks. D30 now drives its arm through a belt stage that slips under shock, and tapers its forks 10 to 6 mm, with a spare pair.</p></div>
<div style="width:100%"><b>Five fights in a row</b><p>Arm damage carried between rounds falls by about 70%, bent forks by about half. Chance of winning a five-fight bracket: {pct(T["before"]["p_win_all"])} first draft, {pct(T["after"]["p_win_all"])} now.</p></div>
<div style="width:100%"><b>The biggest lever is testing</b><p>Real top robots lose to their own failures. Cutting unforced failures from {pct(fr["unforced_per_fight"])} to {pct(WT["unforced_per_fight"])} a fight gives {pct(WT["mean_win_rate"])} per fight and {pct(WT["p_win_5"])} for five straight wins, with no extra weight.</p></div></div></div></div>
<p class="foot">Real records: NHRL all-time 30 lb statistics (wiki.nhrl.io); Colossal Avian (Illinois Robotics); Ask Aaron lifter FAQ. Model: modelled, not measured.</p></section>''')

slides.append(f'''<section><h2>The upgrade, and where D30 is still weakest</h2><div class="cols"><div>
<h3>Four changes, still under 30 kg</h3><ol>{upg}</ol>
<p>Mass went from 28,761 g to {s["total_mass_g"]:,.0f} g, leaving {30000 - s["total_mass_g"]:,.0f} g for wiring and paint.</p></div><div>
<h3>Hardest matchups, and the plan</h3><ul>
<li><b>{hard[0][0]}: {pct(hard[0][1]["win_rate"])}.</b> Keep the drum high on the arm to meet the saw; never sit still under it.</li>
<li><b>{hard[1][0]}: {pct(hard[1][1]["win_rate"])}.</b> The skimming forks win the low edge more often; drive away from walls.</li>
<li><b>{hard[2][0]}: {pct(hard[2][1]["win_rate"])}.</b> Attack from the front only, while its bar is still spinning up.</li>
</ul><p class="foot">These are the first things to test in sparring.</p></div></div></section>''')

slides.append(f'''<section><h2>What it costs</h2>
<table class="cost"><tr><th>Item</th><th class="n">Qty</th><th class="n">₹</th><th>Where the number comes from</th></tr>{cost_rows}
<tr class="tot"><td>Total with 15% contingency</td><td></td><td class="n">{inr(tlo)}–{inr(thi)}</td><td>{lakh(tlo)} to {lakh(thi)}; first-place prize alone is ₹65,000</td></tr></table>
<p class="foot">Four lines are prices I checked on 22 Dec 2026; the rest are my estimates until we get quotes. Spares are included, so the robot can fight a second event.</p></section>''')

slides.append('''<section><h2>Build plan: 16 weeks to the robot, then the abstract</h2>
<table class="gantt">
<tr><th>Weeks</th><th>Work</th><th>Done when</th></tr>
<tr><td>1–2</td><td>Weigh and order motors, ESCs, packs; get quotes for Ti, Hardox, 7075, S7</td><td>All parts ordered, cost fixed</td></tr>
<tr><td>3–6</td><td>Waterjet, laser and CNC parts; drum turned and heat-treated</td><td>Every made part checked against the drawings</td></tr>
<tr><td>7–8</td><td>Frame, drive and arm assembly; weapon on the bench</td><td>Rolling chassis; arm lifts the robot</td></tr>
<tr><td>9–10</td><td>Wiring, radio, E-stop, ESC setup; first spin behind a shield</td><td>Full-speed spin, brake under 60 s, weight under 30 kg</td></tr>
<tr><td>11–14</td><td>Driver practice; sparring against a wedge and a spinner; fix what breaks</td><td>3 full matches with no repair needed</td></tr>
<tr><td>15</td><td>Film the video abstract; write the Techfest abstract</td><td>Abstract submitted before the deadline</td></tr>
<tr><td>16</td><td>Make spares: second drum belt, forks, rails, packs</td><td>Pit box packed</td></tr></table>
<p class="foot">To be ready for a Techfest 2027 abstract deadline around early November (it was 8 Nov in 2026), start by mid-2027 at the latest.</p></section>''')

slides.append('''<section><h2>The team: five roles</h2><div class="cards five">
<div><b>Captain and driver</b><p>Runs the schedule and drives every match. Needs hours of practice, so starts driving the chassis in week 7.</p></div>
<div><b>Mechanical lead</b><p>Owns the CAD, drawings and suppliers; checks every made part. Needs CAD and fabrication experience.</p></div>
<div><b>Electronics lead</b><p>Wiring, ESC setup, radio, E-stop and battery safety. Needs high-current DC and LiPo experience.</p></div>
<div><b>Weapon and test lead</b><p>Drum, belt and arm; runs spin tests, sparring and the fight-sim updates from what breaks. Needs Python.</p></div>
<div><b>Operations and media</b><p>Budget, sponsors, travel and the video abstract that gets us shortlisted. Needs video editing and outreach.</p></div>
</div></section>''')

slides.append('''<section><h2>Risks, and how we handle them</h2>
<table class="cost"><tr><th>Risk</th><th>Effect</th><th>What we do</th></tr>
<tr><td>Parts weigh more than the estimates</td><td>Over 30 kg</td><td>Weigh everything in week 2; drop the top guard (229 g) first, rails to 4 mm Ti second</td></tr>
<tr><td>Simulation is wrong about armour</td><td>A weak spot we didn't predict</td><td>Spar early; update the model inputs from real damage</td></tr>
<tr><td>Motor or packs out of stock</td><td>Weeks lost</td><td>Order in week 1; two listings were backorder or out of stock on 22 Dec 2026</td></tr>
<tr><td>Belt snaps in a weapon clash</td><td>No weapon for that match</td><td>Kevlar belt and guard; spare belt and 5-minute swap drill</td></tr>
<tr><td>LiPo damage</td><td>Fire, disqualification</td><td>Foam mounts, fireproof bag, charge only with the balance charger</td></tr>
<tr><td>Not shortlisted</td><td>No event</td><td>Film the drum and arm working; lead the abstract with test results</td></tr></table></section>''')

slides.append('''<section><h2>What's already done</h2><div class="cols"><div><ul>
<li><b>Full CAD</b>: STEP and DXF files for every made part, ready for suppliers.</li>
<li><b>21-page builder package</b>: bought parts, made parts, drawings, wiring, assembly, torques, ESC setup, tests, spares, safety, research.</li>
<li><b>28 automated design checks</b> in CI: weight, clearances, arm travel, rules, physics and the fight-sim result.</li>
<li><b>Physics and fight simulator</b> in Python, so every change is checked before metal is cut.</li>
<li><b>Live 3D page</b> with a fight lab: mahak867.github.io/unskinny/d30</li>
</ul></div><div><img class="big" src="../out/render_weapon_closeup.png"></div></div></section>''')

slides.append(f'''<section><h2>Draft abstract for Techfest shortlisting</h2>
<div class="abstract"><p><b>Unskinny D30</b> is a 30 kg combat robot built around a 202 mm wide S7 tool-steel drum on a powered arm. The drum stores about {s["weapon_energy_J"] / 1000:.1f} kJ at {s["weapon_rpm"]:,} rpm and reaches 90% speed in {s["spinup_90pct_s"]} s on a 12S (50.4 V) pack, and its own brake stops it in under 7 s. The arm, driven by a gearmotor through a belt stage that slips under shock, raises the drum to meet attacks from above, lifts opponents and rights the robot even with the drum stopped; the chassis is invertible. Armour is Hardox 500 at the front and rear and Ti-6Al-4V on the sides and top. We designed D30 in code: full CAD, a physics model and a fight simulator that tested it against eight opponent types and drove six armour and drive upgrades before any metal was cut, checked against the published records of real 30 lb robots. Safety: radio E-stop, a reachable main switch, a weapon lock pin and foam-mounted packs.</p></div>
<p class="foot">Draft only: update the numbers from the built robot and the video before submitting.</p></section>''')

css = '''@page{size:338.67mm 190.5mm;margin:0}
body{margin:0;font-family:"DejaVu Sans",sans-serif;color:#e8eaed;background:#0f1115}
section{width:338.67mm;height:190.5mm;box-sizing:border-box;padding:14mm 16mm;page-break-after:always;position:relative;background:#0f1115;overflow:hidden}
h1{font-size:44pt;margin:4mm 0 3mm;color:#fff} h2{font-size:22pt;margin:0 0 7mm;color:#fff;border-left:5px solid #e2632a;padding-left:4mm}
h3{font-size:13pt;color:#e2632a;margin:0 0 3mm}
.kicker{color:#e2632a;font-size:11pt;letter-spacing:.5pt}
.sub{font-size:14pt;color:#c4c8ce;line-height:1.4}
.title{display:flex}.title .l{width:52%}.title .r{width:48%;display:flex;align-items:center}.title .r img{width:100%}
.stats{display:flex;gap:6mm;margin:10mm 0}.stats div{border-top:3px solid #e2632a;padding-top:2mm;width:40mm}
.stats b{font-size:22pt;display:block;color:#fff}.stats span{font-size:9pt;color:#9aa3ad}
.foot{position:absolute;bottom:8mm;left:16mm;right:16mm;font-size:8pt;color:#8a929b}
.cols{display:flex;gap:10mm}.cols>div{flex:1}.c2>div:first-child{flex:1.15}
ul,ol{font-size:12pt;line-height:1.45;padding-left:6mm;margin:0} li{margin-bottom:2.5mm}
img.big{width:100%;border-radius:3mm}
table{border-collapse:collapse;width:100%;font-size:10.5pt}
td,th{padding:1.6mm 2.5mm;border-bottom:1px solid #2a2f36;text-align:left;vertical-align:top} th{color:#9aa3ad;font-weight:normal}
.n{text-align:right;white-space:nowrap}.hi{color:#e2632a;font-weight:bold}
.spec td:first-child{color:#9aa3ad;width:28%}.spec{font-size:11.5pt}
.mini{font-size:9.5pt}.cost{font-size:9.5pt}.src{color:#9aa3ad;font-size:8.5pt}
.tot td{font-weight:bold;border-top:2px solid #e2632a;color:#fff}
.lead{font-size:13pt;line-height:1.4;margin-top:0}
.cards{display:flex;flex-wrap:wrap;gap:5mm}.cards>div{width:94mm;background:#171a20;border-radius:3mm;padding:4mm 5mm;box-sizing:border-box}
.cards.five>div{width:57mm}.cards b{color:#e2632a;font-size:12pt}.cards p{font-size:10.5pt;line-height:1.4;margin:2mm 0 0;color:#c4c8ce}
.gantt td:first-child{color:#e2632a;font-weight:bold;width:14mm}.gantt{font-size:11pt}
.abstract{background:#171a20;border-left:4px solid #e2632a;padding:6mm 8mm;font-size:12.5pt;line-height:1.55;border-radius:2mm}
'''
html = f'<!doctype html><html><head><meta charset="utf-8"><title>Unskinny D30 team pitch</title><style>{css}</style></head><body>{"".join(slides)}</body></html>'
open(os.path.join(HERE, "deck.html"), "w").write(html)
import weasyprint  # noqa: E402
weasyprint.HTML(os.path.join(HERE, "deck.html"), base_url=HERE).write_pdf(os.path.join(HERE, "Unskinny_D30_Team_Pitch.pdf"))
print("deck:", len(slides), "slides; cost", inr(tlo), "-", inr(thi))
