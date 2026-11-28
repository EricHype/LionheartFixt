# Gate 2 against one playthrough

Every row of `qa.md`'s *Gate 2 - the feature checklist* (0.1.0 through 0.10.0, 615 rows), marked against what one real save records. The save is the maintainer's `QuickSave.sav` of 2026-11-28: a level 13 Demokin who sided with the Goblin Horde to Champion, became a Dark Wielder and Necromancer, took the Thieves' route against the beggars, and killed Torquemada and Raphael. A save holds the quest log (status and active state of 54 quests), the perks and the scripting variables, so it proves outcomes on the route taken. It cannot prove routes not taken, or what a line says and whether a reply is offered, unless that step was unavoidable on a completed route.

| Verdict | Means | Count |
|---|---|---|
| SAVE | the row's pass is recorded in the save, or was a forced step on a route the save shows complete | 46 |
| NOT REACHED | another route, faction, race, stat or failure branch, or nothing the save records | 520 |
| STALE | a later release changed the behaviour the row describes; rewrite before testing | 38 |
| UNSURE | the save shows the outcome but not which branch produced it, or lacks the data | 11 |

**Update, 2026-11-28:** the 36 STALE rows were rewritten in `qa.md` against the current game (marked REWRITTEN below), three of them split (H10b, G10b, Q11b), and MS17 and PM17 are correct again since 0.99.49 restored Brother Michel's nodes (marked RESTORED). No row is stale now.

Strict by design: when in doubt a row is NOT REACHED, because a false SAVE hides a real test.

## Findings beyond the marks

- **Brother Michel's Fixt nodes were lost in 0.16.0 (MS17, PM17).** `141 out of the east` and the ring reply (*"A snake eating its tail..."*) were in `BrotherMichel.DialogTree` through 0.11.0 and are absent from 7a15e11 (0.16.0 tier 6) onward; its message does not mention them. A regression, not a design change.
- **`Esteban Dead` is unset although the patrol contract is complete (X8c).** The only reply that pays the contract (`3 Return Dialogue`, *"He does not breathe..."*) runs `Esteban Death Consequences`, which sets it on the player, yet the save holds no trace of it. Javier's 0.99.39 refusal reads that variable, so this character may never be refused. Needs investigating.
- **Two copies each of `Goblin Chum` and `Goblin Champion` (G7c).** The second Champion fits G8 (the Khan's own perk beside Fixt's); no row expects a second Chum.

Marked 2026-11-28; spot-checked by hand (H8, G11, F7, C5, O4 among others). Remake it against a later save when more of the game has been played.

# Gate 2 audit against QuickSave.sav (2026-11-28, level 13 Demokin)

One verdict per Gate 2 row of docs/qa.md. SAVE: the save proves it. NOT REACHED: route not taken or not recorded. STALE: a later release changed it. UNSURE: evidence missing.

## Fix - the repaired dead ends

| ID | Verdict | Evidence |
|---|---|---|
| F1 | NOT REACHED | Optional branch; the save records nothing about it. |
| F2 | NOT REACHED | Marked not testable in the row itself (node has no inbound links). |
| F3 | NOT REACHED | Marked not testable in the row itself (balloon only). |
| F4 | NOT REACHED | Optional branch; the save records nothing about it. |

## Extend - the way into the Horde

| ID | Verdict | Evidence |
|---|---|---|
| H1 | NOT REACHED | Stat or reply variant; PE and reply choice not in the save. |
| H2 | NOT REACHED | Stat or reply variant; PE and reply choice not in the save. |
| H3 | NOT REACHED | Stat or reply variant; PE and reply choice not in the save. |
| H4 | NOT REACHED | Stat or reply variant; PE and reply choice not in the save. |
| H5 | NOT REACHED | Stat or reply variant; PE and reply choice not in the save. |
| H6 | NOT REACHED | Stat or reply variant; PE and reply choice not in the save. |
| H7 | NOT REACHED | Stat or reply variant; PE and reply choice not in the save. |
| H8 | SAVE | Spy for Hrubjub the Goblin Compleated. |
| H9 | SAVE | Completion line is unavoidable on the reply that completes Spy for Hrubjub (Compleated). |
| H10 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: Tier bonuses now go only to a character sworn to no order (build_goblin_standing_by_title, 0.99.37); this sworn Wielder gets the title only. |

## Extend - the faction gates

| ID | Verdict | Evidence |
|---|---|---|
| G1 | NOT REACHED | Which camp-entry reply was used is not recorded. |
| G2 | NOT REACHED | Which camp-entry reply was used is not recorded. |
| G3 | NOT REACHED | Which camp-entry reply was used is not recorded. |
| G4 | NOT REACHED | Which camp-entry reply was used is not recorded. |
| G5 | NOT REACHED | Which camp-entry reply was used is not recorded. |
| G6 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: Numeric rank and tier bonuses replaced by title perks; bonuses only if unsworn (build_goblin_standing_by_title, 0.99.37). |
| G7 | NOT REACHED | Spy quest also counts as a service; order of services not recorded. |
| G7b | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: Checks numeric Goblin Rank 1->2->3; the ladder now reads title perks, no rank for sworn characters (build_goblin_standing_by_title). |
| G7c | UNSURE | Perk list holds Goblin Chum twice and Goblin Champion twice; cannot tell if a late service duplicated a title. |
| G7d | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: Everlasting rewards now dispatch Name Goblin Champion, not one rank step (build_goblin_standing_by_title, 0.99.37). |
| G8 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: 'Rank 3' gone: Everlasting names Champion directly, faction only if unsworn (build_goblin_standing_by_title). Save does hold two Champion perks. |
| G9 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: rank==2 guard replaced by perk-based Name Goblin Champion dispatch (build_goblin_standing_by_title, 0.99.37). |
| G10 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: Sums tier bonuses by rank; bonuses now only for an unsworn character (build_goblin_standing_by_title). This character is a sworn Wielder. |
| G11 | SAVE | Perks held: Goblin Chum, Goblin Blooded, Goblin Champion. |

## 0.1.2 - the camp reacts to standing

| ID | Verdict | Evidence |
|---|---|---|
| T1 | NOT REACHED | Greeting line, not required for any recorded outcome. |
| T2 | NOT REACHED | Greeting line, not required for any recorded outcome. |
| T3 | NOT REACHED | Greeting line, not required for any recorded outcome. |
| T4 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: Quote changed: Rakeb now says 'The frogs have been saying so', reworded in 0.99.1. |
| T5 | NOT REACHED | Greeting line, not required for any recorded outcome. |
| T6 | NOT REACHED | Greeting line, not required for any recorded outcome. |
| T7 | NOT REACHED | Greeting line, not required for any recorded outcome. |
| T8 | NOT REACHED | Greeting line, not required for any recorded outcome. |
| T9 | NOT REACHED | Greeting line, not required for any recorded outcome. |
| T10 | NOT REACHED | Greeting line, not required for any recorded outcome. |
| T11 | NOT REACHED | Greeting line, not required for any recorded outcome. |
| T12 | NOT REACHED | Greeting line, not required for any recorded outcome. |
| T13 | NOT REACHED | Greeting line, not required for any recorded outcome. |

## 0.1.4 - what playtesting found

