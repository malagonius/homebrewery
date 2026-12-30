"""Monte Carlo balance sim: homebrew Druid (half caster) vs 2024 half casters (Paladin, Ranger).
Writes druid-damage-profile.html next to this script.

Assumptions (see "balance discoveries"): Wisdom / main stat +3/+4/+5 at levels 1/4/8, target AC 13 -> 18,
target saving throw bonus +1 -> +5, 4-round single-target fight. Moonbeam catches the target on 70% of its turns.

Resource modes:
  none  - at-will only: attacks, cantrips, Shillelagh, Clearcasting procs.
  slots - spell slots may be spent (no per-rest class features, so no Incarnation).
  all   - spell slots + every per-rest feature (Incarnation, Celestial Alignment, Paladin Channel Divinity...).

Start scenarios (Incarnation needs you to be shapeshifted first, and Shapeshift is a Magic action):
  ready - the Druid walks around in a CR 0 form, so round 1 is: Bonus Action Incarnation, then attack.
  cold  - round 1 is: Magic action Shapeshift, Bonus Action Incarnation, no attack.

Druid reading of the current draft (druid/druid):
  * Primal Strikes: Wild 2d6 (level 2), Cat 2d8, Bear 1d8, Owlkin 1d6, Treant 1d8, + Wisdom. Shillelagh can still be
    used in a form if its die is bigger (you keep your equipment).
  * Extra Attack at 5 for Feral and Guardian only.
  * Clearcasting: 1d12, 12 (11-12 in Incarnation); from level 11, 11-12 and 2d12 in Incarnation. Lasts until the end of
    your next turn. The free spell is the highest-level spell you have slots for (the text has no level cap).
  * Generic damage spell (no exact spell list yet): (spell level + 1)d10, save for half (DMG single-target guideline).
  * Balance Eclipse: random at the start of the fight, switches after each level 1+ spell (rule from the first draft;
    the current text has no switching rule). Lunar = +1 spell level (max 6). Solar = cast with a slot one lower and lose
    one level of upcast benefit, so it is neutral for damage. Celestial Alignment (both Eclipses) = +2 levels, no switch.
  * Feral: Hunter's Mark (slot or Clearcasting), Primal Weaving (7) replaces an attack with the Clearcasting spell,
    Shred (11) gives Disadvantage on that save, Pounce (15) adds one Primal Strike after a Clearcasting spell.
For each Druid build/level/mode the sim tries several resource plans and keeps the best one.
"""
import itertools
import os
import random
import statistics as st

R = random.Random(11)
FIGHTS = 2000
SEARCH_FIGHTS = 200
ROUNDS = 4
MODES = ["none", "slots", "all"]
SCENARIOS = ["ready", "cold"]
AURA_UPTIME = 0.7
CLEARCASTING = True  # set to False to measure how much damage Clearcasting adds
SPECS = ["feral", "guardian", "balance", "restoration"]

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
def top_spell(l): return len(SLOTS[l])
def avg(die): return die[0] * (die[1] + 1) / 2


def attack(bonus, l, adv=False):
    r = max(R.randint(1, 20), R.randint(1, 20)) if adv else R.randint(1, 20)
    crit = r == 20
    return crit or (r != 1 and r + bonus >= ac(l)), crit


def fails_save(l): return R.randint(1, 20) + tsave(l) < dc(l)
def p_hit(bonus, l): return min(0.95, max(0.05, (21 - (ac(l) - bonus)) / 20))
def p_fail(l): return min(1.0, max(0.0, (dc(l) - tsave(l) - 1) / 20))


def take(pool, min_level=1, high=True):
    ok = [s for s in pool if s >= min_level]
    if not ok:
        return 0
    s = max(ok) if high else min(ok)
    pool.remove(s)
    return s


# ---------------------------------------------------------------- baselines (same as shaman_sim.py)

def paladin(l, mode, _opts=None, _scenario=None):
    """Devotion Paladin, longsword + shield, Dueling. Divine Smite on the first hit of each turn (highest slot).
    all: + free Paladin's Smite, Sacred Weapon (+Cha to hit) from 3, Holy Nimbus at 20."""
    pool = slot_pool(l) if mode != "none" else []
    if mode == "all" and l >= 2:
        pool.append(1)
    sacred = mode == "all" and l >= 3
    nimbus = mode == "all" and l >= 20
    rounds = []
    for rd in range(ROUNDS):
        total, smote = 0, nimbus and rd == 0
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


