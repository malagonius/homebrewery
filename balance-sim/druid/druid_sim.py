"""Monte Carlo balance sim: homebrew Druid (half caster) vs 2024 half casters (Paladin, Ranger).
Writes druid-damage-profile.html next to this script.

Assumptions (see "balance discoveries"): Wisdom / main stat +3/+4/+5 at levels 1/4/8, target AC 13 -> 18,
target saving throw bonus +1 -> +5, 4-round single-target fight. Moonbeam catches the target on 70% of its turns.

Resource modes:
  none  - at-will only: attacks, cantrips, Shillelagh, Clearcasting procs.
  slots - spell slots may be spent (no per-rest class features, so no Incarnation).
  all   - spell slots + every per-rest feature (Incarnation, Celestial Alignment, Starfall, Paladin Channel Divinity).

Druid reading of the current draft (druid/druid):
  * Incarnation: Bonus Action from any form. Wild Strikes: Wild 2d6 (level 2), Cat 2d8, Bear 2d6, Owlkin 1d6,
    Treant 1d8, + Wisdom. Shillelagh is used instead if its die is bigger (you keep your equipment).
  * Extra Attack at 5 for Feral and Guardian only.
  * Clearcasting: 1d12, 12 (11-12 in Incarnation); from level 11, 11-12 and 2d12 in Incarnation. Lasts until the end of
    your next turn. The free spell is the highest-level spell you have slots for (the text has no level cap).
  * Generic damage spell (no exact spell list yet): (spell level + 1)d10, save for half (DMG single-target guideline).
  * Feral: Primal Weaving (Clearcasting spell, or a cantrip that ends Cat Form, replaces an attack), Ferocious Bite ((slot + 1)d6 on a melee
    hit, once per turn, counts as the turn's spell slot), Hunter's Mark, Spellclaw (7: Bonus Action melee attack after
    casting a level 1+ spell with the Magic action), Shred (11: +2d8 once per turn in Cat Form), Pounce (15).
  * Primal Weaving cantrips don't get the level 17 Cantrip Upgrade (max 3 dice).
  * Guardian: Extra Attack only in Bear Form.
  * Balance: Astral Power (+Wis to cantrip damage, +1 cantrip die from 5), Owlkin Starsurge (+Wis once per turn to a
    level 1+ spell), Eclipse (random at Initiative, chosen from 7, switches after each level 1+ spell; Lunar = +1 spell
    level up to 9, Solar = neutral for damage), Celestial Alignment (both Eclipses = always +1, no switch), Starfall (15: 10d6 three
    times, Concentration, so it can't run beside Moonbeam).
  * Wrath: the Druid damage cantrip, 1d8 ranged spell attack.
  * Power of the Archdruid (18): one slot each of levels 6-9, only in Incarnation form (all mode only).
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
def incarnations(l): return 0 if l < 2 else 2 if l < 6 else 3 if l < 17 else 4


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


# ---------------------------------------------------------------- druid as written

FORM_DIE = {"wild": (2, 6), "feral": (2, 8), "guardian": (2, 6), "balance": (1, 6), "restoration": (1, 8)}


def form_die(spec, l): return FORM_DIE["wild"] if l < 3 else FORM_DIE[spec]
def shillelagh_die(l): return (1, 8) if l < 5 else (1, 10) if l < 11 else (1, 12) if l < 17 else (2, 6)
def extra_attack(spec, l, in_form):
    return l >= 5 and (spec == "feral" or (spec == "guardian" and in_form))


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
    def __init__(self, spec, l, mode, opts):
        self.spec, self.l, self.mode, self.opts = spec, l, mode, opts
        self.wis = stat(l)
        self.to_hit = stat(l) + pb(l)
        self.pool = slot_pool(l) if mode != "none" else []
        self.uses = incarnations(l) if mode == "all" else 0
        self.in_form = False
        self.aligned = False
        self.shillelagh = False
        self.hm = False
        self.beam = 0
        self.starfall_left = 0
        self.clear_until = -1
        balance = spec == "balance" and l >= 3
        self.lunar = balance and (l >= 7 or R.random() < 0.5)
        self.procced = False
        self.slot_used = False
        self.surged = False

    # --- small helpers
    def eclipse_bonus(self):
        if self.spec != "balance" or self.l < 3:
            return 0
        if self.aligned:
            return 1
        return 1 if self.lunar else 0

    def cast_level(self, slot):
        """Eclipse can't push a spell above level 9."""
        return min(9, slot + self.eclipse_bonus())

    def after_levelled_spell(self):
        if self.spec == "balance" and self.l >= 3 and not self.aligned:
            self.lunar = not self.lunar

    def starsurge(self):
        """Owlkin Form: + Wis once per turn to a level 1+ spell."""
        if self.spec == "balance" and self.in_form and self.l >= 3 and not self.surged:
            self.surged = True
            return self.wis
        return 0

    def omen(self, rd):
        """Roll Omen of Clarity once per turn."""
        if self.procced or self.l < 2:
            return
        self.procced = True
        if R.random() < clear_chance(self.l, self.in_form):
            self.clear_until = rd + 1

    def has_clear(self, rd): return self.clear_until >= rd

    def use_clear(self):
        self.clear_until = -1
        self.slot_used = True

    def melee_die(self):
        dice = [(1, 6)]  # quarterstaff with Strength +0
        if self.shillelagh:
            dice.append(shillelagh_die(self.l))
        if self.in_form:
            dice.append(form_die(self.spec, self.l))
        return max(dice, key=avg)

    def melee_bonus(self):
        return self.to_hit if (self.shillelagh or self.in_form) else pb(self.l)

    def melee_dmg_mod(self):
        return self.wis if (self.shillelagh or self.in_form) else 0

    def strike_avg(self):
        return p_hit(self.melee_bonus(), self.l) * (avg(self.melee_die()) + self.melee_dmg_mod() + (3.5 if self.hm else 0))

    def attack_action_avg(self):
        return (2 if extra_attack(self.spec, self.l, self.in_form) else 1) * self.strike_avg()

    def cantrip_bonus(self):
        """Balance Astral Power: + Wis, and one extra die from level 5."""
        if self.spec == "balance" and self.l >= 3:
            return self.wis, (1 if self.l >= 5 else 0)
        return 0, 0

    def cantrip_avg(self, woven=False):
        flat, extra = self.cantrip_bonus()
        dice = min(3, cantrip_dice(self.l)) if woven else cantrip_dice(self.l)
        return p_hit(self.to_hit, self.l) * ((dice + extra) * 4.5 + flat)

    def wants_melee(self):
        if self.spec in ("feral", "guardian"):
            return True
        best_melee = max(avg(shillelagh_die(self.l)), avg(form_die(self.spec, self.l)) if self.in_form else 0)
        return p_hit(self.to_hit, self.l) * (best_melee + self.wis) > self.cantrip_avg()

    def blast(self, level, rd, disadv=False):
        failed = fails_save(self.l) or (disadv and fails_save(self.l))
        dmg = d(level + 1, 10) + self.starsurge()
        if failed:
            self.omen(rd)
            return dmg
        return dmg // 2

    def strike(self, rd, bite=False):
        hit, crit = attack(self.melee_bonus(), self.l)
        if not hit:
            return 0, False
        m = 2 if crit else 1
        n, s = self.melee_die()
        dmg = d(n * m, s) + self.melee_dmg_mod() + (d(m, 6) if self.hm else 0)
        if self.spec == "feral" and self.l >= 11 and self.in_form and not self.shredded:
            self.shredded = True
            dmg += d(2 * m, 8)
        if bite and not self.slot_used and self.pool:
            self.slot_used = True
            dmg += d(m * (take(self.pool) + 1), 6)
        self.omen(rd)
        return dmg, True

    def cantrip(self, rd, woven=False):
        hit, crit = attack(self.to_hit, self.l)
        if not hit:
            return 0
        m = 2 if crit else 1
        flat, extra = self.cantrip_bonus()
        self.omen(rd)
        dice = min(3, cantrip_dice(self.l)) if woven else cantrip_dice(self.l)
        return d((dice + extra) * m, 8) + flat

    # --- one round
    def turn(self, rd):
        self.procced = self.slot_used = self.surged = self.shredded = False
        spec, l, opts = self.spec, self.l, self.opts
        bonus_free = True
        dmg = 0

        # Starfall keeps falling at the start of your turn
        if self.starfall_left:
            self.starfall_left -= 1
            dmg += self.starfall_hit(rd)

        # 1. Incarnation (Bonus Action, from any form)
        if opts.get("incarnate") and not self.in_form and self.uses >= 1:
            self.uses -= 1
            bonus_free = False
            self.in_form = True
            if l >= 18:
                self.pool += [6, 7, 8, 9]  # Power of the Archdruid
            if opts.get("align") and self.uses >= 1:
                self.uses -= 1
                self.aligned = True

        # 2. Bonus Action: Hunter's Mark (Feral), then Shillelagh
        if bonus_free and spec == "feral" and l >= 3 and opts.get("hm") and not self.hm:
            if self.has_clear(rd):
                self.use_clear()
                self.hm = True
                bonus_free = False
            elif self.pool:
                take(self.pool, high=False)
                self.slot_used = self.hm = True
                bonus_free = False
        if bonus_free and not self.shillelagh and self.wants_melee():
            current = avg(form_die(spec, l)) if self.in_form else 0
            if avg(shillelagh_die(l)) > current:
                self.shillelagh = True
                bonus_free = False

        # 3. Action (and Spellclaw, which needs the Bonus Action)
        if spec == "balance":
            dmg += self.balance_action(rd)
        else:
            dmg += self.melee_action(rd, bonus_free)

        # 4. Target's turn: Moonbeam
        if self.beam and R.random() < AURA_UPTIME:
            self.procced = self.surged = False  # a new turn for Omen of Clarity and Starsurge
            failed = fails_save(l)
            roll = d(self.beam, 10) + self.starsurge()
            dmg += roll if failed else roll // 2
            if failed:
                self.omen(rd)
        return dmg

    def starfall_hit(self, rd):
        roll = d(10, 6)
        if fails_save(self.l):
            self.omen(rd)
            return roll
        return roll // 2

    def balance_action(self, rd):
        l, opts = self.l, self.opts
        if opts.get("starfall") and l >= 15 and self.uses >= 1 and not self.starfall_left and not self.beam:
            self.uses -= 1
            self.starfall_left = 2
            return self.starfall_hit(rd)
        concentrating = self.beam or self.starfall_left
        if opts.get("moonbeam") and l >= 5 and not concentrating and self.pool and not self.slot_used:
            s = take(self.pool, high=True)
            self.beam = self.cast_level(s)
            self.slot_used = True
            self.after_levelled_spell()
            return 0
        if self.has_clear(rd) and not self.slot_used:
            self.use_clear()
            level = self.cast_level(top_spell(l))
            self.after_levelled_spell()
            return self.blast(level, rd)
        if opts.get("blast") and self.pool and not self.slot_used:
            s = take(self.pool, high=True)
            self.slot_used = True
            level = self.cast_level(s)
            self.after_levelled_spell()
            return self.blast(level, rd)
        if self.wants_melee() and (self.shillelagh or self.in_form):
            return self.strike(rd)[0]
        return self.cantrip(rd)

    def melee_action(self, rd, bonus_free):
        l, spec, opts = self.l, self.spec, self.opts
        feral = spec == "feral" and l >= 3
        spellclaw = spec == "feral" and l >= 7 and bonus_free
        pounce = spec == "feral" and l >= 15
        bite = feral and opts.get("bite") and self.pool and not self.slot_used
        top = top_spell(l)
        strike = self.strike_avg()
        attack_value = self.attack_action_avg()
        if bite:
            p_any = 1 - (1 - p_hit(self.melee_bonus(), l)) ** (2 if extra_attack(spec, l, self.in_form) else 1)
            attack_value += p_any * (max(self.pool) + 1) * 3.5

        # Option: cast a spell with the Magic action (Clearcasting or a slot), then Spellclaw
        cast_extra = strike if spellclaw else 0
        weave_clear = feral and extra_attack(spec, l, self.in_form)  # Primal Weaving puts the Clearcasting spell inside the Attack action
        if self.has_clear(rd) and not self.slot_used and not weave_clear:
            if blast_avg(top, l) + cast_extra > attack_value:
                self.use_clear()
                total = self.blast(top, rd)
                return total + (self.strike(rd)[0] if spellclaw else 0)
        if opts.get("blast") and self.pool and not self.slot_used:
            if blast_avg(max(self.pool), l) + cast_extra > attack_value:
                s = take(self.pool, high=True)
                self.slot_used = True
                total = self.blast(s, rd)
                return total + (self.strike(rd)[0] if spellclaw else 0)
        # Restoration without Extra Attack: a cantrip can beat a single melee strike
        if not self.wants_melee() or not (self.shillelagh or self.in_form):
            if self.cantrip_avg() > attack_value:
                return self.cantrip(rd)

        # Attack action, with Primal Weaving on the last attack
        n = 2 if extra_attack(spec, l, self.in_form) else 1
        total, hit_this_turn = 0, False
        for i in range(n):
            last = i == n - 1
            if weave_clear and last and self.has_clear(rd) and not self.slot_used:
                self.use_clear()
                total += self.blast(top, rd, disadv=l >= 11 and hit_this_turn)
                if pounce:
                    total += self.strike(rd)[0]
                continue
            # a woven cantrip ends Cat Form, so it is only worth it out of form
            if feral and last and n > 1 and not self.in_form and self.cantrip_avg(woven=True) > strike:
                total += self.cantrip(rd, woven=True)
                continue
            dmg, hit = self.strike(rd, bite=bool(bite))
            total += dmg
            hit_this_turn = hit_this_turn or hit
        return total