| ID | Verdict | Evidence |
|---|---|---|
| F1 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: Checks numeric rank 3; standing now read from title perks (build_goblin_standing_by_title). Save holds all three titles. |
| F2 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: Running-total tier bonuses apply only to an unsworn character now (build_goblin_standing_by_title, 0.99.37). |
| F3 | NOT REACHED | Rakeb's mid-errand greetings are not recorded; selector also changed in 0.99.26 (build_woodcutter_fixes). |
| F4 | NOT REACHED | Not recorded in the save. |
| F5 | SAVE | Kill Guard Esteban for the Goblin Patrol Compleated; Seek out Guard Esteban Failed. |
| F6 | NOT REACHED | Not recorded in the save. |
| F7 | SAVE | Met the Goblin Girl=3 and Gave the Goblin Girl the Liver=1: the pie chain needs a non-first-meeting greeting. |
| F8 | NOT REACHED | Not recorded in the save. |

## Extend - the checks

| ID | Verdict | Evidence |
|---|---|---|
| C1 | NOT REACHED | Stat-gated reply; the character's IN/CH/ST/Tribal and reply choice are not in the save. |
| C2 | NOT REACHED | Stat-gated reply; the character's IN/CH/ST/Tribal and reply choice are not in the save. |
| C3 | NOT REACHED | Stat-gated reply; the character's IN/CH/ST/Tribal and reply choice are not in the save. |
| C4 | NOT REACHED | Stat-gated reply; the character's IN/CH/ST/Tribal and reply choice are not in the save. |
| C5 | SAVE | Fixt Companion Health Watch Trapped Conquistador=1: Ernesto joined. |
| C6 | NOT REACHED | Stat-gated reply; the character's IN/CH/ST/Tribal and reply choice are not in the save. |
| C7 | NOT REACHED | Stat-gated reply; the character's IN/CH/ST/Tribal and reply choice are not in the save. |
| C8 | NOT REACHED | Stat-gated reply; the character's IN/CH/ST/Tribal and reply choice are not in the save. |
| C9 | NOT REACHED | Stat-gated reply; the character's IN/CH/ST/Tribal and reply choice are not in the save. |
| C10 | NOT REACHED | Stat-gated reply; the character's IN/CH/ST/Tribal and reply choice are not in the save. |
| C11 | NOT REACHED | Stat-gated reply; the character's IN/CH/ST/Tribal and reply choice are not in the save. |
| C12 | NOT REACHED | Stat-gated reply; the character's IN/CH/ST/Tribal and reply choice are not in the save. |
| C13 | NOT REACHED | Stat-gated reply; the character's IN/CH/ST/Tribal and reply choice are not in the save. |
| C14 | NOT REACHED | Stat-gated reply; the character's IN/CH/ST/Tribal and reply choice are not in the save. |
| C15 | NOT REACHED | Stat-gated reply; the character's IN/CH/ST/Tribal and reply choice are not in the save. |
| C16 | NOT REACHED | Stat-gated reply; the character's IN/CH/ST/Tribal and reply choice are not in the save. |
| C17 | NOT REACHED | Stat-gated reply; the character's IN/CH/ST/Tribal and reply choice are not in the save. |
| C18 | NOT REACHED | Stat-gated reply; the character's IN/CH/ST/Tribal and reply choice are not in the save. |
| C19 | NOT REACHED | Stat-gated reply; the character's IN/CH/ST/Tribal and reply choice are not in the save. |
| C20 | NOT REACHED | Stat-gated reply; the character's IN/CH/ST/Tribal and reply choice are not in the save. |
| C21 | NOT REACHED | Stat-gated reply; the character's IN/CH/ST/Tribal and reply choice are not in the save. |
| C22 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: ST 8+ route now reaches 71 in the goblin's own words, not 70 scared (MS20, 0.10.0). |
| C23 | NOT REACHED | Child Killer perk suggests an evil Scar Ravine outcome; Horde reply not recorded. |
| C24 | NOT REACHED | Stat-gated reply; the character's IN/CH/ST/Tribal and reply choice are not in the save. |
| C25 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: Salt-pork trade now reaches 72, not 70 scared (MS20, 0.10.0). |
| C26 | NOT REACHED | Stat-gated reply; the character's IN/CH/ST/Tribal and reply choice are not in the save. |
| C27 | NOT REACHED | Stat-gated reply; the character's IN/CH/ST/Tribal and reply choice are not in the save. |

## Restore - the cut characters

| ID | Verdict | Evidence |
|---|---|---|
| R1 | SAVE | Met the Goblin Girl=3, Gave the Goblin Girl the Liver=1. |
| R2 | SAVE | First meeting is unavoidable; Met the Goblin Girl=3. |
| R3 | NOT REACHED | With the woodcutter dead the return greeting is node 200, not node 2; not recorded. |
| R4 | NOT REACHED | Optional branch, not recorded. |
| R5 | NOT REACHED | Optional branch, not recorded. |
| R6 | NOT REACHED | Optional branch, not recorded. |
| R7 | NOT REACHED | Optional branch, not recorded. |
| R8 | NOT REACHED | Optional branch, not recorded. |
| R9 | NOT REACHED | Optional branch, not recorded. |
| R10 | NOT REACHED | Optional branch, not recorded. |
| R11 | SAVE | Woodcutter Dead=1 and Gave the Goblin Girl the Liver=1: the liver chain opens from node 200. |

## Restore - the poisoned pie

| ID | Verdict | Evidence |
|---|---|---|
| P1 | UNSURE | Liver handed over (Gave the Goblin Girl the Liver=1); plain vs PE/IN reply and pie in inventory not recorded. |
| P2 | NOT REACHED | Not recorded; inventory and reply choice are not in the evidence. |
| P3 | NOT REACHED | Not recorded; inventory and reply choice are not in the evidence. |
| P4 | NOT REACHED | Not recorded; inventory and reply choice are not in the evidence. |
| P5 | NOT REACHED | Not recorded; inventory and reply choice are not in the evidence. |
| P6 | NOT REACHED | Not recorded; inventory and reply choice are not in the evidence. |
| P7 | NOT REACHED | Not recorded; inventory and reply choice are not in the evidence. |
| P8 | NOT REACHED | Not recorded; inventory and reply choice are not in the evidence. |

## 0.2 - the Goblin Girl follows, but only in the Warrens

| ID | Verdict | Evidence |
|---|---|---|
| F1 | SAVE | Fixt Companion Goblin Girl=1 (travelled with you), Health Watch Goblin Girl=1. |
| F2 | NOT REACHED | Follow and exit behaviour is not recorded. |
| F3 | NOT REACHED | Follow and exit behaviour is not recorded. |
| F4 | NOT REACHED | Follow and exit behaviour is not recorded. |
| F5 | NOT REACHED | Follow and exit behaviour is not recorded. |
| F6 | NOT REACHED | Follow and exit behaviour is not recorded. |
| F7 | NOT REACHED | Follow and exit behaviour is not recorded. |
| F8 | NOT REACHED | Follow and exit behaviour is not recorded. |
| F9 | NOT REACHED | Follow and exit behaviour is not recorded. |
| F10 | NOT REACHED | Follow and exit behaviour is not recorded. |
| F11 | NOT REACHED | Follow and exit behaviour is not recorded. |

## 0.2 - Esteban and the bandit you killed before he asked

| ID | Verdict | Evidence |
|---|---|---|
| E1 | NOT REACHED | Which bandit route (pre-killed or assigned) was taken is not recorded. |
| E2 | NOT REACHED | Which bandit route (pre-killed or assigned) was taken is not recorded. |
| E3 | UNSURE | Find the Crossroads Bandit Compleated, but the save cannot show it was the pre-killed route. |
| E4 | NOT REACHED | Which bandit route (pre-killed or assigned) was taken is not recorded. |
| E5 | NOT REACHED | Which bandit route (pre-killed or assigned) was taken is not recorded. |
| E6 | UNSURE | Find the Crossroads Bandit Compleated, but the save cannot show it was the assigned route. |

