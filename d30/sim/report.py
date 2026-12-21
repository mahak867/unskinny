"""HTML for the fight-simulation and evidence sections, shared by the page and the builder pack.
Everything from fight_results.json is MODELLED; the real records are published 30 lb results."""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = 11   # first source number used here; research.html lists [11]..[20]


def pct(x):
    return f"{x * 100:.0f}%"


def load():
    return json.load(open(os.path.join(ROOT, "out", "fight_results.json")))


def fight_html(fr, img="fight_results.png", h="h2", n_cls=""):
    B, M, A, T = fr["before"], fr["pr9"], fr["after"], fr["tournament"]
    nf = A["n_per_opponent"] * len(A["by_opponent"])
    rows = "".join(f'<tr><td>{n}</td><td{n_cls}>{pct(B["by_opponent"][n]["win_rate"])}</td>'
                   f'<td{n_cls}><b>{pct(A["by_opponent"][n]["win_rate"])}</b> ±{A["by_opponent"][n]["ci95"] * 100:.0f}</td>'
                   f'<td>{next(iter(A["by_opponent"][n]["losses_by"]), "–")}</td></tr>' for n in A["by_opponent"])
    bench = "".join(f'<tr><td>{r["type"]}</td><td{n_cls}>{pct(r["model_win_rate"])}</td><td>{r["real_robot"]}</td>'
                    f'<td{n_cls}>{r["real_record"]} ({pct(r["real_win_rate"])})</td></tr>' for r in fr["benchmark"])
    up1 = "".join(f"<li>{u}</li>" for u in fr["upgrades"])
    up2 = "".join(f"<li>{u}</li>" for u in fr["evidence_upgrades"])
    wt = fr["well_tested"]
    dmg = lambda k: T[k]["damage_carried"]
    return f'''<{h}>Fight simulation, checked against real 30 lb records</{h}>
  <p><b>Modelled, not a real test.</b> No D30 has been built or fought. This is a seeded Monte Carlo simulation: {nf:,} three-minute fights per version against eight 30 kg opponent types built from published designs. It ranks weaknesses; it does not predict a bracket.</p>
  <p><b>Round 1, the simulator's own findings.</b> D30 as first drawn won {pct(B["mean_win_rate"])}. Wedges and flippers got under its 1 mm forks and pushed it into hazards, horizontal spinners breached the side rails, an overhead saw breached the top, and belts snapped in weapon clashes. Four changes took it to {pct(M["mean_win_rate"])}:</p>
  <ol>{up1}</ol>
  <p><b>Round 2, what real robots say.</b> I then read the public records of real 30 lb (13.6 kg) robots [{SRC}] and builders' write-ups. Two failures D30 shares with real robots were not in the simulator: a drum arm's gearbox breaking from weapon shock, as on UIUC's Colossal Avian, whose builders say a slipping clutch is required [{SRC + 3}], and forks bending, which made the same team thicken theirs. Ask Aaron's lifter guide gives the fix for the first: an external 4:1 belt stage set to slip cuts the shock reaching the gearbox by 4× [{SRC + 4}]. I added both failures to the simulator, then two changes. D30 now weighs {fr["mass_g"]:,} g, {(30000 - fr["mass_g"]) / 1000:.2f} kg under the limit:</p>
  <ol>{up2}</ol>
  <p>In single fights these barely move the number: {pct(M["mean_win_rate"])} before, <b>{pct(A["mean_win_rate"])}</b> after. Their value is across a tournament, where damage carries from round to round. Over a five-fight knockout, arm-drive damage carried into the next round falls from {dmg("pr9").get("arm", 0)} to {dmg("after").get("arm", 0)} cases in {T["after"]["n"]:,} simulated runs, and bent forks from {dmg("pr9").get("fork", 0)} to {dmg("after").get("fork", 0)}. The chance of winning all five fights goes {pct(T["before"]["p_win_all"])} (first draft), {pct(T["pr9"]["p_win_all"])} (round 1), <b>{pct(T["after"]["p_win_all"])}</b> (now).</p>
  <img src="{img}" alt="D30 simulated win rate by opponent, first draft and now" style="width:100%;border-radius:8px">
  <div class="tbl"><table>
    <thead><tr><th>Opponent (30 kg archetype)</th><th>First draft</th><th>Now (95% range)</th><th>Main way D30 still loses</th></tr></thead>
    <tbody>{rows}</tbody></table></div>
  <p><b>Is the model believable?</b> Two checks against the real records [{SRC}]. First, its ceiling: the top 30 robots in NHRL's 30 lb class have won 511 of 809 fights (63%), and the best, MegatRON, an articulated hammer saw, is 52-13 (80%) [{SRC + 2}]. So the simulator now includes a {pct(fr["unforced_per_fight"])} chance per fight of an unforced failure (radio, speed controller, wiring or driver error), set so D30's {pct(A["mean_win_rate"])} sits inside that 63-80% band rather than above it. Second, the opponents. Run as the subject, each archetype wins about half its simulated fights, while the best real robot of each type does better:</p>
  <div class="tbl"><table>
    <thead><tr><th>Archetype in the model</th><th>Model win rate</th><th>Real 30 lb robot of that type</th><th>Real record</th></tr></thead>
    <tbody>{bench}</tbody></table></div>
  <p>The gap is driving, build quality and practice, which the model does not have. It does get the order of threats right: the hammer saw is D30's hardest matchup in the model, and a hammer saw holds the best real 30 lb record. The other lesson from the records is that the best robots lose to themselves: ARES, an MIT S7 vertical beater with a belt drive, very close to D30, is 34-16 with 12 knockout losses [{SRC + 1}]. If the team cuts unforced failures from {pct(fr["unforced_per_fight"])} to {pct(wt["unforced_per_fight"])} per fight with sparring and a pit checklist, the model gives {pct(wt["mean_win_rate"])} per fight and {pct(wt["p_win_5"])} for five straight wins, with no extra weight.</p>
  <p style="font-size:.85rem">Unmeasured inputs that matter most: armour breach energy per material, ground-game height, hit-zone odds, hazard odds, the stuck rate, arm and fork damage odds and the unforced-failure rate. Code: <code>d30/sim/fights.py</code>. First real test: spar against a wedge and a horizontal spinner, then update the inputs from what breaks.</p>'''


