import random
import unittest

from warrior_sim import MANEUVERS, Encounter, build_at


class FixedRoll(random.Random):
    def __init__(self, value: float) -> None:
        super().__init__(0)
        self.value = value

    def random(self) -> float:
        return self.value


HIT = FixedRoll(0.65)  # every d20 is a 14: a hit, never a crit


class WarriorDamageTests(unittest.TestCase):
    def test_titan_grip_adds_one_two_handed_nick_attack_per_weapon(self) -> None:
        def turn(level: int) -> float:
            return Encounter(build_at(level, "fury", False, disabled=MANEUVERS), HIT).turn(0, False)

        self.assertEqual(turn(9), 24)  # two shortsword attacks, one Nick, one bonus
        self.assertEqual(turn(10), 38)  # two greatsword attacks, two Nick, no bonus
        self.assertEqual(turn(11), 50)

    def test_great_weapon_master_adds_proficiency_to_all_five_titan_grip_swings(self) -> None:
        turn = Encounter(build_at(12, "fury", False, disabled=MANEUVERS), HIT).turn(0, False)
        self.assertEqual(turn, 50 + 5 * 4)

    def test_mortal_strike_waits_for_two_rage(self) -> None:
        arms = Encounter(build_at(3, "arms", False, disabled=MANEUVERS), HIT)
        self.assertEqual([arms.turn(i, False) for i in range(4)], [11, 19, 11, 19])

    def test_focused_strike_turns_a_near_miss_into_a_hit_then_heroic_strike_uses_the_rest(self) -> None:
        warrior = Encounter(build_at(1, "arms", False), FixedRoll(0.26))  # d20 6 + 5 misses AC 13 by 2
        warrior.rage = 2
        self.assertEqual(warrior.turn(0, False), 7 + 3 + 3.5)
        self.assertEqual(warrior.rage, 0)

    def test_revenge_spends_rage_on_a_reaction_attack_when_the_target_misses(self) -> None:
        warrior = Encounter(build_at(3, "fury", False), HIT)
        warrior.rage = 3
        self.assertEqual(warrior.enemy_turn(hit=False), 6.5 + 3.5)  # Revenge plus Heroic Strike
        self.assertEqual(warrior.rage, 0)

    def test_action_surge_does_not_repeat_light_weapon_followups(self) -> None:
        fighter = Encounter(build_at(17, "fighter_light", True), HIT)
        self.assertEqual([fighter.turn(i, False) for i in range(4)], [68, 68, 42.5, 42.5])


if __name__ == "__main__":
    unittest.main()