## 0.5 - buying Tomas out

| ID | Verdict | Evidence |
|---|---|---|
| B1 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: Quoted reply no longer in Warning Troll tree; now 'I am looking for a human child...' (troll rewrite, 0.99.24). |
| B2 | NOT REACHED | How the debt or peace was settled is not recorded; no Tomas-debt variable. |
| B3 | NOT REACHED | Price route not recorded. |
| B4 | NOT REACHED | How the debt or peace was settled is not recorded; no Tomas-debt variable. |
| B5 | NOT REACHED | How the debt or peace was settled is not recorded; no Tomas-debt variable. |
| B6 | NOT REACHED | How the debt or peace was settled is not recorded; no Tomas-debt variable. |
| B7 | NOT REACHED | How the debt or peace was settled is not recorded; no Tomas-debt variable. |
| B8 | NOT REACHED | Tomas found (Find the lost boy Tomas Compleated) but whether the pit was settled first is not recorded. |
| B9 | NOT REACHED | How the debt or peace was settled is not recorded; no Tomas-debt variable. |
| B10 | NOT REACHED | How the debt or peace was settled is not recorded; no Tomas-debt variable. |
| B11 | NOT REACHED | How the debt or peace was settled is not recorded; no Tomas-debt variable. |
| B12 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: Quoted parley line no longer in the tree; entrance troll text rewritten (build_troll_voice, 0.99.24). |
| B13 | NOT REACHED | How the debt or peace was settled is not recorded; no Tomas-debt variable. |
| B14 | NOT REACHED | How the debt or peace was settled is not recorded; no Tomas-debt variable. |
| B15 | NOT REACHED | How the debt or peace was settled is not recorded; no Tomas-debt variable. |
| B16 | NOT REACHED | How the debt or peace was settled is not recorded; no Tomas-debt variable. |

## 0.5 - the Red Ore trade

| ID | Verdict | Evidence |
|---|---|---|
| O1 | NOT REACHED | Not recorded; negative or alternative path. |
| O2 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: Old opener quoting node 96 replaced by 'Is there anything your people need from the city?' (AU3/TR6, 0.5; 0.99.24). |
| O3 | SAVE | The Red Ore Trade Compleated; hearing the terms is the only way to take it. |
| O4 | SAVE | The Red Ore Trade Compleated with state 0 (TRD4K8ZM) activated. |
| O5 | NOT REACHED | Absence of the repeat offer is not recorded. |
| O6 | NOT REACHED | Reply proven on one opening (state 1 reached), not on every opening. |
| O7 | UNSURE | Demokin reached state 1, but which of Eduardo's eight openings he used is not recorded. |
| O8 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: Tongs line present, but 'Fourteen years I have sent boys' no longer in Blacksmith tree (reworded 0.99.1). |
| O9 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: State part held (TRD7Q2NB), but Eduardo now names Mateo unless the player offers Tomas (AU7/AU8, 0.5). |
| O10 | NOT REACHED | Not recorded; negative or alternative path. |
| O11 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: Chief no longer hands the ore: 102 word carried sends you to the chest (0.11.0 ore chest, TP1). |
| O12 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: Ore now taken from the chest across the pit, not handed over (0.11.0 ore chest, TP1). |
| O13 | NOT REACHED | Not recorded; negative or alternative path. |
| O14 | NOT REACHED | Not recorded; negative or alternative path. |
| O15 | NOT REACHED | Not recorded; negative or alternative path. |

## 0.5 - the missing blank line: 47 broken replies across three releases

| ID | Verdict | Evidence |
|---|---|---|
| BL1 | UNSURE | Red Ore Trade passed state 1, but plain vs Barter 35 agreement is not recorded. |
| BL2 | UNSURE | Red Ore Trade passed state 1, but plain vs Barter 35 agreement is not recorded. |
| BL3 | NOT REACHED | Not recorded. |
| BL4 | NOT REACHED | Two of three turn-ins done (Quinn Reagents Delivered=2); hide turn-in never reached. |
| BL5 | NOT REACHED | Not recorded. |
| BL6 | NOT REACHED | Tooling check, not a play outcome. |

## 0.5 - continuity audit of the whole troll faction

| ID | Verdict | Evidence |
|---|---|---|
| AU1 | NOT REACHED | Not recorded; depends on order of meetings the save does not keep. |
| AU2 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: Entrance troll's wererat reply no longer tied to Quinn's hide or gives one; chief gives it (build_troll_choices, 0.99.24). |
| AU3 | NOT REACHED | Not recorded; depends on order of meetings the save does not keep. |
| AU4 | NOT REACHED | Not recorded; depends on order of meetings the save does not keep. |
| AU5 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: Node 110's 'You have seen it. Good' rewritten in the troll voice pass (build_troll_voice, 0.99.24). |
| AU6 | NOT REACHED | Not recorded; depends on order of meetings the save does not keep. |
| AU7 | NOT REACHED | Not recorded; depends on order of meetings the save does not keep. |
| AU8 | UNSURE | Tomas rescued and Eduardo state 1 passed, but whether the rescue came first and the reply was used is unknown. |

## 0.5 - the chief's errands are tiered, not offered all at once

| ID | Verdict | Evidence |
|---|---|---|
| TR1 | NOT REACHED | Offer list at that moment is not recorded. |
| TR2 | NOT REACHED | Offer list at that moment is not recorded. |
| TR3 | NOT REACHED | Rite taken after ore (The Chief Before Compleated); absence of Speak-for-us at that point not recorded. |
| TR4 | SAVE | Speak for the Trolls active after The Chief Before Compleated. |
| TR5 | NOT REACHED | Offer list at that moment is not recorded. |
| TR6 | NOT REACHED | Offer list at that moment is not recorded. |

## 0.5 - the chief before

| ID | Verdict | Evidence |
|---|---|---|
| CB1 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: Quoted reply no longer in the tree; the rite offer was rewritten (build_troll_voice, 0.99.24). |
| CB2 | NOT REACHED | Not recorded. |
| CB3 | SAVE | The Chief Before Compleated; state 0 activated at node 111. |
| CB4 | NOT REACHED | Not recorded. |
| CB5 | SAVE | The Chief Before reached state 1, which needs the old chief's body clicked. |
| CB6 | SAVE | Node 120 opens unavoidably on the body before the rite; The Chief Before Compleated. |
| CB7 | NOT REACHED | Not recorded. |
| CB8 | SAVE | The Chief Before state 1 activated (node 121). |
| CB9 | SAVE | The Chief Before Compleated (state 2). |
| CB10 | NOT REACHED | Not recorded. |
| CB11 | NOT REACHED | Turn-in done, but a fade is cosmetic and not recorded. |
| CB12 | NOT REACHED | Not recorded. |
| CB13 | NOT REACHED | Not recorded. |
| CB14 | SAVE | Rite stood from node 120 before the turn-in; The Chief Before Compleated. |
| CB15 | NOT REACHED | Desecration not done: The Chief Before Compleated, not failed; peace held. |
| CB16 | NOT REACHED | Desecration not done: The Chief Before Compleated, not failed; peace held. |
| CB16b | NOT REACHED | Desecration not done: The Chief Before Compleated, not failed; peace held. |
| CB16c | NOT REACHED | Desecration not done: The Chief Before Compleated, not failed; peace held. |
| CB16d | NOT REACHED | Desecration not done: The Chief Before Compleated, not failed; peace held. |
| CB17 | NOT REACHED | Desecration not done: The Chief Before Compleated, not failed; peace held. |
| CB18 | NOT REACHED | Desecration not done: The Chief Before Compleated, not failed; peace held. |
| CB19 | NOT REACHED | Desecration not done: The Chief Before Compleated, not failed; peace held. |