def druid(spec, l, mode, opts):
    fight = DruidFight(spec, l, mode, opts)
    return [fight.turn(rd) for rd in range(ROUNDS)]


def druid_options(spec, l, mode):
    if mode == "none":
        return [{}]
    keys = ["blast"]
    if spec == "feral" and l >= 3:
        keys += ["hm", "bite"]
    if spec == "balance" and l >= 5:
        keys.append("moonbeam")
    if mode == "all" and l >= 2:
        keys.append("incarnate")
    if mode == "all" and spec == "balance" and l >= 11:
        keys.append("align")
    if mode == "all" and spec == "balance" and l >= 15:
        keys.append("starfall")
    plans = [dict(zip(keys, combo)) for combo in itertools.product([False, True], repeat=len(keys))]
    return [p for p in plans if not (p.get("align") and not p.get("incarnate"))]


def plan_label(opts):
    names = {"incarnate": "Incarnation", "hm": "Hunter's Mark", "bite": "Ferocious Bite", "moonbeam": "Moonbeam",
             "blast": "slot damage spells", "align": "Celestial Alignment", "starfall": "Starfall"}
    used = [v for k, v in names.items() if opts.get(k)]
    return ", ".join(used) if used else "-"


BUILDS = {"paladin": paladin, "ranger": ranger}
BUILDS.update({spec: (lambda s: lambda l, m, o: druid(s, l, m, o))(spec) for spec in SPECS})


