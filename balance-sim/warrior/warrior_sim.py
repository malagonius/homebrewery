"""Four-round, single-target damage comparison of the Horde Warrior against the 2024 Champion Fighter.

Writes warrior-damage-profile.html next to this script. Rules modeled and assumptions are listed in the report.
"""

import json
import random
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from functools import cache
from math import sqrt
from pathlib import Path

ROUNDS = 4
FIGHTS = 6_000
TARGET = 1.50
ADVANTAGE = (0, 30, 80)
ABLATION_ADV = 30
MODES = ("repeatable", "fresh")
BLOODRAGE = ("off", "on")
ENEMY_HIT = 0.5  # chance the target's attack on its turn hits the Warrior (Enrage) instead of missing (Revenge)
BLOODIED_FROM_ROUND = 2  # 0-based: the target is Bloodied in rounds 3 and 4
# Damage a Rage point is worth when spent on maneuvers; Bloodthirst is used only if it beats this.
RAGE_VALUE = 2.5
FIGHTERS = ("fighter_heavy", "fighter_light")
WARRIORS = ("arms", "fury")
MANEUVERS = frozenset({"heroic", "execute", "focused", "revenge"})
FEATURES = {
    "arms": ("mortal_strike", "gwm", "heroic", "execute", "focused", "revenge", "bloodrage", "crit_rage",
             "colossus", "shout", "avatar"),
    "fury": ("second_nick", "gwm", "bloodthirst", "heroic", "execute", "focused", "revenge", "bloodrage", "enrage",
             "unbridled", "death_wish", "shout", "avatar"),
}


def target_ac(level: int) -> int:
    return next(ac for max_level, ac in ((3, 13), (4, 14), (7, 15), (9, 16), (12, 17), (20, 18)) if level <= max_level)


def die(sides: int, great_weapon_fighting: bool) -> float:
    """Average of one die; Great Weapon Fighting treats 1s and 2s as 3s."""
    return (6 + sum(range(3, sides + 1))) / sides if great_weapon_fighting else (sides + 1) / 2


@dataclass(frozen=True, slots=True)
class Weapon:
    dice: float
    flat: int
    graze: int = 0
    vex: bool = False


@dataclass(frozen=True, slots=True)
class Build:
    level: int
    proficiency: int
    accuracy: int
    ac: int
    attacks: int
    crit_at: int
    main: Weapon
    nick: tuple[Weapon, ...]
    offhand: Weapon | None
    great_weapon_master: bool
    surges: int
    avatar: bool
    colossus: bool
    heroic_inspiration: bool
    studied: bool
    mortal_strike: bool
    overpower: bool
    crit_rage: int
    unbridled: bool
    bloodthirst: bool
    enrage: bool
    rage_per_turn: int
    bloodrage: bool
    shouts: int
    maneuvers: frozenset[str]
    d4: float
    d6: float
    d8: float