## 0.5 - speaking for the trolls

| ID | Verdict | Evidence |
|---|---|---|
| SF1 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: Quoted reply no longer in the tree; chief's text rewritten (build_troll_voice, 0.99.24). |
| SF2 | SAVE | Speak for the Trolls active, state 0 (SPK2H7VL). |
| SF3 | NOT REACHED | Speak for the Trolls only at state 0; Enrique is dead (Kill The Beggar Master completed), his node 701 never reached. |
| SF4 | NOT REACHED | Speak for the Trolls only at state 0; Enrique is dead (Kill The Beggar Master completed), his node 701 never reached. |
| SF5 | NOT REACHED | Speak for the Trolls only at state 0; Enrique is dead (Kill The Beggar Master completed), his node 701 never reached. |
| SF6 | NOT REACHED | Speak for the Trolls only at state 0; Enrique is dead (Kill The Beggar Master completed), his node 701 never reached. |
| SF7 | NOT REACHED | Speak for the Trolls only at state 0; Enrique is dead (Kill The Beggar Master completed), his node 701 never reached. |
| SF8 | NOT REACHED | Speak for the Trolls only at state 0; Enrique is dead (Kill The Beggar Master completed), his node 701 never reached. |
| SF9 | NOT REACHED | Speak for the Trolls only at state 0; Enrique is dead (Kill The Beggar Master completed), his node 701 never reached. |
| SF10 | NOT REACHED | Speak for the Trolls only at state 0; Enrique is dead (Kill The Beggar Master completed), his node 701 never reached. |
| SF11 | NOT REACHED | Speak for the Trolls only at state 0; Enrique is dead (Kill The Beggar Master completed), his node 701 never reached. |
| SF12 | NOT REACHED | Destroy the Lava Trolls absent from the save: Enrique's contract was never offered or taken. |
| SF13 | NOT REACHED | Destroy the Lava Trolls never taken. |

## 0.5 - variance: stat, race and faction checks

| ID | Verdict | Evidence |
|---|---|---|
| VR1 | NOT REACHED | Stat or race gated flavour line; not recorded. |
| VR2 | NOT REACHED | Stat or race gated flavour line; not recorded. |
| VR3 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: Line now '<Thirteen. The big one fell too...>' (build_troll_voice, 0.99.24). |
| VR4 | NOT REACHED | Stat or race gated flavour line; not recorded. |
| VR5 | NOT REACHED | Stat or race gated flavour line; not recorded. |
| VR6 | NOT REACHED | Stat or race gated flavour line; not recorded. |
| VR7 | NOT REACHED | Character is Demokin, not Feralkin or Sylvant. |
| VR8 | NOT REACHED | Demokin, but ST and the absence of the replies are not recorded. |
| VR9 | NOT REACHED | Stat or race gated flavour line; not recorded. |
| VR10 | NOT REACHED | Stat or race gated flavour line; not recorded. |
| VR11 | NOT REACHED | Stat or race gated flavour line; not recorded. |
| VR12 | NOT REACHED | Stat or race gated flavour line; not recorded. |

## 0.5 - the thieves' final job, and the first new map

