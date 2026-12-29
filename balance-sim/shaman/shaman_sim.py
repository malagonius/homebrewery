"""Monte Carlo damage sim: Horde Shaman vs 2024 half casters (Paladin, Ranger).
Writes shaman-damage-profile.html next to this script.

Assumptions (see "balance discoveries"): main stat +3/+4/+5 at levels 1/4/8, target AC 13 -> 18,
target saving throw bonus +1 -> +5, 4-round single-target fight. Static auras (totems, Conjure Elemental)
catch the target on 70% of its turns (always while it is Restrained by them).

Resource modes:
  none  - at-will only: attacks, cantrips, Lesser Totems, always-on features.
  slots - spell slots may be spent (no per-rest class features).
  all   - spell slots + every per-rest feature (Awakening, Channel Divinity, Storm Keeper, Primal Totem...).
For each Shaman build/level/mode the sim tries several resource plans and keeps the best one (an optimizing
player); the chosen plan is shown in the report.
"""
import itertools
import json
import os
import random
import statistics as st

R = random.Random(7)
FIGHTS = 2000
SEARCH_FIGHTS = 250
ROUNDS = 4
MODES = ["none", "slots", "all"]
AURA_UPTIME = 0.7

SLOTS = {1: [2], 2: [2], 3: [3], 4: [3], 5: [4, 2], 6: [4, 2], 7: [4, 3], 8: [4, 3], 9: [4, 3, 2], 10: [4, 3, 2],
         11: [4, 3, 3], 12: [4, 3, 3], 13: [4, 3, 3, 1], 14: [4, 3, 3, 1], 15: [4, 3, 3, 2], 16: [4, 3, 3, 2],
         17: [4, 3, 3, 3, 1], 18: [4, 3, 3, 3, 1], 19: [4, 3, 3, 3, 2], 20: [4, 3, 3, 3, 2]}


def pb(l): return 2 + (l - 1) // 4
def stat(l): return 3 if l < 4 else (4 if l < 8 else 5)
def cha(l): return 2 if l < 12 else (3 if l < 16 else 4)
def ac(l): return 13 if l < 4 else 14 if l < 5 else 15 if l < 8 else 16 if l < 10 else 17 if l < 13 else 18
def tsave(l): return 1 + (l - 1) // 4
def dc(l): return 8 + pb(l) + stat(l)
def d(n, s): return sum(R.randint(1, s) for _ in range(n))
def cantrip_dice(l): return 1 if l < 5 else 2 if l < 11 else 3 if l < 17 else 4
def slot_pool(l): return [lvl + 1 for lvl, n in enumerate(SLOTS[l]) for _ in range(n)]


def attack(bonus, l, adv=False):
    r = max(R.randint(1, 20), R.randint(1, 20)) if adv else R.randint(1, 20)
    crit = r == 20
    return crit or (r != 1 and r + bonus >= ac(l)), crit


def fails_save(l): return R.randint(1, 20) + tsave(l) < dc(l)


def take(pool, min_level=1, high=True):
    ok = [s for s in pool if s >= min_level]
    if not ok:
        return 0
    s = max(ok) if high else min(ok)
    pool.remove(s)
    return s


# ---------------------------------------------------------------- baselines

def paladin(l, mode, _opts=None):
    """Devotion Paladin, longsword + shield, Dueling. Divine Smite on the first hit of each turn (highest slot).
    all: + free Paladin's Smite, Sacred Weapon (+Cha to hit) from 3, Holy Nimbus at 20."""
    pool = slot_pool(l) if mode != "none" else []
    if mode == "all" and l >= 2:
        pool.append(1)
    sacred = mode == "all" and l >= 3
    nimbus = mode == "all" and l >= 20
    rounds = []
    for rd in range(ROUNDS):
        total, smote = 0, nimbus and rd == 0  # round 1 Bonus Action used to start Holy Nimbus
        bonus = stat(l) + pb(l) + (cha(l) if sacred else 0)
        for _ in range(2 if l >= 5 else 1):
            hit, crit = attack(bonus, l)
            if not hit:
                continue
            m = 2 if crit else 1
            dmg = d(m, 8) + stat(l) + 2 + (d(m, 8) if l >= 11 else 0)
            if not smote and pool:
                dmg += d(m * (take(pool) + 1), 8)
                smote = True
            total += dmg
        if nimbus:
            total += cha(l) + pb(l)
        rounds.append(total)
    return rounds