def build_at(level: int, name: str, fresh: bool, bloodrage: bool = False, disabled: frozenset[str] = frozenset()) -> Build:
    fighter = name in FIGHTERS

    def on(feature: str) -> bool:
        return not fighter and feature not in disabled

    arms = name == "arms" and level >= 3
    fury = name == "fury" and level >= 3
    titan = fury and level >= 10
    light = name == "fighter_light" or (name == "fury" and not titan)
    avatar = fresh and level == 20 and on("avatar")
    death_wish = fresh and fury and level >= 17 and on("death_wish")
    strength = (3 if level < 4 else 4 if level < 8 else 5) + int(avatar)
    proficiency = 2 + (level - 1) // 4
    attacks = 1 + int(level >= 5) + int(level >= 11) + int((fighter and level == 20) or avatar)
    crit_at = (20 - int((fighter and level >= 3) or (arms and level >= 10)) - int((fighter or arms) and level >= 15)
               - 5 * int(death_wish))
    gwm = ((name in ("arms", "fighter_heavy") and level >= 6) or (titan and level >= 12)) and (fighter or on("gwm"))
    nick: tuple[Weapon, ...] = ()
    offhand = None

    if light:
        main = Weapon(3.5, strength, vex=fighter or level >= 2)
        extra = Weapon(3.5, strength if fighter else 0)
        if fighter or fury:
            nick = (extra,)
        if not nick or fury or (fighter and level >= 6):
            offhand = extra
    else:
        main = Weapon(8 if arms or fighter else 7, strength, graze=strength if fighter or level >= 2 else 0)
        if titan:
            extra = Weapon(main.dice, 0, graze=main.graze)
            nick = (extra, extra) if on("second_nick") else (extra,)

    known = frozenset(m for m in ("heroic", "focused", "execute") if on(m))
    if level >= 3 and on("revenge"):
        known |= {"revenge"}

    return Build(
        level=level, proficiency=proficiency, accuracy=strength + proficiency - 2 * int(death_wish),
        ac=target_ac(level), attacks=attacks, crit_at=crit_at, main=main, nick=nick, offhand=offhand,
        great_weapon_master=gwm,
        surges=(int(level >= 2) + int(level >= 17)) if fighter and fresh else 0,
        avatar=avatar, colossus=fresh and arms and level >= 13 and on("colossus"),
        heroic_inspiration=fighter and level >= 10, studied=fighter and level >= 13,
        mortal_strike=arms and on("mortal_strike"), overpower=arms and level >= 7,
        crit_rage=(2 if level >= 15 else 1) if arms and level >= 10 and on("crit_rage") else 0,
        unbridled=fury and level >= 15 and on("unbridled"),
        bloodthirst=fury and level >= 13 and on("bloodthirst"),
        enrage=fury and level >= 7 and on("enrage"),
        rage_per_turn=0 if fighter else 1 + int(level >= 6) + int(level >= 14),
        bloodrage=bloodrage and level >= 2 and on("bloodrage"),
        shouts=3 if fresh and level >= 9 and on("shout") else 0,
        maneuvers=known, d4=die(4, arms), d6=die(6, arms), d8=die(8, arms),
    )


@cache
def roll_limits(accuracy: int, ac: int, crit_at: int, advantage: bool) -> tuple[float, float]:
    dice = 2 if advantage else 1
    first_hit = max(2, min(ac - accuracy, crit_at))
    return ((first_hit - 1) / 20) ** dice, ((crit_at - 1) / 20) ** dice