def ranger(l, mode, _opts=None, _scenario=None):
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


# ---------------------------------------------------------------- druid as written

FORM_DIE = {"wild": (2, 6), "feral": (2, 8), "guardian": (1, 8), "balance": (1, 6), "restoration": (1, 8)}


def form_die(spec, l): return FORM_DIE["wild"] if l < 3 else FORM_DIE[spec]
def shillelagh_die(l): return (1, 8) if l < 5 else (1, 10) if l < 11 else (1, 12) if l < 17 else (2, 6)
def extra_attack(spec, l): return spec in ("feral", "guardian") and l >= 5


def clear_chance(l, in_form):
    """Omen of Clarity: chance to gain Clearcasting on one roll."""
    if l < 2 or not CLEARCASTING:
        return 0.0
    if l < 11:
        return 2 / 12 if in_form else 1 / 12
    return 1 - (10 / 12) ** 2 if in_form else 2 / 12


def blast_avg(level, l):
    return (level + 1) * 5.5 * (p_fail(l) + (1 - p_fail(l)) / 2)


class DruidFight:
    def __init__(self, spec, l, mode, opts, scenario):
        self.spec, self.l, self.mode, self.opts = spec, l, mode, opts
        self.wis = stat(l)
        self.to_hit = stat(l) + pb(l)
        self.pool = slot_pool(l) if mode != "none" else []
        self.use_form = mode == "all" and l >= 2 and opts.get("incarnate", False)
        self.shifted = scenario == "ready"
        self.in_form = False
        self.aligned = False
        self.shillelagh = False
        self.hm = False
        self.beam = 0
        self.clear_until = -1
        self.lunar = R.random() < 0.5
        self.procced = False
        self.slot_used = False

    # --- small helpers
    def eclipse_bonus(self):
        if self.spec != "balance" or self.l < 3:
            return 0
        if self.aligned:
            return 2
        return 1 if self.lunar else 0

    def after_levelled_spell(self):
        if self.spec == "balance" and self.l >= 3 and not self.aligned:
            self.lunar = not self.lunar

    def omen(self, rd):
        """Roll Omen of Clarity once per turn."""
        if self.procced or self.l < 2:
            return
        self.procced = True
        if R.random() < clear_chance(self.l, self.in_form):
            self.clear_until = rd + 1

    def has_clear(self, rd): return self.clear_until >= rd

    def melee_die(self):
        dice = [(1, 6)]  # quarterstaff with Strength +0
        if self.shillelagh:
            dice.append(shillelagh_die(self.l))
        if self.in_form:
            dice.append(form_die(self.spec, self.l))
        return max(dice, key=avg)

    def melee_bonus(self):
        # Shillelagh and Primal Strikes use Wisdom; a plain quarterstaff uses Strength +0
        return self.to_hit if (self.shillelagh or self.in_form) else pb(self.l)

    def melee_dmg_mod(self):
        return self.wis if (self.shillelagh or self.in_form) else 0

    def attack_action_avg(self):
        n = 2 if extra_attack(self.spec, self.l) else 1
        per_hit = avg(self.melee_die()) + self.melee_dmg_mod() + (3.5 if self.hm else 0)
        return n * p_hit(self.melee_bonus(), self.l) * per_hit

    def cantrip_avg(self):
        bonus = self.wis if (self.spec == "balance" and self.in_form and self.l >= 3) else 0
        return p_hit(self.to_hit, self.l) * (cantrip_dice(self.l) * 4.5 + bonus)

    def wants_melee(self):
        if self.spec in ("feral", "guardian"):
            return True
        best_melee = max(avg(shillelagh_die(self.l)), avg(form_die(self.spec, self.l)) if self.in_form else 0)
        return p_hit(self.to_hit, self.l) * (best_melee + self.wis) > self.cantrip_avg()

    def blast(self, level, rd, disadv=False):
        failed = fails_save(self.l) or (disadv and fails_save(self.l))
        dmg = d(level + 1, 10)
        if failed:
            self.omen(rd)
            return dmg
        return dmg // 2

    def strike(self, rd):
        hit, crit = attack(self.melee_bonus(), self.l)
        if not hit:
            return 0, False
        m = 2 if crit else 1
        n, s = self.melee_die()
        dmg = d(n * m, s) + self.melee_dmg_mod() + (d(m, 6) if self.hm else 0)
        self.omen(rd)
        return dmg, True

    def cantrip(self, rd):
        hit, crit = attack(self.to_hit, self.l)
        if not hit:
            return 0
        m = 2 if crit else 1
        bonus = self.wis if (self.spec == "balance" and self.in_form and self.l >= 3) else 0
        self.omen(rd)
        return d(cantrip_dice(self.l) * m, 8) + bonus

    # --- one round
    def turn(self, rd):
        self.procced = False
        self.slot_used = False
        spec, l, opts = self.spec, self.l, self.opts
        bonus_free = action_free = True
        dmg = 0

        # 1. Incarnation (Bonus Action, only while shapeshifted)
        if self.use_form and not self.in_form:
            if not self.shifted:
                action_free = False          # Magic action: Shapeshift into a CR 0 Beast
                self.shifted = True
            bonus_free = False               # Bonus Action: Incarnation
            self.in_form = True
            if opts.get("align"):
                self.aligned = True          # Celestial Alignment: one more Incarnation use

        # 2. Bonus Action: Hunter's Mark (Feral), then Shillelagh
        if bonus_free and spec == "feral" and l >= 3 and opts.get("hm") and not self.hm:
            if self.pool:
                take(self.pool, high=False)
                self.slot_used = self.hm = True
                bonus_free = False
            elif self.has_clear(rd):
                self.clear_until = -1
                self.slot_used = self.hm = True
                bonus_free = False
        if bonus_free and not self.shillelagh and self.wants_melee():
            shil = avg(shillelagh_die(l))
            current = avg(form_die(spec, l)) if self.in_form else 0
            if shil > current:
                self.shillelagh = True
                bonus_free = False

        # 3. Action
        if action_free:
            if spec == "balance":
                dmg += self.balance_action(rd)
            else:
                dmg += self.melee_action(rd)

        # 4. Target's turn: Moonbeam
        if self.beam and R.random() < AURA_UPTIME:
            self.procced = False             # a new turn for Omen of Clarity
            failed = fails_save(l)
            roll = d(self.beam, 10)
            dmg += roll if failed else roll // 2
            if failed:
                self.omen(rd)
        return dmg

    def balance_action(self, rd):
        l, opts = self.l, self.opts
        if opts.get("moonbeam") and l >= 5 and not self.beam and self.pool and not self.slot_used:
            s = take(self.pool, high=True)
            self.beam = min(6, s + self.eclipse_bonus())
            self.slot_used = True
            self.after_levelled_spell()
            return 0
        if self.has_clear(rd) and not self.slot_used:
            self.clear_until = -1
            self.slot_used = True
            level = min(6, top_spell(l) + self.eclipse_bonus())
            self.after_levelled_spell()
            return self.blast(level, rd)
        if opts.get("blast") and self.pool and not self.slot_used:
            s = take(self.pool, high=True)
            self.slot_used = True
            level = min(6, s + self.eclipse_bonus())
            self.after_levelled_spell()
            return self.blast(level, rd)
        return self.at_will(rd)

    def at_will(self, rd):
        if self.wants_melee() and (self.shillelagh or self.in_form):
            return self.strike(rd)[0]
        return self.cantrip(rd)

    def melee_action(self, rd):
        l, spec, opts = self.l, self.spec, self.opts
        weave = spec == "feral" and l >= 7
        shred = spec == "feral" and l >= 11
        pounce = spec == "feral" and l >= 15
        top = top_spell(l)
        action_value = self.attack_action_avg()

        # Clearcasting spell as a full action (no Primal Weaving yet)
        if not weave and self.has_clear(rd) and not self.slot_used and blast_avg(top, l) > action_value:
            self.clear_until = -1
            self.slot_used = True
            return self.blast(top, rd)
        # Spell slot on a damage spell instead of attacking
        if opts.get("blast") and self.pool and not self.slot_used and blast_avg(max(self.pool), l) > action_value:
            s = take(self.pool, high=True)
            self.slot_used = True
            return self.blast(s, rd)
        # Restoration without Extra Attack: a cantrip can beat a single melee strike
        if not self.wants_melee() or not (self.shillelagh or self.in_form):
            if self.cantrip_avg() > action_value:
                return self.cantrip(rd)

        n = 2 if extra_attack(spec, l) else 1
        total, hit_this_turn, woven = 0, False, False
        for i in range(n):
            last = i == n - 1
            if weave and last and not woven and self.has_clear(rd) and not self.slot_used:
                self.clear_until = -1
                self.slot_used = woven = True
                total += self.blast(top, rd, disadv=shred and hit_this_turn)
                if pounce:
                    total += self.strike(rd)[0]
                continue
            dmg, hit = self.strike(rd)
            total += dmg
            hit_this_turn = hit_this_turn or hit
        return total