def ranger(l, mode, _opts=None):
    """Hunter Ranger, longbow, Archery. Hunter's Mark from round 1 (slot or Favored Enemy use), Colossus Slayer."""
    hm = mode != "none"
    die = 10 if l >= 20 else 6
    damaged, rounds = False, []
    for _ in range(ROUNDS):
        total, cs = 0, False
        for _ in range(2 if l >= 5 else 1):
            hit, crit = attack(stat(l) + pb(l) + 2, l, adv=hm and l >= 17)
            if not hit:
                continue
            m = 2 if crit else 1
            dmg = d(m, 8) + stat(l) + (d(m, die) if hm else 0)
            if l >= 3 and damaged and not cs:
                dmg += d(m, 8)
                cs = True
            damaged = True
            total += dmg
        rounds.append(total)
    return rounds


# ---------------------------------------------------------------- shaman as written

AFFINITY = {"elemental": ["Fire", "Air", "Earth"], "enhancement": ["Air", "Fire", "Earth"],
            "restoration": ["Water", "Fire", "Earth"]}
SPIRIT_ELEMENT = {"elemental": "Air", "enhancement": "Earth", "restoration": "Water"}
VALUE = {"searing": 0, "magma": 1, "windfury": 2, "spirit": 3, "primal": 4}


def affinities(spec, l):
    n = 0 if l < 3 else 1 if l < 7 else 2 if l < 14 else 3
    return AFFINITY[spec][:n]


def active_cap(spec, l):
    return (1 if l < 5 else 2 if l < 11 else 3 if l < 17 else 4) + (1 if spec == "restoration" and l >= 3 else 0)


def awakenings(l): return 0 if l < 3 else 2 if l < 7 else 3 if l < 15 else 4
def fury_level(spec, l): return spec == "elemental" and l >= 5


CHANGES = {
    "totem_core": "Pulses replace attacks of the Attack action, work on the turn the totem is planted, no Bonus Action Pulse, every totem planted as a Bonus Action",
    "columns": "No Totems Known / Active Totems columns: one Greater Totem at a time (Restoration two)",
    "high_level": "No Elemental Spirit totem, no Searing Smite or Conjure Minor Elementals, Primal Totem = level 5 Conjure Elemental with Concentration",
    "extra_attack": "Extra Attack at level 5 for every Shaman",
    "slot_riders": "Overload and a new Enhancement Stormstrike deal (slot level + 1)d6",
    "numbers": "Searing caps at 2d6, Liquid Magma (slot level - 1)d6 without Wis, Windfury's extra attack adds no modifier",
    "flametongue": "Flametongue deals an extra 1d4 from 5, 1d6 from 11",
    "fury_dice": "Elemental Fury: Searing's die becomes a d10, and from 5 its Pulse deals one extra die (no Bonus Action Pulse)",
}
APPLIED = frozenset(CHANGES) - {"extra_attack"}  # the changes written into the class text


