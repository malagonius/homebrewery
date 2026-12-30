# Half-Caster Baseline (D&D 2024 rules)

Reference for tuning the Horde Shaman. All three classes below use the 2024 rules, like the Shaman draft:

* **Paladin** and **Ranger**: *Player's Handbook* (2024).
* **Artificer**: *Eberron: Forge of the Artificer* (2025), the 2024-rules version.

Feature descriptions are short summaries for comparison, not rules text. Check the books for exact wording.

---

## 1. Shared Half-Caster Chassis

All three classes, and the Shaman, use the same spell slot progression and the same prepared-spell count.

| Level | Prepared Spells | 1st | 2nd | 3rd | 4th | 5th |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| 1 | 2 | 2 | — | — | — | — |
| 2 | 3 | 2 | — | — | — | — |
| 3 | 4 | 3 | — | — | — | — |
| 4 | 5 | 3 | — | — | — | — |
| 5 | 6 | 4 | 2 | — | — | — |
| 6 | 6 | 4 | 2 | — | — | — |
| 7 | 7 | 4 | 3 | — | — | — |
| 8 | 7 | 4 | 3 | — | — | — |
| 9 | 9 | 4 | 3 | 2 | — | — |
| 10 | 9 | 4 | 3 | 2 | — | — |
| 11 | 10 | 4 | 3 | 3 | — | — |
| 12 | 10 | 4 | 3 | 3 | — | — |
| 13 | 11 | 4 | 3 | 3 | 1 | — |
| 14 | 11 | 4 | 3 | 3 | 1 | — |
| 15 | 12 | 4 | 3 | 3 | 2 | — |
| 16 | 12 | 4 | 3 | 3 | 2 | — |
| 17 | 14 | 4 | 3 | 3 | 3 | 1 |
| 18 | 14 | 4 | 3 | 3 | 3 | 1 |
| 19 | 15 | 4 | 3 | 3 | 3 | 2 |
| 20 | 15 | 4 | 3 | 3 | 3 | 2 |

**Shaman check:** the Shaman table matches exactly. ✅

### Core Traits

| Trait | Paladin | Ranger | Artificer | **Shaman (draft)** |
|:---|:---|:---|:---|:---|
| Hit Die | d10 | d10 | d8 | **d8** |
| Saves | Wis, Cha | Str, Dex | Con, Int | **Str, Wis** |
| Armor | All + Shields | Light, Medium, Shields | Light, Medium, Shields | **Light, Medium, Shields** |
| Weapons | Simple, Martial | Simple, Martial | Simple | **Simple, Martial** |
| Skills | 2 | 3 | 2 | **2** |
| Tools | — | — | Thieves', Tinker's, 1 Artisan's | **Herbalism Kit** |
| Weapon Mastery | 2 (Lv 1) | 2 (Lv 1) | — | **Enhancement only (Lv 3)** |
| Cantrips | Only via Fighting Style | Only via Fighting Style | 2 → 4 | **2 Druid cantrips via Earthliving imbue** |
| Extra Attack | Core, Lv 5 | Core, Lv 5 | Subclass only | **Subclass only (Enhancement, Lv 5)** |
| Subclass levels | 3, 7, 15, 20 | 3, 7, 11, 15 | 3, 5, 9, 15 | **3, 7, 11, 15** *(was 3, 9, 10, 13, 17)* |

---

## 2. Paladin (2024)