def druid(spec, l, mode, opts, scenario):
    fight = DruidFight(spec, l, mode, opts, scenario)
    return [fight.turn(rd) for rd in range(ROUNDS)]


def druid_options(spec, l, mode):
    if mode == "none":
        return [{}]
    keys = ["blast"]
    if spec == "feral" and l >= 3:
        keys.append("hm")
    if spec == "balance" and l >= 5:
        keys.append("moonbeam")
    if mode == "all" and l >= 2:
        keys.append("incarnate")
    if mode == "all" and spec == "balance" and l >= 11:
        keys.append("align")
    plans = [dict(zip(keys, combo)) for combo in itertools.product([False, True], repeat=len(keys))]
    return [p for p in plans if not (p.get("align") and not p.get("incarnate"))]


def plan_label(opts):
    names = {"incarnate": "Incarnation", "hm": "Hunter's Mark", "moonbeam": "Moonbeam",
             "blast": "slot damage spells", "align": "Celestial Alignment"}
    used = [v for k, v in names.items() if opts.get(k)]
    return ", ".join(used) if used else "-"


BUILDS = {"paladin": paladin, "ranger": ranger}
BUILDS.update({spec: (lambda s: lambda l, m, o, sc: druid(s, l, m, o, sc))(spec) for spec in SPECS})