def best_plan(name, l, mode):
    if name not in SPECS:
        return {}
    options = druid_options(name, l, mode)
    if len(options) == 1:
        return options[0]
    scores = [st.mean(sum(BUILDS[name](l, mode, o)) for _ in range(SEARCH_FIGHTS)) for o in options]
    return options[scores.index(max(scores))]


def run_damage():
    data = {}
    for mode in MODES:
        data[mode] = {}
        for l in range(1, 21):
            cell = {}
            for name, fn in BUILDS.items():
                opts = best_plan(name, l, mode)
                totals = [sum(fn(l, mode, opts)) / ROUNDS for _ in range(FIGHTS)]
                cell[name] = {"mean": round(st.mean(totals), 2), "plan": plan_label(opts) if name in SPECS else ""}
            data[mode][l] = cell
        print("done", mode)
    return data


# ---------------------------------------------------------------- tank check: Guardian vs Paladin

CON = 2
NON_PHYSICAL = 0.25  # share of enemy hits that are not Bludgeoning, Piercing or Slashing (Bulk doesn't apply)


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
    """Three attacks a round from CR-appropriate enemies. Guardian in Bear Form: Bulk (-PB per physical hit), Ironfur
    (Brace) from 7, Survival Instincts from 15 on one round in four (it uses the Reaction, so no Ironfur that round)."""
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
                reaction, bonus_ac = False, 2
                hit = r + atk >= base_ac + bonus_ac
            if not hit:
                continue
            dmg = per_hit * (2 if crit else 1)
            if survival:
                dmg //= 2
            if guardian_form and R.random() >= NON_PHYSICAL:
                dmg = max(1, dmg - pb(l))
            total += dmg
    return total / fights