| Lv | Feature | What it does |
|:---:|:---|:---|
| 1 | Lay on Hands | Pool of HP equal to 5 × Paladin level. As a Bonus Action, heal with it. Spending 5 points can remove Poisoned. The pool refills on a Long Rest. |
| 1 | Spellcasting | Charisma, half-caster, prepared spells. |
| 1 | Weapon Mastery | Mastery properties for 2 weapon kinds. |
| 2 | Fighting Style | Fighting Style feat, or *Blessed Warrior* for 2 Cleric cantrips. |
| 2 | Paladin's Smite | *Divine Smite* is always prepared. Cast it once per Long Rest without a slot. |
| 3 | Channel Divinity | 2 uses. Regain 1 on a Short Rest and all on a Long Rest. Starts with *Divine Sense*, which detects celestials, fiends, and undead. Rises to 3 uses at Lv 11. |
| 3 | Paladin Subclass | Oath: always-prepared oath spells plus features. |
| 4 | ASI | — |
| 5 | Extra Attack | Two attacks per Attack action. |
| 5 | Faithful Steed | *Find Steed* is always prepared. Cast it once per Long Rest without a slot. |
| 6 | Aura of Protection | You and allies within 10 ft add your Cha mod to saving throws. **Widely considered the strongest class feature in the game.** |
| 7 | Subclass feature | — |
| 8 | ASI | — |
| 9 | Abjure Foes | Channel Divinity option: frighten up to Cha mod creatures within 60 ft. |
| 10 | Aura of Courage | You and allies in your aura can't be Frightened. |
| 11 | Radiant Strikes | Melee weapon and unarmed hits deal +1d8 Radiant. |
| 12 | ASI | — |
| 13 | — | *(no feature)* |
| 14 | Restoring Touch | Lay on Hands can also end Blinded, Charmed, Deafened, Frightened, Paralyzed, or Stunned for 5 points each. |
| 15 | Subclass feature | — |
| 16 | ASI | — |
| 17 | — | *(no feature)* |
| 18 | Aura Expansion | Auras grow to 30 ft. |
| 19 | Epic Boon | — |
| 20 | Subclass capstone | — |

**Example subclass, Oath of Devotion:** Lv 3 oath spells and *Sacred Weapon* (Channel Divinity: + Cha to attacks, weapon sheds light), Lv 7 *Aura of Devotion* (immune to Charmed in the aura), Lv 15 *Smite of Protection* (Divine Smite grants half cover to the aura), Lv 20 *Holy Nimbus* (radiant aura, Advantage on saves vs fiends and undead).

**Role:** frontline tank, burst damage through smites, party save booster through auras, and emergency healing.

---

## 3. Ranger (2024)

| Lv | Feature | What it does |
|:---:|:---|:---|
| 1 | Spellcasting | Wisdom, half-caster, prepared spells. |
| 1 | Favored Enemy | *Hunter's Mark* is always prepared. Cast it without a slot a set number of times per Long Rest: 2 at Lv 1, 3 at Lv 5, 4 at Lv 9, 5 at Lv 13, 6 at Lv 17. |
| 1 | Weapon Mastery | Mastery properties for 2 weapon kinds. |
| 2 | Deft Explorer | Expertise in 1 skill and 2 languages. |
| 2 | Fighting Style | Fighting Style feat, or *Druidic Warrior* for 2 Druid cantrips. |
| 3 | Ranger Subclass | — |
| 4 | ASI | — |
| 5 | Extra Attack | Two attacks per Attack action. |
| 6 | Roving | +10 ft Speed, plus a Climb and Swim Speed, without heavy armor. |
| 7 | Subclass feature | — |
| 8 | ASI | — |
| 9 | Expertise | Expertise in 2 more skills. |
| 10 | Tireless | As a Magic action, gain 1d8 + Wis Temp HP (Wis mod uses per Long Rest). A Short Rest removes 1 Exhaustion level. |
| 11 | Subclass feature | — |
| 12 | ASI | — |
| 13 | Relentless Hunter | Taking damage can't break Concentration on *Hunter's Mark*. |
| 14 | Nature's Veil | As a Bonus Action, become Invisible until the end of your next turn (Wis mod uses per Long Rest). |
| 15 | Subclass feature | — |
| 16 | ASI | — |
| 17 | Precise Hunter | Advantage on attacks against your *Hunter's Mark* target. |
| 18 | Feral Senses | Blindsight 30 ft. |
| 19 | Epic Boon | — |
| 20 | Foe Slayer | *Hunter's Mark* damage die becomes a d10. |

