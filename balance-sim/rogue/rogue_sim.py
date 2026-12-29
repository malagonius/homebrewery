"""Monte Carlo damage sim: 2024 Rogue vs Horde Rogue. Writes rogue-damage-profile.html next to this script.

Assumptions (see "balance discoveries"): two-weapon fighting (1d6 main + mod, 1d6 off-hand), Vex-style
Advantage on the 2nd attack after a hit, 4-round single-target fight. "hide" = chance a turn starts with
Advantage (hidden, Invisible for the first attack). An ally is adjacent to the target on 50% of turns
(baseline Sneak Attack, Horde Backstab).
"""
import json, random, statistics as st, os

R = random.Random(11)
FIGHTS = 3000
ROUNDS = 4
HIDES = [0.0, 0.3, 0.6, 0.8, 1.0]

def pb(l): return 2 + (l - 1) // 4
def dex(l): return 3 if l < 4 else (4 if l < 8 else 5)
def ac(l): return 13 if l < 4 else 14 if l < 5 else 15 if l < 8 else 16 if l < 10 else 17 if l < 13 else 18
def d(n, s): return sum(R.randint(1, s) for _ in range(n))

def atk(l, adv, crit_range):
    r = max(R.randint(1, 20), R.randint(1, 20)) if adv else R.randint(1, 20)
    crit = r >= crit_range
    return crit or (r != 1 and r + dex(l) + pb(l) >= ac(l)), crit

AS_WRITTEN = {1: (1, 6), 3: (2, 6), 5: (2, 8), 7: (3, 8), 9: (3, 10), 11: (4, 10), 13: (4, 12), 15: (5, 12), 17: (6, 12), 19: (7, 12)}
SUGGESTED = {1: (1, 6), 5: (1, 8), 7: (1, 10), 9: (2, 6), 11: (2, 8), 17: (2, 10)}

def dice(table, l): return table[max(x for x in table if x <= l)]

def horde(table, l, hide, rules="written"):
    """Returns damage per round for one fight.
    rules: "written" = original text (Prey on the Weak doubles every Advantage hit from lvl 14).
           "core"    = new rules: Backstab (ally next to the target -> the first attack of the turn has
                       Advantage); Prey on the Weak no longer adds Combo Points.
           "subtlety"= new rules + Ambush (+1 CP once per turn when hitting while Invisible from Hide),
                       but no Backstab from level 3 (Ambush replaces it)."""
    cp, cap = 0, (3 if l < 5 else 5)
    n, s = dice(table, l)
    crit_range = 19 if (rules == "written" and l >= 20) else 20  # new Stroke of Luck has no crit range
    rounds = []
    for rd in range(ROUNDS):
        hidden = R.random() < hide
        ally = R.random() < 0.5
        adv, invisible = hidden, hidden
        if (rules == "core" or (rules == "subtlety" and l < 3)) and ally:
            adv = True  # Backstab: ally next to the target gives the first attack Advantage
        weak_used = ambush_used = False
        total = 0
        for w in (0, 1):
            a, inv = adv, invisible
            hit, crit = atk(l, a, crit_range)
            adv = invisible = False
            if not hit:
                continue
            m = 2 if crit else 1
            dmg = d(m, 6) + (dex(l) if w == 0 else 0)
            if w == 0:
                adv = True  # Vex
            if a:
                prey = rules == "written" and l >= 14
                cp += 2 if (prey or (l >= 3 and not weak_used)) else 1
                weak_used = True
            if rules == "subtlety" and inv and l >= 3 and not ambush_used:
                cp += 1
                ambush_used = True
            if crit:
                cp += 1
            cp = min(cp, cap)
            if cp >= cap or (rd == ROUNDS - 1 and cp >= 1 and l >= 5):
                dmg += d(m * n * cp, s)
                cp = 0
            total += dmg
        rounds.append(total)
    return rounds

def baseline(l, hide):
    sa = (l + 1) // 2
    rounds = []
    for _ in range(ROUNDS):
        adv = R.random() < hide
        ally = R.random() < 0.5
        used, total = False, 0
        for w in (0, 1):
            a = adv
            hit, crit = atk(l, a, 20)
            adv = False
            if not hit:
                continue
            m = 2 if crit else 1
            dmg = d(m, 6) + (dex(l) if w == 0 else 0)
            if w == 0:
                adv = True
            if not used and (a or ally):
                dmg += d(m * sa, 6)
                used = True
            total += dmg
        rounds.append(total)
    return rounds

BUILDS = {
    "baseline": lambda l, h: baseline(l, h),
    "written": lambda l, h: horde(AS_WRITTEN, l, h, "written"),
    "core": lambda l, h: horde(SUGGESTED, l, h, "core"),
    "subtlety": lambda l, h: horde(SUGGESTED, l, h, "subtlety"),
}

def pct(sorted_vals, p): return sorted_vals[min(len(sorted_vals) - 1, int(p * len(sorted_vals)))]

def run():
    data = {}
    for hide in HIDES:
        hk = str(int(hide * 100))
        data[hk] = {}
        for l in range(1, 21):
            cell = {}
            for name, fn in BUILDS.items():
                fights = [fn(l, hide) for _ in range(FIGHTS)]
                turns = sorted(x for f in fights for x in f)
                mean = st.mean(turns)
                cell[name] = {
                    "mean": round(mean, 2),
                    "sd": round(st.pstdev(turns), 2),
                    "p10": pct(turns, 0.10), "p50": pct(turns, 0.50), "p90": pct(turns, 0.90),
                    "max": turns[-1],
                    "low": round(sum(1 for x in turns if x < 0.5 * mean) / len(turns), 3),
                    "byRound": [round(st.mean(f[i] for f in fights), 2) for i in range(ROUNDS)],
                    "turns": turns[:: max(1, len(turns) // 2000)],
                }
            data[hk][l] = cell
        print("done hide", hk)
    return data

if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data = run()
    with open(os.path.join(os.path.dirname(here), "template.html"), encoding="utf-8") as f:
        html = f.read().replace("/*DATA*/null", json.dumps(data, separators=(",", ":")))
    out = os.path.join(here, "rogue-damage-profile.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", out)