def run_tank():
    rows = []
    for l in range(1, 21):
        rows.append({"level": l, "paladin": damage_taken_per_round("paladin", l, False),
                     "guardian_form": damage_taken_per_round("guardian", l, True),
                     "guardian_no_form": damage_taken_per_round("guardian", l, False),
                     "hp_paladin": hp("paladin", l), "hp_guardian": hp("guardian", l)})
    return rows


# ---------------------------------------------------------------- healer check: Restoration vs Paladin Lay on Hands

FIGHTS_PER_DAY = 4
SHORT_RESTS = 2


def run_heal():
    """Healing per day without spell slots. Lifebloom heals at the start of turns 2-4 of each 4-round fight (it has no
    Bloodied requirement now, so it always has a target). Flourish (15) = two targets. Tranquility (11) uses spare
    Incarnation uses. Aura of Vitality (Paladin, level 3 spell: 2d6 a Bonus Action for 10 rounds) is a second yardstick
    for "a healing effect that costs a resource"."""
    rows = []
    for l in range(1, 21):
        wis = stat(l)
        uses = incarnations(l) + (SHORT_RESTS if l >= 2 else 0)  # one use back on each Short Rest
        form_fights = min(uses, FIGHTS_PER_DAY)
        spare = max(0, uses - form_fights)
        targets = 2 if l >= 15 else 1
        lifebloom = form_fights * 3 * (3.5 + wis) * targets if l >= 3 else 0
        tranquility = spare * 6 * ((22.5 if l >= 17 else 13.5) + wis) if l >= 11 else 0
        bounty = sum(wis + s for s in slot_pool(l)) if l >= 3 else 0
        rows.append({"level": l, "lifebloom": lifebloom, "per_fight": 3 * (3.5 + wis) * targets if l >= 3 else 0,
                     "tranquility": tranquility, "bounty": bounty, "lay_on_hands": 5 * l})
    return rows