def shaman(spec, l, mode, opts, v2=frozenset()):
    """One fight, returns damage per round. v2 = set of CHANGES keys to apply on top of the written rules."""
    W, P = stat(l), pb(l)
    core, few, trims = "totem_core" in v2, "columns" in v2, "high_level" in v2
    nums = "numbers" in v2
    pool = slot_pool(l) if mode != "none" else []
    awak = awakenings(l) if mode == "all" else 0
    awak_level = min(3, len(SLOTS[l]))  # an Awakening use counts as your highest slot, max level 3
    aff = affinities(spec, l)
    elem, enh, resto = spec == "elemental", spec == "enhancement", spec == "restoration"
    fury = elem and l >= 3
    overload = fury and mode != "none"
    stormstrike = "slot_riders" in v2 and enh and l >= 3 and mode != "none"
    wb, wm = (W + P, W) if (enh and l >= 3) else (2 + P, 2)
    n_att = 2 if l >= 5 and (enh or "extra_attack" in v2) else 1
    if "flametongue" in v2:
        flametongue = (0 if l < 5 else 4 if l < 11 else 6) if enh else 0
    else:
        flametongue = (8 if l >= 10 else 4) if (enh and l >= 2) else 0
    smite_die = 6 if "slot_riders" in v2 else 8
    has_cantrip = l >= 2 and not enh
    sear_dice = 1 if l < 11 else 2 if (l < 17 or nums) else 3
    sear_die = 10 if (fury and "fury_dice" in v2) else 6
    if "fury_dice" in v2 and fury_level(spec, l):
        sear_dice += 1
    greater_cap = (2 if resto and l >= 3 else 1) if few else 99
    total_cap = 99 if few else active_cap(spec, l)

    totems = {}  # name -> {"el": element, "since": round planted, "lvl": slot level}
    restrained = primal_used = storm = ascended = False
    burn = cme = 0
    rounds = []

    def element_of(name):
        return {"searing": "Fire", "magma": "Fire", "windfury": "Air", "spirit": SPIRIT_ELEMENT[spec],
                "primal": "Fire" if elem else "Air"}[name]

    def exempt(name):  # Elemental Fury: Searing ignores the totem limits
        return name == "searing" and fury

    def can_plant(name):
        el = element_of(name)
        drop = [n for n, t in totems.items() if t["el"] == el and not exempt(n) and not exempt(name)]
        if any(VALUE[n] >= VALUE[name] for n in drop):
            return False, []
        for counts, cap in ((lambda n: not exempt(n), total_cap), (lambda n: n != "searing", greater_cap)):
            kept = [n for n in totems if n not in drop and counts(n)]
            if len(kept) + (1 if counts(name) else 0) > cap:
                cheapest = min(kept, key=VALUE.get) if kept else None
                if cheapest is None or VALUE[cheapest] >= VALUE[name]:
                    return False, []
                drop.append(cheapest)
        return True, drop

    for rd in range(ROUNDS):
        total = 0
        ba_used = action_used = slot_spell = False
        adv = restrained

        # ---- setup: plants and buffs (one Bonus Action per turn)
        wants = []
        if not trims and opts.get("spirit") and l >= 17:
            wants.append("spirit")
        if opts.get("primal") and l >= 18 and not resto:
            wants.append("primal")
        if opts.get("windfury") and enh and l >= 9:
            wants.append("windfury")
        wants += ["magma", "searing"] if opts.get("totem_first") else ["searing", "magma"]
        if not opts.get("magma") or mode == "none":
            wants.remove("magma")
        for name in wants:
            if name in totems or (name == "windfury" and "primal" in totems):
                continue
            ok, drop = can_plant(name)
            if not ok:
                continue
            if name in ("searing", "primal"):
                if ba_used or (name == "primal" and primal_used):
                    continue
                lvl = (5 if trims else 7) if name == "primal" else 0
                primal_used = primal_used or name == "primal"
                ba_used = True
            else:
                need = {"magma": 1, "windfury": 3, "spirit": 5}[name]
                affine = element_of(name) in aff
                uses_ba = affine or core
                if slot_spell or (ba_used if uses_ba else action_used):
                    continue
                if affine and awak and awak_level >= need:
                    awak -= 1
                    lvl = awak_level
                else:
                    lvl = take(pool, need)
                    if not lvl:
                        continue
                    slot_spell = True
                if uses_ba:
                    ba_used = True
                else:
                    action_used = True
            for n in drop:
                del totems[n]
            totems[name] = {"el": element_of(name), "since": rd, "lvl": lvl}
        if opts.get("storm") and fury and l >= 13 and not storm and not ba_used and awak:
            awak -= 1
            storm = ba_used = True
        if opts.get("ascend") and l >= 20 and not ascended and not ba_used:
            ascended = ba_used = True

        # ---- action
        sear_ready = "searing" in totems and (core or totems["searing"]["since"] < rd)
        flags = {"overload": False, "storm": False}

        def pulse():
            hit, crit = attack(W + P, l, adv)
            if not hit:
                return 0
            m = 2 if crit else 1
            dmg = d(m * sear_dice, sear_die) + (W if fury else 0) + (d(m * cme, 8) if cme else 0)
            if overload and not flags["overload"] and pool:
                dmg += d(m * (take(pool) + 1), smite_die)
                flags["overload"] = True
            if storm and not flags["storm"]:
                dmg += d(m * 2, 8)
                flags["storm"] = True
            return dmg

        hits, choice = [], None
        if not action_used:
            if opts.get("cme") and not cme and not slot_spell and l >= 13 and any(s >= 4 for s in pool):
                cme, slot_spell = take(pool, 4) - 2, True
            elif core and not enh:
                options = {"weapon": n_att * (6.5 if not fury else 4.5 + 2)}
                if has_cantrip:
                    options["cantrip"] = 4.5 * cantrip_dice(l)
                if sear_ready:
                    options["pulse"] = n_att * ((sear_die + 1) / 2 * sear_dice + (W if fury else 0)) + (99 if overload else 0)
                choice = max(options, key=options.get)
            elif not core and fury and sear_ready:
                choice = "pulse"
            elif enh or not has_cantrip:
                choice = "weapon"
            else:
                choice = "cantrip"

            if choice == "pulse":
                for _ in range(n_att if core else 1):
                    total += pulse()
            elif choice == "cantrip":
                hit, crit = attack(W + P, l, adv)
                if hit:
                    m = 2 if crit else 1
                    total += d(m * cantrip_dice(l), 8) + (d(m * cme, 8) if cme else 0)
            elif choice == "weapon":
                attacks, extra, struck, i = n_att, False, False, 0
                skyfury = enh and "primal" in totems
                while i < attacks:
                    i += 1
                    hit, crit = attack(wb, l, adv)
                    if not hit:
                        continue
                    m = 2 if crit else 1
                    windfury_swing = nums and extra and i == attacks and not skyfury  # no ability modifier
                    dmg = d(m, 8) + (0 if windfury_swing else wm) + (d(m * cme, 8) if cme else 0) + (d(m, 6) if skyfury else 0)
                    if flametongue and not hits:
                        dmg += d(m, flametongue)
                    if stormstrike and not struck and pool:
                        dmg += d(m * (take(pool) + 1), 6)
                        struck = True
                    hits.append(m)
                    if not extra and ("windfury" in totems or skyfury):
                        attacks, extra = attacks + 1, True
                    total += dmg

        # ---- Bonus Action damage
        if not ba_used:
            if opts.get("smite") and hits and not slot_spell and pool and not burn:
                burn = take(pool)
                total += d(hits[0] * burn, 6)
            elif sear_ready and not core:
                total += pulse()
        if ascended and "searing" in totems:
            total += pulse()

        # ---- target's turn
        if burn:
            total += d(burn, 6)
            if not fails_save(l):
                burn = 0
        for name in ("spirit", "primal"):
            if name in totems and not (name == "primal" and enh):
                if restrained:
                    if fails_save(l):
                        total += d(4, 8)
                    else:
                        restrained = False
                elif R.random() < AURA_UPTIME and fails_save(l):
                    total += d(8 + max(0, totems[name]["lvl"] - 5), 8)
                    restrained = True
        if "magma" in totems and (restrained or R.random() < AURA_UPTIME):
            dmg = d(max(1, totems["magma"]["lvl"] - 1) if nums else totems["magma"]["lvl"] + 1, 6) + (W if (fury and l >= 10 and not nums) else 0)
            total += dmg if fails_save(l) else dmg // 2
        rounds.append(total)
    return rounds