def best_plan(name, l, mode, scenario):
    if name not in SPECS:
        return {}
    options = druid_options(name, l, mode)
    if len(options) == 1:
        return options[0]
    scores = [st.mean(sum(BUILDS[name](l, mode, o, scenario)) for _ in range(SEARCH_FIGHTS)) for o in options]
    return options[scores.index(max(scores))]


def run_damage():
    data = {}
    for scenario in SCENARIOS:
        data[scenario] = {}
        for mode in MODES:
            data[scenario][mode] = {}
            for l in range(1, 21):
                cell = {}
                for name, fn in BUILDS.items():
                    opts = best_plan(name, l, mode, scenario)
                    totals = [sum(fn(l, mode, opts, scenario)) / ROUNDS for _ in range(FIGHTS)]
                    cell[name] = {"mean": round(st.mean(totals), 2), "plan": plan_label(opts) if name in SPECS else ""}
                data[scenario][mode][l] = cell
            print("done", scenario, mode)
    return data


# ---------------------------------------------------------------- tank check: Guardian vs Paladin

CON = 2


def enemy_attack_bonus(l): return 4 if l < 4 else 5 if l < 5 else 6 if l < 8 else 7 if l < 13 else 8 if l < 17 else 9
def enemy_hit_damage(l): return round(4 + 1.5 * l)


def hp(build, l):
    if build == "paladin":
        return 10 + CON + (6 + CON) * (l - 1)
    base = 8 + CON + (5 + CON) * (l - 1)
    return base + (3 + (l - 3) if l >= 3 else 0)  # Thick Hide


def armor_class(build, l, in_form):
    if build == "paladin":
        return 18 if l < 5 else 20  # chain mail + shield, plate + shield
    medium = (16 if l < 5 else 17) + 2  # scale mail / half plate (Dex +2) + shield
    bear = 13 + stat(l) + 2 if in_form else 0
    return max(medium, bear)