| ID | Verdict | Evidence |
|---|---|---|
| SR1 | SAVE | Thieve in Temple District Compleated: the room must load to reach the cache. |
| SR2 | NOT REACHED | Not recorded. |
| SR3 | NOT REACHED | Not recorded. |
| SR4 | NOT REACHED | Not recorded. |
| SR5 | NOT REACHED | Leaving was necessary, but where the player landed is not recorded. |
| SR6 | NOT REACHED | Not recorded. |
| SR7 | SAVE | Thief Friend perk held; Collect Dues in Port District Compleated. |
| SR8 | SAVE | Thieve in Temple District Compleated; node 130 is its only activator. |
| SR9 | NOT REACHED | Not recorded. |
| SR10 | SAVE | Accepting is the only way to activate Thieve in Temple District (Compleated). |
| SR11 | SAVE | Thieve in Temple District (Steal from A Noble of the Temple District) state 0 activated. |
| SR12 | SAVE | Thieve in Temple District state 1 (2MQMFLZR) activated. |
| SR12b | NOT REACHED | Not recorded. |
| SR13 | NOT REACHED | Not recorded. |
| SR13b | NOT REACHED | Not recorded. |
| SR14 | NOT REACHED | Not recorded. |
| SR15 | SAVE | Thieve in Temple District Compleated; the turn-in reply is the only completer. |
| SR16 | SAVE | Thieve in Temple District Compleated. |
| SR17 | NOT REACHED | Not recorded. |
| SR18 | SAVE | Many Temple District quests Compleated (Task for Machiavelli, Thieve in Temple District). |
| SR19 | NOT REACHED | Machiavelli's door used (Task for Machiavelli Compleated); the unnamed door's state not recorded. |
| SR20 | NOT REACHED | Several of these doors were used, but not all are provable from the save. |
| SR21 | SAVE | Rob the house of a Spanish Noble Compleated (Juanita's node 124 Temple District job). |
| SR22 | NOT REACHED | Not recorded. |
| SR23 | SAVE | Room was reached (Thieve in Temple District Compleated), which needs the yard gate. |
| SR24 | SAVE | Room was reached from the yard (Thieve in Temple District Compleated). |
| SR25 | NOT REACHED | Clean or caught robbery is not recorded. |

## 0.5 - getting caught, and what Juanita makes of it

| ID | Verdict | Evidence |
|---|---|---|
| SR26 | NOT REACHED | Whether a guard caught the player is not recorded; no arrest marker among the variables. |
| SR27 | NOT REACHED | Whether a guard caught the player is not recorded; no arrest marker among the variables. |
| SR27b | NOT REACHED | Whether a guard caught the player is not recorded; no arrest marker among the variables. |
| SR28 | NOT REACHED | Whether a guard caught the player is not recorded; no arrest marker among the variables. |
| SR29 | NOT REACHED | Whether a guard caught the player is not recorded; no arrest marker among the variables. |
| SR30 | NOT REACHED | Whether a guard caught the player is not recorded; no arrest marker among the variables. |
| SR31 | NOT REACHED | Whether a guard caught the player is not recorded; no arrest marker among the variables. |
| SR32 | NOT REACHED | Whether a guard caught the player is not recorded; no arrest marker among the variables. |
| SR33 | NOT REACHED | Whether a guard caught the player is not recorded; no arrest marker among the variables. |
| SR34 | NOT REACHED | Whether a guard caught the player is not recorded; no arrest marker among the variables. |
| SR35 | NOT REACHED | Whether a guard caught the player is not recorded; no arrest marker among the variables. |
| SR36 | NOT REACHED | Whether a guard caught the player is not recorded; no arrest marker among the variables. |
| SR37 | NOT REACHED | Whether a guard caught the player is not recorded; no arrest marker among the variables. |
| SR38 | NOT REACHED | Whether a guard caught the player is not recorded; no arrest marker among the variables. |
| SR39 | NOT REACHED | Whether a guard caught the player is not recorded; no arrest marker among the variables. |
| SR40 | NOT REACHED | Whether a guard caught the player is not recorded; no arrest marker among the variables. |
| SR41 | NOT REACHED | Whether a guard caught the player is not recorded; no arrest marker among the variables. |
| SR42 | NOT REACHED | Whether a guard caught the player is not recorded; no arrest marker among the variables. |

## 0.5 - peace with the lava trolls

| ID | Verdict | Evidence |
|---|---|---|
| T1 | NOT REACHED | Not recorded. |
| T2 | NOT REACHED | Not recorded. |
| T3 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: Entrance troll no longer gives the hide; he sends you to the chief with the peace (build_troll_choices, 0.99.24). |
| T4 | NOT REACHED | Peace held long enough for the errands, but whether any spawn attacked is not recorded. |
| T5 | NOT REACHED | Not recorded. |
| T6 | SAVE | Chief conversations required: The Red Ore Trade and The Chief Before Compleated. |
| T7 | NOT REACHED | Not recorded. |
| T8 | NOT REACHED | Not recorded. |
| T9 | SAVE | The rite is stood over the boss corpse; The Chief Before Compleated. |

## 0.5 - the Helpful Wererat

| ID | Verdict | Evidence |
|---|---|---|
| W1 | NOT REACHED | Nothing in the save shows the Helpful Wererat. |
| W2 | NOT REACHED | Nothing in the save shows the Helpful Wererat. |
| W3 | NOT REACHED | Nothing in the save shows the Helpful Wererat. |
| W4 | NOT REACHED | Nothing in the save shows the Helpful Wererat. |
| W5 | NOT REACHED | Nothing in the save shows the Helpful Wererat. |
| W6 | NOT REACHED | Nothing in the save shows the Helpful Wererat. |

## 0.4 - Quinn's reagents

| ID | Verdict | Evidence |
|---|---|---|
| Q1 | SAVE | Wolf Pelts for Quinn Compleated. |
| Q2 | SAVE | Wolf Pelts for Quinn Compleated; no Wolf Trapper perk held, so plain pelts. |
| Q3 | NOT REACHED | No Wolf Trapper perk held. |
| Q3b | NOT REACHED | No Wolf Trapper perk held, so no quality pelts. |
| Q4 | SAVE | Wasp Stingers for Quinn Compleated after the pelts. |
| Q5 | NOT REACHED | Refusal branch not recorded. |
| Q6 | NOT REACHED | Stingers obtained, but their source (cave wasps vs Wasp Queen) is not recorded. |
| Q7 | SAVE | Wasp Stingers for Quinn Compleated; Quinn Reagents Delivered=2. |
| Q8 | SAVE | Troll Hide for Quinn active, state 0. |
| Q9 | NOT REACHED | Troll Hide for Quinn still at state 0: no hide obtained. |
| Q10 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: Warning Troll no longer gives a hide; the chief does (134 the hide owed) (build_troll_choices, 0.99.24). |
| Q11 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: The Warning Troll hide reply no longer exists, and killing is no longer the only route (build_troll_choices, 0.99.24). |
| Q12 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: Reserve reply removed: one shop window with earned tiers (MS25, 0.10.0). |
| Q13 | NOT REACHED | Potion purchases not recorded. |

## 0.3 - the Knights of Saladin award the rank, not just the title

| ID | Verdict | Evidence |
|---|---|---|
| S1 | NOT REACHED | Not a Saladin: no Dervish or Scholar of the Crescent perk. |
| S2 | NOT REACHED | Not a Saladin: no Dervish or Scholar of the Crescent perk. |
| S3 | NOT REACHED | Not a Saladin: no Dervish or Scholar of the Crescent perk. |
| S4 | NOT REACHED | Not a Saladin: no Dervish or Scholar of the Crescent perk. |
| S5 | NOT REACHED | Not a Saladin: no Dervish or Scholar of the Crescent perk. |
| S6 | NOT REACHED | Not a Saladin: no Dervish or Scholar of the Crescent perk. |
| S7 | NOT REACHED | Not a Saladin: no Dervish or Scholar of the Crescent perk. |
| S8 | NOT REACHED | Not a Saladin: no Dervish or Scholar of the Crescent perk. |
| S9 | NOT REACHED | Not a Saladin: no Dervish or Scholar of the Crescent perk. |

## 0.3 - the Sacred Scimitar, and Farshad

| ID | Verdict | Evidence |
|---|---|---|
| S10 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: Reply now 'You were weighing something just then...' (791f05e, the offer no longer assumes you met Eduardo). |
| S11 | NOT REACHED | No scimitar quest in the save; not a Saladin. |
| S12 | NOT REACHED | No scimitar quest in the save; not a Saladin. |
| S13 | NOT REACHED | No scimitar quest in the save; not a Saladin. |
| S14 | NOT REACHED | No scimitar quest in the save; not a Saladin. |
| S15 | NOT REACHED | No scimitar quest in the save; not a Saladin. |
| S16 | NOT REACHED | No scimitar quest in the save; not a Saladin. |
| S17 | NOT REACHED | No scimitar quest in the save; not a Saladin. |
| S18 | NOT REACHED | No scimitar quest in the save; not a Saladin. |
| S19 | NOT REACHED | No scimitar quest in the save; not a Saladin. |
| S20 | NOT REACHED | No scimitar quest in the save; not a Saladin. |
| S21 | NOT REACHED | No scimitar quest in the save; not a Saladin. |
| S22 | NOT REACHED | No scimitar quest in the save; not a Saladin. |
| S23 | NOT REACHED | No scimitar quest in the save; not a Saladin. |
| S24 | NOT REACHED | No scimitar quest in the save; not a Saladin. |
| S25 | NOT REACHED | No scimitar quest in the save; not a Saladin. |
| S26 | NOT REACHED | No scimitar quest in the save; not a Saladin. |
| S27 | NOT REACHED | No scimitar quest in the save; not a Saladin. |

## 0.2 - Grumdjum after the dryad

| ID | Verdict | Evidence |
|---|---|---|
| G1 | NOT REACHED | Post-dryad Grumdjum dialogue is not recorded. |
| G2 | NOT REACHED | Post-dryad Grumdjum dialogue is not recorded. |
| G3 | NOT REACHED | Post-dryad Grumdjum dialogue is not recorded. |
| G4 | NOT REACHED | Post-dryad Grumdjum dialogue is not recorded. |
| G5 | NOT REACHED | Post-dryad Grumdjum dialogue is not recorded. |
| G6 | NOT REACHED | Hand-in proven (Slay the River Dryad Compleated), the rotating greetings are not. |

## 0.2 - the Khan's war campaign

| ID | Verdict | Evidence |
|---|---|---|
| K1 | NOT REACHED | Briefing grants nothing and sets nothing; not recorded. |
| K2 | NOT REACHED | Briefing grants nothing and sets nothing; not recorded. |
| K3 | NOT REACHED | Briefing grants nothing and sets nothing; not recorded. |
| K4 | NOT REACHED | Briefing grants nothing and sets nothing; not recorded. |
| K5 | NOT REACHED | Briefing grants nothing and sets nothing; not recorded. |
| K6 | NOT REACHED | Briefing grants nothing and sets nothing; not recorded. |
| K7 | NOT REACHED | Briefing grants nothing and sets nothing; not recorded. |
| K8 | NOT REACHED | Esteban was killed and Champion held, but the reply is not recorded. |
| K9 | NOT REACHED | Briefing grants nothing and sets nothing; not recorded. |
| K10 | NOT REACHED | Esteban was killed and Champion held, but the reply is not recorded. |
| K11 | NOT REACHED | Briefing grants nothing and sets nothing; not recorded. |
| K12 | NOT REACHED | Briefing grants nothing and sets nothing; not recorded. |

## 0.2 - the goblin jailor, and rank as an argument

| ID | Verdict | Evidence |
|---|---|---|
| J1 | UNSURE | Darsh was a companion (Health Watch Darsh=1), but whether he was walked out past the jailor is unknown. |
| J2 | NOT REACHED | How Darsh left the camp is not recorded. |
| J3 | NOT REACHED | How Darsh left the camp is not recorded. |
| J4 | NOT REACHED | How Darsh left the camp is not recorded. |
| J5 | NOT REACHED | How Darsh left the camp is not recorded. |
| J6 | NOT REACHED | How Darsh left the camp is not recorded. |

## 0.1.1 - the Crossroads patrol

| ID | Verdict | Evidence |
|---|---|---|
| X1 | SAVE | Investigate the goblin menace for Esteban never taken, yet the patrol leader gave the contract. |
| X1b | SAVE | Kill Guard Esteban for the Goblin Patrol taken from the Patrol Leader. |
| X1c | NOT REACHED | Esteban's goblin quest (Investigate the goblin menace) never taken. |
| X1d | NOT REACHED | Not recorded. |
| X2 | NOT REACHED | Not recorded. |
| X3 | NOT REACHED | Not recorded. |
| X4 | NOT REACHED | Not recorded. |
| X4b | NOT REACHED | Not recorded. |
| X4c | NOT REACHED | Contract taken, but at which title is not recorded. |
| X5 | NOT REACHED | Not recorded. |
| X6 | SAVE | Kill Guard Esteban for the Goblin Patrol state 0 activated. |
| X7 | NOT REACHED | Not recorded. |
| X8 | SAVE | Esteban killed with the contract held: Kill Guard Esteban Compleated. |
| X8a | NOT REACHED | Not recorded. |
| X8c | UNSURE | Seek out Guard Esteban Failed, but Esteban Dead is 0 in the save; the variable clause contradicts. |
| X8d | NOT REACHED | Not recorded. |
| X8e | NOT REACHED | Not recorded. |
| X8b | NOT REACHED | Not recorded. |
| X9 | SAVE | Kill Guard Esteban for the Goblin Patrol Compleated (state 1). |
| X10 | NOT REACHED | Not recorded. |
| X11 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: Javier now refuses outright and fails open initiation quests (build_templar_killer_refused, 0.99.39). |
| X11b | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: Javier now refuses outright and fails open initiation quests (build_templar_killer_refused, 0.99.39). |
| X12 | NOT REACHED | Character took the contract; not the Character B route. |

## Extend - Hub'blub's two prices

| ID | Verdict | Evidence |
|---|---|---|
| V1 | NOT REACHED | Vendor reply and prices are not recorded. |
| V2 | NOT REACHED | Vendor reply and prices are not recorded. |
| V3 | NOT REACHED | Vendor reply and prices are not recorded. |
| V4 | NOT REACHED | Vendor reply and prices are not recorded. |

## 0.9.0 - the Temple District

| ID | Verdict | Evidence |
|---|---|---|
| TD1 | NOT REACHED | Route not taken or not recorded; Montaillou not reached (Travel to Montaillou still active). |
| TD2 | NOT REACHED | Route not taken or not recorded; Montaillou not reached (Travel to Montaillou still active). |
| TD3 | NOT REACHED | Route not taken or not recorded; Montaillou not reached (Travel to Montaillou still active). |
| TD4 | NOT REACHED | Route not taken or not recorded; Montaillou not reached (Travel to Montaillou still active). |
| TD5 | NOT REACHED | Route not taken or not recorded; Montaillou not reached (Travel to Montaillou still active). |
| TD6 | NOT REACHED | Route not taken or not recorded; Montaillou not reached (Travel to Montaillou still active). |
| TD7 | NOT REACHED | Route not taken or not recorded; Montaillou not reached (Travel to Montaillou still active). |
| TD8 | NOT REACHED | Route not taken or not recorded; Montaillou not reached (Travel to Montaillou still active). |
| TD9 | NOT REACHED | Route not taken or not recorded; Montaillou not reached (Travel to Montaillou still active). |
| TD10 | NOT REACHED | Route not taken or not recorded; Montaillou not reached (Travel to Montaillou still active). |
| TD11 | NOT REACHED | Route not taken or not recorded; Montaillou not reached (Travel to Montaillou still active). |
| TD11b | NOT REACHED | Route not taken or not recorded; Montaillou not reached (Travel to Montaillou still active). |
| TD12 | NOT REACHED | Route not taken or not recorded; Montaillou not reached (Travel to Montaillou still active). |
| TD13 | NOT REACHED | Route not taken or not recorded; Montaillou not reached (Travel to Montaillou still active). |
| TD14 | NOT REACHED | Route not taken or not recorded; Montaillou not reached (Travel to Montaillou still active). |
| TD15 | NOT REACHED | Route not taken or not recorded; Montaillou not reached (Travel to Montaillou still active). |
| TD16 | NOT REACHED | Route not taken or not recorded; Montaillou not reached (Travel to Montaillou still active). |
| TD17 | NOT REACHED | Route not taken or not recorded; Montaillou not reached (Travel to Montaillou still active). |
| TD18 | NOT REACHED | Route not taken or not recorded; Montaillou not reached (Travel to Montaillou still active). |
| TD19 | NOT REACHED | Help Cervantes hunt La Bestia Compleated, but the return greeting is not recorded. |

## 0.9.1 - the areas around Barcelona

| ID | Verdict | Evidence |
|---|---|---|
| AB1 | NOT REACHED | Not recorded; Luck and gate greetings are not in the save. |
| AB2 | NOT REACHED | Not recorded; Luck and gate greetings are not in the save. |
| AB3 | NOT REACHED | Not recorded; Luck and gate greetings are not in the save. |
| AB4 | NOT REACHED | Not recorded; Luck and gate greetings are not in the save. |
| AB5 | NOT REACHED | Not recorded; Luck and gate greetings are not in the save. |
| AB6 | NOT REACHED | Not recorded; Luck and gate greetings are not in the save. |
| AB7 | NOT REACHED | Not recorded; Luck and gate greetings are not in the save. |

## 0.10.0 - Montserrat

| ID | Verdict | Evidence |
|---|---|---|
| MS1 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| MS2 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| MS3 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| MS4 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| MS5 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| MS6 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| MS7 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| MS8 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| MS9 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| MS10 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| MS11 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| MS12 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| MS13 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| MS14 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| MS15 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| MS16 | NOT REACHED | Sir Tomas's Journal still active at state 0: never reported. |
| MS17 | RESTORED | 0.99.49 put Michel's nodes back (`tools/build_michel_restore.py`); the row is correct as written. Was: Michel's 'I know who attacked Montserrat' and 141 were dropped by commit 7a15e11 (0.16.0 tier 6); absent from the current tree. |
| MS18 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| MS19 | SAVE | help distressed sailor Compleated via JUA1LIVE (Juan lives): draught branch only; leave-him branch untested. |
| MS20 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| MS21 | UNSURE | Vodyanoi Anatomist perk held, but the combat log is not in the evidence. |
| MS22 | NOT REACHED | Not a Saladin; Fixt Cathedral Summit Done=1 came by another patron. |
| MS23 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| MS24 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| MS25 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| MS26 | NOT REACHED | All three errands were given, but the reply's removal after the troll errand is not recorded. |
| MS27 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| MS28 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| MS29 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| MS30 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| MS31 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| MS32 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| MS33 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| MS34 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: Javier now refuses an Esteban killer instead of giving the Auric step (build_templar_killer_refused, 0.99.39). |
| MS35 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| PM1 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| PM2 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| PM3 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| PM4 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| PM5 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| PM6 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| PM7 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| PM8 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| PM9 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| PM10 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: The drain now comes up in the passage by the stair, not Pau's cell (e06e176, 0.11.0); 'square of darkness' gone. |
| PM10b | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: 'The same' as PM10, whose destination changed (e06e176, 0.11.0). |
| PM11 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| PM12 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| PM13 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| PM14 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| TP1 | SAVE | The Red Ore Trade Compleated; the chest after 102 word carried is the paid route. |
| TP2 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: First unpaid open now warns 'Not yours. You pay first.'; second is theft via 93, no desecration scene (build_troll_voice, 0.99.24). |
| TP3 | NOT REACHED | Not recorded. |
| PM15 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| PM16 | REWRITTEN | Rewritten 2026-11-28 to match the current game. Was: 'Then send me north' now goes to 51 she refuses and a negotiation (0.82.0). Outcome proven: Sahar Parley=1, Travel to Montaillou active. |
| PM17 | RESTORED | 0.99.49 put Michel's nodes back (`tools/build_michel_restore.py`); the row is correct as written. Was: Michel's ring reply was dropped by commit 7a15e11 (0.16.0 tier 6); 'snake eating its tail' only in Sahar's tree now. |
| PM18 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| PM19 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| PM20 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| PM21 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| PM22 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| PM23 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| PM24 | NOT REACHED | Montserrat or Barcelona detail not recorded in the save. |
| CP1 | NOT REACHED | La Calle Perdida / Wielder variant not recorded. |
| CP2 | NOT REACHED | Relican not killed by this Wielder. |
| CP3 | NOT REACHED | La Calle Perdida / Wielder variant not recorded. |
| CP4 | NOT REACHED | La Calle Perdida / Wielder variant not recorded. |
| CP5 | NOT REACHED | La Calle Perdida / Wielder variant not recorded. |
| CP6 | NOT REACHED | Relican not killed: the Dark Wielder quests are Compleated, not failed. |
| CP7 | NOT REACHED | Relican not killed: the Dark Wielder quests are Compleated, not failed. |
| CP8 | NOT REACHED | La Calle Perdida / Wielder variant not recorded. |
| CP9 | NOT REACHED | La Calle Perdida / Wielder variant not recorded. |
| CP10 | NOT REACHED | La Calle Perdida / Wielder variant not recorded. |
| CP11 | NOT REACHED | La Calle Perdida / Wielder variant not recorded. |
| CP12 | NOT REACHED | La Calle Perdida / Wielder variant not recorded. |
| CP13 | NOT REACHED | La Calle Perdida / Wielder variant not recorded. |
| CP14 | NOT REACHED | La Calle Perdida / Wielder variant not recorded. |
| CP15 | NOT REACHED | La Calle Perdida / Wielder variant not recorded. |
| CR7 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR8 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR9 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR10 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR11 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR12 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR13 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR14 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR15 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR16 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR17 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR18 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR19 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR20 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR21 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR22 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR23 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR24 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR25 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR26 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR27 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR28 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR29 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR30 | NOT REACHED | Necromancer title held, but act 4 Crypt not reached. |
| CR31 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR32 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR33 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR34 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR35 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR36 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR37 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR38 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR39 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR40 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR41 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR42 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR43 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR44 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR45 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR46 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR47 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR48 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR49 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR50 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR51 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR52 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR53 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR54 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR55 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR56 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR57 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| CR58 | NOT REACHED | Act 4 Crypt not reached (Travel to Montaillou still active). |
| NO1 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO2 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO3 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO4 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO5 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO6 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO7 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO8 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO9 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO10 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO11 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO12 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO13 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO14 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO15 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO16 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO17 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO18 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO19 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO20 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO21 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO22 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO23 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO24 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO25 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO26 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO27 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO28 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO29 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO30 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO31 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO32 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO33 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO34 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO35 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO36 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO37 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO38 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO39 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO40 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO41 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO42 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO43 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO44 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO45 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO46 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO47 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO48 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO49 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO50 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO51 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO52 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO53 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO54 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO55 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO56 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO57 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO58 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO59 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO60 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO61 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO62 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO63 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO64 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO65 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO66 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO67 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO68 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO69 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO70 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO71 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO72 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO73 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO74 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO75 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO76 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO77 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO78 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO79 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO80 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO81 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO82 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO83 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO84 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO85 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO86 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO87 | NOT REACHED | Child Killer held, but act 5 not reached. |
| NO88 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO89 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO90 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO91 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO92 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO93 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO94 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO95 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |
| NO96 | NOT REACHED | Act 5 not reached (Travel to Montaillou still active). |

## Summary

Total rows: 615. SAVE 46, NOT REACHED 520, STALE 38, UNSURE 11.

| Subsection | Rows | SAVE | NOT REACHED | STALE | UNSURE |
|---|---|---|---|---|---|
| Fix - the repaired dead ends | 4 | 0 | 4 | 0 | 0 |
| Extend - the way into the Horde | 10 | 2 | 7 | 1 | 0 |
| Extend - the faction gates | 14 | 1 | 6 | 6 | 1 |
| 0.1.2 - the camp reacts to standing | 13 | 0 | 12 | 1 | 0 |
| 0.1.4 - what playtesting found | 8 | 2 | 4 | 2 | 0 |
| Extend - the checks | 27 | 1 | 24 | 2 | 0 |
| Restore - the cut characters | 11 | 3 | 8 | 0 | 0 |
| Restore - the poisoned pie | 8 | 0 | 7 | 0 | 1 |
| 0.2 - the Goblin Girl follows, but only in the Warrens | 11 | 1 | 10 | 0 | 0 |
| 0.2 - Esteban and the bandit you killed before he asked | 6 | 0 | 4 | 0 | 2 |
| 0.5 - buying Tomas out | 16 | 0 | 14 | 2 | 0 |
| 0.5 - the Red Ore trade | 15 | 2 | 7 | 5 | 1 |
| 0.5 - the missing blank line: 47 broken replies across three releases | 6 | 0 | 4 | 0 | 2 |
| 0.5 - continuity audit of the whole troll faction | 8 | 0 | 5 | 2 | 1 |
| 0.5 - the chief's errands are tiered, not offered all at once | 6 | 1 | 5 | 0 | 0 |
| 0.5 - the chief before | 22 | 6 | 15 | 1 | 0 |
| 0.5 - speaking for the trolls | 13 | 1 | 11 | 1 | 0 |
| 0.5 - variance: stat, race and faction checks | 12 | 0 | 11 | 1 | 0 |
| 0.5 - the thieves' final job, and the first new map | 27 | 12 | 15 | 0 | 0 |
| 0.5 - getting caught, and what Juanita makes of it | 18 | 0 | 18 | 0 | 0 |
| 0.5 - peace with the lava trolls | 9 | 2 | 6 | 1 | 0 |
| 0.5 - the Helpful Wererat | 6 | 0 | 6 | 0 | 0 |
| 0.4 - Quinn's reagents | 14 | 5 | 6 | 3 | 0 |
| 0.3 - the Knights of Saladin award the rank, not just the title | 9 | 0 | 9 | 0 | 0 |
| 0.3 - the Sacred Scimitar, and Farshad | 18 | 0 | 17 | 1 | 0 |
| 0.2 - Grumdjum after the dryad | 6 | 0 | 6 | 0 | 0 |
| 0.2 - the Khan's war campaign | 12 | 0 | 12 | 0 | 0 |
| 0.2 - the goblin jailor, and rank as an argument | 6 | 0 | 5 | 0 | 1 |
| 0.1.1 - the Crossroads patrol | 23 | 5 | 15 | 2 | 1 |
| Extend - Hub'blub's two prices | 4 | 0 | 4 | 0 | 0 |
| 0.9.0 - the Temple District | 20 | 0 | 20 | 0 | 0 |
| 0.9.1 - the areas around Barcelona | 7 | 0 | 7 | 0 | 0 |
| 0.10.0 - Montserrat | 226 | 2 | 216 | 7 | 1 |

### Every STALE row

- Extend - the way into the Horde / H10: Tier bonuses now go only to a character sworn to no order (build_goblin_standing_by_title, 0.99.37); this sworn Wielder gets the title only.
- Extend - the faction gates / G6: Numeric rank and tier bonuses replaced by title perks; bonuses only if unsworn (build_goblin_standing_by_title, 0.99.37).
- Extend - the faction gates / G7b: Checks numeric Goblin Rank 1->2->3; the ladder now reads title perks, no rank for sworn characters (build_goblin_standing_by_title).
- Extend - the faction gates / G7d: Everlasting rewards now dispatch Name Goblin Champion, not one rank step (build_goblin_standing_by_title, 0.99.37).
- Extend - the faction gates / G8: 'Rank 3' gone: Everlasting names Champion directly, faction only if unsworn (build_goblin_standing_by_title). Save does hold two Champion perks.
- Extend - the faction gates / G9: rank==2 guard replaced by perk-based Name Goblin Champion dispatch (build_goblin_standing_by_title, 0.99.37).
- Extend - the faction gates / G10: Sums tier bonuses by rank; bonuses now only for an unsworn character (build_goblin_standing_by_title). This character is a sworn Wielder.
- 0.1.2 - the camp reacts to standing / T4: Quote changed: Rakeb now says 'The frogs have been saying so', reworded in 0.99.1.
- 0.1.4 - what playtesting found / F1: Checks numeric rank 3; standing now read from title perks (build_goblin_standing_by_title). Save holds all three titles.
- 0.1.4 - what playtesting found / F2: Running-total tier bonuses apply only to an unsworn character now (build_goblin_standing_by_title, 0.99.37).
- Extend - the checks / C22: ST 8+ route now reaches 71 in the goblin's own words, not 70 scared (MS20, 0.10.0).
- Extend - the checks / C25: Salt-pork trade now reaches 72, not 70 scared (MS20, 0.10.0).
- 0.5 - buying Tomas out / B1: Quoted reply no longer in Warning Troll tree; now 'I am looking for a human child...' (troll rewrite, 0.99.24).
- 0.5 - buying Tomas out / B12: Quoted parley line no longer in the tree; entrance troll text rewritten (build_troll_voice, 0.99.24).
- 0.5 - the Red Ore trade / O2: Old opener quoting node 96 replaced by 'Is there anything your people need from the city?' (AU3/TR6, 0.5; 0.99.24).
- 0.5 - the Red Ore trade / O8: Tongs line present, but 'Fourteen years I have sent boys' no longer in Blacksmith tree (reworded 0.99.1).
- 0.5 - the Red Ore trade / O9: State part held (TRD7Q2NB), but Eduardo now names Mateo unless the player offers Tomas (AU7/AU8, 0.5).
- 0.5 - the Red Ore trade / O11: Chief no longer hands the ore: 102 word carried sends you to the chest (0.11.0 ore chest, TP1).
- 0.5 - the Red Ore trade / O12: Ore now taken from the chest across the pit, not handed over (0.11.0 ore chest, TP1).
- 0.5 - continuity audit of the whole troll faction / AU2: Entrance troll's wererat reply no longer tied to Quinn's hide or gives one; chief gives it (build_troll_choices, 0.99.24).
- 0.5 - continuity audit of the whole troll faction / AU5: Node 110's 'You have seen it. Good' rewritten in the troll voice pass (build_troll_voice, 0.99.24).
- 0.5 - the chief before / CB1: Quoted reply no longer in the tree; the rite offer was rewritten (build_troll_voice, 0.99.24).
- 0.5 - speaking for the trolls / SF1: Quoted reply no longer in the tree; chief's text rewritten (build_troll_voice, 0.99.24).
- 0.5 - variance: stat, race and faction checks / VR3: Line now '<Thirteen. The big one fell too...>' (build_troll_voice, 0.99.24).
- 0.5 - peace with the lava trolls / T3: Entrance troll no longer gives the hide; he sends you to the chief with the peace (build_troll_choices, 0.99.24).
- 0.4 - Quinn's reagents / Q10: Warning Troll no longer gives a hide; the chief does (134 the hide owed) (build_troll_choices, 0.99.24).
- 0.4 - Quinn's reagents / Q11: The Warning Troll hide reply no longer exists, and killing is no longer the only route (build_troll_choices, 0.99.24).
- 0.4 - Quinn's reagents / Q12: Reserve reply removed: one shop window with earned tiers (MS25, 0.10.0).
- 0.3 - the Sacred Scimitar, and Farshad / S10: Reply now 'You were weighing something just then...' (791f05e, the offer no longer assumes you met Eduardo).
- 0.1.1 - the Crossroads patrol / X11: Javier now refuses outright and fails open initiation quests (build_templar_killer_refused, 0.99.39).
- 0.1.1 - the Crossroads patrol / X11b: Javier now refuses outright and fails open initiation quests (build_templar_killer_refused, 0.99.39).
- 0.10.0 - Montserrat / MS17: Michel's 'I know who attacked Montserrat' and 141 were dropped by commit 7a15e11 (0.16.0 tier 6); absent from the current tree.
- 0.10.0 - Montserrat / MS34: Javier now refuses an Esteban killer instead of giving the Auric step (build_templar_killer_refused, 0.99.39).
- 0.10.0 - Montserrat / PM10: The drain now comes up in the passage by the stair, not Pau's cell (e06e176, 0.11.0); 'square of darkness' gone.
- 0.10.0 - Montserrat / PM10b: 'The same' as PM10, whose destination changed (e06e176, 0.11.0).
- 0.10.0 - Montserrat / TP2: First unpaid open now warns 'Not yours. You pay first.'; second is theft via 93, no desecration scene (build_troll_voice, 0.99.24).
- 0.10.0 - Montserrat / PM16: 'Then send me north' now goes to 51 she refuses and a negotiation (0.82.0). Outcome proven: Sahar Parley=1, Travel to Montaillou active.
- 0.10.0 - Montserrat / PM17: Michel's ring reply was dropped by commit 7a15e11 (0.16.0 tier 6); 'snake eating its tail' only in Sahar's tree now.

### Findings beyond the verdicts

- Esteban Dead is 0 although Kill Guard Esteban for the Goblin Patrol is Compleated and Seek out Guard Esteban is Failed. Esteban Death Consequences.can, which also fails that quest, sets it with Expression Context=$Instigator, so when the death script runs it may land on the killer rather than the player. Javier's 0.99.39 refusal reads this variable, so this character may not be refused. Worth checking.
- The perk list holds Goblin Chum twice and Goblin Champion twice. Two Champions matches G8's 'alongside the shipped perk'; the second Chum has no row that expects it.
- Brother Michel's Fixt nodes for MS17 (141 out of the east) and PM17 (the ring) were removed by commit 7a15e11 (0.16.0 tier 6), whose message does not mention them. Likely an accidental regression, not a design change.