**Example subclass, Hunter:** Lv 3 *Hunter's Lore* (learn a marked target's immunities, resistances, and vulnerabilities) and *Hunter's Prey* (Colossus Slayer or Horde Breaker), Lv 7 *Defensive Tactics*, Lv 11 *Superior Hunter's Prey* (part of the Hunter's Mark damage splashes to a second target), Lv 15 *Superior Hunter's Defense* (Reaction for Resistance to one hit).

**Role:** sustained single-target damage, exploration, and survival. It is the weakest class of the three in social scenes.

---

## 4. Artificer (2025, *Forge of the Artificer*)

| Lv | Feature | What it does |
|:---:|:---|:---|
| 1 | Spellcasting | Intelligence, half-caster, with tools as the spellcasting focus. Cantrips go 2 → 3 at Lv 10 → 4 at Lv 14. |
| 1 | Tinker's Magic | Know *Mending*. As a Magic action, create an ordinary piece of adventuring gear (rope, torch, caltrops…) that lasts until a Long Rest. Int mod uses per Long Rest. |
| 2 | Replicate Magic Item | Know magic item plans (4 → 8). After a Long Rest, create items from them (2 → 6 at once), such as Bag of Holding, Sending Stones, +1 weapon, or Wand of the War Mage. **This is the core of the class.** |
| 3 | Artificer Subclass | Subclass spells plus features. |
| 4 | ASI | — |
| 5 | Subclass feature | Often Extra Attack, for Battle Smith and Armorer. |
| 6 | Magic Item Tinker | Spend slots to recharge your items. Once per Long Rest, destroy an item to get a slot back. Once per Long Rest, transform an item into another plan. You can also hold 3 items at once. |
| 7 | Flash of Genius | When you or a creature within 30 ft fails an ability check or save, use your Reaction to add your Int mod. Int mod uses per Long Rest. |
| 8 | ASI | — |
| 9 | Subclass feature | — |
| 10 | Magic Item Adept | Attune to 4 items. |
| 11 | Spell-Storing Item | Store a 1st–3rd level Artificer spell in an item. **Anyone** holding it can cast it, a limited number of times. |
| 12 | ASI | — |
| 13 | — | *(no feature)* |
| 14 | Advanced Artifice | Attune to 5 items. Regain a Flash of Genius use on a Short Rest. |
| 15 | Subclass feature | — |
| 16 | ASI | — |
| 17 | — | *(no feature)* |
| 18 | Magic Item Master | Attune to 6 items. |
| 19 | Epic Boon | — |
| 20 | Soul of Artifice | When you drop to 0 HP, destroy items you made to stay up with 20 HP per item. Regain Flash of Genius uses on a Short Rest while attuned to an item. |

**Example subclass, Battle Smith:** Lv 3 *Steel Defender* companion and Int-based weapon attacks, Lv 5 *Extra Attack*, Lv 9 *Arcane Jolt* (damage or healing through weapon or defender hits), Lv 15 *Improved Defender*.

**Role:** **support through items and prep work**, problem solving, and utility. Much of the class's power is handed to the party. It has the closest design goal to the Shaman.

---

## 5. Level by Level, Side by Side

Subclass features are marked *(S)*. ASI and Epic Boon are left out to keep the table readable. Shaman Specialization features are also marked *(S)*.

| Lv | Paladin | Ranger | Artificer | **Shaman** |
|:---:|:---|:---|:---|:---|
| 1 | Lay on Hands, Spellcasting, Weapon Mastery | Spellcasting, Favored Enemy, Weapon Mastery | Spellcasting, Tinker's Magic | **Spellcasting, Totems, Spirit Tongue** |
| 2 | Fighting Style, Paladin's Smite | Deft Explorer, Fighting Style | Replicate Magic Item | **Elemental Imbue, Ghost Wolf** |
| 3 | Channel Divinity, *(S)* | *(S)* | *(S)* | **Specialization *(S: totem + 2 features)*, Elemental Affinity** |
| 4 | — | — | — | — |
| 5 | Extra Attack, Faithful Steed | Extra Attack | *(S)* | **Awakening, Farseer Rituals** |
| 6 | Aura of Protection | Roving | Magic Item Tinker | — |
| 7 | *(S)* | *(S)* | Flash of Genius | **Totemic Projection**, ***(S)*** |
| 8 | — | — | — | — |
| 9 | Abjure Foes | Expertise | *(S)* | **Second Affinity** |
| 10 | Aura of Courage | Tireless | Magic Item Adept | **Bloodlust** |
| 11 | Radiant Strikes | *(S)* | Spell-Storing Item | ***(S)*** |
| 12 | — | — | — | — |
| 13 | — | Relentless Hunter | — | **Farseer Rituals improvement** |
| 14 | Restoring Touch | Nature's Veil | Advanced Artifice | **Third Affinity** |
| 15 | *(S)* | *(S)* | *(S)* | ***(S)*** |
| 16 | — | — | — | — |
| 17 | — | Precise Hunter | — | **Call of the Elements** |
| 18 | Aura Expansion | Feral Senses | Magic Item Master | **Primal Totem** |
| 19 | Epic Boon | Epic Boon | Epic Boon | Epic Boon |
| 20 | *(S)* capstone | Foe Slayer | Soul of Artifice | **For the Horde** |
| **Empty levels** | 13, 17 | none | 13, 17 | **6** |
| **Levels with 2+ new features** | 1, 2, 3, 5 | 1, 2 | 1 | **1, 2, 3, 5, 7** *(was 1, 2, 3, 11, 14)* |

---

## 6. Resource Budget Comparison

Count of **separate things the player must track** at level 11 or higher, core class only:

| Class | Trackers | List |
|:---|:---:|:---|
| Paladin | 5 | Slots, Lay on Hands pool, Channel Divinity, free Smite, free Steed |
| Ranger | 4 | Slots, free Hunter's Mark, Tireless, Nature's Veil |
| Artificer | 5–6 | Slots, Tinker's Magic, Flash of Genius, Drain (1/LR), Transmute (1/LR), stored spell charges |
| **Shaman** | **6 + subclass** | Slots, Awakening (Lv 5), Ghost Wolf, Astral Recall (Lv 13), Bloodlust, Primal Totem (Lv 18), plus Earth Shield free use, Shamanistic Rage, or Wellspring (Lv 15). *Elemental Shields removed. All other Farseer Rituals and Spirit Tongue are ritual-only (no tracker). Elemental's Storm Keeper, Elemental Mastery, and Awakened Element all spend Awakening, so they add no new tracker.* |

The Shaman also manages **board state**: up to 4 active totems with element and Greater limits, 120 ft range, and the HP of each totem. No baseline class has this. It is the class's identity, but it also costs mental load.

### Free or Extra Casting Compared

| Class | "Free" magic on top of slots |
|:---|:---|
| Paladin | 1 free *Divine Smite*, 1 free *Find Steed*, 2–3 Channel Divinity |
| Ranger | 2–6 free *Hunter's Mark* (still needs Concentration) |
| Artificer | None directly. The value is in items and stored spells. |
| **Shaman** | Unlimited Lesser Totems (Searing as a Bonus Action turret), **2–4 Awakening uses that work as slots up to 3rd level and regain on a Short Rest**, free ritual casting (Spirit Tongue, Farseer Rituals), plus 1/LR features (Astral Recall, Bloodlust, Primal Totem) and Restoration's Wellspring |

Awakening sits in the same budget space as Paladin's Channel Divinity: 2 uses, regain 1 on a Short Rest. However, Awakening converts directly into slot-level effects. It is **the single biggest budget item to watch**.

---

## 7. Support, Social and Exploration Features in the Baseline

| Class | Out-of-combat / social / RP features |
|:---|:---|
| Paladin | Divine Sense (detection), Faithful Steed (mount), Cha-based class (strong face by stats, not by features) |
| Ranger | Deft Explorer (Expertise + 2 languages), Roving (climb/swim), Expertise ×2 more, Tireless (Exhaustion recovery), Feral Senses |
| Artificer | Tinker's Magic (make gear), Replicate Magic Item (Sending Stones, Bag of Holding…), 3 tool proficiencies, Spell-Storing Item (gives magic to non-casters) |
| *Bard (not a half-caster, reference for "support")* | *Expertise, Jack of All Trades, Bardic Inspiration on checks, Countercharm-style protection, many social spells* |
| **Shaman** | **Spirit Tongue** (Primordial + 1 language, *Speak with Animals* ritual, Wis for Persuasion with beasts, elementals, fey, and spirit-honoring communities), Ghost Wolf (travel/tracking), Farseer Rituals: Water Walking, **Ancestral Counsel** (*Augury*), **Elemental Communion** (question the local element spirits), Far Sight (*Clairvoyance*), **Voice of the Ancestors** (*Speak with Dead*), Astral Recall (party teleport home), Enhancement's **Elemental Weapons** (arms allies), Herbalism Kit |

**Gap (closed in tuning pass 2):** the Shaman now talks to beasts, elements, and ancestors through Spirit Tongue and the Farseer Rituals. None of these add a tracker or combat power.

---

## 8. First Findings: Shaman vs Baseline

### 🔧 Tuning pass 1 (applied to the draft)
* **Subclass levels** moved to **3, 7, 11, 15**, matching the Ranger. The old Lv 10 features moved to Lv 7 and the old Lv 13 features moved to Lv 11. The two TBD slots (old Lv 9 and 17) became one TBD at Lv 15.
* **Level density** is close to the Paladin, with doubles at 1, 2, 3, 5, and 7, and Lv 6 empty. Awakening moved from Lv 3 to 5, Second Affinity from 7 to 9, Bloodlust from 11 to 10, and Call of the Elements from 15 to 17.
* **Farseer Rituals** (Lv 5) replace the Farseer's Kit. Water Walk (Lv 5) and Clairvoyance (Lv 13) are ritual-only with no uses to track. Astral Recall moved to Lv 13 and stays at 1/LR. Ghost Wolf (Lv 2) is now a standalone feature. Elemental Shields were removed.
* **Totem cap:** one active totem per element, max 4, and any of them can be Greater. No feature grants a second totem of the same element. Instead, Elemental's Fire Greater Totems also carry Searing's Pulse, and Restoration's Water Greater Totems also carry Healing Stream's Aura and Pulse, plus double HP. This replaces the old "two Greater Totems" perk.
* **Concentration added to:** Stoneskin, Earthgrab, Strength of Earth, Living Water (the strongest group-wide totems when stacked), Bloodlust, and the Primal Totems Skyfury and Spirit Link.
* **Kept by design:** Fire Nova stays at *Fireball* damage from a 2nd-level slot.

### ?? Tuning pass 2 (applied to the draft)
* **Core:**
  * Elemental Shields removed.
  * **Totemic Projection** (Lv 7) is now a core feature, built from Master of the Elements: as a Bonus Action, move all totems 30 ft, and move one for free when you spend a slot or Awakening use.
  * **Searing** is now a turret like the Artificer's cannon: its Pulse can also be triggered as a Bonus Action, once per turn.
* **Social / RP:** **Spirit Tongue** (Lv 1) plus three new Farseer Rituals: Ancestral Counsel and Elemental Communion at Lv 5, and Voice of the Ancestors at Lv 13.
* **Specialization Totems:** each Specialization has one exclusive totem per totem level, granted at Lv 3, 5, 9, 13, and 17 like Paladin oath spells.
  * New totems: Flame Shock, Thunderhead, Crash Lightning, and Earthen Wall.
  * Existing totems now tied to a Specialization: Living Flame, Strength of Earth, Grace of Air, Living Water, and Mana Spring.
* **Prepared spells reduced** to pay for the extra Specialization totems: ?1 from Lv 9, ?2 from Lv 13, and ?3 from Lv 17. Always-prepared totems plus prepared spells now total 20 at Lv 20 (5 Specialization + 3 affinity gifts + 12 prepared). That's the same as before this pass and below the Paladin's 25 (15 prepared + 10 oath spells).
* **Elemental:**
  * Lv 3 *Elemental Fury*: 2 Fire/Lightning cantrips; a Searing turret with 2d8 damage (3d8 at Lv 11), 60 ft range, and 5 ? level HP; Fire Greater Totems also carry Searing's Pulse.
  * Lv 3 *Lava Burst* replaces Overload. As a Magic action, spend a slot: 2d8 + Wis Fire, +1d8 per slot level, with no roll, against a target that took Fire damage since your last turn.
  * Lv 7 *Storm Keeper*: +1d8 Lightning on the first damage from your spells, totems, or Lava Burst each turn.
  * Lv 11 *Elemental Mastery*: ignore Fire and Lightning Resistance, and Lava Burst can use Awakening.
  * Lv 15 *Awakened Element*: Lava Beam, Tempest, Earthquake, or Icefury, set by your Primary Affinity (Elemental Shamans now choose any element as Primary), for one Awakening use.
* **Enhancement:**
  * The Lv 3 slot rider was renamed **Maelstrom Strike**.
  * Lv 7 **Elemental Weapons**: after a rest, imbue the weapons of up to Wis mod allies with Flametongue or Rockbitter. This replaces Dual Imbue.
  * Lv 15 **Stormstrike**: once per turn, an extra off-hand attack as part of the Attack action.
  * Shamanistic Rage at 1/Short Rest is kept as is (see below).
* **Restoration:**
  * Lv 3 Earthen Wall totem.
  * Lv 15 **Wellspring**: after a Long Rest, the first Water Greater Totem of each level 1?4 is planted for free, at its base level. Mana Spring is excluded.

**Balance notes for pass 2**
* *Searing turret* (core): 1d6 for a Bonus Action is about the Ranger's Hunter's Mark. It competes with planting totems for the Bonus Action, which is the intended tension.
* *Elemental Lv 5 round* (Fire Bolt + turret): about 2d10 + 2d8 ? 20, close to a Paladin's 2 ? (2d6 + 4) = 22. Lava Burst matches Divine Smite's dice but takes your action. In exchange it needs no roll, so it has no miss risk.
* *Shamanistic Rage*: one round of Resistance to all damage per Short Rest at Lv 11 is **balanced, on the weak side**. Compare the Rogue's Uncanny Dodge (every round, from Lv 5) and the Hunter's Lv 15 defense. If it feels flat in play, let it also grant Temp HP equal to your Shaman level.
* *Elemental Weapons*: Rockbitter's +1 AC on 3?4 allies all day is the strongest part. If it's too much, limit allies to Flametongue only.
* *Wellspring*: up to 4 free slot-equivalents (1st?4th) per day, all healing or support. That's high for a Lv 15 feature, but it fits a healer and costs nothing to track beyond "used / not used".

*The notes below are from the original review, before tuning passes 1 and 2.*

### ✅ Fine / on target
* Slot table, Hit Die, armor, and save choices sit within the baseline range.
* Extra Attack only through the Enhancement subclass follows the Artificer pattern. Good for a support class.
* Stormstrike/Overload (2d6 + 1d6 per slot level) is weaker per slot than Divine Smite (2d8 + 1d8 per slot level). **However**, it costs no Bonus Action, while the 2024 Smite does.
* Elemental Imbue (3 options, chosen on a Long Rest) works like the Fighting Style choice. Earthliving's 2 Druid cantrips directly match the Ranger's *Druidic Warrior*.
* Astral Recall at Lv 14 lines up with *Teleport*-like utility other classes get around tier 3.

### ⚠️ Needs tuning
1. **Too many subclass levels.** The baseline uses 4 subclass levels after the pick. The Shaman uses 5 (3, 9, 10, 13, 17) and its subclass also grants totems at 5, 9, and 13. Levels 9 and 10 are back to back. Consider **3, 7, 11, 15** like the Ranger. Second Affinity could move to Lv 9 or 10.
2. **No empty or "breathing" levels, and many double levels** (2, 3, 11, 14). The baseline has 0–2 empty levels and doubles up mostly in tier 1. Lv 3 is especially dense: Specialization with 3 parts, Affinity, and Awakening together.
3. **Too many 1/LR trackers (8 vs 4–5).** Candidates to fold together:
   * Merge **Far Sight**, **Water Walking**, and **Astral Recall** into one scaling "Farseer ritual" list, like the Warlock's invocations or the Paladin's always-prepared spells.
   * Give **Ghost Wolf** and **Elemental Shields** one shared uses pool, or make Elemental Shields cost Awakening.
4. **Concentration-free stacking.** Greater Totems don't need Concentration. A Shaman can run a Concentration spell, a Greater Totem, and 3 Lesser Totems at once, and a Restoration Shaman can run 2 Greater Totems. The baseline's only always-on support (Paladin auras) is passive and has a fixed radius. Watch especially for *Living Water* (Advantage on all saves), *Strength of Earth* (+2 to hit and damage), and *Windfury* stacking with *Bless* or *Haste*.

### 🚩 Possibly off the rails (check in playtest)
* **Fire Nova** (Elemental, Lv 5): 8d6 in a 20-ft radius from a **2nd-level** slot. That is *Fireball* damage one spell level early. The one-turn delay and warning help, but it can also be planted with Awakening.
* **Bloodlust** (Lv 11): a party-wide, Concentration-free, *Haste*-like effect for up to Wis mod creatures. The baseline has nothing similar before tier 4. Exhaustion is a real cost, but this is a big jump in power.
* **Primal Totem, Spirit Link** (Lv 18): Resistance to all damage plus 2d8 HP per round for the group, free, without Concentration. It is far above Aura Expansion or Feral Senses at the same level.
* **Stoneheart** (5th-level totem): halving all damage you take is strong, but it is self-only and the totem can be targeted. Likely OK, so just keep an eye on it.

### 💡 Room for social / RP features (to keep the budget balanced, add them **by replacing** a tracker above)
Ideas in the style of Artificer and Bard utility features, with low combat impact:
* **Spirit Speech (Lv 1–2):** know Primordial. Cast *Speak with Animals* as a ritual. Elementals and nature spirits start Indifferent instead of Hostile.
* **Ancestral Counsel:** cast *Augury* as a ritual, or ask the ancestors one question per Long Rest (*Commune*-lite).
* **Elemental Communion (tier 2):** a 10-minute ritual that asks the local elements about the area (*Commune with Nature*-lite: terrain, water, recent creatures passing through).
* **Voice of the Tribe:** add Wis mod to Persuasion or Insight checks with tribal, primitive, or nature-bound communities. Alternatively, gain Expertise in one social skill.
* **Spirit Healer (Herbalism):** during a Short Rest, allies who spend Hit Dice regain extra HP (a nod to the 2014 Bard's *Song of Rest*).
* **Totem of Peace (Lesser Totem variant):** a non-combat totem that calms beasts or gives Advantage on Charisma checks to calm hostile creatures within 10 ft.