def shaman_options(spec, l, mode, v2):
    if mode == "none":
        return [{}]
    trims = "high_level" in v2
    keys = ["magma", "totem_first"]
    if l >= 17 and not trims:
        keys.append("spirit")
    if l >= 13 and not trims:
        keys.append("cme")
    if spec == "enhancement":
        if not trims:
            keys.append("smite")
        if l >= 9:
            keys.append("windfury")
    if mode == "all":
        if spec == "elemental" and l >= 13:
            keys.append("storm")
        if l >= 18 and spec != "restoration":
            keys.append("primal")
        if l >= 20:
            keys.append("ascend")
    plans = [dict(zip(keys, combo)) for combo in itertools.product([False, True], repeat=len(keys))]
    if trims:  # Primal Totem needs Concentration, so it cannot run beside Conjure Minor Elementals
        plans = [p for p in plans if not (p.get("primal") and p.get("cme"))]
    return plans


def plan_label(opts):
    names = {"magma": "Liquid Magma", "windfury": "Windfury", "spirit": "Elemental Spirit",
             "cme": "Conjure Minor Elementals", "smite": "Searing Smite", "storm": "Storm Keeper",
             "primal": "Primal Totem", "ascend": "Ascendance", "totem_first": "Greater Totem before Searing"}
    used = [v for k, v in names.items() if opts.get(k)]
    return ", ".join(used) if used else "-"