# ---------------------------------------------------------------- output

NAMES = {"paladin": "Paladin", "ranger": "Ranger", "feral": "Feral", "guardian": "Guardian",
         "balance": "Balance", "restoration": "Restoration"}


def summary(data, tank, heal):
    names = list(BUILDS)
    for mode in MODES:
        print(f"\n== {mode} ==  (DPR, x Paladin)")
        print("lvl " + " ".join(f"{NAMES[n][:11]:>14}" for n in names))
        for l in range(1, 21):
            c = data[mode][l]
            base = c["paladin"]["mean"]
            print(f"{l:>3} " + " ".join(f"{c[n]['mean']:>6.1f} x{c[n]['mean'] / base:4.2f} " for n in names))
    print("\n== plans (all) ==")
    for l in (3, 5, 7, 11, 15, 17, 20):
        print(l, " | ".join(f"{s}: {data['all'][l][s]['plan']}" for s in ("feral", "balance")))
    print("\n== tank: damage taken per round (3 enemy attacks), rounds to drop ==")
    print("lvl  paladin  guard(form) guard(no form)  rounds pal / guard(form)")
    for r in tank:
        print(f"{r['level']:>3} {r['paladin']:>8.1f} {r['guardian_form']:>11.1f} {r['guardian_no_form']:>14.1f}"
              f"   {r['hp_paladin'] / r['paladin']:>5.1f} / {r['hp_guardian'] / max(0.1, r['guardian_form']):>5.1f}")
    print("\n== healer: slotless healing per day (4 fights, 2 short rests) ==")
    print("lvl  lifebloom/fight  lifebloom/day  tranquility  bounty(slots)  lay_on_hands")
    for r in heal:
        print(f"{r['level']:>3} {r['per_fight']:>16.0f} {r['lifebloom']:>14.0f} {r['tranquility']:>12.0f}"
              f" {r['bounty']:>14.0f} {r['lay_on_hands']:>13}")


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
    for mode in MODES:
        parts.append(f"<h2>{mode}</h2><table><tr><th>Lvl</th><th>Paladin DPR</th>")
        parts += [f"<th>{NAMES[n]}</th>" for n in BUILDS if n != "paladin"]
        parts.append("<th>Plans (Feral / Guardian / Balance / Restoration)</th></tr>")
        for l in range(1, 21):
            c = data[mode][l]
            base = c["paladin"]["mean"]
            parts.append(f"<tr><td>{l}</td><td>{base:.1f}</td>")
            for n in BUILDS:
                if n == "paladin":
                    continue
                ratio = c[n]["mean"] / base
                parts.append(f"<td style='background:{colour(ratio, n in ('guardian', 'restoration'))}'>x{ratio:.2f}</td>")
            parts.append(f"<td class='plan'>{' / '.join(c[s]['plan'] for s in SPECS)}</td></tr>")
        parts.append("</table>")
    parts.append("<h2>Tank check: Guardian vs Paladin</h2><p>Damage taken per round from 3 enemy attacks "
                 "(enemy bonus +4 to +9, 4 + 1.5 x level damage per hit, 25% of hits not physical) and rounds until "
                 "0 HP.</p><table><tr><th>Lvl</th><th>Paladin taken</th><th>Guardian in Bear Form</th>"
                 "<th>Guardian, no form</th><th>Paladin rounds</th><th>Guardian rounds (form)</th></tr>")
    for r in tank:
        rp = r["hp_paladin"] / r["paladin"]
        rg = r["hp_guardian"] / max(0.1, r["guardian_form"])
        parts.append(f"<tr><td>{r['level']}</td><td>{r['paladin']:.1f}</td><td>{r['guardian_form']:.1f}</td>"
                     f"<td>{r['guardian_no_form']:.1f}</td><td>{rp:.1f}</td>"
                     f"<td style='background:{colour(rg / rp / 1.5, False)}'>{rg:.1f}</td></tr>")
    parts.append("</table><h2>Healer check: Restoration slotless healing per day</h2><p>4 fights and 2 short rests a "
                 "day, Lifebloom always has a target. Paladin Lay on Hands is the baseline.</p><table><tr><th>Lvl</th>"
                 "<th>Lifebloom per fight</th><th>Lifebloom per day</th><th>Tranquility</th>"
                 "<th>Nature's Bounty (on slots)</th><th>Paladin Lay on Hands</th></tr>")
    for r in heal:
        parts.append(f"<tr><td>{r['level']}</td><td>{r['per_fight']:.0f}</td><td>{r['lifebloom']:.0f}</td>"
                     f"<td>{r['tranquility']:.0f}</td><td>{r['bounty']:.0f}</td><td>{r['lay_on_hands']}</td></tr>")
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