def damage_taken_per_round(build, l, in_form, fights=4000):
    """Three attacks a round from CR-appropriate enemies. Guardian in Bear Form: Bulk (-PB per hit), Ironfur from 7,
    Survival Instincts from 15 on one round in four (it uses the Reaction, so no Ironfur that round)."""
    atk, per_hit = enemy_attack_bonus(l), enemy_hit_damage(l)
    base_ac = armor_class(build, l, in_form)
    guardian_form = build == "guardian" and in_form and l >= 3
    total = 0
    for f in range(fights):
        survival = guardian_form and l >= 15 and f % 4 == 0
        reaction = guardian_form and l >= 7 and not survival
        bonus_ac = 0
        for _ in range(3):
            r = R.randint(1, 20)
            crit = r == 20
            hit = crit or (r != 1 and r + atk >= base_ac + bonus_ac)
            if hit and reaction and not crit:
                reaction, bonus_ac = False, 2  # Ironfur: +2 AC including against the triggering attack
                hit = r + atk >= base_ac + bonus_ac
            if not hit:
                continue
            dmg = per_hit * (2 if crit else 1)
            if survival:
                dmg //= 2
            if guardian_form:
                dmg = max(1, dmg - pb(l))
            total += dmg
    return total / fights


def run_tank():
    rows = []
    for l in range(1, 21):
        pal = damage_taken_per_round("paladin", l, False)
        g_form = damage_taken_per_round("guardian", l, True)
        g_none = damage_taken_per_round("guardian", l, False)
        rows.append({"level": l, "paladin": pal, "guardian_form": g_form, "guardian_no_form": g_none,
                     "hp_paladin": hp("paladin", l), "hp_guardian": hp("guardian", l)})
    return rows


# ---------------------------------------------------------------- healer check: Restoration vs Paladin Lay on Hands

FIGHTS_PER_DAY = 4
SHORT_RESTS = 2


def incarnations(l): return 0 if l < 2 else 2 if l < 6 else 3 if l < 17 else 4


def run_heal():
    """Healing per day without spell slots. Lifebloom heals 3 times in a 4-round fight (start of turns 2-4).
    Flourish (15) is counted as 3 Bloodied targets. Tranquility (11) uses spare Incarnation uses."""
    rows = []
    for l in range(1, 21):
        wis = stat(l)
        uses = incarnations(l) + (SHORT_RESTS if l >= 2 else 0)  # one use back on each Short Rest
        form_fights = min(uses, FIGHTS_PER_DAY)
        spare = max(0, uses - form_fights)
        targets = 3 if l >= 15 else 1
        lifebloom = form_fights * 3 * (3.5 + wis) * targets if l >= 3 else 0
        tranquility = spare * 6 * (13.5 + wis) if l >= 11 else 0
        bounty = sum(wis + s for s in slot_pool(l)) if l >= 3 else 0
        rows.append({"level": l, "lifebloom": lifebloom, "tranquility": tranquility, "bounty": bounty,
                     "lay_on_hands": 5 * l})
    return rows


# ---------------------------------------------------------------- output

NAMES = {"paladin": "Paladin", "ranger": "Ranger", "feral": "Feral", "guardian": "Guardian",
         "balance": "Balance", "restoration": "Restoration"}


def summary(data, tank, heal):
    names = list(BUILDS)
    for scenario in SCENARIOS:
        for mode in MODES:
            print(f"\n== {scenario} / {mode} ==  (DPR, x Paladin)")
            print("lvl " + " ".join(f"{NAMES[n][:11]:>14}" for n in names))
            for l in range(1, 21):
                c = data[scenario][mode][l]
                base = c["paladin"]["mean"]
                print(f"{l:>3} " + " ".join(f"{c[n]['mean']:>6.1f} x{c[n]['mean'] / base:4.2f} " for n in names))
    print("\n== tank: damage taken per round (3 enemy attacks), rounds to drop ==")
    print("lvl  paladin  guard(form) guard(no form)  rounds pal / guard(form)")
    for r in tank:
        print(f"{r['level']:>3} {r['paladin']:>8.1f} {r['guardian_form']:>11.1f} {r['guardian_no_form']:>14.1f}"
              f"   {r['hp_paladin'] / r['paladin']:>5.1f} / {r['hp_guardian'] / max(0.1, r['guardian_form']):>5.1f}")
    print("\n== healer: slotless healing per day (4 fights, 2 short rests) ==")
    print("lvl  lifebloom  tranquility  bounty(slots)  lay_on_hands")
    for r in heal:
        print(f"{r['level']:>3} {r['lifebloom']:>10.0f} {r['tranquility']:>12.0f} {r['bounty']:>14.0f} {r['lay_on_hands']:>13}")


def colour(ratio, support):
    if support:
        return "#cfe2f3" if ratio < 0.8 else "#d9ead3" if ratio < 1.0 else "#f4cccc"
    if ratio < 0.8:
        return "#cfe2f3"
    if ratio < 0.95:
        return "#d9ead3"
    if ratio < 1.0:
        return "#fff2cc"
    return "#f4cccc"