class Encounter:
    def __init__(self, build: Build, rng: random.Random) -> None:
        self.b = build
        self.rng = rng
        self.rage = 0
        self.shouts = build.shouts
        self.colossus = build.colossus
        self.next_adv = self.overpower = self.enraged = self.bloodied = False
        self.external_adv = self.weakened = self.inspiration = False
        self.crit_this_turn = self.mortal_used = self.execute_used = self.heroic_used = self.rage_proc = False
        self.shout_bonus = 0

    def gain_rage(self, amount: int) -> None:
        self.rage = min(10, self.rage + amount)

    def d20(self, advantage: bool) -> int:
        roll = int(self.rng.random() * 20) + 1
        return max(roll, int(self.rng.random() * 20) + 1) if advantage else roll

    def attack(self, weapon: Weapon, kind: str = "action", penalty: int = 0) -> float:
        b = self.b
        adv = b.avatar or self.external_adv or self.next_adv or self.weakened
        self.external_adv = False
        bonus = b.accuracy + self.shout_bonus - penalty
        self.shout_bonus = 0

        def hits(roll: int) -> bool:
            return roll != 1 and (roll >= b.crit_at or roll + bonus >= b.ac)

        roll = self.d20(adv)
        hit = hits(roll)
        if not hit and self.inspiration:
            self.inspiration = False
            roll = self.d20(False)
            hit = hits(roll)
        maneuver = False
        gwm = b.proficiency if kind == "action" and b.great_weapon_master else 0
        if (not hit and roll != 1 and kind != "reaction" and "focused" in b.maneuvers and self.rage >= 2
                and roll + bonus + b.proficiency >= b.ac
                and weapon.dice + weapon.flat + gwm - weapon.graze >= 2 * RAGE_VALUE):
            self.rage -= 2
            hit = maneuver = True
        if not hit:
            self.next_adv = b.studied
            if weapon.graze and b.overpower:
                self.overpower = True
            return weapon.graze

        critical = roll >= b.crit_at
        m = 2 if critical else 1
        self.next_adv = weapon.vex
        self.crit_this_turn |= critical
        damage = m * weapon.dice + weapon.flat + 2 * penalty + gwm
        if self.weakened:
            damage += b.proficiency
        if self.enraged:
            self.enraged = False
            damage += m * b.d4

        if kind == "action":
            if critical and b.crit_rage and not self.rage_proc:
                self.gain_rage(b.crit_rage)
                self.rage_proc = True
            if b.unbridled and not self.rage_proc:
                self.gain_rage(1)
                self.rage_proc = True
            if self.colossus:
                self.colossus = False
                self.weakened = True
                damage += m * weapon.dice + weapon.flat
                maneuver = True
            if b.mortal_strike and not maneuver and not self.mortal_used and self.rage >= 2:
                self.rage -= 2
                self.mortal_used = maneuver = True
                damage += m * (2 + int(critical or self.overpower)) * b.d6
                self.overpower = False

        if ("execute" in b.maneuvers and kind != "reaction" and self.bloodied and not maneuver
                and not self.execute_used and self.rage >= 2):
            self.rage -= 2
            self.execute_used = True
            damage += m * 2 * b.d8
        if "heroic" in b.maneuvers and not self.heroic_used and self.rage >= 1:
            self.rage -= 1
            self.heroic_used = True
            damage += m * b.d6
        return damage

    def bloodthirst_gain(self) -> float:
        b, weapon = self.b, self.b.main
        on_hit = weapon.dice + weapon.flat + (b.proficiency if b.great_weapon_master else 0)

        def expected(penalty: int, advantage: bool, shout: int) -> float:
            miss, crit = roll_limits(b.accuracy + shout - penalty, b.ac, b.crit_at, advantage)
            return miss * weapon.graze + (1 - miss) * (on_hit + 2 * penalty) + (1 - crit) * weapon.dice

        first = b.avatar or self.external_adv
        rage = self.rage
        return (expected(rage, first, self.shout_bonus) + expected(rage, b.avatar, 0)
                - expected(0, first, self.shout_bonus) - expected(0, b.avatar, 0))

    def turn(self, round_index: int, external_adv: bool) -> float:
        b = self.b
        self.gain_rage(b.rage_per_turn)
        self.external_adv = external_adv
        self.weakened = self.crit_this_turn = self.mortal_used = self.execute_used = False
        self.heroic_used = self.rage_proc = False
        self.bloodied = round_index >= BLOODIED_FROM_ROUND
        self.inspiration = b.heroic_inspiration
        bonus_used = False
        if b.bloodrage and self.rage <= 8:
            self.gain_rage(2)
            bonus_used = True
        elif self.shouts and b.offhand is None:
            self.shouts -= 1
            self.shout_bonus = b.proficiency
            bonus_used = True

        swings: list[tuple[Weapon, int]] = []
        attacks = b.attacks
        if b.bloodthirst and self.rage and self.bloodthirst_gain() > RAGE_VALUE * self.rage:
            spent, self.rage = self.rage, 0
            swings += [(b.main, spent)] * 2
            attacks -= 2
        swings += [(b.main, 0)] * attacks + [(weapon, 0) for weapon in b.nick]
        if round_index < b.surges:
            swings += [(b.main, 0)] * b.attacks
        offhand = b.offhand if not bonus_used else None

        total = 0.0
        for weapon, penalty in swings:
            total += self.attack(weapon, penalty=penalty)
        if offhand is not None:
            total += self.attack(offhand, "bonus")
        elif not bonus_used and b.great_weapon_master and self.crit_this_turn:
            total += self.attack(b.main, "bonus")
        return total

    def enemy_turn(self, hit: bool) -> float:
        self.heroic_used = self.execute_used = False
        if hit:
            self.enraged = self.b.enrage
            return 0.0
        if "revenge" in self.b.maneuvers and self.rage >= 2:
            self.rage -= 2
            return self.attack(self.b.main, "reaction")
        return 0.0


