# homebrewery

Shared notes for every class:

- [Balance discoveries](balance%20discoveries): numbers, power budget and scaling
- [Class design](class%20design): structure, wording and complexity rules
- [References](references): baseline sources and language

## Rogue

- [Class source](rogue/rogue) and [previous version](rogue/rogue_old)
- [Damage simulator](balance-sim/rogue/rogue_sim.py) and [damage report](balance-sim/rogue/rogue-damage-profile.html)

To regenerate the report, run this from the `homebrewery` folder:

```powershell
python .\balance-sim\rogue\rogue_sim.py
```

The simulator reads the [template](balance-sim/template.html) and writes the report next to the script.

## Shaman

- [Class source](shaman/shaman) (first draft, revised after the damage sim) and [previous version](shaman/shaman_old)
- [Damage simulator](balance-sim/shaman/shaman_sim.py) and [damage report](balance-sim/shaman/shaman-damage-profile.html)

To regenerate the report, run this from the `homebrewery` folder:

```powershell
python .\balance-sim\shaman\shaman_sim.py
```

The simulator reads its own [template](balance-sim/shaman/template.html) and compares the three Specializations, both as first drafted and with the revised rules, against the 2024 Paladin (and Ranger), in three resource modes: no resources, spell slots, everything.

## Druid

- [Class source](druid/druid) (brainstorm draft): half caster with Ranger and Artificer as the baseline. The 2024 Druid is a reference for spells, shape-shift power and flavor only.
- Earlier ideas, for inspiration only (not a baseline): [old homebrew Druid](druid/druid_old) and [PF2e Druid](druid/druid_pf2e)
- [Balance simulator](balance-sim/druid/druid_sim.py) and [report](balance-sim/druid/druid-damage-profile.html)

To regenerate the report, run this from the `homebrewery` folder:

```powershell
python .\balance-sim\druid\druid_sim.py
```

The simulator compares the four Specializations against the 2024 Paladin and Ranger in three resource modes (no resources, spell slots, everything). It also has a tank check (Guardian vs Paladin, damage taken) and a healer check (Restoration's healing without spell slots vs Lay on Hands). Set `CLEARCASTING = False` to measure what Clearcasting adds.

## Death Knight

- [Class source](death-knight/death-knight) (brainstorm draft): martial class on the Warrior skeleton, no spell slots. It spends Souls (from kills, Bloodied targets, crits, corpses, or Hit Point Dice) on Death Powers (Death Runes feature). Damage ceiling: 2x the 2024 Paladin. No sim yet.

## Warrior

- [Class source](warrior/warrior), [Rage Maneuvers draft](warrior/rage-maneuvers) and [Protection draft](warrior/protection)
- [Damage simulator](balance-sim/warrior/warrior_sim.py), [template](balance-sim/warrior/template.html), and [damage report](balance-sim/warrior/warrior-damage-profile.html)

To regenerate the standalone report, run this from the `homebrewery` folder:

```powershell
python .\balance-sim\warrior\warrior_sim.py
```

Arms and Fury are compared against two 2024 Champion Fighter builds, with a choice of style-matched or shared benchmarks. The report flags levels over **+50% DPR** and separates repeatable combat damage from fights with fresh resources. Titan Grip is modeled as **one Nick follow-up with each of the two two-handed weapons per turn** from level 10. The Warrior uses the [Rage maneuvers](warrior/rage-maneuvers) that deal damage (Heroic Strike, Execute, Focused Strike, Revenge). The report also shows each Warrior without maneuvers, has a Bloodrage on/off toggle, and includes a per-level table of how much damage each feature adds. The run takes about 3 minutes using all CPU cores; the Python tests are in `test_warrior_sim.py`.