def html_report(data, tank, heal):
    parts = ["<!doctype html><html><head><meta charset='utf-8'><title>Druid balance profile</title>",
             "<style>body{font-family:Segoe UI,sans-serif;margin:24px;color:#222}table{border-collapse:collapse;"
             "margin:8px 0 24px}td,th{border:1px solid #ccc;padding:3px 7px;text-align:right;font-size:13px}"
             "th{background:#eee}td.plan{text-align:left;font-size:11px;color:#555}</style></head><body>",
             "<h1>Druid balance profile</h1>",
             "<p>Average damage per round over a 4-round single-target fight, as a ratio of the 2024 Paladin. "
             "Blue = below x0.80, green = target band x0.80-0.95, yellow = x0.95-1.00, red = at or above the Paladin. "
             "Guardian and Restoration are support subclasses: blue is expected for them.</p>"]
    for scenario in SCENARIOS:
        for mode in MODES:
            parts.append(f"<h2>{scenario} start / {mode}</h2><table><tr><th>Lvl</th><th>Paladin DPR</th>")
            parts += [f"<th>{NAMES[n]}</th>" for n in BUILDS if n != "paladin"]
            parts.append("<th>Plans (Feral / Guardian / Balance / Restoration)</th></tr>")
            for l in range(1, 21):
                c = data[scenario][mode][l]
                base = c["paladin"]["mean"]
                parts.append(f"<tr><td>{l}</td><td>{base:.1f}</td>")
                for n in BUILDS:
                    if n == "paladin":
                        continue
                    ratio = c[n]["mean"] / base
                    support = n in ("guardian", "restoration")
                    parts.append(f"<td style='background:{colour(ratio, support)}'>x{ratio:.2f}</td>")
                plans = " / ".join(c[s]["plan"] for s in SPECS)
                parts.append(f"<td class='plan'>{plans}</td></tr>")
            parts.append("</table>")
    parts.append("<h2>Tank check: Guardian vs Paladin</h2><p>Damage taken per round from 3 enemy attacks "
                 "(enemy bonus +4 to +9, 4 + 1.5 x level damage per hit) and rounds until 0 HP.</p>"
                 "<table><tr><th>Lvl</th><th>Paladin taken</th><th>Guardian in Bear Form</th>"
                 "<th>Guardian, no form</th><th>Paladin rounds</th><th>Guardian rounds (form)</th></tr>")
    for r in tank:
        rp = r["hp_paladin"] / r["paladin"]
        rg = r["hp_guardian"] / max(0.1, r["guardian_form"])
        parts.append(f"<tr><td>{r['level']}</td><td>{r['paladin']:.1f}</td><td>{r['guardian_form']:.1f}</td>"
                     f"<td>{r['guardian_no_form']:.1f}</td><td>{rp:.1f}</td>"
                     f"<td style='background:{colour(rg / rp, False)}'>{rg:.1f}</td></tr>")
    parts.append("</table><h2>Healer check: Restoration slotless healing per day</h2><p>4 fights and 2 short rests a "
                 "day. Paladin Lay on Hands is the baseline.</p><table><tr><th>Lvl</th><th>Lifebloom</th>"
                 "<th>Tranquility</th><th>Nature's Bounty (on slots)</th><th>Paladin Lay on Hands</th>"
                 "<th>Lifebloom + Tranquility vs Lay on Hands</th></tr>")
    for r in heal:
        free = r["lifebloom"] + r["tranquility"]
        ratio = free / r["lay_on_hands"]
        parts.append(f"<tr><td>{r['level']}</td><td>{r['lifebloom']:.0f}</td><td>{r['tranquility']:.0f}</td>"
                     f"<td>{r['bounty']:.0f}</td><td>{r['lay_on_hands']}</td>"
                     f"<td style='background:{colour(ratio / 2, False)}'>x{ratio:.1f}</td></tr>")
    parts.append("</table></body></html>")
    return "".join(parts)


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    damage = run_damage()
    tank = run_tank()
    heal = run_heal()
    summary(damage, tank, heal)
    out = os.path.join(here, "druid-damage-profile.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(html_report(damage, tank, heal))
    print("wrote", out)