def measure(build: Build, advantage: int, seed: str) -> dict[str, float | list[float]]:
    # Separate streams keep scenario rolls aligned when a feature is removed (common random numbers).
    dice = random.Random(seed + "-dice")
    world = random.Random(seed + "-world")
    chance = advantage / 100
    rounds = [0.0] * ROUNDS
    squared = 0.0
    for _ in range(FIGHTS):
        encounter = Encounter(build, dice)
        damage = 0.0
        for r in range(ROUNDS):
            value = encounter.turn(r, world.random() < chance)
            value += encounter.enemy_turn(world.random() < ENEMY_HIT)
            rounds[r] += value
            damage += value
        squared += (damage / ROUNDS) ** 2
    mean = sum(rounds) / (FIGHTS * ROUNDS)
    se = sqrt(max(0.0, squared / FIGHTS - mean**2) / FIGHTS)
    return {"mean": round(mean, 4), "se": round(se, 4), "byRound": [round(v / FIGHTS, 4) for v in rounds]}


def task(args: tuple[str, int, int]) -> tuple[str, int, int, dict, dict | None]:
    mode, adv, level = args
    fresh = mode == "fresh"
    seed = f"{mode}-{adv}-{level}"
    fighters = {name: measure(build_at(level, name, fresh), adv, seed) for name in FIGHTERS}
    tiers, ablation = {}, {} if adv == ABLATION_ADV else None
    for setting in BLOODRAGE:
        bloodrage = setting == "on"
        tier = dict(fighters)
        for name in WARRIORS:
            full = measure(build_at(level, name, fresh, bloodrage), adv, seed)
            tier[name] = full
            tier[f"{name}_plain"] = measure(build_at(level, name, fresh, bloodrage, MANEUVERS), adv, seed)
            if ablation is not None:
                ablation.setdefault(setting, {})[name] = {
                    feature: round(full["mean"] - measure(
                        build_at(level, name, fresh, bloodrage, frozenset({feature})), adv, seed)["mean"], 3)
                    for feature in FEATURES[name]
                }
        tiers[setting] = tier
    return mode, adv, level, tiers, ablation


def run() -> dict:
    jobs = [(mode, adv, level) for mode in MODES for adv in ADVANTAGE for level in range(1, 21)]
    scenarios = {m: {s: {str(a): [None] * 20 for a in ADVANTAGE} for s in BLOODRAGE} for m in MODES}
    ablation = {m: {s: [None] * 20 for s in BLOODRAGE} for m in MODES}
    with ProcessPoolExecutor() as pool:
        for done, (mode, adv, level, tiers, ablations) in enumerate(pool.map(task, jobs), 1):
            for setting in BLOODRAGE:
                scenarios[mode][setting][str(adv)][level - 1] = tiers[setting]
                if ablations is not None:
                    ablation[mode][setting][level - 1] = ablations[setting]
            if done % 20 == 0:
                print(f"{done}/{len(jobs)} level jobs finished.", flush=True)
    return {"fights": FIGHTS, "rounds": ROUNDS, "target": TARGET, "enemyHit": ENEMY_HIT,
            "ablationAdv": ABLATION_ADV, "scenarios": scenarios, "ablation": ablation}


def main() -> None:
    folder = Path(__file__).resolve().parent
    template = (folder / "template.html").read_text(encoding="utf-8")
    marker = "/*DATA*/null"
    if template.count(marker) != 1:
        raise ValueError(f"{folder / 'template.html'} must contain exactly one {marker} marker")
    data = json.dumps(run(), separators=(",", ":"), allow_nan=False)
    out = folder / "warrior-damage-profile.html"
    out.write_text(template.replace(marker, data), encoding="utf-8")
    print(f"Wrote {out.name}.")


if __name__ == "__main__":
    main()