SOURCES = [
    ("https://wiki.nhrl.io/wiki/index.php/NHRL:Stats:All-Time-30lb", "NHRL all-time 30 lb statistics (records, knockouts, knocked out)"),
    ("https://wiki.nhrl.io/wiki/index.php?title=ARES", "ARES, NHRL wiki: S7 vertical beater, poly-V belt, 4WD, 6061 + UHMW + Ti body"),
    ("https://wiki.nhrl.io/wiki/index.php/MegatRON", "MegatRON, NHRL wiki: articulated hammer saw, 52-13"),
    ("https://irobotics.illinois.edu/w/index.php/Colossal_Avian", "Colossal Avian, Illinois Robotics: arm gearbox and fork failures"),
    ("https://runamok.tech/AskAaron/lifter_FAQ.html", "Ask Aaron: lifter FAQ (slipping belt as torque limiter, external reduction, end stops)"),
    ("https://runamok.tech/AskAaron/weapon2.html", "Ask Aaron: weapon FAQ part 2 (bite, hub bearings)"),
    ("https://runamok.tech/RunAmok/weapon_2016.html", "Ask Aaron: win rate by weapon type, smaller classes"),
    ("https://nhrl.io/2024-world-champs-30lb", "NHRL 2024 30 lb world championship spotlight"),
    ("https://flipsky.net/products/75200-pro-84v-with-aluminum-pcb", "Flipsky 75200 Pro speed controller: ratings and setup warnings"),
    ("https://wiki.nhrl.io/wiki/index.php/Common_Robot_Types", "NHRL wiki: common robot types (drum strengths and wear)"),
]


def sources_html():
    return "".join(f'<li value="{SRC + i}"><a href="{u}">{t}</a></li>' for i, (u, t) in enumerate(SOURCES))