RULESETS = {"": frozenset(), "_v2": APPLIED}
SHAMANS = {f"{spec}{suffix}": (spec, rules)
           for suffix, rules in RULESETS.items() for spec in ("elemental", "enhancement", "restoration")}
BUILDS = {"paladin": lambda l, m, o: paladin(l, m), "ranger": lambda l, m, o: ranger(l, m)}
BUILDS.update({name: (lambda spec, v2: lambda l, m, o: shaman(spec, l, m, o, v2))(*sv) for name, sv in SHAMANS.items()})


def best_plan(name, l, mode):
    if name not in SHAMANS:
        return {}
    spec, v2 = SHAMANS[name]
    options = shaman_options(spec, l, mode, v2)
    if len(options) == 1:
        return options[0]
    scores = [st.mean(sum(BUILDS[name](l, mode, o)) for _ in range(SEARCH_FIGHTS)) for o in options]
    return options[scores.index(max(scores))]

def pct(vals, p): return vals[min(len(vals) - 1, int(p * len(vals)))]


def run():
    data = {}
    for mode in MODES:
        data[mode] = {}
        for l in range(1, 21):
            cell = {}
            for name, fn in BUILDS.items():
                opts = best_plan(name, l, mode)
                fights = [fn(l, mode, opts) for _ in range(FIGHTS)]
                turns = sorted(x for f in fights for x in f)
                mean = st.mean(turns)
                cell[name] = {
                    "mean": round(mean, 2), "sd": round(st.pstdev(turns), 2),
                    "p10": pct(turns, 0.10), "p50": pct(turns, 0.50), "p90": pct(turns, 0.90), "max": turns[-1],
                    "low": round(sum(1 for x in turns if x < 0.5 * mean) / len(turns), 3),
                    "byRound": [round(st.mean(f[i] for f in fights), 2) for i in range(ROUNDS)],
                    "turns": turns[:: max(1, len(turns) // 1500)],
                    "plan": plan_label(opts) if name in SHAMANS else "",
                }
            data[mode][l] = cell
        print("done", mode)
    return data


def summary(data):
    names = list(BUILDS)
    for mode in MODES:
        print(f"\n== {mode} ==  (DPR, x Paladin)")
        print("lvl " + " ".join(f"{n[:14]:>15}" for n in names))
        for l in range(1, 21):
            c = data[mode][l]
            base = c["paladin"]["mean"]
            print(f"{l:>3} " + " ".join(f"{c[n]['mean']:>7.1f} x{c[n]['mean'] / base:4.2f} " for n in names))


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    data = run()
    summary(data)
    with open(os.path.join(here, "template.html"), encoding="utf-8") as f:
        html = f.read().replace("/*DATA*/null", json.dumps(data, separators=(",", ":")))
    out = os.path.join(here, "shaman-damage-profile.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", out)
