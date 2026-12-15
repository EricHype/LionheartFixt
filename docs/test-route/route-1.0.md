# The 1.0 test route

Built by `tools/test_route.py` from all 3481 cases in `docs/qa.md`. 3055 still need checking;
187 were replaced by later releases, 79 are duplicates, 43 are automated,
8 were deploy-only probes, 38 are not tests, and 71 are walked:
proved from the dialogue files by `tools/qa_walk.py`, not seen in the game.

Of the 2989 that a new game can reach, 2411 need your eyes, 443 need your eyes plus a save, and
135 are read from a save alone. **NEW** marks 0.99.x work, which has never been played. 66 cases can only
pass on a save from before their release, so they are listed at the end and are not part of a new-game run.

## 1 Barcelona (445)


**Amir**

- [ ] `AM2` (qa.md:2868) step: Take it | say: - | expect: **With voiceover.** *"Unfortunately, we do not know. Our enemy must wield powerful sorcery to overcome the wards we placed around the mosque. We fear that even the Cathedral of Barcelona may be vulnerable to whoever or whatever is targeting the relics."* -- *The dialogue part is walked (tools/qa_walk.py); check the rest.*

**Barcelona Cathedral crypt**

- [ ] `LE14` (qa.md:7736) where: Same | steps: Go back upstairs, then fight the spirits in the crypt if you have not | pass: Upstairs is the cathedral's own ambience again, so the chant has not followed you. Note what plays in the fight: it should be whatever played before, because Medium and Full were left alone

**Barcelona gate (Guard Tomas)**

- [ ] `DL5` (qa.md:7691) where: New game, wait for Guard Tomas to open the gate, then walk through | steps: Listen | pass: *"Come, let's explore this grand city!"* over DaVinci as he follows you in, once only, then *"Now what did I need from the market again?"* when he arrives. **Judgement:** does it overlap his portcullis line or the market line? Rushing the gate may clip the portcullis line -- *Needs a new game; judgement on overlap.*

**Barcelona quest givers; Templar and Inquisition initiations**

- [ ] `N4` (qa.md:6024) pass: Spot-check Barcelona quest givers, the Templar/Inquisition initiations

**Blacksmith map**

- [ ] `MF9` (qa.md:5090) [eyes + save] step: Take it to Eduardo | say: - | expect: He forges the Sacred Scimitar as normal. Nothing in his chain was touched

**Cathedral**

- [ ] `SA1` (qa.md:2019) step: **The reported row.** As an Inquisition character who completed the Saladin initiation, ask Amir what troubles the order and accept "Of course, I will accompany you" | say: - | expect: The **Saladin** summit plays: Javier welcomes Amir, Amir answers, and it runs to "Leave for Montserrat". Before this it stalled on Javier's welcome
- [ ] `SA2` (qa.md:2020) step: The same as a Templar | say: - | expect: The Saladin summit, not the Templar one
- [ ] `SA3` (qa.md:2021) step: The same as a Wielder | say: - | expect: The Saladin summit, not the Wielder one
- [ ] `SA4` (qa.md:2022) step: **Regression.** Reach the summit by the Inquisition route, with the Inquisitors | say: - | expect: The Inquisition summit, unchanged. Its forcing object is set by `Inquisition Foyer1` and is still tested before the faction fallbacks
- [ ] `SA5` (qa.md:2023) step: **Regression.** Reach it by the Templar route, through Lord Javier | say: - | expect: The Templar summit, unchanged
- [ ] `SA6` (qa.md:2024) step: **Regression.** Reach it as a Wielder or Dark Wielder from Calle Perdida | say: - | expect: Unchanged
- [ ] `SA7` (qa.md:2025) step: **Regression.** Complete the Saladin summit, then return to the Cathedral later | say: - | expect: Nothing re-fires. `End Saladin NIS Relay` switches the forcing object off, which the three shipped routes do not do for theirs

**Cathedral (Church Interior)**

- [ ] `CS1` (qa.md:2769) step: **The row that matters.** Join one order, go through the Cathedral summit, then join a second order and take its chapter-2 briefing | say: - | expect: The briefing plays and the conversation ends normally. **No second trip to the Cathedral**, no empty room, no lost controls
- [ ] `CS2` (qa.md:2770) step: **Regression, and the one that must not break.** On a fresh character, join one order and take its chapter-2 briefing | say: - | expect: The summit runs exactly as before: the cast is present, Javier speaks, you are sent to Montserrat
- [ ] `CS3` (qa.md:2771) step: Load the save attached to issue #10 and talk to the Wielder guildmaster | say: - | expect: No warp to the Cathedral. That save already ran its summit, and the guard detects it from the Montserrat quest in the log rather than from the marker, which it cannot have -- *Needs the issue #10 save, not a new game.*
- [ ] `CS5` (qa.md:2773) step: Same for the **Inquisition** (Raphael) and the **Dark Wielders** (Relican) | say: - | expect: Each order's own scene
- [ ] `CS6` (qa.md:2774) step: **Saladin.** Reach the summit as a Knight of Saladin | say: - | expect: Jafar's Saladin summit, now reached because you hold Saladin rank rather than because every other test failed -- *0.80.1 changed how the Saladin arm is chosen; SA1-SA3 (lines 2003-2005) cover cross-faction cases.*
- [ ] `CS7` (qa.md:2775) [save] step: Check your quest log after the summit | say: - | expect: The Montserrat quest belongs to **your** order. A Wielder should not be carrying `Knights Saladin Initiation/Travel to Montserrat`

**Cathedral (Lord Javier)**

- [ ] `X12` (qa.md:1199) steps: **Character B**, never took the contract | pass: The whole Templar initiation still works exactly as vanilla
- [ ] `TD16` (qa.md:1240) [eyes + save] where: Lord Javier | steps: Ask to become an initiate with **no** sponsorship and no second chance | pass: **`190 need sponsor`** -- *"you'll need a sponsor. Perhaps Sir Auric will do it"* -- and the reply sets the *Seek out Sir Auric* quest
- [ ] `TD17` (qa.md:1241) steps: Same **with** Auric's sponsorship | pass: The old route to `100 auric initiate` still fires, and the no-sponsor reply is absent
- [ ] `TD18` (qa.md:1242) steps: On his Montserrat directions, ask about the Sacred Lance | pass: The lore node plays and its reply still leads to *Leave for Montserrat*
- [ ] `MS34` (qa.md:1325) [eyes + save] where: Javier, after Esteban has died with the Esteban step given and not done, killed by the patrol with no goblin contract and no Enemy of the Knights Templar title | steps: Any greeting | pass: *"Sir Esteban is dead."* -> `400 Esteban Slain` (*"This news weighs heavy on my heart..."*) -> the Auric step given; the reply gone once Seek out Sir Auric exists. With the contract or the title, X11 applies instead
- [ ] `MS35` (qa.md:1326) where: Cathedral, fresh map | steps: Attack Javier, wake in the cell, walk back in | pass: About a second after entering, *"If you blaspheme this cathedral again..."* over Javier once; an extra guard beside him on this and every later visit

**DaVinci's secret chamber; Relican**

- [ ] `SB2` (qa.md:2171) [eyes + save] step: **Regression.** The normal order: take the errand, then loot the chamber | say: - | expect: Exactly as 0.39.0 left it. The journal advances on pickup and the same bind reply is offered

**DaVinci's workshop (organ)**

- [ ] `WC22` (qa.md:2543) [eyes + save] step: **The organ gives once, ever.** Play `F A C E`, take the wand, spend every charge, then play it again | say: Read the replies on the drawer node | expect: There is no **Take the wand.** reply the second time, only **Leave the drawer alone.**, whatever you are carrying. The marker is the perk **Leonardo's Gift**, which should appear on the character sheet with no effect. The other four sequences are gone and vanilla's `C, E, C, C, A` still reaches the secret chamber

**Dream Djinni Map**

- [ ] `S1` (qa.md:1044) [eyes + save] where: Dream Djinni, Barcelona | steps: Win the trials by **combat** | pass: `Dervish of the Crescent` awarded **and** the character sheet shows the Aswaran modifiers: +10 One-Handed, +10 Two-Handed, +1 EN, +20 carry
- [ ] `S2` (qa.md:1045) [eyes + save] steps: Win by **wits** instead | pass: `Scholar of the Crescent` awarded, same Aswaran modifiers
- [ ] `S3` (qa.md:1046) [save] steps: Re-trigger the trial reward if possible | pass: Rank does **not** climb past 1. Faction tiers replace rather than stack, and only Aswaran is ever assigned -- *0.23.0 added Blessed and Exalted rungs, so rank 2+ from Jafar or crystals is not a failure.*
- [ ] `S24` (qa.md:1080) [eyes + save] where: Dream Djinni, **carrying a scimitar you forged** | steps: Win the combat trial | pass: He does **not** hand you a second one. He enchants the one you have -- it gains **Flame**, fire damage
- [ ] `S25` (qa.md:1081) steps: Took the **Shard** arm instead, so no forged blade | pass: Vanilla: he hands you a Sacred Scimitar as always
- [ ] `AQ2` (qa.md:1756) step: Fight the zombies in the Dream Djinni Map | say: - | expect: Same, and for the same reason: they count as ranged because they **throw chunks**, `Minimum Attack Distance=350`
- [ ] `GB18` (qa.md:4983) step: A goblin in the **Djinn dream arena** (`Dream Djinni Map`) | say: - | expect: Same profile. `DjinnArenaMonster1` shares the `Goblin Archer` races and is a goblin archer by model -- correct spillover, not a leak

**Eduardo's shop**

- [ ] `LE7` (qa.md:7729) where: **Fresh save.** Attack Eduardo | steps: Get jailed, escape, walk back into the shop | pass: About two seconds in: *"Perhaps now you will think twice about attacking me..."*, voiced, over **his** head. Judge the delay. If he is not standing yet there is no line, and `Delay=2` needs raising -- *Fresh save.*
- [ ] `LE8` (qa.md:7730) where: Same | steps: Leave and come back | pass: Silence. It plays once
- [ ] `LE9` (qa.md:7731) where: **The regression.** Fresh save, never attack him | steps: Enter the shop, buy something, leave, return | pass: No line, customers as normal, greeting unchanged. The spawn point is shared with both of his setup relays

**Ether plane under La Calle Perdida**

- [ ] `MB1` (qa.md:2419) [eyes + save] step: New game. Reach the ether plane under La Calle Perdida and let Marco put his spirit in his boots | say: - | expect: You get Marco Polo's Boots, exactly as in vanilla. Nothing in this release changes how you get them

**Foyer**

- [ ] `HH49` (qa.md:6166) [eyes + save] where: Ran from Torquemada, in the Foyer | steps: - | pass: Raphael is **absent**, not an invincible enemy
- [ ] `HH50` (qa.md:6167) [eyes + save] where: Kill Torquemada, reach Raphael as an Inquisitor | steps: Take the deal | pass: No gold taken. A short fade, he is gone, and the guards are calm
- [ ] `HH51` (qa.md:6168) [save] where: Same, as an outsider with gold | steps: Hand over your purse | pass: **Your gold is exactly 0.** Try an odd amount, this is the only proof of the ladder
- [ ] `HH53` (qa.md:6170) where: Refuse him | steps: - | pass: *"To the hellfire with you, heathen!"* He fights, guards join, and you are not jailed
- [ ] `HH54` (qa.md:6171) [eyes + save] where: Run from that fight and return | steps: - | pass: Still hostile, and no deal is offered
- [ ] `HH55` (qa.md:6172) [save] where: Kill him | steps: Check perks | pass: **Sede Vacante**. He stays dead, and the Inquisition stays hostile

**Foyer, Temple, Gate and Port Districts, Forest Exterior**

- [ ] `HH46` (qa.md:6163) [eyes + save] where: Start the fight with Torquemada and run, new game | steps: Walk through the Foyer, the Temple, Gate and Port Districts, and the Forest Exterior | pass: Named Inquisitors and guards attack on sight. **You are never arrested.** This is the row that proves the release -- *Needs those maps unvisited at fight time, so in practice a new game.*

**Gate District**

- [ ] `EL4` (qa.md:2403) step: New character. Finish the RED FILE guy's quest in the Gate District and open his stock | say: - | expect: **Four** things, not two: Hellfire, Hoarfrost, the Tempest and the Sword of Undead Ice
- [ ] `GB4` (qa.md:2529) step: **Regression.** After the gift, keep walking with him into the city | say: - | expect: He still comments on the portcullis and on the market as he goes. Those two are played straight from his walk, not through the relay, so the fix must not have touched them -- *0.97.1 adds a portcullis bark; DL5 (qa.md 6366) judges overlap.*
- [ ] `GB5` (qa.md:2530) step: **Regression.** Walk up and talk to him | say: - | expect: His return dialogue opens as before, and the faction quest and the opening autosave both still happen
- [ ] `GF10` (qa.md:3103) step: **The row the report is about.** Listen | say: - | expect: *You hear it.* 25 seconds of DaVinci in the male recording, 22 in the female. Silence here means the speaker still is not resolving **PASSED** -- *"it worked"*, 2026-10-13
- [ ] `GF11` (qa.md:3104) step: Watch him while it plays | say: - | expect: He is **still beside you**, on the walk. The scene sits short of the courtyard trigger that releases him, so he should not be strolling or bantering yet **PASSED**
- [ ] `GF15` (qa.md:3108) [eyes + save] step: Dawdle: finish the talk, wander back toward the city gate, then go north later | say: - | expect: The scene still fires when you eventually cross that stretch. The detector stays armed; it is `Trigger Only Once=1`, not time-limited
- [ ] `GF2` (qa.md:3119) step: Same on a **female** character | say: - | expect: *"Signora!"*, and the wording differs through the whole line. The check tests for Male and falls to female, so a wrong gender shows up as a female character hearing *"Signore"*
- [ ] `GF3` (qa.md:3120) [eyes + save] step: Close the scene and open the bag | say: - | expect: The inventory icon flashes, and there is **one more Potion of Healing** than the kit gave you. Two in total
- [ ] `GF4` (qa.md:3121) [save] step: **Regression.** Check the rest of the starting kit | say: - | expect: Unchanged: the weapon or bow the kit rolls for your build, infinite arrows and bolts, and the kit's own single healing potion. The gift relay was added beside that one, not into it
- [ ] `GF5` (qa.md:3122) [save] step: **The one that catches a repeat.** Finish the scene, keep playing, come back and talk to him | say: - | expect: No second gift and no second potion. The relay is `Trigger Only Once=1` and deactivates itself, and nothing in the tree points at the node that fires it
- [ ] `LD3` (qa.md:3890) where: **The approach.** With the task active, talk to DaVinci | steps: - | pass: A `Quest Icon` reply about carrying another man's words -> `800 Fixt Relican Offer`. It must appear from **all five** of his entry nodes: first meeting, the two other first-meeting variants, `3 Return Dialogue`, and `3 Return Dialogue Workshop`
- [ ] `LD4` (qa.md:3891) where: **The row that matters. Refuse him** -- take the ungated *"Relican is offering you power"* reply -> `802` -- then check everything he still does: his shop talk, the Wielder referral to Quinn, and `Build DaVinci's Repeating Crossbow` if you have it | steps: - | pass: **Nothing is withdrawn.** He argues you off the path and takes nothing away. If his crossbow quest breaks or the Quinn referral vanishes, the refusal has teeth it was explicitly not meant to have
- [ ] `LD5` (qa.md:3892) [eyes + save] where: After LD4, talk to him again | steps: - | pass: He does **not** re-offer the conversion; the quest has moved to the refused state. He is cold but functional
- [ ] `LD6` (qa.md:3893) [eyes + save] where: **The ideological route.** At Speech 50 or above, take the reply about the man left in the ether pocket | steps: - | pass: He concedes -> `801 Fixt DaVinci Joins`, journal advances to "return to Relican"
- [ ] `LD7` (qa.md:3894) where: Try LD6 **below** Speech 50 | steps: - | pass: That reply is absent. Only the ungated attempt and the back-out remain
- [ ] `LD8` (qa.md:3895) where: **The arcane route.** With General Thought **or** General Tribal at 80+, take the mastery reply | steps: - | pass: Present and it works. Check **both** disciplines independently -- the gate is a `COR` of vanilla's two 80-threshold cans, so either alone must suffice
- [ ] `LD9` (qa.md:3896) where: **Where 0.39.0 interlocks.** Carrying the **Ring of the Trapped Spirit** from the Enchanter's pact, talk to DaVinci | steps: - | pass: A third route appears -- *"I have been down the well... He wears my bargain now"* -- and succeeds. Without the ring it must be absent
- [ ] `LD10` (qa.md:3897) where: Take the back-out reply (*"Nothing. Forget that I raised it"*) | steps: - | pass: Conversation ends and the quest stays open: the approach reply is offered again next time. **This must be retryable**
- [ ] `DN10` (qa.md:4912) [save] step: Fight or watch **Leonardo da Vinci** take damage -- the Gate District, the workshop, the secret chamber, `01 Hamlet Exterior`, `04 Inn Interior` | say: - | expect: **"Leonardo DaVinci"**, not "River Dryad" -- *0.60.3 found the log prints the can's User Assigned Name, not the race name this release edited. Expected names here came from race names, but 0.60.3 found the log prints the can's User Assigned Name (a hat goblin logs Goblin Striker). A different name is not a failure on its own; check it against the can.*
- [ ] `BS8` (qa.md:5478) step: Compare a `Thug4 Sword` in the Gate District, or `Thug Boss` in act 8 Alamut | say: - | expect: Unchanged -- still 95 AC, no backstab. Thugs share nothing with the new thief races
- [ ] `BA26e` (qa.md:5861) [eyes + save] step: Attack the **Gate District boy** while `Child Leaving` is switched on | say: - | expect: The title is granted
- [ ] `BA26h` (qa.md:5864) step: After any of BA26a-e, walk up to a Gate District guard | say: - | expect: *"There have been reports of a monstrous killer of helpless children..."* -- and on *"I am the killer"* he shouts **"Have at thee, monster!"** and the district turns on you. **This chain has never fired in any playthrough**
- [ ] `BA23` (qa.md:5867) step: BA22, then walk up to any gate guard in the Gate District | say: - | expect: *"There have been reports of a monstrous killer of helpless children...you loosely fit the description."* Two replies: deny, or admit it and threaten him. **Five authored nodes that had never fired**
- [ ] `BA24` (qa.md:5868) step: BA23, then talk to the same guard again | say: - | expect: The `Childkiller Return` variant, not the intro again

**Gate District (Amir)**

- [ ] `BL3` (qa.md:504) where: Amir, with the Sacred Scimitar | steps: Open the conversation | pass: The hand-in reply is reachable from the greeting
- [ ] `S10` (qa.md:1066) where: Amir, Gate District, at `202 make a scimitar` | steps: Reach the second task **without** having taken the Shard | pass: **Two** replies: *"What is it?"* (the Shard) as before, and *"You were weighing something just then. Was there more than one task in your mind?"*, which reaches `210 give scimitar quest` where **Amir** names Eduardo
- [ ] `S11` (qa.md:1067) [eyes + save] steps: Take the scimitar arm | pass: The `Forge a Sacred Scimitar` quest starts -- **from Amir**, not from the dead trigger in the smithy
- [ ] `S12` (qa.md:1068) steps: Take the Shard arm instead, then return | pass: The scimitar reply is **gone**. One arm or the other, never both
- [ ] `S14` (qa.md:1070) steps: Continue | pass: Both arms converge on `120 donate gem` and the trials

**Gate District (Amir) / Cathedral summit**

- [ ] `MS22` (qa.md:1313) [eyes + save] where: Amir, as a Favored One | steps: *"What troubles the Order, Amir?"* -> *"Of course, I will accompany you"* | pass: The cathedral summit plays for Saladin: Javier's opening, Amir's two lines, the exchange, the directions, *"May the Prophet guide you"*, fade, and back to the Gate District with Montserrat on the map. Amir never hostile. **PASSED**, on a save that had not entered the cathedral

**Gate District (Bludjund)**

- [ ] `C19` (qa.md:265) where: Bludjund (Barcelona wall), `10 brain` | steps: ST 8+ | pass: The wrist reply is visible; reaches `30 used speech` and he backs off
- [ ] `C20` (qa.md:266) where: Bludjund, `50 secret mission` | steps: IN 7+ | pass: The "what else are you not telling me" reply is visible; reaches `55 not telling`, which returns cleanly
- [ ] `C21` (qa.md:267) where: Bludjund, after the spy quest (`1 start likes you`) | steps: CH 7+ | pass: The full couplet reply is visible; reaches `1 he likes poem`. The vanilla `IN 4` reply is still there too

**Gate District (Eduardo)**

- [ ] `O6` (qa.md:435) where: Gate District, Eduardo | steps: Open the conversation, any greeting | pass: The reply *"Their chief sends you terms"* is on **every** opening, not buried in a topic
- [ ] `O7` (qa.md:436) steps: As a Demokin / Sylvant / Feralkin / wizard / after insulting him | pass: Still present -- all eight openings carry it
- [ ] `O8` (qa.md:437) steps: Give the terms | pass: `790 the troll terms`: he sets down the tongs. Then `791 terms weighed`: *"Years I have sent boys down there in the dark and told myself it was their business to come back."*
- [ ] `O10` (qa.md:439) steps: **Barter 35+** | pass: The second acceptance reply is present; absent below it
- [ ] `O15` (qa.md:444) where: Any | steps: Never talk to the trolls at all | pass: All four vanilla routes unchanged. Eduardo's node count is vanilla + 3
- [ ] `BL1` (qa.md:502) [eyes + save] where: Eduardo, ore terms | steps: Agree on the **plain** path | pass: Quest reaches state 2. Chief's return reply appears
- [ ] `BL2` (qa.md:503) [eyes + save] steps: Agree on the **Barter 35** path | pass: Same -- this is the reported failure
- [ ] `AU7` (qa.md:528) where: Eduardo, node 792 | steps: Never took Marisol's quest | pass: He does **not** name Tomas
- [ ] `AU8` (qa.md:529) steps: Tomas rescued | pass: A gated player reply offers him, and node 793 is Eduardo realising who he had been sending down there
- [ ] `S15` (qa.md:1071) [eyes + save] where: Eduardo, **retrieved his father's sword** | steps: Take the scimitar | pass: The **Sacred** Scimitar: +5 critical, +10 piercing resistance. Karma or 150 gold as vanilla, depending on whether you took payment
- [ ] `S16` (qa.md:1072) [eyes + save] where: Eduardo, **talked or bartered past the test** | steps: Take the scimitar | pass: The **Crescent** Scimitar -- same art, no bonuses. The quest still completes and Amir still accepts it

**Gate District (Eduardo, Amir)**

- [ ] `S13` (qa.md:1069) [eyes + save] where: Eduardo, then Amir | steps: Forge the blade, return to Amir | pass: *"I have forged the Sacred Scimitar"* now reaches `210 have scimitar` instead of dead-ending. He hands it **back** -- the Shard is surrendered, the scimitar is kept

**Gate District (Farshad)**

- [ ] `S17` (qa.md:1073) where: Farshad, Gate District | steps: Talk to him at all | pass: **A conversation opens.** Before this he gave a one-line balloon and nothing else
- [ ] `S18` (qa.md:1074) steps: As a male Saladin | pass: *"Word of your deeds have come before you, brother. Welcome into the Order of Saladin."*
- [ ] `S19` (qa.md:1075) steps: As a female Saladin | pass: The sister variant of that greeting
- [ ] `S20` (qa.md:1076) steps: Not a Saladin | pass: `1 Conversation Start`, the ordinary entry -- unchanged
- [ ] `S21` (qa.md:1077) [eyes + save] steps: Carrying either scimitar, ask about the duel | pass: He offers a lesson; accept for **+5 One-Handed Melee** after a fade
- [ ] `S22` (qa.md:1078) [eyes + save] steps: Ask again | pass: The offer is **gone**. Once only
- [ ] `S23` (qa.md:1079) steps: Carrying no scimitar, scimitar quest never done | pass: The offer never appears
- [ ] `S26` (qa.md:1082) where: Farshad, **after** the Djinni enchanted your blade | steps: Ask about the duel | pass: The lesson is **still offered**. The gate accepts the quest being completed as well as the item being carried, because re-granting the blade with an addition may not satisfy an item check

**Gate District (Hrubjub)**

- [ ] `L1.4` (qa.md:109) how: talk to Hrubjub; the `PE 7+` reply is visible on a PE 7+ character
- [ ] `F1` (qa.md:167) where: Hrubjub, node `20 ate a poet` | steps: Ask what he is, compliment his poetry, then *"I've heard enough. Goodbye."* | pass: Reaches `5 goodbye` ("you must earn your reprieve"), not a dead stop
- [ ] `H1` (qa.md:176) where: Hrubjub, first conversation | steps: PE 7+ character approaches | pass: Reply *"You are no scavenger..."* is **visible**
- [ ] `H2` (qa.md:177) steps: Choose it | pass: Node `15 spotted the sap` plays; three replies offered
- [ ] `H3` (qa.md:178) [eyes + save] steps: Choose *"I am no friend to these city guards"* | pass: Reaches `100 bad karma`; karma drops 25
- [ ] `H4` (qa.md:179) steps: Instead choose *"I will be reporting every stone of it"* | pass: Reaches `40 combat threat`
- [ ] `H5` (qa.md:180) steps: Instead choose *"I will keep my observations to myself"* | pass: Reaches `5 goodbye`
- [ ] `H6` (qa.md:181) [eyes + save] where: Hrubjub, after Speech 20 talk-down (`60 used speech`) | steps: Choose *"You and I may have more in common..."* | pass: Reaches `100 bad karma`; karma drops 25
- [ ] `H7` (qa.md:182) where: Hrubjub, vanilla route | steps: Ask *"Did you kill this town guard?"* then admire his handiwork | pass: Still works exactly as vanilla
- [ ] `H8` (qa.md:183) [save] where: Spy quest | steps: Accept, scout the gate, return and report | pass: Quest completes
- [ ] `H9` (qa.md:184) steps: On completion, read his line | pass: Names the warrens beyond the western wood and tells you to use his name
- [ ] `H10` (qa.md:185) [save] steps: Check character sheet and perk list after completion, sworn to no order | pass: `Goblin Chum` title perk; Sneak +10, carry weight +10, Poison resistance +10

**Gate District (Quinn)**

- [ ] `BL4` (qa.md:505) where: Quinn | steps: Each of the three reagent turn-ins | pass: All 21 repaired sites are in this tree; every turn-in reply must be selectable
- [ ] `Q1` (qa.md:1004) where: Quinn | steps: Ask what you can help with | pass: He asks for **three wolf pelts**
- [ ] `Q4` (qa.md:1008) where: Quinn, after Q2/Q3 | steps: Ask again | pass: He asks for **five wasp stingers**. The pelt errand is gone
- [ ] `Q5` (qa.md:1009) [eyes + save] steps: Try to turn in with four | pass: He counts, pushes them back, and says to bring all five. **No stingers are taken** -- 0.8.2; before it, four were consumed and the success speech played
- [ ] `Q8` (qa.md:1012) steps: Ask again | pass: He asks for a **lava troll hide**, and mentions the trolls are not animals
- [ ] `Q13` (qa.md:1018) steps: Buy and drink each | pass: Great heals more than Extra Healing; Superior more than Great; Supreme most
- [ ] `S4` (qa.md:1047) where: **Quinn the Herbalist**, Gate District | steps: Talk to him as a Saladin | pass: **6 replies** appear that were previously unreachable -- more than any other NPC in the game
- [ ] `MS25` (qa.md:1316) where: Quinn, fresh shop | steps: Complete an errand, then *"Can I see what you have for sale?"* | pass: One shop window with the earned tiers in it (Great Healing after pelts; Superior after stingers; Supreme after the hide); no reserve reply anywhere. On a save that entered the shop before 0.10.0: the plain shop, and *"What have you set aside for me?"* on the greeting
- [ ] `MS26` (qa.md:1317) where: Quinn, any greeting | steps: *"Is there anything around here I could help you with?"* | pass: `805 errands`: the next open errand offered; the reply gone once the troll errand has been given

**Gate District (Temple Entrance Guard)**

- [ ] `S5` (qa.md:1048) where: Temple Entrance Guard, Gate District | steps: Talk as a Saladin | pass: 1 new reply

**Gate District (Weng Choi)**

- [ ] `MB2` (qa.md:2420) step: Carry them to Weng Choi in the Gate District and talk to him | say: - | expect: A new reply, *"You keep looking at my boots."* It appears whether or not you are a special customer, because both of his return hubs carry it
- [ ] `MB3` (qa.md:2421) [eyes + save] step: Decline with *"They are dead men's errands."* and talk to him again | say: - | expect: The offer is still there. Declining does not activate the quest, so it is not spent
- [ ] `MB4` (qa.md:2422) [save] step: Accept | say: - | expect: A journal entry naming an ogre tusk and a snakebreed venom sac
- [ ] `MB7` (qa.md:2425) [eyes + save] step: **The row the edge case is about.** Put the boots in a chest or sell them, then take both parts to Weng Choi | say: - | expect: He **refuses, aloud**, and **keeps nothing**. Both parts are still in your pack afterwards. If he takes them, the quest can be stranded unfinishable
- [ ] `MB8` (qa.md:2426) [save] step: Recover the boots, return with all three | say: - | expect: He takes the tusk and the sac, the quest completes, **500 XP**, and **Walk a Mile in His Shoes** appears on the character sheet
- [ ] `MB13` (qa.md:2431) step: **Regression.** Talk to Weng Choi about books, the Wind Scroll and his special stock | say: - | expect: Unchanged. Four replies were added to his two hubs and nothing else was touched
- [ ] `MB14` (qa.md:2432) step: After finishing, talk to him again | say: - | expect: No offer, no delivery reply, no refusal. All three are gated on the quest's state or on not having activated it

**Gate District / Inquisition Foyer / La Calle Perdida / Cathedral (patron)**

- [ ] `MS16` (qa.md:1307) [eyes + save] where: Whoever sent you: Amir, Raphael, Cedric, or Javier (cathedral) | steps: Report Montserrat carrying the journal | pass: *"Sir Tomas de Vilanova led the Templars..."* -> the patron's own node, book taken, +500 XP, *Sir Tomas's Journal* closes, back to the report node for the vanilla reply

**Gate District courtyard**

- [ ] `GB1` (qa.md:2526) step: **The row the report is about.** New game. Finish the opening talk, then dawdle -- let him finish the whole stroll and park in the courtyard, turning in place and commenting on things. Now walk north into the gift spot | say: - | expect: The gift scene opens and runs to the end, 25 seconds of it, with **no hovertext line cutting in**. His commentary stops the moment the scene opens and does not come back
- [ ] `GB2` (qa.md:2527) step: Now the other way: new character, walk north with him instead of lagging | say: - | expect: The gift still fires partway up the walk, and his arrival line at that same spot does not land on top of it. That waypoint is where the trigger sits, so this is the near-certain collision, not the unlucky one
- [ ] `GB3` (qa.md:2528) step: **Regression.** On that walk, before the gift fires, listen | say: - | expect: He still banters during the stroll. Nothing is silenced until the gift scene opens

**Gate District, DaVinci's secret chamber**

- [ ] `TR35` (qa.md:3134) step: Seat the ring and watch the screen, not the text | say: - | expect: He teleports in **about half a second** after it seats, while the paragraph about the ring is still up, and the balloon *"Ah! Do not move it, let me *see*!"* lands a second later **PASSED**
- [ ] `TR36` (qa.md:3135) step: Talk to him there | say: - | expect: Three sentences, not eight: *"I felt that through the floor and I knew! <He pats the hull twice.> The turret will turn now..."* **PASSED**
- [ ] `TR37` (qa.md:3136) step: **The judgement row.** Read it next to any vanilla DaVinci line, say his *"There! It is complete."* or *"Bravisimo!"* | say: - | expect: It should sound like the same man. If it still reads like a narrator rather than Leonardo, say so and it gets cut again. **PASSED** -- *"it works"*, 2026-10-13
- [ ] `TR32` (qa.md:3150) [eyes + save] step: **The one that catches a half-restored NPC.** Walk up to him and check he is solid and clickable | say: - | expect: Fully opaque, not a ghost, and the conversation opens. He was faded to zero opacity on his way out, so a silhouette you cannot talk to means the fade or the specifier swap did not land **PASSED** -- he is solid and the conversation opens
- [ ] `TR33` (qa.md:3151) [eyes + save] step: Talk to him again, then leave the chamber and come back | say: - | expect: He is still there and still says it. He does not teleport out again -- the leave relay is spent
- [ ] `TR22` (qa.md:3177) [eyes + save] step: Or ignore him and fit it at the **tank** | say: - | expect: `(look at where the ring would go)`, then `(fit the rotary gear into the turret ring)`, same completion and the same reward
- [ ] `TR24` (qa.md:3179) step: Carry the gear a long time, doing other quests, then try either ending | say: - | expect: Both still offered. The gate now asks only whether you hold the gear, where before it also required the quest's current state to be the one the engine set
- [ ] `TR13` (qa.md:3188) [eyes + save] step: **The report.** Walk into the secret chamber carrying the gear and let the tank's box open by itself, then click through it the way you would dismiss it | say: - | expect: **You still have the gear.** The only options are *(look at where the ring would go)* and *(leave it as it stands)*, and neither costs anything
- [ ] `TR14` (qa.md:3189) step: Choose *(look at where the ring would go)* | say: - | expect: `3 Fixt the empty shaft`: the ring's seat, keyed, oiled and empty. **Then** the fitting is offered
- [ ] `TR15` (qa.md:3190) [eyes + save] step: From there, choose *(fit the rotary gear into the turret ring)* | say: - | expect: The ring seats, the quest completes, the experience is awarded where the marker exists
- [ ] `TR16` (qa.md:3191) [eyes + save] step: From there, choose *(not yet)* | say: - | expect: Nothing happens and you keep the gear. This is the row that proves the second step is a real decision
- [ ] `TR17` (qa.md:3192) [eyes + save] step: With the gear, hand it to DaVinci instead | say: - | expect: His hand-over scene plays as before. **The tank must not have eaten the gear first**, which is what made this look like two bugs
- [ ] `TR9` (qa.md:3201) [save] step: On a character whose **first** visit to the chamber or workshop is after installing, hand in or fit a rotary gear | say: - | expect: The experience arrives. 0.57.4 paid zero here, which is worse than the bug it tried to fix
- [ ] `TR10` (qa.md:3202) [save] step: Check your purse | say: - | expect: **No coin.** This quest pays experience or nothing, by design
- [ ] `TR3` (qa.md:3216) step: `TR2`: read what it says as it goes in | say: - | expect: The ring seats, the turret swings a hand's breadth and stops, *"because nothing inside it is alive yet"*. The tank still needs the spirit, which is the other half of DaVinci's problem and a live quest
- [ ] `TR4` (qa.md:3217) step: Examine the tank **without** the gear | say: - | expect: **Exactly as before:** the description, and no choices at all. Both replies are gated on carrying the gear, the exit included, so nothing changes for a player who has not got it
- [ ] `TR6` (qa.md:3219) step: Hand it to DaVinci, then examine the tank | say: - | expect: No fitting option. The mirror of `TR5`
- [ ] `TR7` (qa.md:3220) step: Examine the **catapult** and the **sweeper** | say: - | expect: Unchanged. They share this tree and must not have grown replies
- [ ] `MC1` (qa.md:3782) where: **The setup.** Reach DaVinci's hidden chamber and talk to him | steps: - | pass: Unchanged from vanilla, plus a new reply asking whether the gears are finished -> `901`. He sends you to his engine, **not** to a blacksmith
- [ ] `MC2` (qa.md:3783) where: Examine the machines in the chamber | steps: - | pass: `1 Catapult`, `1 Sweeper`, `1 Siege Tank` all still work and still say the machines are incomplete. Untouched vanilla
- [ ] `MC3` (qa.md:3784) [save] where: Check the quest log after MC1 | steps: - | pass: `Create Mechanical Gears for DaVinci's Siege Tank` appears and names the steam engine. In vanilla this quest had **no states at all** and could never appear
- [ ] `MC15` (qa.md:3796) where: **The spirit half must be untouched.** Ask him why the engine needs a spirit, and run `Obtain the Spirit Gem for DaVinci` | steps: - | pass: Unchanged. The two halves of the machine are independent and neither blocks the other
- [ ] `EB8` (qa.md:3930) [eyes + save] where: **The shell is now the drop.** Open DaVinci's secret chamber | steps: - | pass: You get the **empty** Sceptre of Bone -- *"Fashioned darkwood that is but an empty shell without a spirit to power it"* -- not the finished one

**Gate District, DaVinci's workshop**

- [ ] `TR26` (qa.md:3162) step: Read what he calls the missing half | say: - | expect: **a spirit**, not a soul. Lowercase, matching his own lines about the spirit gem
- [ ] `TR27` (qa.md:3163) step: Before finishing the quest, check the same greeting | say: - | expect: **No such reply.** It is gated on the quest being complete
- [ ] `TR28` (qa.md:3164) step: Ask him again later | say: - | expect: He says it again. It is a reflection on his machine, not a one-time cutscene, and nothing is paid twice
- [ ] `TR29` (qa.md:3165) step: **Regression.** Find his vanilla line about a dark nature growing in you | say: - | expect: *"There is a sinister taint in your **soul** that you must restrain"* -- unchanged. Only my own line was reworded
- [ ] `TR19` (qa.md:3174) step: **The report.** Buy the gear, then offer it to DaVinci **in the workshop** | say: - | expect: *"No. Not to me, to it."* He **does not take it**, the quest does **not** complete, and he tells you the instrument knows the way down
- [ ] `TR20` (qa.md:3175) [save] step: Check your pack and quest log after `TR19` | say: - | expect: **You still have the gear** and the quest is still open. This is the row that proves he declines rather than silently accepting
- [ ] `TR23` (qa.md:3178) step: Make sure the instrument still works more than once | say: - | expect: It does, and it is ungated: the chamber must stay reachable, or declining in the workshop would strand the quest
- [ ] `TR5` (qa.md:3218) step: Fit it to the tank, then talk to DaVinci | say: - | expect: He has **no** hand-in reply left. Both routes gate on holding the gear, so the quest cannot be paid twice
- [ ] `CG1` (qa.md:3236) step: **The report.** Take the apology route from the engine, **without ever having built the repeating crossbow**, then settle it with DaVinci in the workshop | say: - | expect: He thanks you for the ring and says the engine has had a hand in every machine in the room. **No mention of crossbow gears**
- [ ] `CG2` (qa.md:3237) step: The same, **having finished** `Build DaVinci's Repeating Crossbow` | say: - | expect: The original, richer line: *"it is the engine's ring, the crossbow gears were the engine's too"*. That line is unchanged and should read exactly as it did
- [ ] `CG4` (qa.md:3239) step: Either case: check the apology appears **once** | say: - | expect: One reply, not two. The pair has mutually exclusive gates and identical player text, so a doubled reply means one gate is not resolving
- [ ] `CG5` (qa.md:3240) step: **Mid-quest**: start the crossbow quest but do not finish it, then settle the debt | say: - | expect: The **neutral** line. Completed-rather-than-started is deliberate: the neutral version is never wrong, and this is the row that confirms the safe direction was taken
- [ ] `MC13` (qa.md:3794) where: Take routes 1 or 2 instead, then talk to DaVinci in the workshop | steps: - | pass: **No** crediting reply appears, and the machine never reproaches you. The obligation only exists if you made it
- [ ] `MC16` (qa.md:3797) where: Judge the **writing**, which no check can settle | steps: - | pass: Does the engine read as aggrieved rather than merely rude? Does DaVinci's embarrassment land? And is the promise worth keeping when nothing mechanical rewards it? That last one is the whole point of the release

**Gate District, DaVinci's workshop (steam engine)**

- [ ] `CG3` (qa.md:3238) step: Either case: talk to the engine afterwards | say: - | expect: It stops reproaching you. **Both endings set the same marker**, so a player who got the neutral line is not left owing it forever
- [ ] `GP1` (qa.md:3253) step: Ask the engine for the turret ring carrying **one** potion | say: - | expect: **The flask route is not offered.** It wants three now, and the reply is absent, not greyed
- [ ] `GP2` (qa.md:3254) [eyes + save] step: **The new one.** Carry **three** potions and take that route | say: - | expect: *"Three flasks, then. One for the heat, one for the cut, one for the ring itself."* **Three** potions leave your pack, and you cannot choose which three: every potion in the game is the same item wearing an addition, so the engine picks
- [ ] `GP3` (qa.md:3255) step: With **Endurance 6 or more**, take the blood route | say: - | expect: `703 Fixt the tithe`, then *"(hold out your arm)"*, and you take **50 unavoidable damage**. Armour and resistance do nothing. **This can kill you**, deliberately, and no health floor was added
- [ ] `GP4` (qa.md:3256) step: With **Endurance 5 or less** | say: - | expect: The blood route is absent. A frail character pays in flasks, haggles, or thinks of the apology
- [ ] `GP5` (qa.md:3257) step: With **Barter 50+** | say: - | expect: The haggle route works as before. It used to open at 35, which was vanilla's price for the *small* crossbow gears
- [ ] `GP6` (qa.md:3258) step: With **Barter 35 to 49** | say: - | expect: **No haggle.** This is the row that proves the raise landed
- [ ] `GP7` (qa.md:3259) step: With **Outwit 7+** | say: - | expect: The promise route is offered, free, and still sets the debt the engine reproaches you for
- [ ] `GP8` (qa.md:3260) step: With **Outwit 6 or less** | say: - | expect: **The promise is gone.** It was ungated before, so a dull character used to get the ring for nothing. Check the other routes are still there, because this is the gate that could strand someone if its can failed to resolve
- [ ] `GP9` (qa.md:3261) [eyes + save] step: **Any** of the four routes | say: - | expect: `705 Fixt the gear is cut` plays, the room **shakes**, and the rotary gear lands in your inventory with the quest state advanced
- [ ] `GP10` (qa.md:3262) [eyes + save] step: Buy the **crossbow** gears from the engine, before or after | say: - | expect: Unchanged, still one potion. Only the turret ring was repriced
- [ ] `GC9` (qa.md:3286) step: `GC8`: listen | say: - | expect: **No angry steam sound.** Only the shake was borrowed; the sound belongs to the tantrum, not to work
- [ ] `MC7` (qa.md:3788) where: **Route 3, promise.** Offer to tell DaVinci who built it | steps: - | pass: `702` -- it names its terms: say it to him, **in that room**, out loud. The gear is free -- *Route now needs Outwit 7+ (GP7, 3243).*
- [ ] `MC12` (qa.md:3793) where: **The other row that proves it. Never go back.** Take route 3, finish the quest, and simply never credit the engine. Talk to it a few times | steps: - | pass: `706` every time -- *"One sentence, where I can hear it. Until then I have nothing to say to you that is not this."* There is **no reply anywhere that betrays the promise on purpose**; it breaks by neglect

**Gate District, Eduardo's forge**

- [ ] `SV1` (qa.md:3380) step: Reach Eduardo holding both commissions | say: - | expect: **Both** *"I've been told you can forge a Lion Shield"* and *"...a Sacred Scimitar"* are offered. If only one is, the character is not in both orders and nothing below applies
- [ ] `SV2` (qa.md:3381) [save] step: Bring him the one Magnetized Silver and take **either** item | say: - | expect: It arrives as it always did. `qa.md` has no row for this because vanilla's delivery nodes are reused untouched
- [ ] `SV4` (qa.md:3383) step: Take it | say: - | expect: He explains the filings and the skin off the pour, and names **a thousand gold** -- the silver is free because you went into the mine for it, the weeks are not
- [ ] `SV5` (qa.md:3384) step: With Barter **below** 50 | say: - | expect: Only the flat price is offered. The argument reply is absent
- [ ] `SV6` (qa.md:3385) [eyes + save] step: With Barter **50+** and at least 600 gold | say: - | expect: *"A thousand for sweepings? Six hundred, Eduardo, and you keep a customer."* Pay it and **600** leaves your purse, not 1000
- [ ] `SV7` (qa.md:3386) step: With less gold than the price | say: - | expect: That price's reply is **absent** rather than offered and failing. Both are gated on `CHasMoneyAction`
- [ ] `SV8` (qa.md:3387) [eyes + save] step: Pay, either way | say: - | expect: The second item arrives through vanilla's own delivery node, and its quest advances. **Check your purse** -- the gold must actually be gone
- [ ] `SV9` (qa.md:3388) step: Talk to him once more | say: - | expect: Neither new reply is offered any longer. Both are gated on the item still being owed
- [ ] `BP11` (qa.md:3422) step: Reach Eduardo at the Gate District forge and ask whether his man has been down | say: - | expect: `794 the rock does not answer` -- Mateo knocked three days running. The reply is offered in **all nine** of his greeting variants
- [ ] `BP12` (qa.md:3423) [eyes + save] step: `BP11`, then **admit it**; on a separate run, **lie** | say: - | expect: `795 the smith told` and `796 the smith not told`. Either closes the quest, and the lie is the worse scene. Saying nothing leaves it open
- [ ] `AG12` (qa.md:3828) where: **The Blacksmith, which must NOT have changed.** In the Gate District, commission a Lion Shield or Sacred Scimitar, collect it, and take *"Yes, I need the shield and something else"* | steps: - | pass: You reach `07 what more` with its full menu **including the Red Ore hand-in**. Node `80 Do You Have The Item I Need?` is a superseded draft and was deliberately left unreachable -- if it appears, something was wired that should not have been

**Gate District, Weng Choi's shop**

- [ ] `FJ1` (qa.md:3548) [eyes + save] where: The Gate District, Weng Choi's shop | steps: Become a valued customer and collect his rare books, returning as many times as it takes | pass: You are given a different book each time, cycling through his stock
- [ ] `FJ3` (qa.md:3550) [eyes + save] where: Look at the Journal in your inventory | steps: - | pass: It is called **`Feralkin Journal`** -- with **no trailing full stop**. It was the only one of the twelve books whose name ended in one. Its description mentions the life and trials of a Feralkin at the hands of the Inquisition
- [ ] `FJ4` (qa.md:3551) where: Pick it up and put it down | steps: - | pass: It plays the scroll/book pickup and putdown sounds. Those were always in the item; nothing here changed them
- [ ] `FJ5` (qa.md:3552) where: **He buys it too.** Sell the Journal back to Weng Choi | steps: - | pass: His *"What is this you have sold me? A rare book?"* response fires, exactly as it does for the other ten
- [ ] `FJ8` (qa.md:3555) [save] where: **The regression.** Collect Weng Choi's books again on a fresh character | steps: - | pass: **All ten of the originals still appear** -- Eloquent Works, Art of Barter, the five History books, Centuries, Tome of Geomancy, Book of Death, Poetry Book. This release inserted into the middle of the series that gives them out

**Gate District, secret chamber and workshop**

- [ ] `TR38` (qa.md:3137) step: Finish at the tank, talk to him there, then go up and talk to the workshop DaVinci | say: - | expect: **The two do not repeat each other.** The chamber line is about feeling it through the floor; the workshop line reaches for the spirit's temper instead
- [ ] `MC9` (qa.md:3790) [eyes + save] where: **The row that proves the design.** Take route 3, hand the gear to DaVinci in the chamber, then leave and come back to the workshop | steps: - | pass: The quest is **complete** and paid, but the engine is **still owed**. A new reply to DaVinci in the workshop offers to say it. The debt survived the quest ending -- *Since 0.57.7 finish at the tank; the chamber hand-in only works if he is still there.*

**Gate, Port and Temple Districts; Shylocke's shop**

- [ ] `AQ4` (qa.md:1758) step: **Negative, the sweep that was reverted.** Commit a crime in the Gate, Port or Temple District; talk to Cedric; enter Shylocke's shop | say: - | expect: The guards react as before and every conversation opens as before. The first sweep caught the **Guard Reserves**, which are the crime system, plus `Cedric Talks to Player`, `check if player attack overrided` and `Start Here`, which are dialogue triggers. None of them is touched

**Herbalist's shop**

- [ ] `SD12` (qa.md:1708) step: **Negative, and the one that matters most.** Open the **herbalist's** shop at every stock tier and look for any scroll | say: - | expect: **There is none.** The herbalist sells potions, including Fixt's Great, Superior and Supreme Healing. If a scroll appears there, the picker edit leaked into the potion pool and the whole "magic vendors only" split is gone

**Inquisition Chambers**

- [ ] `TQ1` (qa.md:2609) step: **The row that matters.** Get past the tithe inquisitor and step into the Grand Inquisitor's chamber for the first time | say: - | expect: The apparition forms out of the fog, **Torquemada speaks first** -- *"It is a great honor to speak with you again, Asha."* -- then the Old Man gives his order about the Cathars, then he dissolves
- [ ] `TQ2` (qa.md:2610) step: **The row that stops TQ1 going too far.** Watch it to the end without fast-forwarding | say: - | expect: Controls come back, and the secret door behind him can now be found. A series that stalls on a balloon leaves the player locked in the cutscene with no controls, which is the only way this change can hurt
- [ ] `TQ3` (qa.md:2611) step: Fast-forward it instead | say: - | expect: Same ending: controls back, secret findable
- [ ] `TQ4` (qa.md:2612) step: On a magic-using character, let Torquemada try to purify you with fire | say: - | expect: He now says *"You resist? The flames do not harm you..."* **before** *"I do not know whether divine providence or fiendish charms guard your body"*
- [ ] `TQ5` (qa.md:2613) step: **Regression.** Take each of the three replies on *"do you wield your magic for good or for dark purposes?"* | say: - | expect: Good goes to `204 saved`, own needs to `220 no reasoning`, dark purposes starts the fight. Unchanged -- *0.95.0 changed what a fight with him does before Montserrat (HH1, line 6100).*
- [ ] `IQ1` (qa.md:5157) step: With `Bring the Rogue Inquisitors to Justice` **completed**, enter the Inquisition Chambers | say: - | expect: **No crash.** This is the whole fix
- [ ] `IQ2` (qa.md:5158) step: Talk to the Grand Inquisitor on a normal return (`3 Return Dialogue`) | say: - | expect: He greets you and the conversation opens
- [ ] `IQ3` (qa.md:5159) step: Ask *"Does the Inquisition have any tasks for me?"* on the irritated return (`2 Irritated Return Dialogue`) | say: - | expect: The reply appears and resolves. It is gated on that quest being complete, which is the gate that was crashing
- [ ] `IQ4` (qa.md:5160) step: The same on the favored return (`5 Favored Return`) | say: - | expect: Likewise
- [ ] `IQ5` (qa.md:5161) step: Enter the Chambers **without** that quest complete | say: - | expect: No crash either. The requirement now evaluates instead of failing to load

**Inquisition Chambers (Raphael)**

- [ ] `IQ1` (qa.md:2881) step: After the summit, return to Raphael in the Chambers of the Inquisition | say: - | expect: A new option on his return hub: **"What would you have me do about Montserrat?"**
- [ ] `IQ2` (qa.md:2882) step: Take it | say: - | expect: **With voiceover.** *"To the north is the Abbey of Montserrat... I wish you to head north to the abbey and determine what has happened."*
- [ ] `IQ4` (qa.md:2884) [save] step: Check **Aid Sir Auric** in the log | say: - | expect: Failed. The Inquisition order replaces the Templar initiation, and `321` is what fails it
- [ ] `IQ7` (qa.md:2887) step: **Regression, non-Inquisitor.** Talk to Raphael as a Templar or unaffiliated character | say: - | expect: No new option. It is gated `Inquisitor IS`, the same requirement its neighbour uses
- [ ] `IQ8` (qa.md:2888) step: Ask twice in the same window, if you can | say: - | expect: Harmless. Re-activating a state that is already current is a no-op, and a failed quest cannot fail twice

**Inquisition Chambers (Torquemada)**

- [ ] `TD1` (qa.md:1224) [eyes + save] where: Torquemada, Inquisition Chambers | steps: Join the Inquisition, take the Khan task, kill him, report | pass: You reach **`407 killed khan`** -- *"I have known, child... Are you ready for another task?"* -- and are paid 150 gold
- [ ] `TD2` (qa.md:1225) [eyes + save] steps: Same, as a **non**-Inquisitor | pass: You still reach `408` -> `409`, *"I feel there is now hope for your soul"*, and are paid 150 gold. **Unchanged from vanilla**
- [ ] `TD3` (qa.md:1226) steps: Report as an Inquisitor and read the reply list | pass: Exactly **one** Khan report reply is offered, not two

**Inquisition Chambers (jailor)**

- [ ] `MS30` (qa.md:1321) [eyes + save] where: Inquisition Chambers jailor, as an Inquisitor | steps: *"I am eagerly awaiting training on the Rites of Confession"*, take the keys, talk to any cell prisoner, return | pass: *"I have spoken with the possessed..."* offered; the lesson pays 250/100/25/5 XP by Speech, the belt at the top; not offered again
- [ ] `MS31` (qa.md:1322) where: Same jailor, as a Templar or with Speech 30, not an Inquisitor | steps: *"I'm here on important business from the Knights Templar"* | pass: Keys given; the reply is gone on the next greeting, and *"How do you get inside these cells?"* is not offered

**Inquisition Chambers2 (Sanchez)**

- [ ] `SR32` (qa.md:894) steps: Get out via any of Sanchez's routes -- pay the fine, `Speech 35`, `Speech 50`, or Templar | pass: All work as they always did. Nothing here is new

**Inquisition Chambers2 (cell)**

- [ ] `SR31` (qa.md:893) [save] where: The cell | steps: Check your inventory | pass: **You still have what you stole.** If it is gone, stop -- the quest can no longer be completed

**Inquisition Pit3**

- [ ] `CV13` (qa.md:3344) step: Find Cervantes as a **prisoner** in `Inquisition Pit3` and hurt him | say: - | expect: **No bark.** That map replaces his damaged slot by name, which is expected and deliberately left alone

**Inquisition Pit3 (Galileo)**

- [ ] `CP15` (qa.md:1369) where: Fresh Inquisition Pit3 (Galileo's cell) | steps: Attack Galileo, the random map, walk back in | pass: *"Beware braggart, I have less tolerance now for your idiocy"* (voiced) once over him; not on a first entry

**Inquisition Pit3; Slave Pits; Lava Troll**

- [ ] `AQ3` (qa.md:1757) step: **Negative, and the point of the row.** Fight the Terrors in Inquisition Pit3, the Lava Troll, or the Slave Pits melee | say: - | expect: A little more room before they commit, and **no more than that**. Confirmed in play: *"it doesn't feel vastly different, that's probably ok"*. If it reads as a difficulty drop, that is the risk this release carries and the reason to revert it

**Inquisition foyer**

- [ ] `RJ2` (qa.md:2615) step: **The row that stops RJ1 firing twice.** Leave the foyer and come back | say: - | expect: Nothing on approach. Clicking him opens the ordinary return conversation
- [ ] `RJ3` (qa.md:2616) step: **Regression.** A character who never attacked anyone walks past him | say: - | expect: No balloon, ever, on any visit

**Jafar**

- [ ] `SH3` (qa.md:3392) [eyes + save] step: Give it to him | say: - | expect: `216 the shard unasked`. He presses coins on you and will not take it as a gift. **Karma and 250 coin**, and the Shard leaves your pack
- [ ] `SH4` (qa.md:3393) [save] step: Check the quest log afterwards | say: - | expect: **No new quest, completed or otherwise.** The task stays untaken; only the relic changed hands
- [ ] `SH5` (qa.md:3394) step: Check what he says next | say: - | expect: He does **not** send you to the Dream Djinn trials. That is `215 shard`, the task version, and this route must not reach it
- [ ] `SH6` (qa.md:3395) step: Take the **shard** task at the fork instead, carrying the Shard already | say: - | expect: The existing *"I already have the Shard of Dreams"* reply resolves it, with its own full reward. 0.3.0 built that and this release must not have disturbed it
- [ ] `SH7` (qa.md:3396) step: **The trap case.** Carry the Shard but do not reach Jafar's fork yet | say: - | expect: The new reply is **absent**. It also requires that the scimitar task was actually taken -- otherwise you could hand the relic over and then be sent to find it
- [ ] `SH8` (qa.md:3397) step: Do the shard task normally, start to finish | say: - | expect: Unchanged, including the Dream Djinn hand-off

**Jafar; Slave Pits**

- [ ] `SH1` (qa.md:3390) [save] step: Take Jafar's **scimitar** task at the fork, then recover the Shard of Dreams from the slavers | say: - | expect: No quest appears for it. That is correct and is the design -- you took the other task

**Knights Templar armory (Sir Auric)**

- [ ] `TD14` (qa.md:1238) where: Sir Auric | steps: Complete his first task as a **tainted** character | pass: You get **`100 join tainted`** -- *"I didn't think someone like you could have completed the task"* -- and the sponsorship is granted
- [ ] `TD15` (qa.md:1239) steps: Same as a **human** | pass: You get `100 join`, the vanilla wording. Only one of the two is ever offered
- [ ] `MS33` (qa.md:1324) [eyes + save] where: Knights Templar armory, fresh map | steps: Attack Auric, wake in the cell, walk back to the armory | pass: About a second after entering, *"Save your belligerence..."* (voiced) over Auric, logged; not again on the next entry; he talks normally after

**La Calle Perdida**

- [ ] `CP2` (qa.md:1356) where: La Calle Perdida, fresh, a Wielder who killed Relican | steps: Talk to any generic wizard | pass: *"Welcome, fellow Wielder. We have heard much of your victory over Relican"*; `60 Membership` has no fight reply
- [ ] `CP3` (qa.md:1357) where: La Calle Perdida, fresh, a Wielder who has not, and a non-Wielder | steps: Talk to a wizard | pass: The greetings as before
- [ ] `CP4` (qa.md:1358) where: La Calle Perdida, fresh | steps: Attack Cedric, the random map, walk back in | pass: *"You have strained what little welcome you had..."* (voiced) once over him; not on a first entry
- [ ] `CP5` (qa.md:1359) where: After Relican's takeover | steps: Attack Relican, the random map, walk back in | pass: *"I trust you have come to your senses?"* once over him
- [ ] `CP6` (qa.md:1360) where: Dark Wielder, Relican's `30 power` | steps: *"Power is what you took from the Wielders..."* -> *"With the ones you drove out of here..."* | pass: `80 war`; Relican, the Undead Guard and Brambles the Man attack; Relican takes damage and spells; no random-map relocate
- [ ] `CP7` (qa.md:1361) [eyes + save] where: CP6, kill Relican | steps: - | pass: *"<He goes down the way he stood...>"*; XP; the four Dark Wielder quests failed in the journal; a generic wizard then greets you as the one who killed Relican
- [ ] `CP8` (qa.md:1362) [eyes + save] where: Wielder, Cedric's secondary greeting | steps: *"Is there anything else the Wielders need?"* | pass: `140`; accept -> the crystal quest in the journal; the reply gone after; a non-Wielder never sees it
- [ ] `CP10` (qa.md:1364) [eyes + save] where: CP9, Cedric | steps: *"I went to the crystal by the lake. It raises the dead."* | pass: `141`; quest complete; 400 XP; Cedric's Ward in inventory (no slot, sellable)
- [ ] `CP12` (qa.md:1366) where: Inquisitor, turn the Calle over | steps: Watch the wipeout | pass: Wielders that appear during it die on generation as the shipped relay intends
- [ ] `CP13` (qa.md:1367) where: Brambles, pour the potion, the man | steps: - | pass: After his thanks, one of three random barks over him 1.5 s later
- [ ] `AT3` (qa.md:2916) step: Attack Cedric Alsen in La Calle Perdida | say: - | expect: *"Wielders, to me! La Calle Perdida is under attack! The intruder must not leave here alive!"*
- [ ] `PK9` (qa.md:3656) [save] where: Kill a Wielder in La Calle Perdida | steps: Check the sheet | pass: **Enemy of the Wielders** is listed
- [ ] `PK10` (qa.md:3657) where: After `PK9`, talk to a Wielder wizard there -- **especially if you are a Wielder**, so you get *"Welcome, fellow Wielder"* | steps: - | pass: The candles-down-a-long-hall reply is offered, and the room turning cold is in the line
- [ ] `LD14` (qa.md:3901) where: **No interference.** Run the Quinn task and `40 dark wielder task 3` with the DaVinci quest active, and again after completing it | steps: - | pass: Unchanged. The DaVinci task sits on the hub, not in the numbered chain
- [ ] `LD15` (qa.md:3902) where: **The ignore case.** Play the whole Dark Wielder initiation and never speak to DaVinci about Relican | steps: - | pass: Identical to 0.39.0. The task is optional and nothing waits on it
- [ ] `EB18` (qa.md:3940) [save] where: **The title.** Finish the dark path and answer **Yes** to Relican's Summoning Ring | steps: - | pass: You gain **`Ruler of Calle Perdida`** / "Dark Lord of Calle Perdida". Karma still drops 800 and the three good quests still fail, exactly as before -- the only change is that the ending now names you
- [ ] `SR3` (qa.md:5421) step: La Calle Perdida: complete a favour for **Brambles** | say: - | expect: One of three thank-you balloons appears, varying between runs
- [ ] `AL11` (qa.md:5706) step: As a Wielder who killed Relican, talk to a wizard in La Calle Perdida and reach `60 Membership` | say: *"Did you have to pass such tests?"* | expect: Four replies, not five. The dead *"Save your flattery and begone"* -- a Fight Icon that started no fight and closed the conversation -- is gone from this node as it already was from `50 Spirit` -- *Needs a Wielder who killed Relican.*
- [ ] `CP16` (qa.md:5939) step: Fresh Calle Perdida, as a player who has defeated Relican | say: Walk the Cedric-gated content | expect: Ten canned gates in the Calle pointed at a nonexistent expression until this release and were taking the Else; confirm the defeated-Relican branches now open

**La Calle Perdida well, Trapped Ether Plane**

- [ ] `EB1` (qa.md:3923) where: **The well.** La Calle Perdida, find and enter the well | steps: - | pass: You reach the Trapped Ether Plane. Re-enter it a second time to confirm the door is not once-only

**La Calle Perdida, Lord Relican**

- [ ] `LD1` (qa.md:3888) [eyes + save] where: **The offer.** On Relican's path, talk to Lord Relican at his hub | steps: - | pass: A `Quest Icon` reply asks about Leonardo in the Gate District -> `90 Fixt DaVinci task`. He says he will not have him killed, *"a corpse invents nothing"*. The journal gains `Convince DaVinci to Join the Dark Wielders`
- [ ] `LD2` (qa.md:3889) where: Decline the task (*"Leave the tinker to his toys"*) | steps: - | pass: Conversation ends, no quest activated, and the reply is still offered next time
- [ ] `LD11` (qa.md:3898) [eyes + save] where: **Report success.** After LD6/LD8/LD9, return to Relican | steps: - | pass: A reply reports Leonardo will not stand against him -> `91 Fixt DaVinci joined`. Quest **completes** and you gain **650 XP**
- [ ] `LD12` (qa.md:3899) [eyes + save] where: **Report the refusal.** After LD4, return to Relican | steps: - | pass: A reply reports Leonardo refused -> `92 Fixt DaVinci refused`. Quest **completes** -- it must not sit open or show as failed -- and pays **no** XP
- [ ] `LD13` (qa.md:3900) [save] where: Check the journal after both LD11 and LD12 | steps: - | pass: No dangling entry in either case. Both paths close the quest
- [ ] `EB7` (qa.md:3929) [eyes + save] where: **The fallback, and the row that matters most.** On Relican's path, take the Sceptre shell from DaVinci's secret chamber, then **kill the Enchanter** (or never enter the plane), then talk to Relican | steps: - | pass: A reply offers *"I have the Sceptre, but it is a dead thing"* -> **`47 Fixt Relican Binds Shell`**. He binds it, you receive `Rod Bone WITH Spirit`, the quest completes and you continue to `40 dark wielder task 2`. **If this reply does not appear, the Dark Wielder initiation is unfinishable and the release must be pulled**

**Port District**

- [ ] `AT6` (qa.md:2919) step: Attack Shakespeare in the Port District | say: - | expect: *"Time to make an honorable retreat rather than face a dishonorable foe!"* He cannot actually retreat; nothing in this engine can
- [ ] `FN16` (qa.md:3033) step: **Regression.** Look at the other sailors: the mute one, the crew on the ship, and Juan's body | say: - | expect: All still "Sailor". Only his own template changed, and the shared ship-sailor template was deliberately left alone
- [ ] `PK7` (qa.md:3654) [save] where: Kill a Knight Templar (the Port District has them) | steps: Check the sheet | pass: **Enemy of the Knights Templar** is listed
- [ ] `PK8` (qa.md:3655) where: After `PK7`, talk to a Templar -- **and if you are a Templar yourself, use that path** | steps: - | pass: The reaction is reachable from the ordinary greeting *and* from *"Well met, brother"* / *"Well met, sister"*. The *"I will not call you brother again"* line should land hardest there
- [ ] `EH5` (qa.md:4485) step: **Run this before the rest.** Start a new game and play any ordinary fight -- thugs in the Port District will do. Also skim your character sheet's skill list, and fold in `EH3` while you are there | say: - | expect: **You are looking for nothing to happen.** Port thugs are not the Priest family, so no new behaviour should appear; this only confirms that adding a 93rd `.Skill` to a 92-skill game broke nothing. **Checked 2026-10-10 and the risk is narrower than this row used to claim:** `Skill Values` is keyed by **full path name** with **no `Item Count`** (184 entries of `Skills/<path>=v,min,max`), so there is no positional index and **adding a skill cannot shift anything**. The only live question is whether a name-lookup miss returns 0 or errors. Fail looks like an enemy standing inert or using a visibly wrong attack, a blank or duplicated entry in the skill list, or a crash on entering combat or opening the skill tree -- **not** odd numbers. If it fails, the fallback needs no new skill at all: `CGiveHealthToCharacterAction` fired from a can makes an enemy heal itself. **PASSED 2026-10-10** -- Port District thugs fought normally on a fresh game. The 93rd `.Skill` breaks nothing, so **0.33.0 and 0.34.0 are no longer at risk of wholesale removal** and the name-keyed `Skill Values` reading is confirmed in play. Note this clears the *structural* gate only: the healing feature itself is still unproven, and `EH1` (act 6, a Priest and soldiers together) remains the row it exists for
- [ ] `DN4` (qa.md:4873) step: Check Fernand's stats are unchanged -- HP, AC, how hard he hits | say: - | expect: Identical. The clone carries `Races/NPCs/Sailor`'s three presets verbatim; only the name differs
- [ ] `DN16` (qa.md:4918) [save] step: **Sir Jorge** in the Port District | say: - | expect: **"Sir Jorge"**, not "Knight Templar 3" -- *0.60.3 found the log prints the can's User Assigned Name, not the race name this release edited. Expected names here came from race names, but 0.60.3 found the log prints the can's User Assigned Name (a hat goblin logs Goblin Striker). A different name is not a failure on its own; check it against the can.*
- [ ] `FA1` (qa.md:5197) step: Recruit Fernand, take him into the Vodyanoi fight at the north island | say: - | expect: After killing one, he **moves to the next enemy on his own**, including one behind or beside him. Before this he stood still until something hit him
- [ ] `FA2` (qa.md:5198) step: Stand him where an enemy is roughly 400-500 units off and out of his facing | say: - | expect: He acquires it. The old 300 range and 90-degree cone could see neither
- [ ] `FA3` (qa.md:5199) step: Let an enemy attack him while he is idle | say: - | expect: He fights back, as he always did -- `Target shooter if hit=1` was never the broken part
- [ ] `FA4` (qa.md:5200) step: Take his health below 40 percent | say: - | expect: **He breaks off and retreats.** Deliberate: `Retreat when=40` is kept, unlike Cervantes who never flees. Not a bug
- [ ] `FA5` (qa.md:5201) step: Walk far enough away mid-fight | say: - | expect: He disengages and returns to following. `Max dist from home=500` is unchanged
- [ ] `FA6` (qa.md:5202) step: Compare against Cervantes in the same fight | say: - | expect: Broadly similar engagement now. He still retreats where Cervantes does not, by choice
- [ ] `FN1` (qa.md:5228) step: Recruit Fernand, then talk to him | say: - | expect: The **generic companion menu**: *"What would you like your companion to do?"* with *Release Companion*. That is the engine's, not his, and is expected. **PASSED** 10/01/26, release and rejoin exercised by hand
- [ ] `FN2` (qa.md:5229) step: Choose *Release Companion* | say: - | expect: He stops following. **PASSED** 10/01/26, release and rejoin exercised by hand
- [ ] `FN3` (qa.md:5230) step: Talk to him again | say: - | expect: **His own conversation opens**: *"Shall we continue, or is my place here for now?"* with *Walk with me again, Fernand.* This reply is the whole release. **PASSED** 10/01/26, release and rejoin exercised by hand
- [ ] `FN4` (qa.md:5231) step: Choose *"Walk with me again, Fernand."* | say: - | expect: **He rejoins and follows.** This is the bug, reported five times across seven attempts. **PASSED** 10/01/26, release and rejoin exercised by hand
- [ ] `FN5` (qa.md:5232) step: Talk to him while he follows again | say: - | expect: The generic menu once more. His node is hidden while he follows -- correct, not a regression. **PASSED** 10/01/26, release and rejoin exercised by hand
- [ ] `FN6` (qa.md:5233) step: Cycle release and rejoin three times | say: - | expect: Works every time. No flag, nothing to desynchronise
- [ ] `FN7` (qa.md:5234) step: Choose *"Hold this spot a while longer."* | say: - | expect: The conversation closes and he stays put. Talking again re-offers the rejoin
- [ ] `FD6` (qa.md:5411) step: Take him through a map transition after rejoining | say: - | expect: He follows normally, as on the first recruitment -- *Rejoin is now Release Companion then node 103's 'Walk with me again'; no FN row covers a map transition.*
- [ ] `ES37` (qa.md:5772) [eyes + save] step: **In act 1**, accuse Captain Isabella, hear her out, and choose *"You have persuaded me to silence."* (not the `<Lie>` variant) | say: - | expect: The Morales quest completes at state `JMBN5402` and she says *"I will not forget your kindness."*
- [ ] `ES39a` (qa.md:5775) step: **In act 1**, after ES37, let her finish -- there is a new beat after *"I will not forget your kindness"* | say: - | expect: *"Two years I have worn the name of a Spanish captain, and no one ever cared to ask why. You did."* **Her continue reply had no destination at all in vanilla**
- [ ] `ES39b` (qa.md:5776) [eyes + save] step: Answer *"Your secret is safe with me, Grace."* with Perception **6 or lower** | say: - | expect: *"...But if we both live through this war, I would see you again."* and nothing after it, and **Grace's Regard** appears among your titles. The reply is offered **once**, not twice
- [ ] `ES39c` (qa.md:5778) [eyes + save] step: Decline instead, warmly or coldly | say: - | expect: *"You have my thanks, and an Irish captain does not give that lightly."* No title
- [ ] `ES39d` (qa.md:5779) step: Take the `<Lie>` route at *"You have persuaded me to silence."* | say: - | expect: The beat still plays -- she opens up to someone deceiving her -- but **the reply that answers her is not offered**
- [ ] `ES48b` (qa.md:5791) step: Kill Captain Isabella in the act-1 Port District | say: - | expect: Unchanged -- still HP 36. The act-7 template is separate so act 1's balance is untouched
- [ ] `ES21` (qa.md:5805) [eyes + save] step: **In act 1**, take Guy Fawkes' side and reach either good ending -- decline the Duke's murder, or carry it out and collect the Queen's gold | say: - | expect: **Servant of the Queen** appears among your titles. Vanilla stored the allegiance nowhere at all
- [ ] `ES22` (qa.md:5806) [eyes + save] step: Betray him instead: expose him, or tell the Duke you will deal with him | say: - | expect: **No title.** Both grants sit past every betrayal branch, which matters because the engine has no way to take a perk back
- [ ] `ES23` (qa.md:5807) step: In act 1, accept the Duke's murder -- *"I'll lure the Duke to the trap."* | say: - | expect: He answers: *"you will be remembered forever in English history... When the deed is done, return here."* **In vanilla that reply ended the conversation silently**
- [ ] `BA26a` (qa.md:5857) [eyes + save] step: Attack **Marisol** outside the sewers in the Port District | say: - | expect: She screams *"Ahhh!"*, will not speak to you again, walks off to her disappear point, *Find the lost boy Tomas in the Sewers* fails -- all vanilla -- **and you are now Slayer of Innocents**

**Port District (Fernand)**

- [ ] `CP14` (qa.md:1368) where: Fresh Port District, recruit Fernand, fight beside him | steps: - | pass: He closes to arm's length before swinging; no hits from across the room

**Port District (Fernand, Juan)**

- [ ] `MS19` (qa.md:1310) [eyes + save] where: Port District, Fernand and Juan | steps: Take Fernand's job; go to Juan | pass: Fernand hands over *Fernand's Draught* (not a plain potion); Juan shows the interaction cursor, and Absorb Spirit cannot target him from any range; the draught saves him: he stands, walks to Fernand, and six balloons play -- three vanilla, three of Fernand chiding him -- before he walks to the ship. Leave him instead: *fading* at 20 seconds, the too-late line and the failed state at 45. The Mute Sailor's reward is a plain potion again. **PASSED** on a fresh Port District

**Port District (Shakespeare's house)**

- [ ] `SW8` (qa.md:3077) step: **Regression.** Visit his house in the Port District | say: - | expect: Everything there is as it was: the muse thanks, the debt conversations, the arbitration. One action was added to his whole tree and no line was changed

**Port District (ship)**

- [ ] `SR1` (qa.md:5419) step: Port District: board the ship and talk to **Captain Isabella** | say: anything | expect: The conversation opens. No "infinite loop while trying to load" dialog. **PASSED**, on several separate conversations rather than one -- *Already marked PASSED.*

**Port District tavern**

- [ ] `NR1` (qa.md:3747) [save] where: **Baseline.** In the Port District tavern before Montserrat, spare the drunkard a gold and learn Drunken Boxing | steps: - | pass: Unchanged vanilla. He teaches the style; your Unarmed goes up 3
- [ ] `NR2` (qa.md:3748) where: Speak to him again, still before Montserrat | steps: - | pass: *"Good to see you again, friend. Grab an ale and enjoy yourself"* and **nothing else**. In vanilla this node had no replies at all and before Montserrat it still must not
- [ ] `NR15` (qa.md:3761) where: Check the drunkard still works for a character who **never** gave him gold | steps: - | pass: He stays in his gibberish state. The whole chain hangs off the kindness in NR1

**Port District tavern (Brendan)**

- [ ] `AB5` (qa.md:1278) [eyes + save] where: Port District tavern, Brendan (Luck <= 3) | steps: Take his drink | pass: After *"Take a healthy tug from the Serpent's Bile..."* he notices your luck (`200 low luck`, or the `lass` twin for a woman), and you receive **Sullivan's Clover**; then *"Grand. Now, what can I do fer ye?"*. The clover equips at the neck and shows +1 Luck
- [ ] `AB6` (qa.md:1279) [eyes + save] where: Port District tavern, Brendan (Luck >= 4) | steps: Take his drink | pass: Straight to *"Grand. Now, what can I do fer ye?"*; no clover
- [ ] `AB7` (qa.md:1280) [eyes + save] where: Brendan, negative | steps: Talk to him again after the clover | pass: The drink is not offered again (vanilla `took irish drink`), so no second clover. **This was false from 0.9.1 until 0.83.3** -- six of the seven replies reaching `200 drink` carried the gate and the one on `200 irish` did not, so *"That accent is odd"* re-opened it every conversation. 0.9.1 is recorded as entirely unplayed, so the row was never run rather than wrongly passed. **Take the drink, then try all four ways back to it**
- [ ] `ID1` (qa.md:1900) step: **The reported row.** Port District tavern, Brendan. Take the drink, then re-open the conversation and take *"That accent is odd - where are you from?"* | say: *"I'll take that drink now, if you're still buying."* | expect: **The reply is not there.** That was the tap: six of the seven replies reaching `200 drink` checked the `took irish drink` flag and this one did not
- [ ] `ID2` (qa.md:1901) step: From the same greeting, work through **every** way back to the drink: *"Who are you?"* (`200 name`), *"Why did you say you will fight the English?"* (`200 english`), the singer's return nodes, and `1500 other questions for irish` | say: - | expect: None of them offers it either. Seven paths, seven gates
- [ ] `ID3` (qa.md:1902) step: **Before** taking the drink, check the same seven paths | say: - | expect: Each one **does** offer it. The gate is "not yet taken", so a first-time player loses nothing
- [ ] `ID4` (qa.md:1903) [eyes + save] step: **Luck 3 or less.** Take the drink, get Sullivan's Clover, then try to reach it again by any route | say: - | expect: **One clover only.** `200 low luck` and its `lass` twin are reached from `200 drink` and nothing else, so this loop closed with the drink -- it was farmable the same way
- [ ] `ID5` (qa.md:1904) step: Regression: the drinking song and the insult route | say: *"You're Irish? I don't drink with Irish."* | expect: Unchanged. Only one reply gained a requirement; the song relay, the insult node and the goodbye are untouched

**Port District, Gate District**

- [ ] `NR12` (qa.md:3758) where: **The timing gate.** On a fresh character, try to reach any of the above **before** Montserrat | steps: - | pass: The drunkard's ask is absent, Quinn's reply is absent, the witch's reply is absent. Nothing in the chain is reachable early

**Port District; Slave Pits**

- [ ] `AQ1` (qa.md:1755) step: Fight the Thug archers in the Port District, or the Bow thugs in the Slave Pits | say: - | expect: They open fire **before** you are on them. Their radius went 550 to 850 against a standoff of 350, so they no longer acquire you and then walk 200 units closer before shooting

**Quinn**

- [ ] `WS6` (qa.md:1939) [eyes + save] step: Hand Quinn five stingers | say: *"I have five wasp stingers for you."* | expect: He accepts and the quest advances. Four is refused -- the tree checks the item five times and removes it five times
- [ ] `WS7` (qa.md:1940) [eyes + save] step: **The sibling, for comparison.** Bring Quinn three wolf pelts | say: *"I brought you three wolf pelts, as you asked."* | expect: Accepted. All ten wolf cans drop a pelt, so three pelts is three kills; this row exists to keep the two quests' difficulty in view of each other

**Quinn and Weng Choi shops**

- [ ] `WC20` (qa.md:2544) step: **Charges can be bought.** Visit Quinn and Weng Choi, trade, leave, wait for a restock, return | say: Look for **Wand Charge** in their stock | expect: It turns up about one restock in thirty-one. Four shop slots carry it: Quinn's non-Inquisitor and Wielder stores, Weng Choi's ordinary and special inventories -- *Price is now 50 each (0.83.4).*

**Quinn; the Montaillou witch**

- [ ] `NR14` (qa.md:3760) where: **Nothing shipped disturbed.** Run Quinn's own `Troll Hide` and `Wasp Stingers` fetches and his shop tiers; run the witch's Nostradamus, caverns and Cathar branches | steps: - | pass: All unchanged. Three heavily-used trees were edited and none of their existing content may shift

**RED FILE bonus level**

- [ ] `BS4a` (qa.md:5473) [eyes + save] step: **The RED FILE preorder bonus level**, entered from the Gate District, on a save that has never been in it | say: - | expect: The densest test in the game: **90** spawns carry the new races (Pale x33, 4 Sword x23, 3 Mace x12, plus Tough). Crowds this size are where the behind-attack geometry should happen on its own. Its 100 bow thieves must **never** produce a backstab line

**Relican (Enchanter route)**

- [ ] `SB5` (qa.md:2174) [eyes + save] step: **Regression.** The Enchanter route: ally him, take the ring, then offer him the shell | say: - | expect: `75 Fixt Sceptre`. The shell is removed, the spirited sceptre arrives, and the journal advances to deliver it to Relican

**Slave Pits**

- [ ] `TG1` (qa.md:5345) step: Fight an `Assasin Master` | say: - | expect: Roughly one attack in four spawns a visible effect on him, pauses about a second, then lands an extra hit
- [ ] `TG2` (qa.md:5346) step: Watch for the pause | say: - | expect: **The point of the item.** If the warning does not read as a warning, it failed even if the damage lands
- [ ] `TG3` (qa.md:5347) step: Compare Super against base | say: - | expect: Same shape, bigger extra hit: 12-22 against 6-12
- [ ] `TG4` (qa.md:5348) step: Judge whether it makes the fight more readable or just longer | say: - | expect: The row that decides whether this stays
- [ ] `BS10` (qa.md:5480) step: `1 Barcelona/Slave Pits` at low level | say: - | expect: Survivable. If a level-2 character is being killed by 25 percent backstabs here, drop the base tier to 0.15 before anything else
- [ ] `SP4` (qa.md:7704) where: **The regression.** Slave Pits, wound the slavers | steps: - | pass: No caltrops from any `Thug`. They are not guild thieves, and 0.97.0 briefly gave them the drop

**Slave Pits / Javier**

- [ ] `HH59` (qa.md:6176) where: Finish the slavers, by force and by talk, and be knighted by Javier | steps: - | pass: The Templar theme starts under *"I am proud to bestow upon you the title of Knight"* on every route, and the game's music returns normally afterwards -- *Music: listen only.*

**Slave Pits exterior yard**

- [ ] `SP5` (qa.md:7706) [eyes + save] where: Leave the pits, come back through the exterior | steps: Walk to the yard | pass: Five captives and the buyer stand there, idle, and none of them fights
- [ ] `SP6` (qa.md:7707) where: Same, goblins | steps: Look at them | pass: They animate as goblins, not frozen or in a T-pose
- [ ] `SP7` (qa.md:7708) [save] where: Don Alfonso | steps: **Free** | pass: His thanks, 300 gold, +50 karma, he disappears. **Karma must not also fall by 100**: this row proves the `Gone` guard
- [ ] `SP8` (qa.md:7709) [save] where: Reload, Don Alfonso | steps: **Sell** | pass: His line, 750 gold, -75 karma, he disappears
- [ ] `SP9` (qa.md:7710) [save] where: Reload, Don Alfonso | steps: **Kill** | pass: He dies at once and karma falls by 100, once
- [ ] `SP10` (qa.md:7711) [eyes + save] where: Reload, a Sylvant | steps: Attack with a weapon rather than the reply | pass: If the game lets you, the kill costs 125 karma. Note if it will not let you target them
- [ ] `SP11` (qa.md:7712) [eyes + save] where: After any choice | steps: Leave and come back twice | pass: Nobody who was freed, sold or killed returns, and nobody is doubled. This row proves `Placed`

**Temple District**

- [ ] `SR18` (qa.md:841) where: Temple District | steps: Enter the district at all | pass: Loads normally. Two entities were added to a map with 1028
- [ ] `SR19` (qa.md:842) steps: Machiavelli's door, and the **unnamed door at (1034,499)** the first attempt used | pass: Machiavelli's still opens into the House of Ilk map. The other is inert and unnamed again, exactly as vanilla ships it
- [ ] `SR20` (qa.md:843) steps: The Cathedral, Shylocke, the Inquisition doors, the sewer entrance | pass: All still work
- [ ] `SR21` (qa.md:844) steps: The **other** Temple District robbery -- Juanita's node 124 job with her key | pass: Unaffected. It is a different house and a different quest
- [ ] `SR23` (qa.md:846) where: Temple District, the yard gate | steps: Walk up to the iron gate at (3365, 2504) | pass: It is passable. The swapped `FenceDoor2` sprite is 3x wider than the piece it replaced, so also check it sits in the fence run rather than overhanging it
- [ ] `SR24` (qa.md:847) steps: Walk from the gate to the house doorway | pass: A continuous walkable route, without going round the outside. The waypoints show a band at y 2483-2540 and nothing between 2363 and 2483, which should be the house itself
- [ ] `SR25` (qa.md:848) [eyes + save] steps: Rob the house cleanly, then walk the district | pass: **No** guards appear anywhere. There are **27** entities named `Temple Guard Reserves` and name-targeted actions broadcast, so a mistake here spawns guards across the whole district, not just at the yard. The new post is uniquely named to avoid that
- [ ] `AT1` (qa.md:2914) step: **The row that matters most.** Walk into the Temple District at all | say: - | expect: **No crash.** Torquemada's node id ends in a space and a can naming a node is matched byte-exactly; getting it wrong is a load-time crash, not a missed line **PASSED** -- *"temple district loads"*, 2026-10-16, on 0.64.0 verified deployed (`'1000 attack torquemada '` read back from data.dat with its trailing space) -- *Passed on 0.64.0; any visit re-checks it.*
- [ ] `CV9` (qa.md:3340) step: **The regression row that matters most.** Attack Cervantes yourself in the Temple District | say: - | expect: The district still reacts exactly as before -- his damaged slot relays `Damage a guard in the Temple district`. His bark bank was **wrapped beside** that action, never over it. If the guards stop caring, the wrap is wrong and this is a real bug
- [ ] `PK5` (qa.md:3652) [save] where: **Proves half two.** Kill any ordinary Inquisition member -- a generic inquisitor in the Temple District will do | steps: Check the sheet | pass: **Enemy of the Inquisition** is listed
- [ ] `PK6` (qa.md:3653) where: After `PK5`, talk to any other inquisitor | steps: - | pass: From *"Greetings, child"*, a new reply leads to the ledger-and-arithmetic line
- [ ] `MA6` (qa.md:3689) where: **The composition.** Accept at level 5+, then leave the house to trigger the ambush | steps: Look at the four attackers | pass: Four snake-women, not four identical ones: **one visibly larger** leader near the door, two of the same smaller build, and one that **attacks from range** rather than closing
- [ ] `MA7` (qa.md:3690) [eyes + save] where: During the ambush, read the name under any attacker | steps: - | pass: It is **no longer "Demokin"**. That label was the player race leaking through
- [ ] `MA9` (qa.md:3692) where: **The judgement row.** Play the ambush properly at level 5 and try to keep Machiavelli alive | steps: - | pass: He survives if you play well. He has **AC 40 / HP 35**, so he is meant to be genuinely at risk -- but if he dies even when you fight well, level 5 is too low and the gate needs raising
- [ ] `MA10` (qa.md:3693) where: Watch the ranged one specifically | steps: - | pass: It spits at range for piercing and poison damage. Judge whether it can reach Machiavelli past you from the far corner -- that is the one new threat vector this release adds
- [ ] `MA12` (qa.md:3695) where: Save Machiavelli, then talk to him | steps: - | pass: His thank-you plays, he asks you to let him go, and the Barcelona reward is paid as shipped
- [ ] `MA14` (qa.md:3697) where: **The control.** Deliberately let him die, or refuse the task entirely and continue the game | steps: - | pass: The failure and refusal paths behave exactly as they always have. Only the enemies and the gate changed
- [ ] `BU53` (qa.md:4813) step: Take it to **Shylocke** in the Temple District, from `5 Questions` | say: *"I hold the deed to a silver mine…"* | expect: `700 the deed` -- *"You are selling me a hole in the ground full of creatures, and the law of Spain agrees the hole is yours to sell. Twelve hundred, and I will never visit it."*
- [ ] `BU54` (qa.md:4814) [eyes + save] step: Accept at the opening price | say: *"Done."* | expect: **1200 gold**, the deed leaves your inventory
- [ ] `BU55` (qa.md:4815) [eyes + save] step: With **Barter 40**, haggle | say: *"It pays whether you go or not. Eighteen hundred."* | expect: **1800**
- [ ] `BU56` (qa.md:4816) [eyes + save] step: With **Barter 70** | say: *"…you know what the smiths pay for what comes out of it."* | expect: **2500**, which is vanilla's own ceiling for a dialogue payout
- [ ] `BU57` (qa.md:4817) step: Sell it, then try to sell it again | say: - | expect: **Not offered.** The deed is removed on all three price routes, so there is no selling it twice
- [ ] `TD1` (qa.md:5932) step: **A save that has never entered the Temple District.** Enter it from the Gate District | say: - | expect: A named guard stands a few steps inside the gate; talking to him gives *"Greetings stranger. I hope your day in the Temple District is a pleasant one."* Leave the map and come back: *"Hello again citizen."*
- [ ] `TD2` (qa.md:5933) step: TD1, ask who is allowed inside | say: *"Who is allowed inside these walls?"* | expect: The restriction speech, then *"What do you mean by tainted citizens?"* gives the pointed-teeth-and-cat-eyes explanation
- [ ] `TD3` (qa.md:5934) step: TD1 as a Feralkin, Sylvant or Demokin | say: *"You are looking at a tainted citizen standing on holy ground."* | expect: `30 tainted`: he does not challenge or attack; he asks that an Inquisitor not hear of it. A human never sees the reply
- [ ] `TD4` (qa.md:5935) step: TD1, then cast a spell or strike a guard in the district | say: - | expect: Pablo reacts exactly as the other Temple Guards do (spellcast detected, the damaged-guard relay); he must not be the only guard who ignores it
- [ ] `TD5` (qa.md:5936) step: TD1, walk past him repeatedly and leave the district and return | say: - | expect: He never blocks passage, never demands a donation, and the outer gate guard's scene is unchanged
- [ ] `TD6` (qa.md:5941) step: Temple District, Lord Javier, before beginning the initiate quest | say: His initiate replies | expect: The gate that reads "initiate quest NOT begun" now resolves; check the pre-quest and post-quest branches differ

**Temple District (Cervantes)**

- [ ] `TD19` (qa.md:1243) where: Cervantes, Temple District | steps: Talk to him, walk away, talk again | pass: The **second** conversation opens `3 Return Dialogue` -- *"It was just here! Perhaps you saw it this time?"* -- with its four replies

**Temple District (Lord Javier)**

- [ ] `LJ2` (qa.md:3056) step: Same run, watch the gear icon | say: - | expect: It clears. If it is still spinning after the fade, the relay did not fire
- [ ] `LJ3` (qa.md:3057) step: **Regression, the main path.** Take *"I am ready to depart for Montserrat."* straight away | say: - | expect: Unchanged, exactly as it always worked
- [ ] `LJ4` (qa.md:3058) step: **Regression, the vanilla detours.** Ask about the Crown of Thorns and about the relics, then depart | say: - | expect: Both still loop back to the directions node and the scene still ends
- [ ] `LJ5` (qa.md:3059) step: Check the Lance text itself | say: - | expect: Unchanged. Only where the reply goes changed, and no line in the tree was rewritten
- [ ] `LJ6` (qa.md:3060) step: Afterwards, talk to Javier again in the Temple District | say: - | expect: Normal return dialogue. The quest is live and nothing about the knighting or the faction paths moved

**Temple District (Raphael)**

- [ ] `AT5` (qa.md:2918) step: Attack Raphael in the Temple District | say: - | expect: *"To the hellfire with you, heathen!"*

**Temple District (any inquisitor)**

- [ ] `FJ6` (qa.md:3553) where: **The reaction.** Carry the Journal and talk to any ordinary inquisitor | steps: Read the replies | pass: A new reply offers to tell him you are carrying an account of what his order did to a feralkin. Taking it gets his answer about the wretch having written it *alive*
- [ ] `FJ7` (qa.md:3554) [save] where: After `FJ6`, check your inventory | steps: - | pass: **You still have the book.** He demands it and nothing takes it -- that is deliberate. If the Journal is gone, something is wrong
- [ ] `FJ9` (qa.md:3556) where: Without the Journal, talk to an inquisitor | steps: - | pass: The new reply is **absent**. It is gated on actually carrying the book. The 0.47.0 *"Enemy of the Inquisition"* reply, if you have earned that title, is unaffected and still works
- [ ] `FJ10` (qa.md:3557) where: Judge the **scene**, which no check settles | steps: Do `FJ6` as a feralkin character, if you can | pass: Does his answer land? He is being shown an account of his own order's cruelty and refuses the accusation rather than denying the facts. If it reads as toothless, the node is worth rewriting

**Temple District (walled yard)**

- [ ] `SR1` (qa.md:811) where: Temple District, the walled yard | steps: Walk through the iron gate at the far end of the district and into the arched doorway of the house inside | pass: You load into a room. **A crash, a hang or a black screen here is the whole test failing**
- [ ] `SR6` (qa.md:816) steps: Walk into the doorway again | pass: You go back in. It is not a one-shot
- [ ] `SR27` (qa.md:888) steps: Take it with **PE 4 or lower and Find Traps under 35** | pass: Step outside and a guard is there: *"You came out of a house that is not yours, carrying something that is not yours, and you did not even have the sense to do it quietly."*
- [ ] `SR28` (qa.md:890) steps: Same, but check the timing | pass: He appears at the doorway you came out of, not somewhere across the yard, and the conversation opens by itself
- [ ] `SR29` (qa.md:891) where: The guard | steps: *"You will not take me anywhere."* | pass: He turns hostile and fights. Killing him leaves you free, and you keep the cache

**Temple District / 08 Final Encounter**

- [ ] `DN11` (qa.md:4913) [save] step: **Galileo** in the Temple District, and again in `08 Final Encounter` | say: - | expect: **"Galileo"** both times. He shared Leonardo's race in Barcelona and the endgame pair race at the end, so he was reading *River Dryad* and then *Leo* -- *0.60.3 found the log prints the can's User Assigned Name, not the race name this release edited. Expected names here came from race names, but 0.60.3 found the log prints the can's User Assigned Name (a hat goblin logs Goblin Striker). A different name is not a failure on its own; check it against the can.*

**Temple District yard / Inquisition Chambers2**

- [ ] `SR30` (qa.md:892) steps: *"I will come quietly."* | pass: Screen fades, controls lock, and you wake in the Inquisition prison with Sanchez talking at you

**Temple District, Machiavelli's house**

- [ ] `MA1` (qa.md:3684) where: Temple District, Machiavelli's door. Talk to him on a **new game**, below level 5 | steps: Pick any of mercenary / soldier / general, reach his task offer | pass: He describes his dangerous opponents as shipped. The conversation works exactly as before
- [ ] `MA2` (qa.md:3685) where: **Half one of the gate.** Same conversation, still **under level 5** | steps: Read every reply on the task offer | pass: *"I'm interested. You can count on me for support."* is **absent**, and a new reply *"I could not protect you as I am. Not yet."* is present. Choosing it gives his refusal line about buying company in the grave. **Not a pass on its own -- see MA3**
- [ ] `MA3` (qa.md:3686) where: **Half two, and the one that matters.** Reach **level 5**, return and talk to him again | steps: Use his return greeting, then ask about work | pass: *"I'm interested..."* is now **present** with its quest icon, and the *"I could not protect you"* reply is **gone**. If the offer is still missing at level 5, the level check is not resolving and the release must be pulled
- [ ] `MA4` (qa.md:3687) [save] where: After `MA3`, accept the task | steps: - | pass: The quest `Task for Machiavelli` activates in your log exactly as it always did
- [ ] `MA5` (qa.md:3688) where: **The lockout check.** Before reaching 5, exhaust his conversation -- refuse, leave, come back, refuse again | steps: - | pass: He never runs out of replies, the goodbye option is always there, and returning later still leads back to the offer. The quest must never become permanently unavailable

**Temple District, Shylocke**

- [ ] `LU12` (qa.md:3862) where: **Shylocke**, Temple District. Reach his *favors you* return greeting | steps: - | pass: Audible -- 91 KB. Unrelated to Lucius; same filename-drift cause

**Temple District; Montaillou**

- [ ] `HH52` (qa.md:6169) [eyes + save] where: After either deal | steps: Temple District, then Montaillou | pass: Neutral everywhere

**Temple Ilk Store Room**

- [ ] `SR2` (qa.md:812) where: Inside | steps: Look around | pass: A furnished Barcelona interior, walls and floor drawn normally, no missing geometry or holes
- [ ] `SR3` (qa.md:813) steps: Walk to each corner, and around the table and shelves | pass: Pathing works and the character routes around furniture. Getting stuck, walking through a prop, or refusing to move is a **navmesh mismatch** -- report it
- [ ] `SR4` (qa.md:814) steps: Open the map / minimap | pass: The automap draws. A blank or garbage automap is a `.frm16` problem, not a quest problem
- [ ] `SR12` (qa.md:827) [eyes + save] where: The store room | steps: Look at the floor **just south of the bookshelf** | pass: A glint at (568,509). Click it: **250 coin**, **50 XP**, and the journal advances to *"Tell Juanita about Temple District success"*
- [ ] `SR12b` (qa.md:828) steps: Check it does not fight the exit | pass: It sits 138 units clear of the exit area. It previously sat at (486,681), inside that area, so clicking it competed with leaving the room -- found in play
- [ ] `SR13` (qa.md:829) steps: Do SR12 on **any** build, however low PE and Find Traps | pass: It is there and it is clickable. Finding the cache is not skill-gated at all; skill only decides whether the guard is waiting outside (SR26/SR27)
- [ ] `SR13b` (qa.md:830) [eyes + save] steps: Enter the room with **no quest at all**, any skill | pass: **There is no secret in the room.** The cache is `Active=0` until the spawn point sees the quest state. A passer-by finds the bookshelf potion and has no reason to think anything of the place
- [ ] `SR14` (qa.md:831) steps: The bookshelf, on any character | pass: Gives a random potion, exactly as it does in `Port House Near Warehouse`. It is byte-identical to vanilla and carries no quest wiring
- [ ] `SR26` (qa.md:887) where: The store room | steps: Take the cache with **PE 5+ or Find Traps 35+** | pass: You leave unchallenged. No guard, no dialogue. This is a separate, scripted check from the one that reveals the cache -- finding it is the engine's job, being *seen* is this one
- [ ] `SR27b` (qa.md:889) steps: Rob the house **before** Juanita ever mentions it, then take the job and go back | pass: The cache is there when you return. It was never present to be consumed early -- this was a genuine soft-lock until the cache was gated on the quest

**Temple Ilk Store Room / Temple District yard**

- [ ] `SR5` (qa.md:815) steps: Leave by the exit at the edge of the room | pass: You land back inside the yard, on walkable ground, near the doorway you came in by -- not outside the fence

**Thieves Congregation / sewers**

- [ ] `CT9` (qa.md:4320) step: **The balance row.** A crowded fight: the Thieves Congregation, or a sewer room with five thieves | say: - | expect: Five patches at most, one each. Judge whether the floor becomes unmanageable. The dials are radius 55 and the damage, not the number of layers

**Torquemada's chambers**

- [ ] `HH1` (qa.md:6118) where: His chambers, **before** Montserrat. Admit to the taint and reply *"You are the one who will burn"* | steps: Listen | pass: The full 14 seconds, **voiced**, then jail. **You must not see "Perhaps some time in a cell"**
- [ ] `HH2` (qa.md:6119) where: Same | steps: Hit him instead of talking | pass: As before: the cell line, then jail. This is the regression on vanilla's behaviour
- [ ] `HH3` (qa.md:6120) where: Same | steps: Cast a spell near him as a magic user | pass: *"Magic use has been detected!"* and jail, unchanged
- [ ] `HH4` (qa.md:6121) where: **Before** Montserrat | steps: Look at his replies | pass: *"I have come to end you"* is **absent** at every greeting
- [ ] `HH5` (qa.md:6122) where: **After** Montserrat, any faction | steps: Talk to him at each greeting you can reach | pass: The reply is present, with a fight icon
- [ ] `HH6` (qa.md:6123) [eyes + save] where: Same | steps: Take it | pass: The speech, then a fight. **He attacks you**, two guards arrive, and *"Arrogant fool! Guards! Restrain this heretic!"* plays. You must **never** be jailed. This is the row that proves the release
- [ ] `HH7` (qa.md:6124) where: Same | steps: Hit him instead | pass: The same fight with no speech
- [ ] `HH8` (qa.md:6125) where: Same, as a mage | steps: Damage him with a spell | pass: It lands. In vanilla `Spell Immunity` would have blocked it
- [ ] `HH9` (qa.md:6126) where: Hurt the pit guards first, then start the fight | steps: Let the guards reach you | pass: Still no jail. The chase poly fires on enemies and the fight has to disarm it
- [ ] `HH10` (qa.md:6127) [eyes + save] where: Leave mid-fight and return | steps: - | pass: **Reversed in 0.96.0.** He and his guards are still hostile, and so is everyone in `HH46`. There must be no duplicate guards -- *Pass text already reflects the 0.96.0 reversal.*
- [ ] `HH11` (qa.md:6128) [save] where: **Kill him as an Inquisitor** | steps: Check perks and journal | pass: **Dark Inquisitor** and **Enemy of the Inquisition**. `Create a Rod` and `Slay the Goblin Khan` fail if open
- [ ] `HH12` (qa.md:6129) [save] where: **Kill him as anyone else** | steps: Check perks | pass: **Breaker of the Hammer** and **Enemy of the Inquisition**, and not Dark Inquisitor
- [ ] `HH13` (qa.md:6130) [eyes + save] where: Leave and come back | steps: - | pass: He stays dead, and the Old Man cutscene does not play over the empty room
- [ ] `HH16` (qa.md:6133) where: **Judgement.** Fight him at the level you reach him | steps: Is 260 HP / AC 225 right? Does he feel like the head of the Inquisition, or a tall guard? | pass: The stats are a starting number, and he carries no unique reward. Say what it wants -- *Judgement row.*

**Trapped Ether Plane**

- [ ] `EB2` (qa.md:3924) [eyes + save] where: **Kill him.** Fight the Enchanter to death as in vanilla | steps: - | pass: He drops `Kublai Khans Sword` and gold, exactly as before. **Nothing in this release may change this route**
- [ ] `EB3` (qa.md:3925) where: **Talk him to death.** The `63/65 Self Destruct` route | steps: - | pass: Unchanged from vanilla; he destroys himself and the crystal powers
- [ ] `EB4` (qa.md:3926) [eyes + save] where: **Spare him.** Take `50 Escape` -> `55` -> `57` -> `59 Winner` without insulting him | steps: - | pass: He spares you, then **`61 Fixt Bound Token`** fires and you receive the **Amulet of the Trapped Spirit**
- [ ] `EB5` (qa.md:3927) where: After EB4, leave the plane by powering the crystal from the spirits | steps: - | pass: You get out **with the Enchanter still alive**. This is the shipped route; confirm 0.39.0 did not break it
- [ ] `EB6` (qa.md:3928) where: After EB4, re-enter the plane and talk to him | steps: - | pass: He is non-hostile and opens at `05 Return Dialogue 1`
- [ ] `EB10` (qa.md:3932) [eyes + save] where: **The pact.** On Relican's path, with the Enchanter spared, talk to him | steps: - | pass: A `Quest Icon` reply offers the hidden city of wielders -> `70 Fixt Pact 1` -> `71 Fixt Pact 2`. You receive the **Ring of the Trapped Spirit**
- [ ] `EB11` (qa.md:3933) where: Try EB10 **without** having joined Relican | steps: - | pass: The pact reply is **absent**. It is gated on the Dark Wielder initiation having been activated
- [ ] `EB13` (qa.md:3935) where: Try EB12 **without** the shell in inventory | steps: - | pass: The reply is absent. It is gated on holding the shell *and* being at the bind step
- [ ] `EB17` (qa.md:3939) [eyes + save] where: **The bluff route completes the pair.** Resolve him by the `40 Barter` -> `43` -> `45 Barter 3` bluff instead of `59 Winner`, then take the pact | steps: - | pass: You receive **both** items, not just the ring. `Trigger Only Once=1` must yield **exactly one** amulet -- if two arrive, the guard failed

**Trapped Ether Plane (Enchanter)**

- [ ] `CP1` (qa.md:1355) where: Trapped Ether Plane, the Enchanter, `50 Escape` | steps: *"The crystal you fashioned. It only needs enough energy..."* -> the continue replies at 55 and 57 | pass: `59 Winner`; he stands down and *"I am still watching you"* on a click; the undead stay hostile; the lie route and `53 Whoops` unchanged

**Weng Choi or the Herbalist**

- [ ] `WV1` (qa.md:1887) step: Buy a Wand Charge from Weng Choi or the Herbalist | say: - | expect: **50 gold each**, not 10. At 10 a charge undercut every comparable potion; a Wand of Revelation cast did an 80-gold potion's job for 10

**Weng Choi's shop**

- [ ] `WV5` (qa.md:1891) step: **The open question.** Enter Weng Choi's shop, leave, wait past his 900-second restock, and return -- repeatedly. Watch the Wand Charge **and the arrow** stacks on his shelf | say: - | expect: **If his stacks grow each restock, the reported pile of 20 was merchant-side merging, not our stack size** -- and arrows would grow too, since they stack the same way at `Current Count=50`. If neither grows, the 20 came from somewhere else and this row is how we find out -- *Open question; observation only*

**Weng Choi; also Weird woman (Hamlet Burned), Witch Interior, Rogue Inquisitor (Plains)**

- [ ] `SD13` (qa.md:1709) step: Open **Weng Choi's** shop, the **Weird woman** in Hamlet Burned or the Witch Interior, or the **Rogue Inquisitor** on the Plains, and restock a few times | say: - | expect: Healing scrolls turn up. They stock the scroll pool, where Healing is now 22.1% of rolls. Before this the pool's most frequent entry was a Very Rare ward, so scrolls effectively never appeared

**Wilderness wolves, then Gate District (Quinn)**

- [ ] `Q3` (qa.md:1006) [eyes + save] steps: Same **with** the Trapper perk | pass: The quality pelts are accepted too. **This is the case that was broken**: a Trapper gets `Wolf Pelt Perk Quality` and the turn-in only took the plain pelt, so the perk locked you out of the errand
- [ ] `Q3b` (qa.md:1007) steps: Mix them -- some plain, some quality | pass: Any three count, in any combination

**a magic vendor (Weng Choi)**

- [ ] `SD3` (qa.md:1699) step: Check its price and its drop grade in a shop | say: - | expect: **50 gold**, and it now appears in scroll loot at all. It was graded `1 Common` and absent from every generator, so that grade had never been exercised

**anywhere in the act**

- [ ] `AT8` (qa.md:2921) step: **Regression.** Talk to all five normally, before attacking anything | say: - | expect: Their conversations are unchanged. Only the combat slot was touched
- [ ] `PK11` (qa.md:3658) [save] where: Kill a Knight of Saladin, or **Jafar** | steps: Check the sheet | pass: The Saladin title is listed. **This one was dead in vanilla too** -- its shipped grant sits on an inactive part that nothing activates
- [ ] `PK12` (qa.md:3659) where: After `PK11`, talk to a Knight of Saladin, ideally one who greets you with *"Word of your deeds have come before you, brother"* | steps: - | pass: The *"do not call me brother where the others can hear you"* reply is offered
- [ ] `PK15` (qa.md:3662) [eyes + save] where: **The control.** Play Barcelona normally, killing none of these factions | steps: - | pass: No faction title appears, none of the new replies is offered, and every one of these NPCs behaves exactly as before
- [ ] `LD16` (qa.md:3903) where: Judge the **writing**, which no check can verify | steps: - | pass: Does Relican's refusal to have him killed read as his own judgement rather than an engine limit? Does DaVinci's warning land as concern rather than a lecture? This is the only row that can fail on craft
- [ ] `WD8d` (qa.md:4039) [eyes + save] step: **The row that proves the gate is real.** Find any magic equipment in act 1 and check its rarity in the item description | say: - | expect: Never above Uncommon. If a Very Rare or Unique turns up early, the mojo list is not being consulted and the gating has failed
- [ ] `WD10` (qa.md:4042) step: Fight in act 1 and 2 and watch drops | say: - | expect: Changed only as much as those acts draw from `1 MASTER ALL Items in the game`. Most early maps use their own tables, so the shift should be smaller there
- [ ] `FN10` (qa.md:5237) [save] step: `python tools/savecheck.py grep "Fernand Is Waiting" --save latest` | say: - | expect: Absent. 0.25.4's scripting variable is deleted and nothing depends on it. **PASSED** -- absent in every save checked
- [ ] `FN11` (qa.md:5238) [save] step: **Save immediately after recruiting him, before releasing.** `python tools/savecheck.py grep "Original AIInteractionSpecifier" --save latest` | say: - | expect: **The decisive check, and it needs no release at all.** It must be present, and the specifier parked inside it must open `103 fernand waiting`. That is the engine's own restore slot -- Cervantes' holds `3 Return after release as a companion`. **PASSED** 10/01/26 -- parked and opening `103 fernand waiting`
- [ ] `FN12` (qa.md:5239) [save] step: In the same save, count his active specifiers | say: - | expect: **Exactly one**, the generic `Generic Companion Dialog` at `X Radius=30`. Two means the join race is back: the engine appended the overlay instead of swapping his out, nothing was parked, and release will have nothing to restore. **PASSED** 10/01/26 -- exactly one, the generic at `X Radius=30`
- [ ] `TH5` (qa.md:5263) [save] step: Take the hide to Quinn | say: - | expect: He takes it, removes it from the pack, and goes to `850 troll hide turned in`
- [ ] `BK1` (qa.md:5283) step: Fight thieves | say: - | expect: Floating text **over the thief's head**, not in the combat log
- [ ] `BK2` (qa.md:5284) step: Fight a thief **boss** and a thief **archer** in the same run | say: - | expect: Different registers. The boss gives orders -- *"Hold him! He is worth more breathing!"*; the archer talks range -- *"Keep your distance from him!"*
- [ ] `BK3` (qa.md:5285) step: Fight the same thief for a long stretch | say: - | expect: **It varies.** One creature should not repeat one line. This is the fault the first build had
- [ ] `BA22` (qa.md:5866) [eyes + save] step: **A save that has never entered the Gate District.** In peacetime Barcelona, kill one unarmed citizen | say: - | expect: **Slayer of Innocents** appears among your titles. Vanilla never granted this perk anywhere
- [ ] `BA25` (qa.md:5869) [eyes + save] step: Kill a vendor instead | say: - | expect: **Merchant Slayer**, as in vanilla. The two vendor cans are deliberately not wired to the new title
- [ ] `HH48` (qa.md:6165) [eyes + save] where: **The regression.** Never fight him | steps: Play Barcelona normally | pass: Nobody is hostile, jail still works, and every district's arrival still does what it did. The relay is on all 74 spawn points
- [ ] `BF8` (qa.md:7484) **NEW** where: Slave Pits, then any act 8 map | steps: Bring an Assassin Master below half health | pass: No whistle line in the Slave Pits; in act 8, sometimes the line and two dogs | new: True -- *added after the 1.0 classification*

## Sewers (171)


**01 Sewer Main Entrance**

- [ ] `AM6` (qa.md:3528) [eyes + save] where: The Sewers, `01 Sewer Main Entrance` | steps: Trigger the generator that used to give magic arrows | pass: It now gives **either** magic arrows or magic bolts. It is the one place that always gave enchanted ammunition and should still do so
- [ ] `BS1` (qa.md:5469) step: Walk into `Sewers/01 Sewer Main Entrance` and just **look** at a thief before fighting | say: - | expect: He appears normally, walks at normal speed, is visible and targetable. **If thieves are invisible, creeping, or missing, stop and revert** -- that means `Sneak Enabled` reached the engine's sneak state after all -- *Most important row: stop and revert if thieves are invisible or creeping.*
- [ ] `BS2` (qa.md:5470) [eyes + save] step: Fight a `Sewer Theif4 Sword` head-on, facing him | say: - | expect: No backstab line in the log. The facing condition needs at least 90 degrees of difference
- [ ] `BS3` (qa.md:5471) [save] step: Engage one thief, let a **second** close on you from behind, then **save** | say: - | expect: `python tools/savecheck.py events latest --backstab` prints a line with the **thief** as attacker: *"... sneaks up on ... and hits for ... (25 percent backstab bonus)"*. This is the whole point of the release. The log is a rolling 300 events, so save soon after the fight

**02 Thieves Congregation**

- [ ] `BS4` (qa.md:5472) [save] step: Same in `02 Thieves Congregation`, where 51 thieves spawn | say: - | expect: Same, and more often -- crowds make flanking happen by itself

**04 Hall of Beggars**

- [ ] `BP15` (qa.md:3426) step: Tell Enrique in the Hall of Beggars | say: - | expect: `713 the contract nobody paid` -- *"I am not going to ask you which."* He accuses you of nothing, and nothing is recorded from him

**05 Troll Pit**

- [ ] `BP1` (qa.md:3412) step: Make peace with the trolls by any route, then strike one | say: - | expect: **The chief comes and speaks.** Nothing happening is the exact failure this release exists to fix
- [ ] `BP2` (qa.md:3413) step: `BP1` having also stood the rite over the old chief (`The Chief Before` complete) | say: - | expect: `160 the peace broken rite` -- *"You counted our chief, and the number was true."* (reworded 0.99.24) The deepest of the three, and it should beat the other two
- [ ] `BP3` (qa.md:3414) step: `BP1` having carried the ore terms and taken the first ore, **without** the rite | say: - | expect: `161 the peace broken ore` -- *"The same man each time. So we know the face."*
- [ ] `BP4` (qa.md:3415) step: `BP1` with neither -- only the case argued to Enrique | say: - | expect: `162 the peace broken word` -- *"Nobody sends you now. You came for free."* (reworded 0.99.24)
- [ ] `BP5` (qa.md:3416) step: In any of `BP2`-`BP4`, look for a way to talk it back | say: - | expect: There is none. One reply, `<There is nothing you can say to this.>`, and **no Speech check anywhere in the scene**
- [ ] `BP6` (qa.md:3417) step: Watch the pit for the few seconds after he finishes | say: - | expect: The trolls near you come. The far side of the pit does not, until you go to it
- [ ] `BP7` (qa.md:3418) step: Count what engages at once | say: - | expect: A handful, exactly as `LT11` still requires. **If the whole pit converges the restore has been pushed instead of restored** -- that would mean a `CGoToCombatAction` is in the relay, and none should be
- [ ] `BP8` (qa.md:3419) step: Strike a second and a third troll | say: - | expect: No second speech. The relay is `Trigger Only Once=1`
- [ ] `BP9` (qa.md:3420) step: Let the fight run well past half a minute | say: - | expect: **Nobody goes idle again.** The `Troll Peace Keeper` is stopped before anything else happens; a troll that stops fighting after about twenty-four seconds means its two-second tick is still running
- [ ] `BP10` (qa.md:3421) [save] step: Open the quest log | say: - | expect: *The Peace You Brokered* is there, and it says nobody above was paying for this one
- [ ] `BP14` (qa.md:3425) step: Break the peace, survive, then walk onto the old chief's body field | say: - | expect: **Known overlap:** the desecration scene plays as well, because that relay is not gated on the peace. Recorded rather than patched blind -- report what it looks like
- [ ] `LT1` (qa.md:5171) step: Fight the drones | say: - | expect: Hover text over their heads, roughly one attack in four, broken and terse -- *"You no belong!"*, *"Hot now, yes?"* -- and sometimes a wordless line like *"<It grunts, and keeps coming.>"* -- *0.52.0 halved the swing bark rate to about 1 in 8.*
- [ ] `LT2` (qa.md:5172) step: Fight the chief | say: - | expect: A different register, measured and counting: *"I will count you with the others."*, *"Hold him. He is one and we are many."* **No drone should ever speak a chief line, or the reverse**
- [ ] `LT3` (qa.md:5173) step: Watch the ground when a troll connects | say: - | expect: The **Troll Stomp** effect plays. The radius-120 area pulse was always there; this is the first time it is visible
- [ ] `LT4` (qa.md:5174) step: Take a hit from the chief and count the damage lines | say: - | expect: Fire damage, one or two pulses of 6-16. That is the stomp, not a separate attack
- [ ] `LT5` (qa.md:5175) step: Wound a troll, then break off and watch it | say: - | expect: It **closes its own wounds** -- 0.6 HP/sec for a drone, 1.0 for the chief, against your own ~0.37. Visible over several seconds, not instant
- [ ] `LT6` (qa.md:5176) step: Fight the chief to the end with a **piercing** weapon | say: - | expect: Hard. Troll races resist piercing at 50 percent, and the simulation puts this near a coin flip
- [ ] `LT7` (qa.md:5177) step: Fight him again with **cold** | say: - | expect: Markedly easier: `Cold Damage Resistance=-15` is their one weakness and it already shipped in vanilla
- [ ] `LT8` (qa.md:5178) step: Hit a lone drone away from the others | say: - | expect: **The chief comes.** One ally, not the pit. Fires once per drone
- [ ] `LT9` (qa.md:5179) step: Hit a second drone | say: - | expect: The chief does not come twice. `COnlyOnceAction` is per troll, and he only has to arrive once
- [ ] `LT11` (qa.md:5181) step: Count the trolls that engage after an alarm | say: - | expect: A handful, never the whole level. The pit holds 80-94 trolls with a 4000 leash -- a group-wide call was built, measured, and deliberately cut back. **0.53.0 holds to this**: breaking the peace restores hostility rather than pushing a charge, so engagement is still bounded by the 550 acquisition range and not by the 4000 leash
- [ ] `LT12` (qa.md:5182) [save] step: Kill the chief | say: - | expect: The *Lava Troll Hide* still arrives in your pack (`TH1`). None of this touched the drop
- [ ] `TH1` (qa.md:5259) [eyes + save] step: Fresh Troll Pit. Kill the troll chief (the big one, any difficulty) | say: - | expect: *Lava Troll Hide* arrives **in inventory** with an on-screen notification. Not on the floor
- [ ] `TH2` (qa.md:5260) [save] step: Check the quest log | say: - | expect: `Troll Hide for Quinn` can now be completed. Killing him still completes `Destroy the Lava Troll Menace` as before
- [ ] `TH3` (qa.md:5261) step: Listen as he dies | say: - | expect: The sewer ambience still switches from monsters to quiet. The vanilla bookkeeping is untouched -- the give was appended, not substituted
- [ ] `TH4` (qa.md:5262) [save] step: Kill the ordinary trolls, tough and super included | say: - | expect: **No** hide from any of them. Only the chief carries one, deliberately
- [ ] `TH6` (qa.md:5264) [save] step: Peace route instead: ask the chief for a hide (`133 the hide`, or `30 troll trade`) | say: - | expect: He hands one over as before. Unchanged by this fix
- [ ] `TH7` (qa.md:5265) [save] step: Peace route, then desecrate the field and kill the angry chief | say: - | expect: A hide, exactly one. His generator got the same give, so both chiefs behave alike
- [ ] `TH8` (qa.md:5266) [save] step: Already hold a hide, then kill the chief | say: - | expect: A second one. Harmless, and the same as vanilla's behaviour for a Titan heart
- [ ] `BA26c` (qa.md:5859) [eyes + save] step: Attack **Tomas** in the troll pit | say: - | expect: He screams and flees; the title is granted

**Hall of Beggars**

- [ ] `W1` (qa.md:985) where: Sewers, Hall of Beggars, near Enrique Garcia | steps: Enter the map on a fresh character | pass: A wererat stands apart from the swarm and **does not attack**
- [ ] `W2` (qa.md:986) steps: Talk to him | pass: *"Since you are a friend of beasts, I'll give you some advice. Never trust a thief and beware of the lava trolls."*
- [ ] `W3` (qa.md:987) steps: Ask where the thieves are | pass: The eastern corridors, and a warning about traps
- [ ] `W4` (qa.md:988) steps: Ask where the lava trolls are | pass: The lower levels, and advice to avoid them
- [ ] `W5` (qa.md:989) steps: Leave and return | pass: He is still there and still talks
- [ ] `W6` (qa.md:990) steps: Attack him | pass: He fights back like any wererat. Nothing else in the map changes

**Hall of Beggars (Enrique)**

- [ ] `SF3` (qa.md:704) where: Hall of Beggars, Enrique | steps: Open the conversation, either greeting | pass: The reply is on **both** openings, not buried in a topic
- [ ] `SF4` (qa.md:705) steps: Deliver it | pass: Node 701 -- he gets faster and less comfortable
- [ ] `SF5` (qa.md:706) steps: **Speech 50+** | pass: *"You are paying to create the problem you are paying to solve"*
- [ ] `SF6` (qa.md:707) steps: **Barter 45+** | pass: The ledger argument. Both absent below the thresholds
- [ ] `SF7` (qa.md:708) steps: With **The Red Ore Trade** complete | pass: A third door, no skill needed -- the trade is worth more than the trolls are dead. **PASSED**, once the gate was made `completed OR current(final)`
- [ ] `SF8` (qa.md:709) steps: Without it | pass: That third reply is absent
- [ ] `SF9` (qa.md:710) [eyes + save] steps: Any of the three | pass: Contract withdrawn. `Destroy the Lava Trolls` shows **failed** if it was active, untouched if not
- [ ] `SF10` (qa.md:711) steps: Say nothing (node 703) | pass: He keeps the offer open. Nothing is lost
- [ ] `SF12` (qa.md:713) where: Hall of Beggars | steps: On `141 Lava Trolls 2`, decline | pass: **New in Fixt**: *"No. I will not hunt them for you."* Node 704 keeps a way back to the contract
- [ ] `SF13` (qa.md:714) [eyes + save] steps: Take the contract, kill the trolls anyway | pass: Vanilla's route is entirely unchanged
- [ ] `VR9` (qa.md:744) where: Enrique, node 701 | gate: `Templar IS` | pass: *"I am being lectured about mercy toward monsters. By a Templar."* And: you are the first one who asked them first
- [ ] `VR10` (qa.md:745) gate: `Inquisitor IS` | pass: He checks the chair for a trap. *"I am extremely listening."*
- [ ] `VR11` (qa.md:746) gate: `CH lessthan 6` | pass: The blunt version lands *better* -- he was braced for cleverness and got a fact
- [ ] `VR12` (qa.md:747) gate: Any of VR9-VR11 | pass: Returns to node 701. Speech / Barter / ore-trade routes all still reachable
- [ ] `MS24` (qa.md:1315) [eyes + save] where: Enrique, after the contract is withdrawn | steps: Either greeting | pass: *"You said there was one thing more you needed, before the trolls came between us."* -> his confession -> the cure quest, exactly as the kill route gives it. Absent once the cure quest has ever been given

**Sewer Main Entrance / Thieves' Congregation (stash chest)**

- [ ] `MS27` (qa.md:1318) [eyes + save] where: Thieves' stash chest (Main Entrance top-left, or Congregation SA1), Sneak below 25/30 | steps: Open it | pass: Loot drops, then *"Oi! Hands off the guild's take!"* over a thief, then the guild turns; the line is in the log
- [ ] `MS28` (qa.md:1319) [eyes + save] where: Same chest, Sneak at or above the threshold | steps: Open it | pass: Loot drops and *"<Nobody is looking your way...>"* over the chest; nobody turns
- [ ] `MS29` (qa.md:1320) [eyes + save] where: Same chest, Sneak below the threshold, every `Sewer Thief` on the map dead | steps: Open it | pass: Loot drops, no bark, nobody turns (Juanita and the dogs stay as they were)

**Sewers (Warning Troll)**

- [ ] `Q10` (qa.md:1014) [eyes + save] steps: **Or**: on the hide errand, settle the wererats first (cure them, or destroy the Beggars either way), then talk to the Warning Troll and go on to the chief | pass: The Warning Troll sends you to the chief and gives nothing. The chief offers *"The herbalist in the city needs the hide of a lava troll. I am asking you for one."* -> `134 the hide owed`; **Lava Troll Hide** in inventory. The pit does not turn hostile
- [ ] `Q11` (qa.md:1015) steps: Same errand, wererats unresolved, peace made through the Tomas parley (B12) | pass: At the chief, *"I am asking you for one"* is absent. Killing a Boss (Q9) is the only hide until Speak for the Trolls is done

**Sewers entrance (Warning Troll)**

- [ ] `B12` (qa.md:392) where: Sewers entrance, **on** the Tomas quest | steps: Talk to the Warning Troll | pass: *"A boy came down here from the city and did not come back up. Small, human. Have your people seen him?"* on **both** `01 Greeting` and `20 no trust` -- *Reply text has since been reworded (now asks about a boy); match by node.*
- [ ] `B13` (qa.md:393) steps: Not on the quest, or debt already settled | pass: Both are absent
- [ ] `B14` (qa.md:394) [eyes + save] steps: Take the parley | pass: He points you deep, past the water. Peace comes on. `make troll mad` is switched off, so he does not re-aggro as you walk away
- [ ] `B15` (qa.md:395) steps: Walk to the chief and negotiate | pass: B1-B11 all reachable now
- [ ] `B16` (qa.md:396) steps: Open with *"I come in peace, Eduardo said..."* | pass: `20 no trust` is no longer a fight-or-leave dead end -- parley and the wererat route are both there

**Sewers stash; an ogre map with the charm**

- [ ] `XS13` (qa.md:7626) where: Sewers stash at low Sneak; break an ogre charm with ogres in view | steps: - | pass: *"Oi! Hands off..."* appears over the stash. The charm line comes from one ogre, which may be off screen, so note whether it reads as silent -- *Two unrelated balloons, in different acts.*

**Skulker**

- [ ] `VJ2` (qa.md:1738) [eyes + save] step: The same with **Strength 8 or more** | say: then *"Nobody in the sewers would miss a skulker. Pay more, or join the muck."* | expect: Node `65`: *"&lt;He does not reach for his knife, and takes a moment to decide that.&gt;"* and **50 more**, for 450. He pays the 400 first, so watch the counter move twice
- [ ] `VJ3` (qa.md:1739) step: **Negative.** VJ2, then leave and talk to him again | say: - | expect: The hand-over reply is **gone** and so is the threat. If either is still offered, the quest can be farmed and the release must be held
- [ ] `VJ5` (qa.md:1741) [eyes + save] step: The same with **Barter 40 or more** | say: then *"The door man saw nobody. That is worth more than this."* | expect: Node `64`: *"&lt;He counts it out twice, and does not look happy about the second time.&gt;"* and **200 more**, for 700
- [ ] `VJ6` (qa.md:1742) [save] step: **Negative, and the row the whole feature turns on.** Walk VJ1 and VJ4 on the same character in two saves and compare the totals | say: - | expect: **400 against 500.** If both pay 400 the manner flag is never written; if both pay 500 it is written on the hostile route too. Either way every other row above still passes, which is why this comparison is the test -- *The row the feature turns on*
- [ ] `VJ7` (qa.md:1743) step: **Negative.** Kill the door man, then hand the box over on a character with **Barter 40+** | say: - | expect: No haggle reply. The premium is for discretion; with a body on the floor he is not in a haggling mood, and the Barter push lives only on node `63`

**Skulker / thieves' vault**

- [ ] `VJ1` (qa.md:1737) [eyes + save] step: Take the job, kill the door man, take the box, hand it over with **Strength under 8** | say: *"I have your strongbox."* | expect: Node `62`, **400 gold**, 600 xp, and then **no further reply but the exit**. The threat must not be offered
- [ ] `VJ4` (qa.md:1740) [eyes + save] step: Talk the door man aside (Thief Friend or Speech 40), bribe him the hundred, **or** slip past on Sneak 35. Take the box, hand it over with **Barter under 40** | say: *"I have your strongbox."* | expect: Node `63`: *"&lt;He weighs the box, then adds a second handful.&gt; Door man saw nobody."* and **500 gold**. All three quiet routes must read the same

**Thieves' Congregation (Juanita)**

- [ ] `SR7` (qa.md:822) [eyes + save] where: Juanita, after handing over the Port District dues | steps: Take the reward | pass: She still gives the **Bracers of Stealthy Cunning** and the **Thief Friend** perk, and prints "You have become a friend of the thieves." The rewards come *before* the new job and cannot be missed
- [ ] `SR8` (qa.md:823) steps: Continue | pass: She offers the final job: *"Now, for the final task. In the Temple District there is a prime location"*
- [ ] `SR9` (qa.md:824) steps: Choose *"Another time. I have business elsewhere."* | pass: Goes straight to the seduction, exactly as it did before this change. **This is the regression case** -- declining must lose nothing
- [ ] `SR10` (qa.md:825) steps: Choose *"Consider it done. Where am I going?"* | pass: She names a walled yard with an iron gate at the far end of the district, says the gate stands open, mentions a guard, and warns that what she wants will not be sitting out on a table
- [ ] `SR16` (qa.md:834) [eyes + save] return after sr12: Take it | a new reply: *"the house by the flags is lighter than it was. this was in it."*: Quest completes, **500 XP** (the same as her other jobs), and the conversation moves to the seduction
- [ ] `SR17` (qa.md:835) [eyes + save] return after sr12: Talk to her again | a new reply: *"the house by the flags is lighter than it was. this was in it."*: The turn-in reply is gone. No double completion, no double XP
- [ ] `SR33` (qa.md:895) where: Juanita, after being jailed | steps: Hand in the job | pass: She is disgusted -- *"you sat in Sanchez's prison with my name in your mouth and my errand in your pocket"* -- and demands **300**
- [ ] `SR34` (qa.md:896) [save] steps: Pay the 300 | pass: You stay a member. The debt does not come up again
- [ ] `SR35` (qa.md:897) [eyes + save] steps: Say you do not have it, leave, come back | pass: The debt is still there as a reply on her hub. It does not quietly vanish
- [ ] `SR36` (qa.md:898) steps: With the debt unpaid or paid, try for the seduction | pass: **She refuses either way.** Being jailed on her errand ends that possibility permanently -- the fee buys membership, not forgiveness
- [ ] `SR37` (qa.md:899) where: Juanita, after fighting the guard off | steps: Hand in the job | pass: She takes you to bed as normal, but first: *"a dead guard at a rich man's gate is a thing people ask questions about. Next time you go quiet or you do not go."*
- [ ] `SR38` (qa.md:900) where: Juanita, clean job | steps: Hand in the job | pass: Neither speech appears. Straight to the seduction, exactly as before this branch existed
- [ ] `SR39` (qa.md:929) where: Anywhere | steps: Get jailed for something **unrelated** -- provoke Eduardo, the Church, Inquisition Foyer1, the Knights Templar or the Crossroads -- then go and see Juanita | pass: **She does not care at all.** No disgust, no fee, seduction still available
- [ ] `SR40` (qa.md:930) [eyes + save] where: Juanita, after the seduction | steps: Sleep with her on **CH 9 or better** | pass: An on-screen line: *"You wake refreshed, and alone. Juanita has gone about her business."* Without it she simply vanishes and nothing explains it -- found in play
- [ ] `SR41` (qa.md:931) [eyes + save] steps: Sleep with her on **CH under 9** | pass: *"You wake refreshed, and alone. Your purse feels lighter than it did."* **She robs you**, scaled to what you carry -- up to 500 gold
- [ ] `SR42` (qa.md:932) [save] steps: Count your gold before and after SR41 | pass: The loss matches one of vanilla's brackets: 500 / 400 / 300 / 200 / 100 / 50 / 25, or nothing under 25

**Thieves' Congregation (Juanita) / Port District**

- [ ] `SR22` (qa.md:845) where: Juanita | steps: The henchman shakedown: refuse to pay the 150, meet the thug in the Port District, pay him, return | pass: Node 230 still opens and still leads to the seduction

**Troll Pit**

- [ ] `B1` (qa.md:363) where: Troll Pit, **on** the Tomas quest | steps: Talk to the alpha | pass: A new reply: *"I am looking for a human child. Small, and not from down here."*, leading to `96 the boy` -- *Reply text has since been reworded ("I am looking for a human child"); match by node.*
- [ ] `B2` (qa.md:364) steps: Not on the quest | pass: That reply is **absent**
- [ ] `B3` (qa.md:365) steps: Ask his price | pass: Two hundred gold -- *"Not for him. For the times we did not catch him."* (reworded 0.99.24)
- [ ] `B4` (qa.md:366) [eyes + save] steps: Pay it (needs 200) | pass: 200 taken, the pit stands down, XP
- [ ] `B5` (qa.md:367) [eyes + save] steps: **Barter 40+**, with 100 gold | pass: 100 taken instead. The reply is absent below Barter 40 or under 100 gold
- [ ] `B6` (qa.md:368) steps: **Speech 45+** | pass: He concedes for nothing -- *"A child. Yes. Sent by men who are not"*
- [ ] `B7` (qa.md:369) steps: Refuse and threaten him | pass: Combat, and the peace switches **off**
- [ ] `B8` (qa.md:370) where: After settling any way | steps: Walk the pit and find Tomas | pass: No fighting needed. He leaves under his own power, as vanilla
- [ ] `B9` (qa.md:371) steps: Tell Tomas you did **not** kill the trolls | pass: *"That's too bad. I was looking forward to getting revenge."* Vanilla's own line, and the sting the peaceful route earns
- [ ] `B10` (qa.md:372) steps: Talk to the alpha again | pass: The offer is gone -- it is gated on the debt being unsettled
- [ ] `B11` (qa.md:373) [save] steps: Check gold after B4/B5 | pass: Taken exactly once. Reloading and re-settling must not charge twice
- [ ] `O1` (qa.md:430) where: Troll Pit, peace **not** made | steps: Talk to the chief | pass: The ore reply is **absent** -- it is gated on the peace being live
- [ ] `O3` (qa.md:432) steps: Hear him out | pass: Node 100, then his four terms: dig and stack, one man in daylight, paid in **iron not coin**, the same face each time
- [ ] `O4` (qa.md:433) [save] steps: Accept | pass: Quest **The Red Ore Trade** appears at state 1
- [ ] `O5` (qa.md:434) [eyes + save] steps: Talk to the chief again | pass: The offer is **gone**. If it reappears the marker gate failed and the quest can be walked backwards
- [ ] `O12` (qa.md:441) [save] steps: Walk to the red ore chest and take what drops | pass: One **Red Ore** by the chest, with the ore drop sound; it goes into inventory and the trolls do not move. Clicking the chest again drops no second ore -- *The ore now comes from the pit chest (TP1, line 1326).*
- [ ] `O13` (qa.md:442) [save] steps: Talk to him again | pass: Nothing repeats. No second ore, no second grant
- [ ] `O14` (qa.md:443) [save] steps: Check Davinci's quest | pass: The ore behaves exactly as looted ore does -- this adds an item, it does not touch `3KL9W1JQ`
- [ ] `CB2` (qa.md:600) steps: Peace **not** made | pass: That reply is absent
- [ ] `CB3` (qa.md:601) [eyes + save] steps: Hear him out | pass: Node 111: a chief is counted by one who was not there. Quest **The Chief Before** at state 1
- [ ] `CB4` (qa.md:602) [eyes + save] steps: Talk to him again | pass: The offer is gone -- marker-gated, cannot run backwards
- [ ] `T1` (qa.md:963) where: Troll Pit, wererats **not** settled | steps: Walk in | pass: Vanilla: the Warning Troll confronts you, the pit is hostile
- [ ] `T2` (qa.md:964) steps: Take a Fight-icon reply | pass: Combat, exactly as vanilla
- [ ] `T3` (qa.md:965) [eyes + save] where: Troll Pit, wererats **settled** | steps: Talk to the Warning Troll, take *"The wererats are finished. The beggars' guild is done."* | pass: `30 troll trade`: *"You go to chief. My people not touch you."* **No hide** is given, and the pit stands down
- [ ] `T4` (qa.md:966) steps: Walk the **whole** pit, southern path included | pass: Trolls spawning ahead of you settle within a second or two. None of them attacks
- [ ] `T5` (qa.md:967) steps: Click an ordinary troll | pass: It **grumbles** -- one of three lines. It does not attack, and it is not inert
- [ ] `T6` (qa.md:968) steps: Click the **alpha** (taller, different model) | pass: A conversation, not a grumble
- [ ] `T8` (qa.md:970) [eyes + save] steps: After breaking it, walk on | pass: Newly spawned trolls stay hostile -- the keeper is off
- [ ] `T9` (qa.md:971) steps: Look for the dead boss corpse | pass: Still lying there, untouched by any of this
- [ ] `TP1` (qa.md:1342) [eyes + save] where: Troll Pit, at peace, the Red Ore Trade carried to the chief | steps: *"I will see he keeps to it. <Go and take it.>"* | pass: The chest across the pit opens with the ore sound; one Red Ore on it; the trolls do not move
- [ ] `TP2` (qa.md:1343) [eyes + save] where: Troll Pit, at peace, chief alive, ore not yet paid | steps: Open the ore chest, then open it again | pass: First open: the chest stays shut and *"Not yours. You pay first."* shows over the chief. Second: the chief, where he stands, speaks `93 theft` (*"That is ours. I told you."*); its reply turns every troll hostile and fails The Chief Before if active. The chief never vanishes
- [ ] `TP3` (qa.md:1344) [eyes + save] where: Troll Pit, fought in, no peace | steps: Open the ore chest | pass: Plain: animation, one ore, no reaction

**Troll Pit (Warning Troll)**

- [ ] `AU1` (qa.md:522) where: Warning Troll, `20 no trust` | steps: Character who has done **nothing** about the wererats | pass: The *"wererats are finished"* reply is **absent**. Before this it was ungated -- see below
- [ ] `AU2` (qa.md:523) steps: Wererats resolved by any of the three routes, **not** on Quinn's hide errand | pass: *"The wererats are finished. The beggars' guild is done."* appears, exactly as on `01 Greeting`, and reaches `30 troll trade`; no hide is given

**Troll Pit (chief)**

- [ ] `AU3` (qa.md:524) where: Troll chief, ore offer | steps: Never took Eduardo's or DaVinci's Red Ore quest | pass: *"Is there anything your people need from the city?"* -- the player claims nothing. The **chief** names the ore and names Eduardo
- [ ] `AU4` (qa.md:525) steps: Then hear the terms | pass: *"The smith sends one man"* now has an antecedent
- [ ] `AU5` (qa.md:526) steps: Rite offer | pass: *"There is a dead troll out on the rock bigger than any I have seen standing. Who was he?"* is an observation, and `110 the field of them` answers it: *"You saw. Good."*
- [ ] `AU6` (qa.md:527) steps: Speak-for-us offer, **never having met Enrique** | pass: The player asks who sent the bodies; the chief answers *"Enrique Garcia. The beggars' man."* (reworded 0.99.24) That is also how the player learns where to go
- [ ] `TR1` (qa.md:568) where: Troll chief, first conversation | steps: Peace just made, nothing done | pass: **Exactly one** errand offered -- the ore trade. Plus the Tomas reply if you are on that quest, the flavor replies, and the goodbye
- [ ] `TR2` (qa.md:569) steps: Take the ore trade, return before finishing | pass: No new offers. The ore offer itself is gone
- [ ] `TR3` (qa.md:570) steps: Finish the ore trade | pass: The rite appears. Speak-for-us does **not**
- [ ] `TR4` (qa.md:571) steps: Finish the rite | pass: Speak-for-us appears
- [ ] `TR5` (qa.md:572) steps: Finish all three | pass: No offers left. Only flavor and the goodbye
- [ ] `TR6` (qa.md:573) steps: Reach peace via the **wererat** route, never taking the Tomas quest | pass: The ore trade is still offered -- tier 1 keys on peace, not on Tomas
- [ ] `CB9` (qa.md:607) [eyes + save] where: Back at the chief | steps: Tell him | pass: Node 112 -- the trolls move east *en masse*. **1509 XP**, quest state 3
- [ ] `CB10` (qa.md:608) [eyes + save] steps: Talk again | pass: Nothing repeats
- [ ] `CB11` (qa.md:619) where: Troll chief | steps: Turn in the rite | pass: The screen fades down and comes back by itself
- [ ] `SF2` (qa.md:703) [eyes + save] steps: Hear him out | pass: He gives you the exact words. Quest **Speak for the Trolls** at state 1
- [ ] `SF11` (qa.md:712) [eyes + save] steps: Back at the chief | pass: Node 132 -- he sits down. **1509 XP**, quest state 3
- [ ] `VR6` (qa.md:741) where: Troll chief, node 95 | gate: `ST 8+` | pass: He looks away first, and makes it a courtesy. *"Big is common down here"*
- [ ] `VR7` (qa.md:742) gate: Feralkin or Sylvant | pass: He sees it. They have a word for you up there and it is the same word the trolls get
- [ ] `VR8` (qa.md:743) gate: Human / Demokin, ST 7 or less | pass: Both absent
- [ ] `MS23` (qa.md:1314) [eyes + save] where: Troll chief, after *Speak for the Trolls* completes, Quinn's hide errand open, no hide held | steps: Talk to him | pass: *"The herbalist in the city needs the hide of a lava troll..."* -> he gives one from his dead. Absent with a hide in hand or the errand turned in

**Troll Pit (corpse field)**

- [ ] `CB5` (qa.md:603) where: Troll Pit, far east end | steps: Walk to (4736, 3014) | pass: The old chief's body. **It can be clicked and it talks** -- *0.99.1 corrected the corpse positions, so the coordinates may have moved.*
- [ ] `CB6` (qa.md:604) steps: Read node 120 | pass: It names what is lying around him, and does not arrange them
- [ ] `CB7` (qa.md:605) steps: **Not** on the quest | pass: Node 120 still opens; the rite reply is absent, the look-and-leave reply is not
- [ ] `CB8` (qa.md:606) [eyes + save] steps: Stand the rite | pass: Node 121. Quest to state 2
- [ ] `CB12` (qa.md:620) [eyes + save] where: The field | steps: Walk back in | pass: **The five troll bodies are gone.** The eight raiders are still lying there
- [ ] `CB13` (qa.md:621) steps: Read what fires now | pass: Node 125, not 120 -- it describes the drag marks and what was left. Node 120 must **not** fire, it describes a body that no longer exists
- [ ] `CB14` (qa.md:622) steps: Before the rite | pass: Node 120 still fires normally
- [ ] `CB15` (qa.md:640) where: The field | steps: Cast **Absorb Spirit** on the old chief | pass: You are healed and the body is consumed -- vanilla behaviour, unchanged
- [ ] `CB16` (qa.md:641) [eyes + save] steps: Immediately after | pass: **The chief speaks** -- node 127 -- and then peace ends and Lava Troll, Troll Chief and the gatekeeper all turn hostile
- [ ] `CB16b` (qa.md:642) steps: **Without ever being given the errand** | pass: Same reaction -- he still arrives, they still turn. But the line is node **128**, not 127
- [ ] `CB16c` (qa.md:643) steps: With the errand given | pass: Node **127** -- the only case where "I asked you because you owed him nothing" is a sentence he can say
- [ ] `CB16d` (qa.md:644) steps: Having fought your way east through a hostile pit | pass: Node 128 still reads correctly. It says nothing about alliance or permission
- [ ] `CB17` (qa.md:645) [save] steps: Check the journal | pass: **The Chief Before** is failed. No-op if it was never taken
- [ ] `CB18` (qa.md:646) steps: Walk back into the field | pass: Node **126**, not 120 -- a shape in the dust, and the eight raiders left. Node 120 must not fire
- [ ] `CB19` (qa.md:647) steps: Do it having never taken the rite | pass: Same reaction. Peace still ends; the errand is simply never offered
- [ ] `VR1` (qa.md:736) where: The corpse field, node 120 | gate: `PE 7+` | pass: The four trolls are in a line, all facing his way -- they were still coming when it ended. A bow with no arrow nocked. The dogs are the only ones who ran
- [ ] `VR2` (qa.md:737) gate: `IN 6+` | pass: Wererats *and* thieves in one party -- two ends of a war that has run for years. Somebody bought both halves for the same night and told neither
- [ ] `VR3` (qa.md:738) gate: `IN below 4` | pass: *"<Count them.>"* -> `124 a lot of them`: *"Thirteen. The big one fell too. Whatever came, it was worse than him."* Short and flat, not comic
- [ ] `VR4` (qa.md:739) gate: PE 6 or less / IN 4-5 | pass: VR1 and VR2 absent. The plain description is all you get
- [ ] `VR5` (qa.md:740) gate: After any of VR1-VR3 | pass: Returns to node 120. The rite is still available

**thieves' vault**

- [ ] `VJ8` (qa.md:1744) [eyes + save] step: Rob the vault **without ever taking the job**, then ask Skulker about the door | say: - | expect: Unchanged and impossible as before: the strongbox part is `Active=0` until he sets the quest, so there is nothing to take. This row exists because it was asked and answered, not because anything changed
- [ ] `VJ9` (qa.md:1745) [save] step: Click the strongbox in the vault room | say: - | expect: The log says **You have the thieves' strongbox. It is too big for your pack, so you carry it under one arm.** emphasized, and the journal updates. The box is a map entity with no item file at all, so before this the only feedback was the chest vanishing with a trap-disarm sound. The line prints **before** `Taken Hidden Treasure`, which deletes the interaction's own host

**anywhere in the act**

- [ ] `BS5` (qa.md:5475) [save] step: Note the bonus percentage in the log across tiers | say: - | expect: 25 for base, 35 for Tough, 50 for Super
- [ ] `BS6` (qa.md:5476) [save] step: Fight a `Sewer Theif3 Bow` or `Theif4 Bow` | say: - | expect: **Never** a backstab line. Archers were deliberately left out
- [ ] `BS7` (qa.md:5477) step: Judge whether the sewers are harder in an interesting way or simply harder | say: - | expect: **The row that decides whether the release stays.** Remember AC and HP also rose with the repoint -- *Judgement row: decides whether the release stays.*
- [ ] `BS9` (qa.md:5479) [eyes + save] step: Kill a thief and check its XP and drops | say: - | expect: Unchanged. The repoint touched `Race=` only; XP lives on the can

## Wilderness (394)


**Abandoned Cave**

- [ ] `TK12` (qa.md:1964) [eyes + save] step: Abandoned Cave, after Bernat packs up and leaves | say: - | expect: **His campfire is out.** The bales and crate go with it. Before this it burned on in an empty camp
- [ ] `RN20` (qa.md:6002) step: Fresh Abandoned Cave, walk west to the camp | say: Talk to Bernat | expect: *"Hold! Hold, Guilhem, it is on two legs."* (0.99.53); who/news/shop all answer; Guilhem and Peire have their own barks; no wolves spawn on top of the camp; a second visit opens `3 return dialogue`
- [ ] `RN21` (qa.md:6003) [eyes + save] step: RN20 carrying a potion | say: *"Your man is hurt. He can have one of my potions."* | expect: Rewritten 0.99.53, see BC2: one potion is taken, Peire's bark changes to *"The arm holds. My thanks."*, no XP; the reply gone afterwards
- [ ] `RN22` (qa.md:6004) step: RN20 before beating Aka Manah | say: - | expect: The "road south is open" reply is absent
- [ ] `RN23` (qa.md:6005) [eyes + save] step: RN20 after the charm breaks | say: *"The road south is open."* | expect: 400 gold, the Tome of Geomancy, 600 XP; Bernat, Guilhem and Peire and the camp props are gone; the cold-camp hover plays where they were
- [ ] `RN24` (qa.md:6006) step: Fresh Abandoned Cave, the camp | say: Walk to the bodies north-west of the fire; ask Bernat *"There are bodies in here."* | expect: The hover once; his answer on every greeting; the fire is lit and his opening line matches it

**Barcelona Coast**

- [ ] `CE12` (qa.md:2597) step: Kill Cervantes for Don Quixote instead | say: - | expect: The shade thanks you: *"Thank you for helping me destroy that madman!"* 39 KB of recorded audio that has never played
- [ ] `CV11` (qa.md:3342) step: **`Barcelona Coast`, not yet visited on that save**: walk up to Cervantes several times | say: - | expect: He now cycles **three** lines -- his greeting, *"We must not waste any time. La bestia is lurking nearby."*, and *"Have caution, squire, la bestia is everywhere."* Two of the three are what vanilla cycled

**Bounty Hunter Camp**

- [ ] `AU1` (qa.md:2468) [eyes + save] step: Reach the Bounty Hunter Camp in the Wilderness and walk into the trigger | say: - | expect: Three amulets at once: Icy Fury, Acid Touch and Lava Burn

**Crossroads**

- [ ] `F5` (qa.md:238) [eyes + save] where: Crossroads | do: Kill Esteban, return to the patrol leader | expect: He pays, the quest completes, his own quests fail. A corpse still *exists*, so the check had to ask whether he was *alive*
- [ ] `E1` (qa.md:340) where: Crossroads | steps: Kill El Bandito Rie **before** taking any Esteban quest, then talk to him and ask about thieves | pass: The reply *"I've already taken care of those thieves"* is offered
- [ ] `E2` (qa.md:341) steps: Take it | pass: He verifies, screen fades, and he returns with *"**Really? Most excellent.** Here is your reward"* -- **not** *"Good work!"*
- [ ] `E3` (qa.md:342) [save] steps: Check money and log | pass: 150 gold and the XP from the verify step, `Find the Crossroads Bandit` completed. Unchanged from before this fix -- the payout was never the broken part
- [ ] `E4` (qa.md:343) [eyes + save] steps: If the wasps are also dead, take *"I have also slain the wasps"* | pass: Wasp quest completes, 100 gold, **and he now answers** with `103 wasps killed` -- *"Muy excelente!"* Before, the conversation ended silently
- [ ] `E5` (qa.md:344) steps: Take *"I should be on my way"*, or press Escape | pass: `10 Goodbye`. This reply did not exist on the node before; its default used to push you on to `35 dangers 2`
- [ ] `E6` (qa.md:345) where: Crossroads, the **assigned** route | steps: Take the thief quest from Esteban normally, then complete it | pass: Still reaches `113 Thief success` and *"Good work!"* -- 113 is reached from six other places and must be untouched
- [ ] `X1` (qa.md:1177) where: Crossroads | steps: Ask Esteban about the dangers -- but **do not accept his goblin quest** -- then walk to the patrol | pass: The goblins **do not attack**. They patrol and can be approached
- [ ] `X1b` (qa.md:1178) steps: Talk to the Patrol Leader | pass: A conversation opens. **In vanilla and in the first 0.1.1 build the only interaction was an attack**; his `GetCloseThenTriggerAndFight` specifier was shadowing the conversation
- [ ] `X1c` (qa.md:1179) steps: Now accept Esteban's goblin quest | pass: The patrol turns hostile -- vanilla's `goblin confrontation` relay. **This is the choice, not a bug**: you agreed to clear them out
- [ ] `X1d` (qa.md:1180) steps: Mouse over any goblin in the patrol before anything turns hostile | pass: A **speech** cursor, not a sword. Clicking gets a line of banter
- [ ] `X2` (qa.md:1181) steps: Attack one anyway | pass: The full vanilla fight starts -- Patrol Leader, Scout **and** the corner goblins all turn. If any stands inert, `goblins attack` did not re-arm it
- [ ] `X3` (qa.md:1182) where: Goblin Patrol Leader | steps: Talk to him with **no** Horde rank | pass: The purge line, a `Speech 40` route, a fight and a walk-away. **No contract offered**
- [ ] `X4` (qa.md:1183) steps: Talk carrying **rank 1 only**, before ever meeting the Khan | pass: He recognises you but offers **no contract** -- he sends you to the Khan first
- [ ] `X4b` (qa.md:1184) steps: Meet the Khan, come back still at rank 1 | pass: *"You are still only a chum."* He tells you to do the shaman's work. Still no contract
- [ ] `X4c` (qa.md:1185) steps: Come back at **rank 2** (after Rakeb's eyes quest) | pass: Now the contract is offered. With IN 7+ you can also work out why he needs a *human* hand
- [ ] `X5` (qa.md:1186) steps: With IN 7+ | pass: The "you need a human hand" reply is visible and leads to the same offer
- [ ] `X6` (qa.md:1187) [eyes + save] steps: Accept the contract | pass: Quest appears; karma drops 50. **Esteban is unaffected** -- he was not there and cannot know
- [ ] `X7` (qa.md:1188) where: Guard Esteban | steps: Talk to him after accepting | pass: He behaves **exactly as before**. Still offers his quests, still takes turn-ins
- [ ] `X8` (qa.md:1189) steps: **With the contract accepted**, attack him | pass: A real fight starts. **You are not sent to prison.** In vanilla any player damage triggers `Esteban Sends you to jail`. He is 200 HP / 200 AC / melee 90 and **spell-immune** -- roughly Goblin Khan tier, weapons only
- [ ] `X8a` (qa.md:1190) steps: As a caster, cast near him after accepting | pass: Also no jail -- the 400-radius spellcast ward is removed too
- [ ] `X8c` (qa.md:1191) [eyes + save] steps: Kill him | pass: His two quests fail, the Templar step fails and rewinds to `F5BCFW6V`, karma drops 75, `Esteban Dead` is set
- [ ] `X8d` (qa.md:1192) steps: **Without** the contract, attack him | pass: **Still jailed.** The wards are lifted only by taking the contract; vanilla behaviour is untouched for everyone else
- [ ] `X8e` (qa.md:1193) steps: Accept the contract, **leave the Crossroads and come back**, then attack | pass: Still no jail. Every map entry re-clones a warded Esteban from the generator, so the fix has to survive that -- it disables the reset itself
- [ ] `X8b` (qa.md:1194) steps: If you find another way to kill him without the contract | pass: Same consequences. Killing a Templar man-at-arms costs the same whoever asked
- [ ] `X9` (qa.md:1195) [eyes + save] where: Goblin Patrol Leader | steps: Return after killing Esteban | pass: He pays 450 gold, completes the quest, karma drops another 75
- [ ] `X10` (qa.md:1196) [eyes + save] steps: Talk again after payment | pass: The `50 after` line, and **no second payment**
- [ ] `WR2` (qa.md:1872) step: **Regression, the whole point of the release.** Recover the muse and **do not** cross him | say: - | expect: Unchanged from 0.60.0: arrival on the first approach, the Richard II pitch and the stay-or-go choice on the second, *"return later"* on every one after
- [ ] `WR3` (qa.md:1873) step: Having crossed him, take the hostile line and then try to talk again | say: - | expect: The same line again. It is reply-less, so the conversation ends on it each time
- [ ] `WR4` (qa.md:1874) step: **Negative.** Having crossed him, check that no reply appears offering *"But I have recovered your muse Sytheria"* | say: - | expect: **It must not.** That reply belongs to `4 Shakespeare Hates you` and leads to `200 saved muse`, which would flip him to grateful, re-complete the quest and pay experience from a `Muse Quest XP` marker that exists in Shakespeares Home and **not** in the Crossroads. `800` was chosen over `4` for exactly this
- [ ] `WR5` (qa.md:1875) [eyes + save] step: Cross him by **each** of the two routes, on separate characters | say: - | expect: Both suppress the arrival. Four separate moments raise the old `shakespeare hates you` checker across two maps and two replies, and all four now also set the variable, because no single one of them is on every route
- [ ] `WR6` (qa.md:1876) step: Having crossed him, choose *"This place is too dangerous for you. Return to Barcelona."* | say: - | expect: **Not offered** -- that reply lives on `1000 in wilderness 2`, which a hostile player never reaches. He stays on the road, refusing you, which is the intended end state
- [ ] `HR36` (qa.md:2992) [eyes + save] step: **The report.** Stand near the horse, then walk away across the camp | say: - | expect: It stays where it is. It does not trail you, and it does not trail your companion either
- [ ] `HR37` (qa.md:2993) step: Watch it for a while | say: - | expect: It still shifts about its own small area. The patrol was never the problem and is untouched
- [ ] `HR38` (qa.md:2994) step: **Regression.** Click it, ten times; then hit it | say: - | expect: Whinnies, the tenth line, and Alvaro still objects. None of that moved
- [ ] `HR39` (qa.md:2995) step: **The save-reaching half.** On a character whose horse already follows, trade with Alvaro | say: - | expect: It settles and stops following from that moment -- *Needs a save whose horse already follows; n/a on a new game.*
- [ ] `HR33` (qa.md:3001) step: **The report.** Enter the Crossroads | say: - | expect: It loads. 0.60.5 died here with a DataCrash about an unexpected `{` while parsing `CSkeletonAI`  **PASSED** -- *"works"*, 2026-10-15 -- *Passed on 0.60.6; any visit re-checks it.*
- [ ] `HR28` (qa.md:3009) step: **The report.** Provoke it however you can: hit it, let a wolf at it, fight beside it | say: - | expect: It never swings, and the wrong model never appears
- [ ] `HR32` (qa.md:3013) step: **The save-reaching half.** On a character whose horse was already standing there, trade with Alvaro, then provoke it | say: - | expect: Same: it wanders, it will not swing. The shop replies swap its behaviour for the de-fanged copy -- *Needs a pre-install save; n/a on a new game.*
- [ ] `HR23` (qa.md:3020) step: Click it a few more times | say: - | expect: The line varies. Four of them, picked at random, the way the Montaillou chickens work
- [ ] `HR24` (qa.md:3021) step: **The save-reaching half.** On a character whose horse was already standing there, trade with Alvaro, then click the horse | say: - | expect: Same: it whinnies. The shop reply hands it the interaction with `CAddAIAction`, beside the pacifier from 0.60.2 -- *Needs a pre-install save; n/a on a new game.*
- [ ] `HR27` (qa.md:3024) step: Walk away, come back, keep clicking | say: - | expect: The count carries on where it left off rather than restarting. `CSeriesAction` keeps its index per instance, and the instance is in your save
- [ ] `HR17` (qa.md:3042) step: **New character.** Reach the Crossroads and walk up to the merchant's camp | say: - | expect: The horse stands by the cart. It does **not** approach you, does not attack, and your companion ignores it **PASSED** -- *"the horse is calm now"*, 2026-10-14 -- *Passed on 0.60.2.*
- [ ] `HR18` (qa.md:3043) step: **The save-reaching half.** On a character that already met the hostile horse, trade with Alvaro once | say: - | expect: It settles from that moment: no more charging, and the companion loses interest. The pacifier rides on his shop replies because dialogue is read fresh and map entities are not **PASSED in effect.** The report did not say which half delivered it, fresh spawn or shop repair, so this row is still worth walking deliberately on a save that had the hostile horse -- *Needs a save that met the hostile horse; n/a on a new game.*
- [ ] `SW1` (qa.md:3070) step: Recover Shakespeare's muse from Shylocke, then travel to the Crossroads from Barcelona | say: - | expect: He is standing on the road a few steps in, west of where you arrive
- [ ] `SW2` (qa.md:3071) step: Talk to him | say: - | expect: *"And enter the hero, stage right!"* -- he is visiting your battle sites to research a play. **With voiceover**
- [ ] `SW3` (qa.md:3072) step: Talk again | say: - | expect: The pitch: **Richard II**, named for you, *"a tale whose ending *you* will complete"*, and two replies
- [ ] `SW4` (qa.md:3073) step: Take *"I'm pleased and flattered"* | say: - | expect: *"Oh joyous moment... You must return later and I will reveal to you the opening scene of your play!"*
- [ ] `SW5` (qa.md:3074) step: Talk to him after that | say: - | expect: *"The fruit of the tree is too young and not yet ripe for the picking."* Every time, for good -- the game contains no opening-scene node, so this is the honest end of the thread
- [ ] `SW7` (qa.md:3076) [eyes + save] step: After sending him home, leave the Crossroads and come back | say: - | expect: Still gone. The generator is switched off too, so he does not respawn
- [ ] `HR1` (qa.md:3717) where: **The row that matters.** Travel to the Crossroads in the Wilderness and look near Alvaro the merchant | steps: - | pass: A **horse** is standing there, rendered, on the ground, close to him. If it is absent, floating, or sunk into the terrain, the placement is wrong and nothing else in this section can be tested
- [ ] `HR4` (qa.md:3720) where: **The consequence.** Attack the horse once | steps: - | pass: Alvaro shouts *"Away from her! She has pulled my cart these nine years and you raise a hand to her?"* in a balloon over his head, **and then turns hostile and attacks you** -- *Attack from the attack cursor; a plain click now whinnies (0.60.4).*
- [ ] `HR5` (qa.md:3721) [eyes + save] where: After HR4, try to trade with him | steps: - | pass: You cannot. He is hostile. This is a real cost for a petty act, which is the point
- [ ] `HR6` (qa.md:3722) where: Reload and instead **rob** Alvaro (pickpocket/steal), without touching the horse | steps: - | pass: The **shipped** reaction still happens: he cries *"Thief! THIEF!"*, walks to the guard captain, and goes hostile. The new relay must not have replaced or broken that one
- [ ] `HR7` (qa.md:3723) where: Reload and attack **Alvaro** directly, leaving the horse alone | steps: - | pass: His own vanilla damaged script still fires `Merchant1 requests help`. Unchanged
- [ ] `HR8` (qa.md:3724) where: Reload and kill the horse outright | steps: - | pass: It dies, plays its death animation, and you should **hear the horse death sound** -- a 27 KB recording that has never played in this game
- [ ] `HR10` (qa.md:3726) [eyes + save] where: Leave the Crossroads and return | steps: - | pass: The horse is still there, and if you had already angered Alvaro he is still hostile. The relay is `Trigger Only Once=1`, so the shout must not repeat endlessly
- [ ] `HR12` (qa.md:3728) where: Judge the **fiction**, which no check can settle | steps: - | pass: Does a cart horse with no cart read as odd? No map in the game places a cart model, so the cart exists only in his line. If the absence is glaring, that is worth knowing -- the alternative is placing an unverified model
- [ ] `DN14` (qa.md:4916) [eyes + save] step: **Guard Esteban** at the Crossroads: hit him once, then let him live | say: - | expect: Logs as **"Guard Esteban"**. Critically, **he must still be killable** -- if he shrugs off everything, this is the row that caught it, and the fix is to re-check his race presets are 200/200 and not 1000/10000 -- *0.60.3 found the log prints the can's User Assigned Name, not the race name this release edited. Expected names here came from race names, but 0.60.3 found the log prints the can's User Assigned Name (a hat goblin logs Goblin Striker). A different name is not a failure on its own; check it against the can.*
- [ ] `DN15` (qa.md:4917) [eyes + save] step: Kill Esteban deliberately, then take the Templar initiation to Javier | say: - | expect: Exactly as before this patch: `Esteban Death Consequences` fires and Javier's alternative line is reachable. His stats did not change, only his name -- *Expected names here came from race names, but 0.60.3 found the log prints the can's User Assigned Name (a hat goblin logs Goblin Striker). A different name is not a failure on its own; check it against the can.*
- [ ] `HC1` (qa.md:5513) step: Sworn to the **Goblin Horde**, buy from Alvaro at the Crossroads | say: - | expect: `21 the horde price` and his speech about the three carts, before any shop opens
- [ ] `HC2` (qa.md:5514) step: Buy something and compare the price with a non-Horde character | say: - | expect: Visibly worse: 1.5 against 1
- [ ] `HC3` (qa.md:5515) step: Repeat at **high karma**, where he offers his special supplies | say: - | expect: Also gated. The special stock does not dodge the surcharge
- [ ] `HC4` (qa.md:5516) step: Take *"Keep them"* | say: - | expect: `10 goodbye`, no shop, no hostility. He is a trader, not a guard
- [ ] `HC5` (qa.md:5517) step: Repeat carrying **no Horde allegiance**, at both normal and high karma | say: - | expect: `Vendor 1 Inventory` and `Good Karma Store for Alvaro` exactly as in vanilla

**Crossroads (Alvaro)**

- [ ] `TS1` (qa.md:2948) step: Talk to Alvaro and take *"Can you spare some coin for a poor traveller?"* | say: - | expect: *"You have some nerve begging from me, you tainted lout! Be off with you!"*
- [ ] `TS3` (qa.md:2950) step: **The row that matters.** If the beg option is still offered, take it again and reopen the shop | say: - | expect: Prices **unchanged from TS2**. The surcharge is once per character, and the vanilla gate that would have stopped a second beg is the checker that was missing
- [ ] `TS4` (qa.md:2951) step: On a **high-karma** non-human, do TS2 against his special stock | say: - | expect: The 15% lands there too. Vanilla's relay named only the ordinary store
- [ ] `TS5` (qa.md:2952) step: On a **Horde-sworn** non-human, do TS2 | say: - | expect: The 15% lands on the Horde store as well, so his 1.5 becomes 1.65
- [ ] `TS6` (qa.md:2953) step: **New save only.** Beg once, leave the conversation, talk to him again | say: - | expect: *"What *you* want now?"* and **no beg option**. That greeting has never been reachable at the Crossroads
- [ ] `TS7` (qa.md:2954) step: **Regression, human character.** Beg | say: - | expect: *"What do you think I am running here, a charity?"* and **no price change**. The surcharge is the non-human branch only
- [ ] `TS8` (qa.md:2955) step: **Regression.** Shop as a non-human who has **not** begged | say: - | expect: Normal prices. Nothing applies until you ask him for money
- [ ] `HR21` (qa.md:3046) step: **Regression.** Buy and sell with Alvaro, including as a Goblin Horde character | say: - | expect: The shop works exactly as before, on all three of his shop replies. The pacifier was added in front of the merchant window, not in place of it

**Crossroads (Guard Esteban)**

- [ ] `F4` (qa.md:170) where: Guard Esteban, Crossroads, node `50 Monsters` | steps: Ask about monsters, then "Goodbye." | pass: Reaches `10 Goodbye` ("Be safe traveler.")

**Crossroads (cross him in Shakespeares Home)**

- [ ] `WR1` (qa.md:1871) [eyes + save] step: **The reported row.** Recover the muse, then cross him -- extort Shylocke (`270 threat`) or tell him *"Sounds like you deserve your fate"* (`400 shylocke continued`). Then go to the Crossroads | say: - | expect: He is standing on the road as before, and the **first and every** approach gives *"Thou art a villain to impugn me thus. So I bid you farewell, and pray you pester a soul more deserving of your slander!"* -- `800 shakespeare hates you`, which is recorded. No arrival scene, no play named after you

**Darkwood Cave**

- [ ] `UE1` (qa.md:3087) step: Enter Darkwood Cave from the Woodcutter Forest and walk west | say: - | expect: A few steps in, the screen takes over: your spirit appears beside you with its own summoning effect, says its line, and vanishes again
- [ ] `UE2` (qa.md:3088) step: Listen | say: - | expect: *With voiceover.* Beast and Elemental: *"I sense abominations... unliving creatures animated by dark spirits."* Demonic has its own: *"Die by their hands and you'll join them in unlife. Do *try* and avoid dying, mmm?"*
- [ ] `UE3` (qa.md:3089) step: **The row that proves the spirit branch.** Play a character of each spirit | say: - | expect: Each gets **their own** recording and their own summoning effect, Beast / Demonic / Elemental. The same three-way test the wererat cave scene uses
- [ ] `UE4` (qa.md:3090) step: Note where it fires | say: - | expect: **Before** the first undead, not on top of them, and not as the map loads. It sits 350 units past the arrival pad and 339 short of the nearest skeleton generator
- [ ] `UE5` (qa.md:3091) [eyes + save] step: **Once only.** Leave the cave and come back; find undead elsewhere | say: - | expect: It does not play again, anywhere. It is guarded by a scripting variable that is set the first time, exactly as the first-mana-pickup scene is
- [ ] `UE6` (qa.md:3092) step: Watch the end of it | say: - | expect: Controls come back, the spirit plays its Disappear and is gone. Anything left standing in the cave means the cleanup did not run
- [ ] `UE8` (qa.md:3094) step: **Regression.** Finish the darkwood errand | say: - | expect: Unchanged. Nothing else in the cave was touched: every other level part is byte-identical to vanilla

**Goblin House Interior / ShamanInterior**

- [ ] `BU50` (qa.md:4796) step: And an **outlying** village -- any `Goblin House Interior`, the vendor hut, `ShamanInterior` | say: - | expect: **Still neutral**, by design. If that reads as an oversight rather than as distance, say so: each one has its own `Make Goblins Hostile Relay` and adding them is one line each

**Goblin Vendor Interior**

- [ ] `V1` (qa.md:1205) where: Goblin Vendor Interior | steps: Character B | pass: Only the vanilla *"I would like to see what you have for sale"* is offered; store opens normally
- [ ] `V2` (qa.md:1206) steps: Character A with Horde rank | pass: Chum-price reply visible; `25 chum vendor` plays; store opens
- [ ] `V3` (qa.md:1207) steps: Character A with Barter 60+, no rank | pass: Barter reply visible; same store opens
- [ ] `V4` (qa.md:1208) steps: Compare a specific item's price between V1 and V2 | pass: **Noticeably cheaper** in the chum store

**Goblin Warrens**

- [ ] `G7b` (qa.md:199) [save] where: Any two further services, in any order | steps: The vodyanoi then the Everlasting; on another save the Everlasting then the vodyanoi | pass: Vodyanoi first: `Goblin Blooded`, then `Goblin Champion`. Everlasting first: `Goblin Champion` at once, and the vodyanoi then adds no title. Neither order goes past Champion
- [ ] `G7c` (qa.md:200) [save] where: A fourth and fifth service after reaching rank 3 | steps: Anything else pro-goblin | pass: Nothing happens. No rank, no duplicate title perk
- [ ] `F4` (qa.md:237) [eyes + save] do: Ask the girl for a pie twice; ask Rakeb for the fish job twice | expect: Neither is given twice. Both were farmable
- [ ] `R1` (qa.md:279) [eyes + save] where: Goblin Warrens, near the Khan's court | steps: Enter the map on a fresh save | pass: **Goblin Girl is present and talkable**
- [ ] `R2` (qa.md:280) steps: Talk to her the first time | pass: Node `1 First time PC enters village` plays
- [ ] `R3` (qa.md:281) steps: Talk again | pass: Node `2 PC Enters the village again...` plays
- [ ] `R4` (qa.md:282) steps: *"give me some sugar"* -> insult her complexion | pass: `7 sugar part 2` -> `90 Follow`
- [ ] `R5` (qa.md:283) steps: Rebuff her instead | pass: `80 Rebuffed`, conversation ends cleanly
- [ ] `R6` (qa.md:284) steps: After killing the woodsman, choose *"why don't you find a nice goblin man"* | pass: Node `250 Rejection` plays and **ends cleanly** (this node did not exist in vanilla)
- [ ] `R10` (qa.md:288) steps: Talk again | pass: `120 Player returns again after killing dryad...`
- [ ] `P1` (qa.md:295) [eyes + save] where: Goblin Girl, after bringing the woodsman's liver | steps: Take the plain reply | pass: Node `290 follow 3` plays; **pie appears in inventory**
- [ ] `P2` (qa.md:296) [eyes + save] steps: Check the inventory entry | pass: Named "Liver Pie", correct pie icon, description unchanged from vanilla
- [ ] `P3` (qa.md:297) steps: PE 7+ character | pass: *"a sharp green smell"* reply visible; reaches `227 momma's seasoning`
- [ ] `P4` (qa.md:298) steps: IN 7+ character | pass: The "measuring me for a pot" reply visible; reaches `227`
- [ ] `P5` (qa.md:299) [eyes + save] steps: From `227`, accept | pass: Still receive the pie, then `290 follow 3`
- [ ] `F1` (qa.md:312) where: Goblin Warrens, at any follow node (`90`, `190`, `195`, `290`) | steps: Take the accepting reply | pass: She falls in behind you and keeps up across the cave
- [ ] `F2` (qa.md:313) steps: Take the declining reply instead | pass: Conversation ends, she stays put, nothing else changes
- [ ] `F3` (qa.md:314) steps: Open the conversation and press Escape | pass: Same as F2 -- decline is the default reply, so cancelling is never the committing path
- [ ] `F4` (qa.md:315) where: Warrens main exit, **while she follows** | steps: Click the exit | pass: Node `295 goblin girl stays behind` opens instead of the map change
- [ ] `F5` (qa.md:316) steps: Take *"Not yet. There is more down here."* | pass: **You do not leave the map.** She is still following
- [ ] `F7` (qa.md:318) where: Waterfall passage exit, while she follows | steps: Same as F4-F6 | pass: Node `296 goblin girl stays behind waterfall`; different line, same behaviour
- [ ] `F8` (qa.md:319) where: Either exit, **not** following | steps: Click the exit | pass: Straight map change, no dialogue -- vanilla behaviour is untouched
- [ ] `F10` (qa.md:321) where: Warrens, kill her while she follows | steps: Then click an exit | pass: Straight map change, **no farewell from a corpse**. Her death script clears the marker, and the exit also checks `CIsAliveAction`
- [ ] `F11` (qa.md:322) where: Warrens, leave and return while she followed | steps: Talk to her | pass: She is where you left her and still greets by quest state
- [ ] `PK2` (qa.md:3649) where: After `PK1`, talk to any goblin villager | steps: - | pass: A new reply is offered: *"You know what I am. Say it."* Taking it gets the *"you are weather"* speech, and notably **the villager does not offer to eat you**, which every one of its other 17 greetings does
- [ ] `BU32` (qa.md:4674) [eyes + save] step: Take the Khan's contract | say: *"It will be done, Great Khan."* | expect: **`The Goblin of Butu's Line`** opens -- *"The Khan wants him dead and does not want to hear his name."*
- [ ] `BU35` (qa.md:4677) step: After killing him on the contract, go back to the Khan | say: *"The east rock is yours again. I will not say the name."* | expect: `382 you did not say it` -- *"Then there was never anybody there, and I never sent anybody east, and you have gone up in the world for doing nothing at all. That is how it works, morsel."*
- [ ] `BU24` (qa.md:4725) step: Talk to the Khan in the Goblin Warrens **before** reaching Montserrat | say: - | expect: **No mention of the east cave.** The reply is gated on the same quests as the takeover, so he never refers to something that has not happened
- [ ] `BU25` (qa.md:4726) step: Reach Montserrat, then talk to the Khan again | say: *"Someone is sitting in your east cave, and he is not one of yours."* | expect: `380 the east rock is taken` -- *"Butu's line were nobodies when I was young and they are nobodies with a cave. He has my east rock and my shiny and he tells my goblins that I draw maps."* **He never says Hrargrub's name**, and tells you not to bring it back
- [ ] `BU26` (qa.md:4727) step: Take the Speech reply | say: *"He says you have been drawing those maps for six winters."* | expect: `381 do not repeat that` -- *"He does not move at all, which from him is the loudest thing available."* No punishment, which is the joke
- [ ] `BU27` (qa.md:4728) step: Both of the Khan's entry nodes | say: - | expect: The reply appears from a first conversation and from `05 Return Friends of Khan` alike
- [ ] `BU28` (qa.md:4729) step: Kill the Khan, then look for the pointer | say: - | expect: Gone with him, as it should be. A player who killed Plumjum and never went east simply never hears about Hrargrub -- fair, and worth confirming it fails quietly rather than leaving an orphan reply
- [ ] `BU48` (qa.md:4794) step: Go to the **Goblin Warrens** afterwards | say: - | expect: **They attack**, Khan included, so there is no conversation with him. Confirm the game does not try to open one
- [ ] `GL16` (qa.md:5130) step: Reach the Goblin Khan after delivering, on a **first** meeting | say: - | expect: A Quest-icon reply about the child. `375 the khan has eaten well` -- Grimek's runner beat you there by three days with his own name in front
- [ ] `GL17` (qa.md:5131) step: Reach him again later as a goblin friend | say: - | expect: The same reply is offered from `05 Return Friends of Khan`
- [ ] `HC6` (qa.md:5518) step: As a Horde member, buy from **Hub'blub** in the warrens | say: - | expect: Still 0.75. The Horde's own discount is untouched
- [ ] `N1` (qa.md:6021) pass: Every vanilla solution still reachable -- *Summary row: met by playing the goblin-thread scenes with a second, different character.*
- [ ] `N3` (qa.md:6023) pass: Confirmed -- *Summary row: met by a low-stat character finishing the goblin scenes.*
- [ ] `N6` (qa.md:6026) [eyes + save] pass: Quest completes and the shipped `Goblin Champion` perk is still granted. The rank guard fails silently; it must not swallow the perk
- [ ] `S1` (qa.md:7771) [save] pass: Rank and bonuses survive
- [ ] `S4` (qa.md:7774) [eyes + save] pass: Girl and Guards persist
- [ ] `S5` (qa.md:7775) pass: No script errors; camp hostility behaves normally

**Goblin Warrens (Goblin Girl)**

- [ ] `T9` (qa.md:220) where: Goblin Girl, **first meeting**, with the River Dryad already dead | steps: Talk to her | pass: *"You're cute for a... whatever it is you are."* **Not** the snails line. Reported from play: she used to greet a stranger as an old friend
- [ ] `T10` (qa.md:221) steps: Same, with the **woodcutter** already dead | pass: Still the first-meeting line. World state must never beat first contact
- [ ] `T11` (qa.md:222) steps: Talk again after that first meeting | pass: *Now* the state greetings apply -- snails if the dryad is dead, the woodsman line if he is
- [ ] `F8` (qa.md:241) do: Click every reply on her first-meeting node | expect: No blank option that does nothing. Six such replies were repaired

**Goblin Warrens (Khan)**

- [ ] `G7d` (qa.md:201) [save] where: The Khan's *"I'm glad we see eye-to-eye, great Khan. Here is the weapon."* reply | steps: Take it holding `Goblin Blooded` | pass: Exactly **one** `Goblin Champion` perk is added, and *Slay the Bounty Hunter for the Khan* completes. That reply both completes the bounty quest and names you Champion, and once advanced twice
- [ ] `G8` (qa.md:202) [save] where: Goblin Khan | steps: Hand over the Everlasting holding `Goblin Blooded`, sworn to no order, by any of the three paid routes (`170 Hard Bargaining`, `190 double-crossed`, `195 Charisma`) | pass: `Goblin Champion` title perk and the Champion faction: the sheet now shows G10's totals. Sworn to an order, the title only
- [ ] `G9` (qa.md:203) [save] steps: Earn `Goblin Champion` by three other services (spy, dryad, eyes), then hand over the Everlasting | pass: Sneak, Barter, both resistances, Agility and carry weight are unchanged afterwards: the Champion faction is assigned again, not added on top. Judge by the stats; a second `Goblin Champion` line in the perk list is the vanilla gift
- [ ] `T6` (qa.md:217) where: The Khan, entering his cave | steps: At **rank 3** | pass: A different greeting: *"Not 'morsel'. Not today."* <span>If he still opens with the morsel line, the map-side rank gate failed</span>
- [ ] `T7` (qa.md:218) steps: At rank 3, when he demands entertainment | pass: You can refuse: *"Ask the room whether the Khan's champion dances."*
- [ ] `T8` (qa.md:219) steps: At **rank 0-2** | pass: Every vanilla greeting and the entertainment demand are unchanged
- [ ] `T12` (qa.md:223) where: The Khan, **first meeting at rank 3** earned without the Everlasting (spy + dryad + eyes) | steps: Enter his cave | pass: The **vanilla** greeting. He must not claim the Everlasting hangs on his wall
- [ ] `T13` (qa.md:224) steps: Then deliver the Everlasting and return | pass: *Now* the Champion greeting
- [ ] `C8` (qa.md:254) [eyes + save] where: Goblin Khan | steps: CH 7+, at `11 Earn Goodbye` | pass: Charm reply visible; reaches `16 flattered khan`; XP awarded
- [ ] `C9` (qa.md:255) steps: Character B with Speech 25 | pass: Vanilla flattery reply still works
- [ ] `C17` (qa.md:263) steps: After C16, talk to the Goblin Khan | pass: The "I could tell you a Goblin poem" option is available -- the Schmooze route sets the same flag the vanilla routes do
- [ ] `K1` (qa.md:1125) where: Goblin Khan, as **Champion** | steps: Talk to him | pass: New reply *"I would serve the Horde again. What does the war need?"* is offered
- [ ] `K2` (qa.md:1126) steps: Take it | pass: `350 next task` -- *"I have need of a strategist"*
- [ ] `K3` (qa.md:1127) steps: Continue twice | pass: `360 attack barcelona`, then `365 barcelona walls`, which names Esteban and the gate guards
- [ ] `K4` (qa.md:1128) steps: Accept | pass: Conversation ends peacefully. Nothing else changes -- the briefing grants no quest and no reward
- [ ] `K5` (qa.md:1129) steps: At `350` or `360`, take the **Exit Icon** reply, or press Escape | pass: Conversation ends, camp stays calm. **The default reply is never the fight**
- [ ] `K6` (qa.md:1130) steps: Take a **Fight Icon** reply at any of the three | pass: `400 Where are you going?` -- *"I did not say you could leave!"* -- and the Khan turns hostile
- [ ] `K7` (qa.md:1131) steps: **Below Champion** (Chum or Blooded) | pass: The entry reply is **absent**; his conversation is unchanged from 0.1.4
- [ ] `K8` (qa.md:1132) where: Khan, **after already killing Esteban** | steps: Reach `365` | pass: A fourth reply appears: *"Esteban is already dead. I cut him down before you asked."* -> `370`, the Khan's reaction
- [ ] `K9` (qa.md:1133) steps: Same, with Esteban **alive** | pass: That reply is **absent**
- [ ] `K10` (qa.md:1134) where: Khan, **after killing Esteban**, on the greeting itself | steps: Talk to him | pass: A **second** Champion reply is offered: *"the gatekeeper Esteban is dead. I want you to hear it from me."* -> straight to `370`, without re-walking the briefing
- [ ] `K11` (qa.md:1135) steps: With Esteban **alive** | pass: That reply is absent; only the briefing entry shows
- [ ] `K12` (qa.md:1136) steps: After reporting, talk again | pass: The briefing entry is still there and still works. Re-hearing his plan is intended; nothing is granted, so there is nothing to farm

**Goblin Warrens (Rakeb)**

- [ ] `G6` (qa.md:197) [eyes + save] where: Rakeb | steps: Holding `Goblin Chum`, sworn to no order: bring the woodcutter's eyes and liver; hand them over (either the Barter 35 route or the plain one) | pass: `Goblin Blooded` title perk; Sneak and Barter each +8, Poison and Disease resistance each +10 over Chum -- *Since 0.1.4 tiers are running totals, so read the delta from rank 1.*
- [ ] `G7` (qa.md:198) [save] steps: Do the eyes quest as your **first** goblin service ever | pass: You become **`Goblin Chum`**, not Blooded -- the cascade grants the next rank you lack, so no service is wasted
- [ ] `T4` (qa.md:215) where: Rakeb | steps: Holding `Goblin Blooded` | pass: *"I have done the clan's work with my own hands. Speak to me as clan."* -> `5 clan business`: *"Clan. Yes. The frogs have been saying so for a while..."* No tourist's price
- [ ] `T5` (qa.md:216) steps: At **rank 3** | pass: He is not sure the clan should be glad -- *"a door left open, and doors are how weather gets in"*
- [ ] `F3` (qa.md:236) where: Goblin Warrens | do: Rakeb, at three points in his errands | expect: Eyes job taken, not delivered -> *"we do not see the eyes"*. Fish killed, second job untaken -> *"I have a job for you"*. All done -> *"the items have served you well"*. All three were unreachable. *"we do not see the eyes"* **confirmed in play**; the other two rungs are not. Needs a character new to the map
- [ ] `C6` (qa.md:252) where: Rakeb (Goblin Warrens) | steps: Tribal 80+, at node `30 Explanation` | pass: Reply about frogs/mirrors/entrails visible; reaches `35 fellow practitioner`
- [ ] `C7` (qa.md:253) steps: Character B | pass: That reply absent; *"I don't speak Goblin"* still there

**Goblin Warrens (entrance guard)**

- [ ] `G1` (qa.md:192) where: Goblin camp entrance guard | steps: Arrive **after** H8, before any Speech option | pass: Reply *"Hrubjub of the Horde sent me..."* is visible
- [ ] `G2` (qa.md:193) steps: Choose it | pass: Reaches `30 khan`; the camp does not turn hostile
- [ ] `G3` (qa.md:194) steps: Character B, no Horde rank | pass: That reply is **absent**
- [ ] `G4` (qa.md:195) steps: Character A with CH 7+ | pass: The `Schmooze` gate reply is visible and also reaches `30 khan`
- [ ] `G5` (qa.md:196) steps: Vanilla Speech 40 route | pass: Still present and still works

**Goblin Warrens (southern approach)**

- [ ] `R7` (qa.md:285) [eyes + save] where: Goblin Warrens, southern approach | steps: Enter the map | pass: **Two guards present**, conversation auto-advances through all four nodes to *"Shhh, did you hear something?"*
- [ ] `R8` (qa.md:286) steps: Attack the camp / trip the hostility relay | pass: Both new NPCs turn hostile with everyone else

**Goblin Warrens (villager)**

- [ ] `T1` (qa.md:212) where: A goblin villager in the Warrens | steps: Talk to one at **rank 0** | pass: The vanilla threat, and only the Speech way out
- [ ] `T2` (qa.md:213) steps: At **any rank** | pass: *"Word travels, and your name has been in three mouths this week."* The spear comes down
- [ ] `T3` (qa.md:214) steps: At **rank 3** | pass: The goblin kneels. *"Forgive it, Champion."*

**Goblin Warrens / 01 Desert Sprawl**

- [ ] `DN7` (qa.md:4876) [save] step: The Warrens' Khan, and Fixt's Rumjun Khan in `01 Desert Sprawl` | say: - | expect: **"Goblin Khan"** and **"Rumjun Khan"** respectively. Rumjun got his own race cloned from `Goblin Hat Super`, carrying 0.30.0's boss damage profile unchanged, so he should still take -10 from fire and shrug off poison -- *0.60.3 found the log prints the can's User Assigned Name, not the race name this release edited. Expected names here came from race names, but 0.60.3 found the log prints the can's User Assigned Name (a hat goblin logs Goblin Striker). A different name is not a failure on its own; check it against the can.*

**Goblin Warrens / Crossroads**

- [ ] `BL5` (qa.md:506) where: Goblin Khan / Esteban | steps: Re-walk 0.2.0's branches | pass: 6 repaired sites

**Goblin Warrens / Mongol Camp**

- [ ] `F6` (qa.md:317) steps: Take *"Wait here for me."* | pass: She stays; you arrive at the Mongol Camp **alone**

**Goblin Warrens or Mongol Camp**

- [ ] `PK1` (qa.md:3648) [save] where: **Proves half one.** Kill goblins in the Goblin Warrens or the Mongol Camp until the Raylark bounty or the Savage Heart quest ticks over (twelve) | steps: Check the character sheet | pass: The title **Goblin Slayer** is now listed. It should arrive at the same moment the bounty or quest advances, because it hangs off that same branch

**Goblin Warrens; Torquemada's chambers**

- [ ] `N5` (qa.md:6025) [eyes + save] pass: Take the contract, kill the Khan, collect from Torquemada -- unchanged from vanilla

**Goblin Warrens; Woodcutter Forest**

- [ ] `N8` (qa.md:6028) pass: No script errors; the camp-hostility relay behaves normally

**Lake**

- [ ] `SR4` (qa.md:5422) step: Wilderness: take **Grumdjum** as a companion | say: - | expect: Conversation survives, and walking up to him again opens the companion nodes, not the first-meeting ones
- [ ] `SR5` (qa.md:5423) step: Dismiss Grumdjum, then approach him again and rejoin | say: - | expect: Both transitions survive; his interaction rewires each time

**Lake (Grumdjum)**

- [ ] `C10` (qa.md:256) where: Grumdjum, dryad branch | steps: IN 7+, **Speech below 20** | pass: The dryad reply is now visible (it was Speech-only before)
- [ ] `C11` (qa.md:257) steps: Speech 20+, IN below 7 | pass: Still visible -- the Speech route was not removed
- [ ] `C12` (qa.md:258) where: Grumdjum (Lake), `10 Smart Goblins` | steps: IN 7+ | pass: The Bonecrusher reply is visible; reaches `11 fellow pedant`, which returns cleanly to `20 The Offer`
- [ ] `C13` (qa.md:259) where: Grumdjum, `81 Magic Node` | steps: Thought 80+ | pass: The reservoirs reply is visible; reaches `82 the residue theory`
- [ ] `C14` (qa.md:260) where: Grumdjum, `91 Dryad Magic` | steps: IN 7+ | pass: The "you are afraid I will listen to her" reply is visible; reaches `92 why silence her`
- [ ] `C15` (qa.md:261) steps: From `92`, choose *"I will hear her out first"* | pass: Conversation ends without accepting the kill contract; the dryad can still be talked to
- [ ] `C16` (qa.md:262) where: Grumdjum, `110 Goblin Poetry` | steps: CH 7+ | pass: The craft-praise reply is visible; reaches `120 More pun-ishment`
- [ ] `C18` (qa.md:264) where: Grumdjum | steps: **Character B** | pass: All four new replies absent; every vanilla route through his tree still works
- [ ] `G1` (qa.md:1099) where: Lake, after handing in the dryad kill | steps: Find Grumdjum at the dryad's crystal and talk to him | pass: *"It is always a pleasure to see you, my dryad slayer..."* and **three replies**. Before this fix he said one line about her brain and the conversation ended
- [ ] `G2` (qa.md:1100) steps: Ask *"What is New Khara'Khorum?"* | pass: `100 Goblin City` -- he says to seek it **through the waterfall to the east**. That is a real direction: the Warrens' second exit is `From Waterfall Passage`
- [ ] `G3` (qa.md:1101) steps: Ask about poetry (needs `Player has heard Grumjun poetry` > 0, so hear a poem from him first) | pass: `200 new poem`, then any of three reactions -> `200 new poem response`
- [ ] `G4` (qa.md:1102) steps: Take the third reply, or press Escape | pass: `160 After Dryad death bubble` -- the brain line, now working as the sign-off it reads as
- [ ] `G5` (qa.md:1103) steps: Re-open the conversation | pass: Repeats cleanly; no farming, since nothing here grants anything
- [ ] `G6` (qa.md:1104) [eyes + save] where: Lake, **before** handing in the dryad kill | steps: Talk to Grumdjum | pass: Unchanged from vanilla -- the rotating `3` / `5` / `6` / `7` greetings, and the hand-in reply still pays the Ring of Fiery Death and advances rank

**Lake (Trapped Conquistador)**

- [ ] `C1` (qa.md:247) where: Trapped Conquistador (Lake) | steps: Character A, CH 7+ | pass: Herald reply visible; leads to `35 herald` then `40 Return Barcelona`
- [ ] `C2` (qa.md:248) steps: Character A, IN 7+, on any of the three argument nodes | pass: Deduction reply visible; goes straight to `40 Return Barcelona`
- [ ] `C3` (qa.md:249) steps: Character B, ST 8+ | pass: *"I am your next challenger..."* visible; goes to `40 Return Barcelona`
- [ ] `C4` (qa.md:250) steps: **Character B** | pass: The vanilla "Where is your home?" route still works, and CH/IN replies are absent
- [ ] `C5` (qa.md:251) [eyes + save] steps: From `40 Return Barcelona`, recruit him | pass: He joins as a companion, XP awarded

**Lake (red crystal node)**

- [ ] `CP9` (qa.md:1363) [eyes + save] where: Fresh Lake map, quest active | steps: Click the node three times, kill the waves | pass: The journal advances to *"The crystal draws the dead..."* when the third wave strips the click

**Lake / Plains / Woodcutter Forest**

- [ ] `GB37` (qa.md:5043) step: Fight `Mongol Goblin` / `Tough` / `Super` in any **other** map -- `Lake`, `Plains`, `Woodcutter Forest` | say: - | expect: **No exchange, and no errors.** The death trigger is guarded on the relay entity existing, and `goblins losing heart` exists in one map of the sixteen that spawn those cans

**Lake, Plains, Woodcutter Forest or Barcelona Coast**

- [ ] `GL1` (qa.md:7509) **NEW** [eyes + save] where: Lake, Plains, Woodcutter Forest or Barcelona Coast, first visit | steps: Find a band with a hat goblin named Goblin War Leader, kill him | pass: The log says the goblins around him lose heart, and his band attacks visibly slower. Other bands are unchanged | new: True
- [ ] `GL2` (qa.md:7510) **NEW** [eyes + save] where: The same, as the Khan's Champion | steps: Walk in | pass: The bands and their war leaders keep their distance | new: True
- [ ] `CO2` (qa.md:7539) **NEW** [eyes + save] where: Lake, Plains, Woodcutter Forest or Barcelona Coast, first visit, Khan killed | steps: Fight a band | pass: The log says they fight with less heart, and they attack visibly slower | new: True
- [ ] `CO3` (qa.md:7540) **NEW** [eyes + save] where: The same, as Goblin Champion | steps: Walk in | pass: The log says they keep their distance, and the bands do not attack. Quest goblins (Grumdjum, the guard at the girl) are unchanged | new: True

**Mongol Camp**

- [ ] `F9` (qa.md:320) [eyes + save] where: Mongol Camp, after F6 | steps: Walk around | pass: **She is not with you.** This is the whole point; if she is here, the release lost its race with the relocate and Mongol Camp needs vanilla's remover entity
- [ ] `J3` (qa.md:1165) steps: Take either other reply, or press Escape | pass: Camp turns hostile. This is vanilla's design, not a bug -- the bluff has no check behind it and the default reply is the bluff
- [ ] `J4` (qa.md:1166) steps: **Goblin Blooded or Champion**, any Speech | pass: New reply *"I am of the Horde, and this morsel is spoken for"* is offered **above** the Speech option, and reaches the same release
- [ ] `J5` (qa.md:1167) steps: Goblin Chum (rank 1) only | pass: The rank reply is **absent** -- the gate is `Goblin Rank > 1`, not merely "in the Horde"
- [ ] `J6` (qa.md:1168) steps: Kill the jailor first, then escort Darsh out | pass: No challenge at all; the trigger checks `CIsAliveAction` before firing
- [ ] `BU49` (qa.md:4795) step: And the **Mongol Camp** | say: - | expect: Also hostile

**Mongol Camp (Goblin Khan)**

- [ ] `PK4` (qa.md:3651) where: **The contradiction.** Hold `Goblin Slayer` **and** goblin rank (be in the horde), then speak to the **Goblin Khan** | steps: - | pass: A reply appears admitting you wear his mark and have killed his people. His answer should be approval, not condemnation. **With no goblin rank this reply must not appear at all**

**Mongol Camp (jail exit)**

- [ ] `J1` (qa.md:1163) where: Mongol Camp, escorting Darsh | steps: Walk Darsh toward the exit | pass: The **Goblin Jailor** stops you: *"And just where do you think you are taking that prisoner?"*
- [ ] `J2` (qa.md:1164) steps: Speech 25+, take *"The Khan has requested to eat this morsel"* | pass: `400 jailor okays release`; **camp stays calm** and you leave with Darsh

**Mongol Camp gate**

- [ ] `AB1` (qa.md:1274) where: Mongol Camp gate | steps: Enter the camp for the first time; take any of the four peaceful routes past the guard (Grumdjum's friend, Horde messenger, Schmooze, Speech) | pass: The challenge plays once as before. Leave the camp and come back through the gate: **`3 Return Dialogue`** -- *"Greetings goblin friend. What do you want?"* -- with the audience ask (Speech 40), the Darsh ask only while the Darsh quest is current, and *"Nothing today. I will be on my way."*
- [ ] `AB2` (qa.md:1275) where: Mongol Camp gate | steps: On the return greeting, pick *"I have come to rid this forest of your existence, monster."* | pass: The camp turns hostile, exactly as the same line does on the first meeting
- [ ] `AB3` (qa.md:1276) where: Mongol Camp gate, negative | steps: Enter, get challenged, and leave without being welcomed or fighting (e.g. *"I come in peace"* goes hostile, so this needs the Darsh route or a quick exit); come back | pass: Silence at the gate, as vanilla. No second challenge
- [ ] `AB4` (qa.md:1277) where: Mongol Camp gate, negative | steps: Make the camp hostile by any route, then cross the gate again | pass: Nothing fires

**Mountain Pass**

- [ ] `TG1` (qa.md:2823) step: Kill a good number of **basic** Rock Titans | say: - | expect: A **sphere** about one in four, worth **100** now rather than 200. **No crystal**
- [ ] `TG2` (qa.md:2824) step: Kill **Tough** ones | say: - | expect: A sphere about one in three. Still no crystal
- [ ] `TG3` (qa.md:2825) step: **The row that matters.** Kill **Super** ones | say: - | expect: A sphere about one in two, **and** a crystal about one in four -- so roughly one Super in eight leaves **both**, which no other titan can
- [ ] `TG5` (qa.md:2827) step: Add up a dozen kills per tier | say: - | expect: Rising roughly 25, 33 and 100 gold expected per kill against 100, 130 and 160 HP
- [ ] `TG6` (qa.md:2828) [eyes + save] step: **Regression.** Check XP and the ordinary loot | say: - | expect: 1509 XP and the same gold and spirit charge on all three, untouched
- [ ] `TC3` (qa.md:2840) step: Look at it on the ground before picking it up | say: - | expect: Its own model, `TitanCrystal_PU`, used by this item alone and never displayed in the game before
- [ ] `RT2` (qa.md:2854) step: **The row that matters.** Look at it on the ground before picking it up | say: - | expect: Its own model, not the generic gem the stone hearts use. `TitanSphere_PU` has never been displayed in the game before
- [ ] `AF1` (qa.md:5574) step: In `Mountain Pass`, walk through a charm sweep polygon **before** breaking the ogre charm | say: - | expect: Nothing happens
- [ ] `AF2` (qa.md:5575) step: Break the charm, then walk back into that same polygon | say: - | expect: `the charm lifts` fires. This is the case the missing field put at risk
- [ ] `RN19` (qa.md:6001) step: Fresh Pass, walk the road south to north | say: - | expect: The dead ground, the titans' quarry and the cairn, once each; after the charm breaks the cairn reads its quiet version

**Ogre Cave**

- [ ] `RN18` (qa.md:6000) step: RN17 by the Speech route instead (`160 tricked aka manah`) | say: - | expect: The same stand-down; the XP and Alamut hook as before

**Ogre Cave, Ogre Sprawl**

- [ ] `AF3` (qa.md:5576) step: Repeat AF1/AF2 in `Ogre Cave` and `Ogre Sprawl` | say: - | expect: Same behaviour on all ten sweeps

**Ogre Cave, Ogre Sprawl, Mountain Pass**

- [ ] `RN17` (qa.md:5999) step: Fresh ogre maps, kill Aka Manah | say: Walk back out through the Cave, the Sprawl and the Pass | expect: Every ogre stands down, once, with *"<The ogre stops mid-swing...>"*; rock titans and wolves still attack; ogres spawning near you afterwards are passive -- *Since 0.98.0 the charm line comes from one ogre only (XS13).*

**Ogre Conjurer Cave**

- [ ] `RN25` (qa.md:6007) step: Ogre Conjurer Cave, fresh | say: *"What do you want with me?"* -> *"So, I have you to thank for all the Ogres in this cave?"* | expect: `30` then `50 Ogre Spells`; *"Who is your master?"* reaches `170 Master`, not the Nueva Barcelona node
- [ ] `RN26` (qa.md:6008) step: As a tainted character | say: *"You have felt what I carry..."* -> *"Then let me walk out..."* | expect: `80`, then `70`; he does not attack, you can leave the cave; a second visit opens `130`; the ogres are still hostile and Bernat is still stuck
- [ ] `RN27` (qa.md:6009) step: Speech 40+ | say: *"Your master has made terms with the Titans of Toulouse."* | expect: `90`; *"Fair enough, and farewell"* makes him leave as the Speech route does -- XP, and the ogres stand down
- [ ] `RN28` (qa.md:6010) step: Speech under 40 | say: The same reply | expect: `120`, and he attacks
- [ ] `RN29` (qa.md:6011) step: Flee the fight and come back without either outcome | say: - | expect: The first greeting again, not *"Was my warning not sufficient?"*

**Ogre maps**

- [ ] `MB5` (qa.md:2423) [eyes + save] step: Kill ogres in the Wilderness | say: - | expect: An **Ogre Tusk**, about one kill in three. Check the icon is a broken ivory tusk with a dark root and **not** the jewelled Alamut medallion
- [ ] `MB15` (qa.md:2433) step: **Regression.** An ogre or a snakebreed killed by something other than you | say: - | expect: No part. The drop sits inside the existing `CWasDamagedByPlayerAction` check

**Plains**

- [ ] `RN1` (qa.md:5983) step: Fresh Plains, any spirit-bearing race, walk to the rogue camp from the south-east | say: - | expect: The spirit manifests ahead of you and says *"Beware, the dark inquisitors wield the power to cancel magic by touch..."* (voiced), fades; once; a Pureblood sees nothing
- [ ] `RN2` (qa.md:5984) step: Fresh Plains, fight the rogue camp | say: Kill them | expect: As the last one or two fall: the summoning flare on the pentagram, *"<The men stop. The circle does not...>"*, a Terror rises and attacks; once
- [ ] `RN3` (qa.md:5985) step: Fresh Plains, kill Diego, tell the rogues | say: `30 join`, close the store | expect: The flare, *"<The circle flares and holds what it called...>"*, a Terror that stands in the circle and does not attack
- [ ] `RN4` (qa.md:5986) step: RN3, then attack a rogue | say: - | expect: The Terror joins the fight; no second rising when the rogues die
- [ ] `RN5` (qa.md:5987) step: Plains, no loan, trip the goons | say: *"Who sends you?"*; then Barter 40 / Outwit 7 / guild / Church / ST 10 threat / Speech 30 lie | expect: Shylocke's name; 100 taken; let pass; stand down; stand down; the intimidation menu then *"K-keep your gold"*; *"A pauper"* -- each once, the leader silent after
- [ ] `RN6` (qa.md:5988) [eyes + save] step: Plains, in debt, trip the goons | say: Barter 40 *"Shylocke's rate is six hundred"* | expect: 600 taken; in Barcelona Shylocke offers no repayment and will lend again
- [ ] `RN7` (qa.md:5989) step: Plains, in debt, a Templar or Inquisitor | say: *"You'd put hands on a sworn brother..."* | expect: *"...his ledger doesn't close for a cross"*; they let you pass; Shylocke still expects payment
- [ ] `RN8` (qa.md:5990) step: Plains, in debt, scare them off (any of the four) | say: Then Shylocke | expect: No repayment offer; a new loan possible
- [ ] `RN9` (qa.md:5991) step: Plains, the goons, a character with Salesman / Eloquence / Educated / Thief / Master Thief / Brutish Hulk / Dark Majesty / Blademaster / Summoning | say: The perk line | expect: The haggle without Barter 40; let pass; the 600; the purse back (Thief +0, Master Thief +50); the four intimidations into the stammer; each once
- [ ] `RN10` (qa.md:5992) step: Fresh Plains, walk to Mauldo's stall, then to the camp's east stake | say: - | expect: *"<A stake cut into a rough cross...>"* once at each; at the camp a PE 7+ character reads the re-set ring instead
- [ ] `RN11` (qa.md:5993) step: Fresh Plains, a Wielder of Cedric's (no Necromancer), walk into the camp | say: - | expect: *"...You are off the hidden street in Barcelona"*; the warning reply -> `21`; study/fight/leave as before
- [ ] `RN12` (qa.md:5994) step: Fresh Plains, a Dark Wielder (Necromancer) | say: *"I know what the circle is for..."* | expect: `22 dark tribute`; accepting arms the Diego quest as before; *"Keep your circle. I have my own."* lets you walk
- [ ] `RN13` (qa.md:5995) step: Fresh Plains, a non-Wielder, and a Wielder with Diego in tow | say: - | expect: The vanilla greeting and `50 Player Has Diego` respectively
- [ ] `RN14` (qa.md:5996) step: Plains, a sworn Inquisitor, talk to Diego | say: *"I am of the Order myself, Inquisitor."* | expect: `21 brother`; "Tell me." reaches his own quest offer unchanged; a non-Inquisitor never sees the reply
- [ ] `RN16` (qa.md:5998) step: Plains, after either rising, talk to Mauldo again | say: - | expect: *"Something answered on the north road..."*; before the rising, the plain return greeting; the low-karma greeting and his shop unchanged

**Plains (Mauldo)**

- [ ] `GS8` (qa.md:2372) step: **Regression.** `Axe of the Feral Curse`, bought from Mauldo in the Plains | say: - | expect: Unchanged: 66 flat against animals, +20 Sneak, +20 Evasion, -1 Charisma, 1,722 gold, still in his stock. Nothing in this release touched it

**Plains / Barcelona Coast / Lake (red crystal node)**

- [ ] `CP11` (qa.md:1365) where: Fresh Plains / Coast / Lake / Grove, walk near the red node | steps: - | pass: *"<A crystal the colour of old blood...>"*; the PE 7+ and Wielder variants; after the third wave the spent line

**Plains or Inquisition Chambers**

- [ ] `PK16` (qa.md:3663) [eyes + save] where: **The judgement row.** Kill a **rogue** inquisitor (the Inquisition Chambers and Plains have them) | steps: Check the sheet | pass: Enemy of the Inquisition should **not** be granted. A rogue has left the order. Decide whether that reads correctly -- the Grand Inquisitor hunts them himself

**Plains, then Torquemada in Barcelona**

- [ ] `RN15` (qa.md:5997) [eyes + save] step: RN14, kill the rogues, return to Torquemada | say: *"There was a cult on the northern plains wearing our habit"* | expect: `413`; 800 XP and 250 gold; the reply gone afterwards; never offered to a non-Inquisitor or before the quest completes

**Random Ethereal Ring / Waterfall Passage / Bounty Hunter Camp**

- [ ] `GB24` (qa.md:5005) step: Fight hats in `Random Ethereal Ring` (12 of them), `Waterfall Passage`, `Bounty Hunter Camp`, `Random Forest Map 1` | say: - | expect: **No alarm** -- those maps have no `Goblin Cave Post`. Only Ravine Cave East was wired this pass

**Ravine Cave East**

- [ ] `BU1` (qa.md:4630) [eyes + save] step: **Act 1**, fresh `Ravine Cave East` entered from `Scar Ravine`. Fight through it | say: - | expect: **Exactly as 0.30.0 and 0.30.1 left it** -- the Khan's goblins, four `Goblin Cave Post` hat posts, the officer alarm, the three-goblin argument. No red goblins, no Hrargrub
- [ ] `BU2` (qa.md:4631) [eyes + save] step: Reach Montserrat and talk to **Brother Montgomerie**, then return to `Ravine Cave East` | say: - | expect: The cave is **Butu's**. Red goblins at the four post positions, and nothing of the Khan's left alive or spawning
- [ ] `BU3` (qa.md:4632) step: Count what is there | say: - | expect: About **24 of capacity** plus the heir, so a shorter fight than act 1's 93 -- the point is that it changed hands, not that it got bigger
- [ ] `BU4` (qa.md:4633) step: Look at them | say: - | expect: **Visibly a different tribe.** `07 Red`. If they read as ordinary goblins in the cave's lighting, say so -- `11 Black` and `08 Purple` are the alternatives
- [ ] `BU5` (qa.md:4634) step: Walk to the far end, **(2319, 748)** | say: - | expect: **Hrargrub**, on the Goblin King model, and he **talks instead of attacking**. 250 HP / AC 225 if it goes wrong
- [ ] `BU6` (qa.md:4635) [eyes + save] step: Read what he calls himself in the log if you fight him | say: - | expect: **Hrargrub**, from his own race. His tribe log as *Butu Officer*, *Butu Archer*, *Butu Goblin*
- [ ] `BU7` (qa.md:4636) [eyes + save] step: Re-enter the cave again after the takeover | say: - | expect: Still Butu's. `Trigger Only Once=1` on both the trigger and the relay
- [ ] `BU8` (qa.md:4642) step: Arrive having **killed Plumjum Khan** | say: *"Plumjum Khan is dead. I killed him."* | expect: `20 you emptied the chair` -- *"You emptied the chair. I am standing in it. I had six winters of reasons and you did it in an afternoon"*
- [ ] `BU9` (qa.md:4643) step: Arrive as the Khan's **Champion** (`Goblin Rank` 3) | say: *"I am the Khan's Champion."* | expect: `30 take off his mark`. He offers the choice; **refusing fights him**, and so does choosing the fight reply
- [ ] `BU10` (qa.md:4644) step: Arrive at **rank 1 or 2** | say: *"The Khan gave me a rank."* | expect: `40 he gives everyone ranks` -- *"He gives ranks the way he gives speeches, and both cost him nothing. Butu gave his goblins poems."*
- [ ] `BU11` (qa.md:4645) step: Arrive having completed **`Rid the Dryad's Forest of the Goblins`** | say: *"I have been killing his goblins for weeks."* | expect: `50 a qualification` -- *"I am not fond of you. I am extremely interested in you."*
- [ ] `BU12` (qa.md:4646) step: Arrive with **no goblin history at all** | say: *"Who was Butu?"* | expect: `60 who was butu`, and the line the whole scene is built on: *"He has drawn plans for six winters. Have you seen the plans? They are very good plans."*
- [ ] `BU13` (qa.md:4647) step: All five routes | say: - | expect: Each leads to `90 the book`. Five entry reads, two of them quest tests in `Custom Requirement=` and two from Fixt's `Goblin Horde *` cans
- [ ] `BU14` (qa.md:4653) step: At `90 the book`, **without** the poetry book | say: *"I will find it."* | expect: `95 agreed`. He does not stand the cave down yet
- [ ] `BU15` (qa.md:4654) [eyes + save] step: Get the `Butu Khan Poetry Book` from the **Goblin Warrens** and bring it back | say: *"I have it here."* | expect: `100 the book returned` -- *"He takes it in both hands, and does not open it."* The book leaves your inventory, XP, and the cave stands down
- [ ] `BU16` (qa.md:4655) step: **If the book is already gone**, tell him so | say: - | expect: **You cannot buy it back** -- an earlier draft of this row said you could, and that was wrong. The turn-in removes the item, Weng Choi's two merchant inventories hold **no books at all**, and the Goblin Warrens copy is the only one placed in the game. So the errand would have been unwinnable; `BU38`-`BU40` are the two routes that close it
- [ ] `BU17` (qa.md:4656) [eyes + save] step: After the handover, walk the cave | say: - | expect: The red goblins **do not attack**. `Butu alliance` clears targeting and drops `Enemy` on `Butu Warriors`
- [ ] `BU18` (qa.md:4657) [eyes + save] step: Open the journal after `95 agreed` | say: - | expect: **`Butu Khan's Poems`** is listed. An earlier draft of this section said there would be no journal entry and that a tracked quest was out of scope -- wrong on both counts, since Fixt has authored fourteen `.Quest.txt` definitions already
- [ ] `BU29` (qa.md:4671) [eyes + save] step: Accept the heir's errand, then check the journal | say: *"I will find it."* | expect: **`Butu Khan's Poems`** at its first state -- *"His Khan's book of poems is somewhere in Plumjum Khan's warren, where it is being kept as shiny."*
- [ ] `BU30` (qa.md:4672) [eyes + save] step: Return the book | say: *"I have it here."* | expect: The quest **completes** -- *"You put Butu Khan's poems back in the hands of his line."* The book leaves your inventory, and the red goblins stand down
- [ ] `BU31` (qa.md:4673) [eyes + save] step: Arrive already **holding** the book, having never taken the errand | say: *"I have it here."* | expect: It still appears in the journal **and then completes**, rather than completing something that was never listed. Both states fire in order on that path deliberately
- [ ] `BU33` (qa.md:4675) [eyes + save] step: Kill Hrargrub **with the contract taken** | say: - | expect: The quest completes, and **`Goblin Rank` advances** -- invoked through `Advance Goblin Rank` with `CUseCannedActionAction`, the way the Khan's own tree already invokes it. Check the perk and faction actually changed
- [ ] `BU34` (qa.md:4676) [save] step: Kill Hrargrub **without** ever taking the contract | say: - | expect: **No quest completes and no rank is given.** The death hook is guarded on `CWasQuestEverActivatedAction`, so killing him on your own account pays nothing
- [ ] `BU36` (qa.md:4678) [eyes + save] step: Try to do **both** | say: - | expect: You cannot. Returning the poems stands the cave down and shuts the act 8 gate; killing him closes the other. Confirm neither route leaves the other's quest stuck open in the journal
- [ ] `BU38` (qa.md:4696) [eyes + save] step: Turn the book in to **Weng Choi** in act 1, then meet Hrargrub and tell him | say: *"I gave them to a collector in the city. He keeps rare books, and he will read it."* | expect: `101 the collector` -- *"A human who keeps words he cannot eat... Then Butu is read in a city that never heard of him, which is further than Plumjum has ever carried anything."* The cave stands down and the errand **completes**. Gated on that quest, so the reply only exists if it is true
- [ ] `BU39` (qa.md:4697) step: On a character who never dealt with Weng Choi, look for that reply | say: - | expect: **Not offered.** The player cannot claim the collector without having used him
- [ ] `BU40` (qa.md:4698) [eyes + save] step: Tell him you sold them | say: *"I sold them."* | expect: `102 the price of poems` -- he puts his hand out and **takes 250**, the exact figure vanilla pays for it, with `CTakeMoneyAction`. *"I did not pick the number. A human did, and you took it."* The errand still completes; the insult is the price, not a refusal
- [ ] `BU41` (qa.md:4699) [eyes + save] step: Do BU40 with **less than 250 gold** | say: - | expect: He deals anyway. The take is wrapped in `CHasMoneyAction`, so a poor player is not softlocked out of the alliance -- confirm no money goes negative
- [ ] `BU42` (qa.md:4700) [eyes + save] step: Across all three routes -- returned, collector, sold | say: - | expect: **Three ways to close `Butu Khan's Poems` and no dead end.** Returning the book is still the best of them: it is the only one where he holds it
- [ ] `BU43` (qa.md:4789) [eyes + save] step: **The row this release most needs.** As a Goblin **Champion**, write down Sneak, Barter, carry weight and poison/disease resistance. Side with Hrargrub. Read them again | say: - | expect: Sneak, Barter, poison and disease should have **dropped by the Champion faction's amounts**, and melee/crushing/slashing/carry risen by the Fallen Champion's. **If the old numbers are still there on top of the new ones**, factions accumulate rather than replace, the inference this build rests on is wrong, and the revoke can has to come back. Report the actual numbers, not a yes or no
- [ ] `BU44` (qa.md:4790) [eyes + save] step: Same as a **Chum** (rank 1) | say: - | expect: **Goblin Traitor - Bad Blood**: melee +20, crushing +15. The poison resistance and carry weight go away entirely, so it is a different build rather than a better one
- [ ] `BU45` (qa.md:4791) [eyes + save] step: Same as **Blooded** (rank 2) | say: - | expect: Also Bad Blood. Ranks 1 and 2 share a tier on purpose
- [ ] `BU46` (qa.md:4792) [eyes + save] step: Same having **never joined the horde** | say: - | expect: **Goblin Traitor - Foe**: melee +10 and nothing else. He is taking a nobody and pays accordingly
- [ ] `BU47` (qa.md:4793) [save] step: Check the perk list after any of them | say: - | expect: A **Goblin Traitor** title perk, and the old goblin title **still there** -- nothing in the engine can remove a perk, and the titles carry no modifiers of their own. *"The Horde has a word for it and the word is not Champion."*
- [ ] `BU52` (qa.md:4812) [save] step: Side with the heir by any of the three book routes, then check inventory | say: - | expect: **Silver Mine Deed.** Handed over in the reply rather than the relay, because `$Instigator` only reliably resolves to the player in a reply's Custom Action
- [ ] `GB19` (qa.md:5000) step: A **high-level** party, fresh `Ravine Cave East`. Find a goblin wearing a hat and hit it once | say: - | expect: The archer posts converge. `COnlyOnceAction`, so it happens once. **Count them and report the number** -- the design budget is 12 and the troll pack alarm had to be rescoped after exactly this measurement
- [ ] `GB20` (qa.md:5001) step: Hit the same officer again, or a second officer | say: - | expect: **No second alarm.** `Trigger Only Once`
- [ ] `GB21` (qa.md:5002) step: Hit the rabble and the archers, never the officer | say: - | expect: **No alarm at all.** Only the hat raises it. If striking an ordinary goblin brings the cave, report it
- [ ] `GB22` (qa.md:5003) step: A **low-level** party in the same cave | say: - | expect: Likely no alarm, because likely no officer -- the Hat is top-tier only. Worth confirming the cave still plays as it always did
- [ ] `GB30` (qa.md:5036) step: Fresh `Ravine Cave East`, entered from `Scar Ravine` (not from the mine -- there is no passage between the halves). Fight inward until **one** goblin is dead | say: - | expect: Over **Drubjub**: *"They have butchered our brothers with alarming ease. Perhaps discretion would be the more prudent course of action?"*
- [ ] `GB31` (qa.md:5037) step: Kill a **second** goblin | say: - | expect: Over **Wumjup**, a different goblin: *"Nonsense, we are Mongol-trained goblins, the scourge of the land!"*
- [ ] `GB32` (qa.md:5038) step: Kill a **third** | say: - | expect: Over **Lumgrub**, a third goblin: *"Yes, Wumjup is right! Muster up your courage and attack! AIIIIiiiiIIII!"* **This is the payoff -- Lumgrub names Wumjup, and Wumjup is the one who actually said it**
- [ ] `GB33` (qa.md:5039) step: Keep killing goblins after that | say: - | expect: **Nothing more.** `When Done=Do Nothing`, so the series stops on the third line and does not loop
- [ ] `GB34` (qa.md:5040) step: Check that the three balloons appeared over **three different goblins** | say: - | expect: The whole point. If all three stack over one goblin, `Name of Position` is not resolving by name and the build has failed
- [ ] `GB35` (qa.md:5041) step: Find the three of them before killing anything -- mid-cave, around (2174, 1197) | say: - | expect: A plain goblin, a `Mongol Goblin Tough` and another plain goblin standing together. They fight normally; nothing about them is pacified
- [ ] `GB36` (qa.md:5042) step: Kill **Wumjup first**, then three other goblins | say: - | expect: The exchange still runs and simply skips his line. `Require Success To Advance=0`, so a dead speaker does not stall the series -- the alternative was it jamming forever on line B

**Ravine Cave West**

- [ ] `WS2` (qa.md:1935) [save] step: The same character in **Ravine Cave West** | say: - | expect: **Unchanged** at about a third. The caves were already correct and must not have moved
- [ ] `BU58` (qa.md:4818) step: Keep it instead and take it to the **Mine Foreman** at Ravine Cave West | say: *"The mine is mine. I have the paper that says so, and a goblin gave it to me."* | expect: `90 the paper` -- *"He takes it, holds it the wrong way up, and hands it back with enormous care… Nurg saw nothing."* The mine opens by title instead of favour
- [ ] `BU59` (qa.md:4819) step: Confirm the symmetry that makes the deed the right gift | say: - | expect: Betraying Plumjum **closes** the `Goblin Horde IS` route past the foreman; the deed **reopens** it. A player who sides with the heir must not be locked out of the Sacred Scimitar as a side effect
- [ ] `BU60` (qa.md:4820) step: Check the foreman's other routes on a character who never met the heir | say: - | expect: Horde mark, Barter 40, Speech 40, Schmooze 7, the ungated demand, the fight, the exit. **Nine nodes now, was eight**
- [ ] `BU61` (qa.md:4821) [save] step: Loot the silver after using the deed | say: - | expect: Exactly one *Magnetized Silver*. The deed moves the guards, not the ore
- [ ] `BU62` (qa.md:4822) step: Sell the deed to Shylocke **and** then try the foreman | say: - | expect: One or the other, not both. That is the intended choice, so confirm the foreman reply is simply absent rather than failing oddly
- [ ] `DN6` (qa.md:4875) [save] step: Attack the **Mine Foreman** at Ravine Cave West instead of parleying | say: - | expect: He logs as **Mongol Goblin Officer**. His dialogue still calls him Nurg; the log cannot show that without giving him a race of his own, which is noted as a refinement rather than done -- *0.60.3 found the log prints the can's User Assigned Name, not the race name this release edited. Expected names here came from race names, but 0.60.3 found the log prints the can's User Assigned Name (a hat goblin logs Goblin Striker). A different name is not a failure on its own; check it against the can.*
- [ ] `GB23` (qa.md:5004) step: The **Mine Foreman** in Ravine Cave West: attack him instead of parleying | say: - | expect: He is `Mongol Goblin Hat Tough`, so he carries the alarm -- but `Goblin Cave Post` does not exist in that map and the alarm is guarded on the name existing, so it must be a **no-op**. `Mine Guards` should wake exactly as they did via the dialogue's fight reply, and nothing else
- [ ] `MF1` (qa.md:5082) step: Enter `Ravine Cave West` from Scar Ravine and walk in about 800 units | say: - | expect: A `Mongol Goblin Hat Tough` -- **Nurg** -- challenges you instead of attacking, with archers around him. *"Far enough… every bow in the dark comes up at once, and none of them wavers."* **They do not shoot**
- [ ] `MF2` (qa.md:5083) step: With **no goblin standing**, choose *"I have come for the silver. Stand aside."* | say: - | expect: `60 refused`. He warns you and nothing attacks -- *"Come for it with coin, or a mark, or a better tongue than that."* You can walk off and come back, so the routes are discoverable without a fight
- [ ] `MF3` (qa.md:5084) step: With `Goblin Horde IS`, choose *"I wear the Khan's mark."* | say: - | expect: `20 the khans man`. The bows go down before he speaks -- *"Then it was never ours to keep."*
- [ ] `MF4` (qa.md:5085) step: With Barter 40+, choose *"I am the buyer you have been waiting on."* | say: - | expect: `30 the price`. This is the one the fiction asks for -- Eduardo says they are driving the price up, so they are sellers with no buyer. *"Four months we sit on rock nobody comes for"*
- [ ] `MF5` (qa.md:5086) step: With Speech 40+, take the reasoned route | say: - | expect: `40 reasoned past` -- *"The Khan hears about dead humans in his mine. He does not hear about rock."*
- [ ] `MF6` (qa.md:5087) step: With Schmooze 7+, take the charm route | say: - | expect: `50 charmed` -- *"You talk like a goblin."*
- [ ] `MF7` (qa.md:5088) [eyes + save] step: After any of MF3-MF6, walk deeper toward the silver | say: - | expect: **The three deeper goblin posts do not attack either.** `Mine passage granted` clears targeting and drops `Enemy` on all four posts. This is the whole point: the parley opens the road
- [ ] `MF8` (qa.md:5089) [save] step: Reach the bone pile at roughly (1983, 455) and loot it | say: - | expect: *Magnetized Silver*, **exactly one**. Negotiation moved the guards, never the ore -- the pile is where vanilla put it
- [ ] `MF10` (qa.md:5091) step: On a fresh character, choose *"Then your people can decide."* | say: - | expect: Nurg **and** the whole archer post turn on you at once. `CGoToCombatAction` on `$Trigger` and on `Mine Guards`
- [ ] `MF11` (qa.md:5092) step: On a fresh character, attack Nurg without talking | say: - | expect: He fights, and so does his post. The deeper posts are hostile as they always were -- the combat route is unchanged
- [ ] `MF12` (qa.md:5093) step: Choose *"Another time, then."* | say: - | expect: He lets you leave -- *"Walk out the way you walked in, and we stay bored."* No state change; you can return and parley
- [ ] `MF13` (qa.md:5094) step: The wasps, on every route | say: - | expect: **Still hostile, and still 57 of them.** A parley gets you past the goblins; it does not clear the nest, and a pure talker may still have to survive the walk to the pile
- [ ] `MF13a` (qa.md:5095) step: **Open question.** Toggle Sneak on and walk in without talking to anyone | say: - | expect: Does anything notice? `Sneak` is a real skill with a HUD toggle and tiers at 10/20/25/35, the wasps carry `Sneak Adjustment=0` and every goblin `+15` -- but what that field *means* is unresolved. Its extremes are Wererat Minions at **-300** and Assassins at **-85**, against Skeletons and Zombies at **+25 to +50**, which reads like the creature's own stealth rather than its alertness. Static analysis cannot settle it; one walk with Sneak up will. **Report what happens**
- [ ] `MF13b` (qa.md:5096) step: If MF13a gets you to the pile untouched, try it again with Sneak **off** | say: - | expect: The control. If sneaking made no difference, the field is about the creature's own stealth and the cave has no stealth route -- which is worth knowing before anyone designs one
- [ ] `MF14` (qa.md:5097) step: Count the archers at the mouth on a weak and then a strong party | say: - | expect: It scales -- the post spawns 1 Archer at `Max Party Mojo=3`, up to 2-3 Archer Supers at 25. The threat is meant to read as serious
- [ ] `MF15` (qa.md:5098) [eyes + save] step: Parley successfully, leave the cave, come back | say: - | expect: The posts should still be stood down. `Mine passage granted` is `Trigger Only Once=1`, so if they are hostile again on re-entry, report it -- that is the entity-snapshot question

**Ravine Cave West / Scar Ravine**

- [ ] `Q6` (qa.md:1010) [eyes + save] where: Ravine Cave West / Scar Ravine | steps: Kill **Cursed or Tainted** wasps | pass: Stingers drop. Plain wasps give none -- 6 of the 9 cans carry it

**Raylark**

- [ ] `PK3` (qa.md:3650) where: After `PK1`, return to **Raylark** | steps: - | pass: A new reply about the vale being quieter. He approves, and complains that every goblin you take is a bounty he never collects

**River**

- [ ] `WS3` (qa.md:1936) [save] step: **River**, a map never entered, at mojo 5 or below | say: - | expect: Wasps there can now drop at all. That band was **0%** -- a pack that could never produce a stinger

**Scar Ravine**

- [ ] `C24` (qa.md:270) steps: Any character | pass: *"What would you take for her?"* is visible and reaches `40 goblin offers trade` -- **unreachable in vanilla**
- [ ] `C26` (qa.md:272) steps: From `40`, **Character B** | pass: Only the fight and the walk-away replies; both still behave as vanilla
- [ ] `C27` (qa.md:273) steps: **Character B**, whole scene | pass: The Speech 55 route and every combat route work exactly as vanilla
- [ ] `MS20` (qa.md:1311) where: Scar Ravine, the goblin holding the girl | steps: ST 8+: *Try.* / Barter 55: the salt-pork offer | pass: The goblin backs down (`71`) or takes the trade (`72`) in his own words; neither mentions the Khan. The Horde and Speech routes still get *"Y-you know the Khan?"*
- [ ] `WS1` (qa.md:1934) [save] step: **The reported row.** A character at mojo 5 or below, on a Scar Ravine that has never been entered. Clear the main area, counting wasps killed and stingers taken | say: - | expect: Roughly **one stinger per three wasps**. Five stingers should cost about fifteen kills, where before the fix the band was 9% and cost about fifty-five
- [ ] `WS4` (qa.md:1937) step: **Regression.** A character above mojo 5 in Scar Ravine | say: - | expect: Unchanged. Only the `Max Party Mojo=5` band was touched; the 10, 50 and 65 bands keep their exact weights
- [ ] `GL1` (qa.md:5115) step: Talk to the goblin, choose *"I was never here, and neither were you."* | say: - | expect: **He lets you go.** No combat, no state change. The scene is still running and you can come back and save her
- [ ] `GL2` (qa.md:5116) step: Talk again and choose *"It's no concern of mine what you do with her"* | say: - | expect: He still attacks, exactly as vanilla. That route was deliberately left alone -- the fix adds a way out, it does not remove one
- [ ] `GL3` (qa.md:5117) step: With Speech 55, choose *"Let me take this child to the Goblin Khan…"* | say: - | expect: The reply is tagged **`<Lie>`**, and it resolves as it always did: he backs down, she escapes, the quest completes as a rescue. The label is the fix -- the words and the outcome finally agree
- [ ] `GL4` (qa.md:5118) step: Regression: ST 8+, Barter 55, and killing him | say: - | expect: All three still free her. `71 backs down`, `72 the trade`, and the fight are untouched
- [ ] `GL5` (qa.md:5119) step: **With goblin standing**, choose *"I carry the Khan's favour…"* (Quest icon) | say: - | expect: `73 the handover`. Grimek steps back, disowns her, and names himself. You take her
- [ ] `GL6` (qa.md:5120) step: After GL5, watch both of them | say: - | expect: **She walks off and vanishes; Grimek also leaves and is gone.** He is disposed of exactly as the rescue routes do it -- if he is still standing there, that is the bug this tier fixed
- [ ] `GL7` (qa.md:5121) [eyes + save] step: **With no goblin standing at all**, choose *"The Khan would want to know who fed him this well…"* | say: - | expect: `74 a way in`. He sponsors you, and you become a **Goblin Chum** -- first standing, earned by the act. `savecheck save` should show `Goblin Rank=1`
- [ ] `GL8` (qa.md:5122) [save] step: After either delivery, check your character | say: - | expect: **Slayer of Innocents** title gained, and **-50 karma**. `savecheck save` shows the karma; the title shows in the perk list
- [ ] `GL18` (qa.md:5132) [save] step: Deliver, then check `python tools/savecheck.py save latest` | say: - | expect: Karma down 50, `Goblin Rank` set, and the title in the perk list. This is also the cheapest check that `$Instigator` resolved to the player in the reply action
- [ ] `BA26b` (qa.md:5858) [eyes + save] step: Attack the **woodcutter's daughter** in Scar Ravine | say: - | expect: The same, plus the goblin turns on you and *Find the Woodcutter's lost son* fails. Then ask the woodcutter about her: he already reads `daughter attacked` in vanilla

**Scar Ravine / Crossroads**

- [ ] `BU51` (qa.md:4797) [eyes + save] step: Try a `Goblin Horde IS` gate elsewhere afterwards -- the Scar Ravine goblin, the Crossroads patrol | say: - | expect: The rank is 0 now, so those routes are closed. **This is the leak worth watching**: the Mine Foreman is the one that matters, and the deed is why it is survivable

**Scar Ravine, 05 Troll Pit**

- [ ] `BA26g` (qa.md:5863) [save] step: Let the goblin stand over the daughter, or the trolls over Tomas, and do nothing | say: - | expect: **No title.** No enemy on those maps can target a neutral, so only the player can trigger a child's hook

**Woodcutter Forest**

- [ ] `GL9` (qa.md:5123) step: After delivery, go to the woodcutter's house | say: - | expect: She is **not** there. Her home generator is deleted, as on the attacked path
- [ ] `GL10` (qa.md:5124) step: Deliver her **without** having taken the quest, then meet Felipe | say: - | expect: He asks for help as normal, and the accept reply is **absent**. Nothing records a failure, because there was no quest to fail -- `CSetQuestSatusToFailedIfActiveAction`
- [ ] `GL11` (qa.md:5125) [save] step: Take his quest first, then deliver her, then return | say: - | expect: The quest is **failed**
- [ ] `GL12` (qa.md:5126) step: Talk to Felipe after delivering or striking her, choose *"I am the reason she did not come home."* | say: - | expect: `31 she never came home`. He does not shout and does not attack. **He shuts the cave**
- [ ] `GL13` (qa.md:5127) step: The same, choosing *"I searched the forest and found nothing."* | say: - | expect: Tagged `<Lie>`, and it lands on the same node. He is not fooled; the cave still closes
- [ ] `GL14` (qa.md:5128) step: After GL12, try to get the Darkwood | say: - | expect: You cannot. The cellar never opens -- `COpenDoorAction` lives in a task only he performs. The **Wielders'** first task is closed, and that is intended: the **Dark Wielders** remain open through Relican, reachable via Brambles or on sight
- [ ] `GL15` (qa.md:5129) step: Strike Gloria instead of delivering her, then talk to Felipe | say: - | expect: The same `31` response. From his side the outcomes are identical -- she never came home either way
- [ ] `N7` (qa.md:6027) [eyes + save] pass: Quest completes and the reward is paid as vanilla. No rank, no error

**goblin maps**

- [ ] `BV8` (qa.md:3501) where: **0.52.1.** Fight a goblin one-on-one -- `Mongol Goblin`, an Archer or a Shaman | steps: Trade blows until you see both a swing bark and a wounded bark close together | pass: **Both are readable.** The wounded line sits clearly higher above the goblin's head than the attack line. Before 0.52.1 they drew at the identical point and overlapped
- [ ] `BV9` (qa.md:3502) where: **0.52.1, the judgement row.** Same fight | steps: - | pass: Is stacked-but-readable good enough? Both barks still *fire* -- 0.52.1 separated them, it did not make one yield. If two lines at once still reads as too much, the next step is a per-creature suppression flag, which is blocked on an engine question about whether a delayed action survives its owner's death
- [ ] `BV10` (qa.md:3503) where: **0.52.1, the one that would mean I got it backwards.** Any goblin that gets wounded | steps: - | pass: The wounded balloon is **above** the goblin, not inside or below it. The offset axis was inferred from shipped values (goblins -60, taller families -70) rather than read out of the engine. If it renders low or inside the model, the sign is wrong and it is a one-character fix

**wherever Mongol Goblin Shamans spawn**

- [ ] `BV5` (qa.md:3498) where: **Mongol Goblin Shaman**, any variant | steps: Fight one and watch which spells it casts | pass: It still casts **both Spike and Static Charge**, with Static Charge roughly twice as common. Its pads encode that mix; if it has started casting almost nothing but Spike, the pad cycling was wrong

**anywhere in the act**

- [ ] `GS5` (qa.md:2369) step: A weapon of **Goblin Slaying** in the Wilderness | say: - | expect: Large, about 22 on a 6,000 gold weapon, and goblins are 20% of what the Wilderness spawns
- [ ] `DN5` (qa.md:4874) [save] step: Fight a goblin in a hat anywhere -- `Bounty Hunter Camp`, `Waterfall Passage`, `Random Ethereal Ring`, `Random Forest Map 1`, `Ravine Cave East` | say: - | expect: **"Mongol Goblin Officer"**, not "Goblin Grumjun" -- *0.60.3 found the log prints the can's User Assigned Name, not the race name this release edited. Expected names here came from race names, but 0.60.3 found the log prints the can's User Assigned Name (a hat goblin logs Goblin Striker). A different name is not a failure on its own; check it against the can.*
- [ ] `DN9` (qa.md:4878) [save] step: Any ordinary goblin, and any goblin shaman | say: - | expect: Unchanged -- *Mongol Goblin* and *Goblin Shaman*. Only the hat and khan races were touched -- *Expected names here came from race names, but 0.60.3 found the log prints the can's User Assigned Name (a hat goblin logs Goblin Striker). A different name is not a failure on its own; check it against the can.*
- [ ] `GB2` (qa.md:4950) step: Fight them for a long stretch -- several minutes | say: - | expect: **It should take a long time to hear a repeat.** 40 lines for the rabble. This is the row the first build would have failed
- [ ] `GB3` (qa.md:4951) step: Listen for the register | say: - | expect: They talk about **eating you**, which is vanilla's own goblin voice: *"The pot is already hot, morsel."*, *"Your bones go in the broth. The rest of you goes in the bowl."*, *"Me eat brain! Then me am smart!"*
- [ ] `GB4` (qa.md:4952) step: Fight a goblin **archer** and a plain goblin in the same run | say: - | expect: Different registers. The archer talks distance -- *"No closer, meat. I like you at this distance."*, *"I do not have to be brave at this range."*
- [ ] `GB5` (qa.md:4953) step: Fight a `Mongol Goblin Hat` / `Hat Tough` / `Hat Super` | say: - | expect: Orders, not hunger -- *"Form! Form, you stupid things!"*, *"It is one of them and twelve of you. Explain that to me."*, *"I will tell the Khan who fought. I will also tell him who did not."*
- [ ] `GB6` (qa.md:4954) step: **Hurt** a goblin without killing it, repeatedly | say: - | expect: A second register entirely, rarer (about one hit in six): *"They are too mighty!"*, *"We must flee and make haste!"*, *"Run! AIIIIiiiiIIII!"*, *"Where is the one with the hat? Where is he!"* **Three of those are vanilla lines `Bounty Hunter Camp` was the only map ever to fire**
- [ ] `GB7` (qa.md:4955) step: Fight a `Mongol Goblin Shaman` and watch it **attack** | say: - | expect: It barks too, which the first build could not manage. Its `Shoot Completed` is a spell *picker*, so the bank went in as a fourth item: *"Flesh is a borrowed thing, and I am calling it back!"*, *"Rakeb taught me this one."*
- [ ] `GB8` (qa.md:4956) step: Watch the shaman's **spells** across a long fight | say: - | expect: **Still Spike and Static Charge, still roughly 1:2.** The picker kept all three of its selections and gained the bark as a fourth. If a shaman stops casting, this is the row that failed
- [ ] `GB9` (qa.md:4957) step: Talk to the **Khan**, **Rakeb**, **Grumdjum**, the Warrens' **Goblin Girl** and **Goblin Guard**, and the **Crossroads Patrol Leader** | say: - | expect: All six exactly as before. **Named and talkable goblins were deliberately given no barks** -- a named character must not speak the rabble's lines
- [ ] `GB10` (qa.md:4958) [save] step: Check the combat log during all of the above | say: - | expect: Barks are **not** in it. `Include In Log=0`
- [ ] `GB11` (qa.md:4976) [eyes + save] step: Burn a goblin. Any fire source, any tier | say: - | expect: **Noticeably more damage.** Fire is the family signature. Nothing else in the game is reliably fire-vulnerable -- wererats are immune and the English resist it 73
- [ ] `GB12` (qa.md:4977) [eyes + save] step: Poison or disease a goblin | say: - | expect: **Nothing.** Both 100, vanilla's own immune value. They eat carrion and brains. The log should say *"resists all of your damage"*
- [ ] `GB13` (qa.md:4978) [eyes + save] step: Hit the **rabble** with a blunt weapon, then a blade | say: - | expect: Crushing -20 against slashing -10: the club should beat the sword. Small bodies, no armour
- [ ] `GB14` (qa.md:4979) [eyes + save] step: Now hit a **hat officer** with the same two weapons | say: - | expect: **It inverts.** Slashing and piercing +20, crushing 0. The officer wears real kit and needs a different answer than the rabble around him
- [ ] `GB15` (qa.md:4980) [eyes + save] step: Hit a **shaman** with Static Charge or Lightning Bolt | say: - | expect: Electrical 50, about half. They throw lightning themselves, so lightning is the wrong tool. Burn them
- [ ] `GB16` (qa.md:4981) [save] step: Check the log on a resisted hit | say: - | expect: `hit ... for <UnresistedDamage> ... (Resisted <n>) INFLICTED <Damage>`. The save logs every hit with its damage type, so one save file settles GB11-GB15 exactly
- [ ] `GB38` (qa.md:5044) step: Watch for the hide-style failure: does killing a goblin do anything it did not before? | say: - | expect: Their `Destroyed Script Action` was empty in vanilla and no `Ravine Cave East` generator sets one, so nothing was overridden -- checked, because `CSetDestroyedScriptActionAction` on a generator is what made the Lava Troll Hide dead code from 0.10.0
- [ ] `GB39` (qa.md:5045) step: **The row this repair exists for.** Find a goblin fighting **alone** -- `Mongol Goblin` spawns alone in 48 of its 64 groups, so this is the common case rather than a hunt. Hurt it and read the bank out | say: - | expect: **Nothing refers to a companion**, a line, or anyone standing behind it. The reported line was `<He looks for the goblin who was beside him a moment ago.>`; it is now `<He looks around for help, and takes his time about believing there is none.>`
- [ ] `GB40` (qa.md:5046) step: A **lone officer** -- `Mongol Goblin Hat`, which is alone in **12 of its 13** groups | say: - | expect: No *"Hold the line!"* and no *"the line tightens"*. He now points and keeps pointing until something moves, which is the joke when nothing does. These were the most frequently wrong of the seven
- [ ] `GB41` (qa.md:5047) step: A goblin fighting **in a group**, any type | say: - | expect: The reworded lines must still read correctly *with* company -- that is the half a deletion would have got for free and a rewrite has to earn. If any of the seven now sounds wrong in a crowd, say which
- [ ] `GB42` (qa.md:5048) step: Count the barks across a long fight | say: - | expect: **Still 92 nodes**, 105 distinct lines with the vanilla ones. Nothing was removed: four banks would have been thinned by deleting the seven, and bank size is the whole defence against repetition

## 2 Montserrat (181)


**01 Grove Exterior**

- [ ] `KM5` (qa.md:2095) [eyes + save] step: **Regression.** Attack a calmed snakebreed during the sentry's parley | say: - | expect: The fight comes back, and **no** Karma change. You gave no word, and the same relay fires if you simply refuse him
- [ ] `KM6` (qa.md:2096) [eyes + save] step: **Regression.** Refuse the sentry outright, or close his conversation | say: - | expect: Hostile, no Karma change
- [ ] `TR1` (qa.md:2106) step: **The reported row.** Let the sentry hail you, then force-attack a calmed snakebreed while the conversation is open | say: - | expect: The whole garrison comes back at you and the three gate packs spawn, exactly as if you had attacked the sentry. Before this it took the hit, did not fight back, and nothing noticed
- [ ] `TR2` (qa.md:2107) step: Let him hail you with an assassin still alive nearby, and just talk | say: - | expect: Nothing attacks you. The parley pacifier now covers `Assassin`, which the accept block always did and it did not
- [ ] `GR1` (qa.md:2137) step: **The reported row.** Fight to the gates, then let the sentry hail you and hold the conversation open | say: - | expect: Nothing attacks you while you talk. Before this, any Viper, Crusher or Summoner still alive kept swinging, because the pacifier named six creatures that do not exist and one that does
- [ ] `GR2` (qa.md:2138) [eyes + save] step: Accept the invitation and watch the gate yard as you are taken | say: - | expect: The whole garrison is standing down, not just the plain snakebreed
- [ ] `GR4` (qa.md:2140) step: **Regression.** Refuse the sentry, or attack him | say: - | expect: The whole garrison comes back at you, including the Vipers and Crushers, and the three gate packs spawn. `sentry draws` had the same half-matching list
- [ ] `SN2` (qa.md:2652) step: Take it through | say: - | expect: He demands your steel exactly as before, and you are delivered. Nothing about the route changed
- [ ] `SN3` (qa.md:2653) step: Start again and name the trap | say: *"This is a trap, but I suppose I have no choice."* | expect: He answers *"I was told to bring you up alive..."* and does **not** reassure you. Then you can go on, or still draw
- [ ] `SN4` (qa.md:2654) step: **Regression.** Run the Outwit 6 bluff, and the Demokin or Sylvant line | say: - | expect: Both unchanged, both still deliver you armed or unsearched as before
- [ ] `SN5` (qa.md:2655) step: **Regression.** Pick the fight instead, at every step including the new node | say: - | expect: `sentry draws` fires every time. There is still no node you can get stuck in
- [ ] `CV12` (qa.md:3343) step: **`01 Grove Exterior`, not yet visited**: with Cortes as a companion, let his remark fire twice | say: - | expect: *"I yearn to find the treasure. Let us return to our quest."* first, then *"Keep that madman Cervantes away from me."* -- **and control returns both times.** The remark plays inside a non-interactive sequence and each entry carries its own end; one that did not would freeze you exactly like the Cathar hang

**01 Grove Exterior (first of his exit points)**

- [ ] `CF1` (qa.md:3306) step: Take **Cortes** as a companion with a **female** character, then reach the point where he has to leave: the Montserrat grove, Montaillou's hamlet, the Titan village, the Crypt entrance, the Heart entrance, the Mountain Pass or the Plains | say: - | expect: **He says goodbye**, in the line recorded for a woman. In the shipped game he leaves without a word
- [ ] `CF2` (qa.md:3307) step: **The regression row.** The same with a **male** character | say: - | expect: **Unchanged**, exactly the farewell that always played. The branch tests for *female* and falls through to the male line, so a male character cannot be affected
- [ ] `CF3` (qa.md:3308) step: Either gender: check he actually goes | say: - | expect: He is still released from the party and still walks off. `CReleaseCompanionAction` and the sequence around it were not touched; only the line he speaks is now chosen

**01 Grove Exterior or 02 Druid Council Level1**

- [ ] `SB1` (qa.md:7490) **NEW** [eyes + save] where: Grove Exterior or Druid Council Level 1, a save that has not entered it | steps: Fight a Snakebreed Summoner | pass: It casts, says a summoning line, and snakebreed appear beside it. They vanish on their own about a minute later | new: True
- [ ] `SB2` (qa.md:7491) **NEW** [eyes + save] where: The same | steps: Kill the Summoner while its brood lives | pass: The log says the brood unravels, and every summoned snakebreed on the map is gone. Ordinary snakebreed are not | new: True
- [ ] `SB3` (qa.md:7492) **NEW** [eyes + save] where: The same, peaceful route | steps: Take Sahar's ring or the parley while a brood is out | pass: The summoned snakebreed stand down with the rest | new: True

**02 Druid Council Level1**

- [ ] `RT7` (qa.md:2079) step: **The great door.** Escape the cell up the stair so Level 1 is first entered from below, then try the great door switch | say: - | expect: It works and the exit polygon is there. Before this you were forced out through the sanctum
- [ ] `WA1` (qa.md:2656) step: Enter Level 1 by **fighting**, clear the hall and the pack beyond it, then talk to the wounded assassin | say: - | expect: *"You are late. They have gone on without me."* His original line, unchanged, because now it is true
- [ ] `WA2` (qa.md:2657) step: **The row that matters.** Get delivered to the pen, escape by the drain, then find him with his own side still alive nearby | say: - | expect: *"They can see me from there. I am not worth the walk."* If he says *"gone on without me"* while they are standing there, the gate did not take
- [ ] `WA3` (qa.md:2658) step: From either opening, ask him everything | say: - | expect: The same eight replies, the same answers, the same Speech 40 and Demokin branches. The two openings differ only in their first line
- [ ] `WA4` (qa.md:2659) step: Talk to him, walk away, come back | say: - | expect: *"Still here? Finish it, or go."* -- the return node, from either opening
- [ ] `WA5` (qa.md:2660) step: **The thing that used to be invisible.** Click him on a save where the hall ambush is alive and unsprung | say: - | expect: He is reachable and says something. He used to do nothing at all, with no way to tell him from scenery

**02 Druid Council Level1; 01 Grove Exterior**

- [ ] `MS1` (qa.md:7516) **NEW** [eyes + save] where: Montserrat peaceful route, a save that has not entered Druid Council Level 1 | steps: Take Sahar's ring, then walk back through Level 1 and the Grove | pass: No snakebreed or assassin attacks you, including the group in the hall and its runner; the wounded assassin still talks | new: True

**02 Druid Council Level2**

- [ ] `PQ1` (qa.md:1974) step: **The reported row.** Take her ring, then walk east | say: - | expect: The wooden posts are open. Before this only killing her opened them, because the only thing that opens them is Brother Montgomerie's tree and he never appears on this route
- [ ] `PQ2` (qa.md:1975) step: **She says no.** Ask her to send you north | say: - | expect: A refusal, not the ring. *"No. I have no wagons left, no sisters to spare..."*
- [ ] `PQ3` (qa.md:1976) step: **A talker.** Speech 50 or better | say: - | expect: *"You need a courier more than you need a corpse"*, then she asks why you would arrive. `IN 7+` or `CH 7+` answer it best
- [ ] `PQ4` (qa.md:1977) step: **Her own orders.** Outwit 9 | say: - | expect: She makes you name who gave them. `Outwit 10` names him
- [ ] `PQ5` (qa.md:1978) step: **The payoff.** Reach `56 she is satisfied` by either route | say: - | expect: She names the pass above Montaillou, and an old man east of here. New information; the route never gave you any
- [ ] `PQ7` (qa.md:1980) step: **Lose it on purpose**, once from each of the five nodes | say: - | expect: She ends the parley and the fight starts. **One strike** -- there is no second attempt
- [ ] `PQ8` (qa.md:1981) step: **The keypress.** Press Escape at her refusal | say: - | expect: The conversation closes and **nothing attacks you**. She can be hailed again. 0.79.9 shipped the opposite of this
- [ ] `PQ9` (qa.md:1982) step: **No levers at all.** Speech under 50, Outwit under 9, Barter under 50, never met Pau | say: - | expect: Two unmarked replies, the explicit fight, and the way out. Say if this reads as a dead end rather than a choice -- *Say if it reads as a dead end*
- [ ] `PQ10` (qa.md:1983) step: **The tell.** Look at the icons on her replies | say: - | expect: The safe and the fatal reply look identical. If one is marked and the other is not at any node, that is the bug this release fixed coming back
- [ ] `PQ11` (qa.md:1984) step: **Regression.** Her opening line | say: - | expect: Ends *"...while you were lying in my cellar."* She should never sound like she is helping you decide
- [ ] `PQ12` (qa.md:1985) step: **The pop.** Walk into the sanctum from the Grove, and again from the prison stair | say: - | expect: She is already standing on the step. Before this she was created by a trigger 230 units away and appeared in front of you
- [ ] `PQ13` (qa.md:1986) step: **She holds her ground.** Watch her before speaking, and again after | say: - | expect: She stays on the reliquary step and turns to watch. She used to wander up to 110 units, which also contradicted her own lines
- [ ] `RD1` (qa.md:1992) step: **The row that proves the release.** Meet Sahar | say: - | expect: She is red. SB1 in 0.80.0 and SB1b in 0.80.2 both failed this; the texture is now repainted rather than remapped -- *The row that proves the release*
- [ ] `RD3` (qa.md:1994) step: **Regression.** Watch her idle, walk, attack, cast and die | say: - | expect: All play normally. Her descriptor still points its eight animation paths at `Snakewoman tough/`, and only the texture bytes changed
- [ ] `RD4` (qa.md:1995) step: **Regression.** Her shading in motion | say: - | expect: Folds, scale edges and shadows look as they always did. Only hue and saturation moved; lightness was untouched, worst drift 0.0000 over 1,771 samples
- [ ] `RD5` (qa.md:1996) step: Watch for a missing or black texture on her at any camera distance | say: - | expect: None. If one appears, the MIP chain is the suspect: the shipped texture has one level and so does the replacement
- [ ] `GH1` (qa.md:2004) [eyes + save] step: **The reported row.** Accept Sahar's ring | say: - | expect: The garrison stops being hostile and **stays where it is**. Before this it was deleted on the spot the instant you agreed
- [ ] `GH2` (qa.md:2005) step: Walk among them afterwards | say: - | expect: They ignore you. They are still armed, still in the abbey, and still holding it
- [ ] `GH3` (qa.md:2006) [eyes + save] step: **Regression.** Attack one of them after the stand-down | say: - | expect: `truce broken` still fires: they turn on you, 100 Karma, once only
- [ ] `ST2` (qa.md:2009) step: **Regression.** Fight her | say: - | expect: Unchanged. The canned AI only handles the talk message; her patrol, pursue and attack AI are untouched
- [ ] `RL1` (qa.md:2034) step: **The rally.** Fight Sahar and her garrison | say: - | expect: They hit harder than the same snakebreed elsewhere: +15 AC and +25 to each offensive damage percent
- [ ] `RL2` (qa.md:2035) step: Break the truce after taking the ring, and fight | say: - | expect: The same rally applies -- it hangs off `truce broken` as well as `sahar fights`
- [ ] `RL3` (qa.md:2036) step: **Kill Sahar with her garrison still standing, and keep fighting** | say: - | expect: They get **measurably weaker**. If they do not, `CRemoveCharacterModifierFromCharacterAction` did not fire -- it has one shipped use in the whole game, in a test map -- and the rally must be cut. **Say so before anything else** -- *Say so before anything else if they do not weaken*
- [ ] `SC3b` (qa.md:2041) step: **The 0.79.9 repair.** Open her conversation, close it with Escape, walk up and click her | say: - | expect: It reopens. 0.79.9 claimed this and shipped it into her *death* script, so it has never worked
- [ ] `SC4` (qa.md:2059) [eyes + save] step: **The ring.** Take the ring, leave, then come back and click her | say: - | expect: `60 the ring is on your hand` -- *"Still here. The ring says what you are and the road says where."* Choosing `<Draw.>` there should cost **100 Karma**, because it fires `truce broken`
- [ ] `SC7` (qa.md:2062) step: The escort route, for the camera | say: - | expect: Arriving before Sahar, the view is framed on the scene rather than leaving her a small shape 462 units away. **If the camera sticks after the conversation, say so** -- it is activate-only, like 108 of the game's 115 camera attractors, and a release is one line
- [ ] `SC8` (qa.md:2063) [eyes + save] step: **Regression.** Refuse her outright with `<Draw.>` from her opening node | say: - | expect: The fight starts as before, via `sahar fights`, with no Karma penalty -- that is refusing a parley, not breaking a truce
- [ ] `RT3` (qa.md:2075) [eyes + save] step: **The one thing here that was measured and not proven.** Watch the sanctum's own survivors in particular | say: - | expect: They should reach `rout exit L2` and vanish. Its marker is the only one of the three with no spawn point near it, so **if they jam, say so** and the marker moves -- *Death route only now; on the ring route they hold the abbey*
- [ ] `RT10` (qa.md:2082) [eyes + save] step: **Montgomerie, which this release did not change.** Kill Sahar and wait | say: - | expect: He comes out, says he will not last, names Brother Michel, unlocks the Plains on the world map and dies. **If he does not appear, say so** -- the files say the only reachable branch reveals him, and if that is wrong it is unfound
- [ ] `KM1` (qa.md:2091) [eyes + save] step: Note your Karma, take Sahar's ring, then attack her | say: - | expect: Karma drops by exactly **100**, once. She and anything still standing turn on you
- [ ] `KM2` (qa.md:2092) [save] step: Keep hitting her after that | say: - | expect: **No further Karma loss.** The relay is `Trigger Only Once=1`; if it drops again the penalty is farmable
- [ ] `KM7` (qa.md:2097) [eyes + save] step: **Regression.** Kill Sahar the ordinary way, without taking the ring | say: - | expect: No truce to break, so no Karma penalty from this release
- [ ] `TR7` (qa.md:2112) [save] step: After breaking the truce, check whether you still have the ring | say: - | expect: You do. Confiscating it would close Machiavelli's two replies and the Crypt assassin's scene, which is deliberately not what this release does
- [ ] `BM7` (qa.md:2577) [eyes + save] step: **Adjudication, not a bug.** Peaceful route, no kills in the sanctum | say: - | expect: Brother Montgomerie does **not** appear, and nothing waits on him. This is deliberate
- [ ] `RL3` (qa.md:2729) [eyes + save] step: **Sahar herself** | say: - | expect: **Stays where she is, alive.** She is not in the roster, deliberately: removing her would flip `Snakebreed dead relay` and summon Brother Montgomerie as a side effect of accepting a ring
- [ ] `RL5` (qa.md:2731) [eyes + save] step: **Regression.** Check the ring, the Montaillou quest state and her balloon | say: - | expect: All unchanged
- [ ] `SL3` (qa.md:2741) step: Reach Sahar having **fought** your way in | say: - | expect: Her opening ends *"I had wagons for this once, and sisters I could spare. You have spent both on your way in."*
- [ ] `SL4` (qa.md:2742) step: On that same character, look for a peaceful reply | say: - | expect: There is still none, and that is deliberate. SL3 is the line that tells you why
- [ ] `SL5` (qa.md:2743) step: **Regression.** Ask her about the master, the Crown and the monks | say: - | expect: All three answers unchanged
- [ ] `SL6` (qa.md:2744) step: **Regression.** Fight her | say: - | expect: Unchanged, and her death still routs the garrison
- [ ] `MP3` (qa.md:2754) [eyes + save] step: **Regression.** Reach Sahar and fight her instead | say: `<Draw.>` | expect: Unchanged: she fights, and on her death the garrison routs exactly as before
- [ ] `MP4` (qa.md:2755) [eyes + save] step: **Regression.** Check you still receive the ring | say: - | expect: `Sahar Ring` in inventory, once, and act 5's assassins still read it as safe conduct
- [ ] `MP5` (qa.md:2756) [save] step: Check the Montaillou quest after taking the ring | say: - | expect: Still advances, as before
- [ ] `MP6` (qa.md:2757) step: **Machiavelli.** Reach Sahar with Outwit 7 but without ever taking Machiavelli's task | say: - | expect: The *"I carry Machiavelli's word"* reply **does not appear**
- [ ] `MP7` (qa.md:2758) step: Same, but after taking Machiavelli's task in the Temple District | say: - | expect: The reply appears, on both her opening node and her delivered-prisoner node
- [ ] `MP9` (qa.md:2760) step: Same, as a **delivered** prisoner | say: - | expect: *"Then send me north"* is offered on that node too, so the Outwit line costs nothing -- *'Then send me north' now leads to her refusal (0.82.0).*

**4 Animal Cave**

- [ ] `QS1` (qa.md:1916) [save] step: Kill the Wasp Queen on a fresh `4 Animal Cave`, with your own damage on her | say: - | expect: **Two** Wasp Stingers, as one stack of 2 -- the item merges. One is the defect this release fixes; zero means you never damaged her, since the drop is gated on `CWasDamagedByPlayerAction`

**4 Animal Cave (Grove wasp nest)**

- [ ] `PM24` (qa.md:1354) [eyes + save] where: Grove, the second cave (wasp nest), fresh | steps: Enter; the hover at the mouth; go to the deep west chamber | pass: The cave loads; *"The floor of the cave is paper..."* a second after arriving; a cursed wasp twice the size, named Wasp Queen, 200 HP; two stingers on death. **Signed off as passing in 0.11.0 while she dropped one** -- her can said `Number of items to generate=1` from the day she was built. The row named the right number; nobody counted them. **Count the stingers.** Fixed in 0.83.2

**4 Undercroft**

- [ ] `PM13` (qa.md:1340) where: Any of PM7-PM11, then walk back down | steps: - | pass: The pen state persists; no second setup; no timer restart
- [ ] `SC2` (qa.md:2057) step: **The warden.** Talk to him in the cell, close the conversation, and watch him | say: - | expect: He stands still on his stool. No skating, and no drifting west into Brother Pau's cell door. Click him again and he talks
- [ ] `RT6` (qa.md:2078) step: **The burned scene.** Fight in the front door, go down the prison stair before ever being captured, look around, leave, then surrender to the sentry | say: - | expect: The cell block is empty on the early visit, and the **real scene still plays** when you are delivered: locked door, jailer, Brother Pau, the 45/75/100 beats. Before this the early visit spent the one-shot and the delivery woke you in an unlocked, empty cell
- [ ] `RT8` (qa.md:2080) step: **Regression.** Attack the warden and let him fight | say: - | expect: He is hostile, auto-targetable, and swings. His `Valid Targets` and `Enemy` category are now restored explicitly
- [ ] `RT9` (qa.md:2081) [eyes + save] step: **Regression, 0.79.7.** Kill Brother Pau | say: - | expect: Karma drops by exactly 200. The array that holds that penalty had its count declared in the wrong place
- [ ] `KM4` (qa.md:2094) [eyes + save] step: **Regression.** Talk to Pau and leave him alive | say: - | expect: No Karma change, and his drain line still works
- [ ] `WD1` (qa.md:2121) step: **The reported row.** Take the drain out of the cell, come up by the stairs, walk back to the warden and click him | say: - | expect: He draws on you. The stair assassin draws, the reinforcements spawn and the floors above are alerted. Before this he said *"Still here. Good. Sit."* to your face
- [ ] `WD2` (qa.md:2122) step: Pick the lock, pass the Sneak roll, then come back and click him | say: - | expect: The same. `Fixt slipped out` is the other quiet escape and is guarded identically
- [ ] `WD3` (qa.md:2123) step: **Regression, and the row that matters.** Click him while you are still in the cell | say: - | expect: `3 still here`, unchanged, with all five replies including Speech 40 and Charisma 7. **If he draws on a prisoner who is still behind bars, the guard is inverted** -- *If he draws on a prisoner still behind bars, the guard is inverted*
- [ ] `WD5` (qa.md:2125) step: **Regression.** Force the pins, or get caught picking the lock | say: - | expect: Hostile as before, by the same relay. Nothing should fire twice or spawn reinforcements twice
- [ ] `WD6` (qa.md:2126) step: Escape by the drain and go straight up the stairs without approaching him | say: - | expect: The abbey is still calm. The guard fires on the click, not on the escape
- [ ] `PN1` (qa.md:2153) step: **The row the release is for.** Get delivered to the pen on a character who has never been in it, and look at the warden | say: - | expect: He is sitting on his stool across the room, in the open. Before this he stood inside the wall beside the cell door
- [ ] `PN2` (qa.md:2154) step: Click him from inside the cell | say: - | expect: His conversation opens, `1 bars` or `3 still here`. His reach is now 320 against the 298 from the stool to the bars. **If nothing happens, say so** -- the fallback is a click-poly at the bars, which is what `cell pins` and `cell drain` already are
- [ ] `PN3` (qa.md:2155) step: **Regression.** Wait in the cell without touching anything | say: - | expect: 45s a glance and a bark, 75s he opens the conversation himself, 100s he escorts you up. All three anchor on him by name, so none depends on where he stands
- [ ] `PN4` (qa.md:2156) step: **The second row the release is for.** Ask Brother Pau about the drain and take either closing reply | say: - | expect: A **Secret Icon appears over the grate** in your cell. Before this you were told it existed and shown nothing
- [ ] `PN5` (qa.md:2157) step: Then click the grate | say: - | expect: You go down the drain and come up at `Drain Out`, abbey calm. Unchanged, this is only about finding it
- [ ] `PN6` (qa.md:2158) [eyes + save] step: **Regression.** Find the drain with Perception 7 instead, without asking Pau | say: - | expect: The icon appears, the secret-found sound plays and you get the **25 experience points**. Being told by Pau should pay nothing
- [ ] `PN7` (qa.md:2159) step: **Regression.** The other four ways out of the pen | say: - | expect: Speech 40 or Charisma 7 through the warden, Strength 8 on the pins, Lock Pick 40 then Sneak 30, and doing nothing. Only the two loud ones turn the abbey hostile
- [ ] `HW2` (qa.md:2636) step: **What t=75 is protecting.** In that first minute, go to the east bars and talk to Brother Pau | say: - | expect: You have time for his whole tree, the drain included, before the warden arrives
- [ ] `HW3` (qa.md:2637) step: On a Speech 40 or Charisma 7 character, take his offer | say: - | expect: He walks you up. You arrive in Druid Council Level 2 and the abbey is calm. This route was unreachable until now
- [ ] `HW6` (qa.md:2640) step: Escape by the drain, the pins or the lock before 75 seconds | say: - | expect: He never walks over, and no conversation opens behind you
- [ ] `UC7` (qa.md:2675) step: Wake in the pen and walk to the east bars | say: - | expect: Pau speaks **without being clicked**, and he is visibly behind bars in a compartment of his own with its own door -- not standing in the open beside the cells
- [ ] `UC8` (qa.md:2676) step: After that conversation ends, click Pau again | say: - | expect: *"Still here. Good..."* -- **not** the opening line a second time. If he repeats it, the series swap did not take
- [ ] `UC9` (qa.md:2677) step: Try to reach Pau by clicking him from the far side of your cell | say: - | expect: You walk to the bars and talk, or you stop at the bars. Either is fine; being teleported or stuck on the geometry is not
- [ ] `UC10` (qa.md:2678) step: Walk south through the cellar after escaping by the drain | say: - | expect: A dressed larder: crates, barrels, litter. Nothing floating, nothing inside a wall, nothing overlapping
- [ ] `UC11` (qa.md:2679) step: Open the chest down there | say: - | expect: It opens, pays loot scaled to your level, and does not re-open for a second payout
- [ ] `UC12` (qa.md:2680) step: **Crash check.** Simply enter the Undercroft | say: - | expect: It loads. Pau's door was a `Door2` carrying `Cur Sequence=Idle`, an animation that model does not have -- *Covered by simply playing the route.*
- [ ] `LE3` (qa.md:2690) step: **Regression.** Walk the delivered route through to Sahar without escaping at all | say: - | expect: Unchanged from 0.71.6
- [ ] `AF4` (qa.md:5577) step: In `4 Undercroft`, cross `guard room poly`, leave the room, cross it again | say: - | expect: It responds on the later crossing as well as the first

**4 Undercroft (cell)**

- [ ] `PM7` (qa.md:1333) where: In the cell | steps: Click the door | pass: Locked; with Lockpick 35 it opens; the guard room, the stair, Level 1's south-west room
- [ ] `PM8` (qa.md:1334) where: In the cell, ST 8 | steps: Click the floor by the door's pins | pass: *"The lower pin shears..."*, the door opens, the handler attacks; with ST below 8, *"Old iron, old stone"*
- [ ] `PM10` (qa.md:1336) where: In the cell | steps: Talk to Brother Pau through the bars, ask how to get out | pass: `20 drain`: it *"comes up in the passage by the stair, behind where that one sits"*. Click the straw: *"...an iron grate over darkness... The grate lifts."*, a fade, and you come up in the stair passage with the handler's back to you (`27 drain out`). Pau's door stays locked
- [ ] `PM10b` (qa.md:1337) where: In the cell, PE 7, without talking to him | steps: Click the straw | pass: The same as PM10, unaided: up in the stair passage behind the handler. Below PE 7 and untold, only *"<Straw, old and flat, over a floor that is older.>"* and nothing happens

**4 Undercroft then 02 Druid Council Level2**

- [ ] `PQ6` (qa.md:1979) [eyes + save] step: **The monk.** Speak to Brother Pau in the cells, then reach her | say: - | expect: A fifth opening, gated on having met him rather than on a stat

**4 Undercroft to 02 Druid Council Level1**

- [ ] `UC1` (qa.md:2669) [eyes + save] step: **The row that matters.** Pick the cell lock, cross the warden's room and pass the Sneak 30 check -- the balloon says you slip past -- then go up the stairs into Level 1 | say: - | expect: **The abbey is calm.** Nothing aggros. If Level 1 turns on you, this release did not take: that is exactly the 0.71.7 bug
- [ ] `UC2` (qa.md:2670) [eyes + save] step: Same run, but fail the Sneak check and let the warden catch you | say: - | expect: Level 1 **is** hostile. The loud half still works, which is what 0.71.7 was for
- [ ] `UC3` (qa.md:2671) [eyes + save] step: Break the pins with Strength 8+ instead | say: - | expect: Hostile above. Unchanged
- [ ] `LE4` (qa.md:2691) step: **The one to watch.** Play the loud route all the way out | say: - | expect: Harder than before, deliberately. None of this had ever run, so if anything is now unwinnable rather than merely hunted, that is worth reporting

**Animal Den**

- [ ] `PM14` (qa.md:1341) where: The Animal Den | steps: Enter | pass: Vanilla: three bears, no door

**Druid Council Level 2**

- [ ] `MS11` (qa.md:1302) where: Level 2, west chest (1143,365) | steps: Open it | pass: Two assassins fade in a second later; at Lockpick/Disarm 35+ the needle line and no assassins
- [ ] `MS14` (qa.md:1305) [eyes + save] where: After Sahar | steps: Kill everything near Montgomerie | pass: He speaks (vanilla gate). Templar: *"I am of the Temple, brother"*; journal: `21 the captain`
- [ ] `MS15` (qa.md:1306) where: Level 2 hovers | steps: Altar (3900,2200), the dead at (3975,2365), the Inquisitor at (2685,1020) | pass: The reliquary line; the missing-monks line; Inquisitor IS sees the sealed order

**Druid Council Level 2 (Montgomerie)**

- [ ] `MS1` (qa.md:1292) where: Montgomerie | steps: Reach `45 prophecy 2` | pass: *"How long ago did they come?"* plays the voiced `60 not long`, then Michel

**Druid Council Level 2 (sanctum)**

- [ ] `MS13` (qa.md:1304) where: Sahar at 60% and 25% | steps: Fight her | pass: *"To me!"* and two assassins at the threshold (three if MS9's runner got through); at 25% the heal effect and *"The Master is not done with me"*
- [ ] `PM15` (qa.md:1345) where: Delivered, arrive at Sahar (escort or walk) | steps: - | pass: *"You walked in. Good. It saves rope"*; the offer reply present; a fighter who walked in gets *"You are late"* as before

**Druid Council Level1**

- [ ] `MS6` (qa.md:1297) where: Level 1, y=1700 | steps: Cross the hall southward | pass: `<Behind you...>` and three assassins fade in north of you. With Sneak 40+: nothing
- [ ] `MS7` (qa.md:1298) [eyes + save] where: Level 1 (2000,1900) | steps: Click the man in black among the dead | pass: Laughs; who (Speech 40 / *"Ask the snakes"*), where, why; Demokin and Saladin lines if applicable; Finish him -> pain sound, corpse, polygon gone, +100 XP; questions +150 XP once
- [ ] `MS8` (qa.md:1299) where: Level 1, before the inner door (y~2800) | steps: Cross it | pass: Poison and the needle line; at Find Traps 35+ the tripwire line and no damage
- [ ] `MS9` (qa.md:1300) where: Level 1 (2450,2450) | steps: Approach | pass: One assassin breaks and runs for the inner door and vanishes there
- [ ] `MS10` (qa.md:1301) where: Level 1 hovers | steps: Barricade at the entrance, jailor body (2312,2450), a candle stand (2479,1263), the druid gate | pass: Balloons; jailor and candles have PE 7+ lines; the gate reads four ways (Wielder / Sylvant / IN 6 or Educated / plain)
- [ ] `MS32` (qa.md:1323) [eyes + save] where: Montserrat Level 1 needle trap, Find Traps below 35, fresh map | steps: Walk the strip before the inner door | pass: Poison, the generic trap message, and *"<Something gives under your foot...>"* over the character
- [ ] `PM19` (qa.md:1349) where: Delivered, quiet escape (lock + Sneak, or drain), walk Level 1 | steps: - | pass: Packs passive with the Keep-walking click
- [ ] `PM20` (qa.md:1350) where: Delivered, loud escape (pins, or caught) | steps: Walk Level 1 | pass: Packs that spawn after are hostile

**Druid Council Level1 / 4 Undercroft**

- [ ] `PM12` (qa.md:1339) where: Level 1, never delivered | steps: Walk down the stair in the south-west room | pass: The undercroft: two cells, doors closed and unlocked, no handler, no monk; the stair hover reads

**Druid Council Level1 to Level2**

- [ ] `SC1` (qa.md:2056) step: **The reported row.** Come up the prison stair into Level 1, cross to Level 2 and head east toward the sanctum | say: - | expect: She stops you. Before this the tripwire covered 271 units of a 1,974-unit gap, so this approach missed it and she was never spawned -- an empty chamber

**Gate District, Quinn (after Montserrat)**

- [ ] `NR6` (qa.md:3752) where: **Quinn.** Take the ask to Quinn in the Gate District | steps: - | pass: He knows the affliction, explains nightshade does not grow south of the mountains, and points you at a woman in Montaillou -- asking you not to say he sent you. Try this from several of his greetings; the reply is on **7** of his hubs -- *0.93.4 put the reply on more of his hubs, so 7 is now a floor.*
- [ ] `NR7` (qa.md:3753) [eyes + save] where: Check the journal after NR6 | steps: - | pass: It names Montaillou and the unlicensed woman, not a vague "find an ingredient"

**Grove Exterior**

- [ ] `MS3` (qa.md:1294) where: Grove | steps: Walk the ruins | pass: Packs are mixed: snakebreed, a human assassin in most packs of three, a Summoner in packs of four. One assassin near (2650,1150) calls *"The Scion! To me!"* on his first wound and two packs arrive
- [ ] `MS4` (qa.md:1295) where: Grove, negative | steps: Kill the sentry in one blow | pass: No call, no reinforcements
- [ ] `MS5` (qa.md:1296) where: Grove hovers | steps: Click the campfire (near 4400,3400), the dead snakebreed at the gate | pass: Balloons; the campfire's second line at PE 7+

**Grove Exterior (gate)**

- [ ] `MS2` (qa.md:1293) [eyes + save] where: Grove gate fight (2730,705) | steps: Click the knight | pass: `<...shield still on his arm...>`; Read -> three entries -> Take. Second click: `2 taken`, Read it again offered, Take not
- [ ] `PM1` (qa.md:1327) where: Grove, fresh Montserrat, walk to the gate | steps: Enter the gate area | pass: The sentry appears passive and *"Far enough..."* opens on him; no pack attacks during the talk
- [ ] `PM2` (qa.md:1328) where: PM1, *"I am not. <Draw.>"* or Escape | steps: - | pass: He draws, *"The Scion! To me!"*, both reinforcement packs come (Tier 4 unchanged)
- [ ] `PM3` (qa.md:1329) [save] where: PM1, *"Take me to your captain"* -> *"Take it"*, carrying a named weapon and a rolled magic one | steps: - | pass: Every weapon and all ammunition gone from the inventory; fade; wake in the den at the back
- [ ] `PM4` (qa.md:1330) [eyes + save] where: After PM3, get out and return to the gate | steps: Look at the ground by the sentry | pass: The named weapon itself, a plain base for each rolled one, and two good weapons; the garrison passive, *"Keep walking, Scion"* on a click
- [ ] `PM5` (qa.md:1331) where: PM1 with Outwit 6 | steps: The armed reply | pass: Delivered with everything kept
- [ ] `PM6` (qa.md:1332) where: PM1 as Demokin or Sylvant | steps: *"Look at me..."* | pass: Delivered unsearched

**Grove Exterior, Druid Council, Clan of the Hand/Skull, Cave 2**

- [ ] `SM1` (qa.md:3364) step: Fight a **Snakebreed Summoner** in act 2 (Grove Exterior, the Druid Council, Clan of the Hand or Skull, Cave 2) and let it summon | say: - | expect: A taunt appears as it casts -- *"Come, my brood. Come."*, *"We are many. You are one."*, *"The nessst wakessss."*, or *"<It calls, and the dark answers>"*

**Inquisition Chambers (Raphael)**

- [ ] `IQ6` (qa.md:2886) [eyes + save] step: **Regression.** Take the report option and finish the thread | say: - | expect: Unchanged. `330 return from montserrat` already completes the quest this release can finally start

**Montserrat / Montaillou**

- [ ] `WD8b` (qa.md:4037) step: **Mid game, mojo 7-16.** Montserrat, Montaillou | say: - | expect: All six slots now, up to **Rare** -- 22 live enchantments. Still nothing Very Rare or Unique -- *Enchantment counts moved with later cloak additions; the slot and rarity ceiling are what to check.*

**Montserrat grove; 04 Maw of the Assasin (act 8)**

- [ ] `SP4a` (qa.md:7705) where: Montserrat grove, then an Assassin Master in the Assassins' caves | steps: Wound one | pass: One patch, once each, as `SP1`. A spellcaster that never closes to melee should still drop one when hurt -- *Two halves in two acts.*

**Montserrat, then Raphael**

- [ ] `IQ5` (qa.md:2885) step: Go to Montserrat, speak to Brother Montgomerie, then come back to Raphael | say: - | expect: The new option is **gone** (Montgomerie advances Javier's quest past the state the option is gated on) and the existing report option is there instead -- *Fight route only: Montgomerie never appears on the peaceful route.*

**Patron, after Montserrat**

- [ ] `BM3` (qa.md:2573) step: **The row that stops BM1 going too far.** Fight through Montserrat, meet Montgomerie, then report | say: - | expect: The original lines, naming him, exactly as before
- [ ] `BM4` (qa.md:2574) step: On the peaceful route, hand your patron Sir Tomas' journal and continue | say: - | expect: You come back to the **assassin** version, not the Montgomerie one. This was the leak the first two passes missed

**Port District tavern (Barcelona), after the Undercroft**

- [ ] `RT5` (qa.md:2077) [eyes + save] step: **Then check Barcelona.** After doing RT4, go to the Tavern in the Port District | say: - | expect: **One** Cortes, not two. Closing the jailer's conversation used to fire the Barcelona Cortes cloner

**Port District tavern, Barcelona (after Montserrat)**

- [ ] `NR4` (qa.md:3750) [eyes + save] where: **The ask.** After Montserrat, return to the drunkard | steps: - | pass: He admits he has been drinking since the news from the abbey and asks you to see Quinn. The journal gains `Gather Nightshade Root for Quinn`, which in vanilla had no states and could never appear
- [ ] `NR5` (qa.md:3751) where: Decline him (*"Drink less."*) | steps: - | pass: Conversation ends, no quest, and the ask is still offered next time

**anywhere in the act**

- [ ] `RD2` (qa.md:1993) step: **Regression.** Any other snakebreed -- boss, summoner, viper, the garrison | say: - | expect: Still green. Only her forked mesh was repainted; the six cans on the donor model are untouched
- [ ] `RL4` (qa.md:2037) step: **Regression.** Snakebreed anywhere outside her sanctum | say: - | expect: Unchanged. The rally names only the four `sahar fights` enumerates, in her map
- [ ] `MA6` (qa.md:2047) [save] step: Check the journal after killing her | say: - | expect: **No new entry.** The outcome is carried by player-scoped scripting variables, not a quest, specifically so a murder does not get a journal line
- [ ] `GR6` (qa.md:2142) step: **Regression.** The wounded assassin, and Brother Montgomerie | say: - | expect: Unchanged. Neither is in any of these lists and neither was touched
- [ ] `GR7` (qa.md:2143) step: Check that nothing in the abbey is pacified that should not be | say: - | expect: The lists gained no new targets. Only the names that matched nothing were corrected, so the undead, the vodyanoi and the wolves in the Grove are exactly as before
- [ ] `MB6` (qa.md:2424) [eyes + save] step: Kill the venom-spitting snakebreed in Montserrat | say: - | expect: A **Snakebreed Venom Sac**, about one in three. Green, veined. The plain and boss snakebreed drop nothing, deliberately
- [ ] `BM2` (qa.md:2572) [save] step: Check the quest log on that route | say: - | expect: *"You have been asked to cross the Pyrenees Mountains"*. No Montgomerie
- [ ] `SM3` (qa.md:3366) step: Watch a summoner that is **not** summoning | say: - | expect: No summoner taunt. These four lines fire only on the summon, unlike the shared and drone banks
- [ ] `SM4` (qa.md:3367) step: Fight ordinary Snakebreed, Venom and Boss variants | say: - | expect: Their barks are exactly as before. Only the three summoner cans changed
- [ ] `BK5` (qa.md:5287) step: Fight Snakebreed, including a Venom and a Boss | say: - | expect: Sibilant throughout; Venom talks poison -- *"Feel it ssspreading?"*; stage directions like *&lt;It rears to its full height&gt;*
- [ ] `BK8` (qa.md:5290) step: Fight `Snakebreed Summoner`, and both PROBE archers | say: - | expect: No bark. All three have an attack slot already in use and were deliberately skipped
- [ ] `FR6` (qa.md:6500) **NEW** where: Each of Sahar's road question, Relican's Montserrat line, Javier's refusal, Machiavelli's Montaillou pay, the vault guard fight | steps: Trigger it, then return | pass: Said or paid once; the save has its flag at 1 | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `QR3` (qa.md:6583) **NEW** where: A Knight of Saladin with *Travel to Montserrat* from Jafar | steps: Reach Brother Montgomerie at Montserrat (or take Sahar's ring) | pass: The quest shows **completed**, and the Temple District siege does not later fail it | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `TZ1` (qa.md:6609) **NEW** where: Visit Torquemada before Montserrat, leave without going near him, finish Montserrat, come back | steps: Walk to his chambers | pass: **One** Torquemada | new: True -- *added after the 1.0 classification*
- [ ] `TZ3` (qa.md:6611) **NEW** where: Before Montserrat, enter and leave several times | steps: Walk to his chambers each time | pass: One Torquemada every time, the invulnerable one | new: True -- *added after the 1.0 classification*
- [ ] `UQ1` (qa.md:6619) **NEW** where: A new game, past Montserrat, in Torquemada's chambers | steps: Challenge him | pass: He has an **attack cursor** and you can hit him; his guards, the guards outside and the jailor and Tithe Inquisitor all fight | new: True -- *added after the 1.0 classification*
- [ ] `UQ10` (qa.md:6628) **NEW** where: Before Montserrat | steps: Visit the chambers and foyer | pass: Nothing changed: Raphael is the ordinary one and nobody confronts you | new: True -- *added after the 1.0 classification*
- [ ] `RB1` (qa.md:6713) **NEW** where: La Calle Perdida, past the Montserrat task (`QuickSave`, whose Relican click is silent) | steps: Click an undead guard, *"Summon your master. I would speak with Lord Relican."* | pass: The guard's talk closes; Relican **walks** to you and stops in front of you; `5 Return Dialogue` opens when he arrives | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `NW1` (qa.md:6756) **NEW** where: Montserrat Level 2, Sahar's offer, any patron | steps: *"<Take the ring.>"* | pass: The world map shows the **Plains**; the patron's Montserrat quest completes and 2,500 XP is paid once. Talk to her again: no *"Which road north?"* | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `MW1` (qa.md:6769) **NEW** where: Montserrat Grove, up the road to the abbey gate | steps: Walk into the gate area | pass: The sentry appears and **walks** toward you; *"Far enough..."* opens when he stops, with him on screen and near | new: True -- *added after the 1.0 classification*
- [ ] `MW3` (qa.md:6771) **NEW** where: Montserrat Level 2, the sanctum, from Level 1 | steps: Walk in | pass: Sahar spawns, walks toward you, and *"1 too late"* opens when she stops | new: True -- *added after the 1.0 classification*
- [ ] `BH1` (qa.md:6783) **NEW** where: Ravine Cave East after Montserrat, Hrargrub at the far end | steps: Hover him | pass: The cursor is talk, not attack; clicking opens *"1 the heir challenges you"* (`BU5`) | new: True -- *added after the 1.0 classification*
- [ ] `CA1` (qa.md:6791) **NEW** where: Ravine Cave East, first entry **after** Montserrat, from Scar Ravine | steps: Walk in and look around the entrance | pass: Only red Butu goblins; **no Khan's goblin ever appears**, so nothing swaps out in view. Note if any red ones pop in after the screen is up | new: True -- *added after the 1.0 classification*
- [ ] `CA3` (qa.md:6793) **NEW** where: First entry **before** Montserrat, no goblin standing | steps: Walk in | pass: The Khan's goblins, posts and the three arguers are there and attack, as `BU1` | new: True -- *added after the 1.0 classification*
- [ ] `CA4` (qa.md:6794) **NEW** where: First entry before Montserrat as a Chum, Blooded or Champion | steps: Walk the cave | pass: The Khan's goblins do **not** attack; the argument still plays | new: True -- *added after the 1.0 classification*
- [ ] `CA6` (qa.md:6796) **NEW** where: CA3 or CA4, then reach Montserrat and come back | steps: Enter | pass: The cave is Butu's at arrival (`BU2`), the Khan's goblins gone | new: True -- *added after the 1.0 classification*
- [ ] `RW1` (qa.md:6802) **NEW** where: Ravine Cave East after Montserrat | steps: Walk from the entrance to Hrargrub without attacking | pass: No red goblin attacks; you reach him and he talks (`BH1`) | new: True -- *added after the 1.0 classification*
- [ ] `WQ1` (qa.md:6850) **NEW** where: Grove, the wasp nest's deep west chamber | steps: Hover and click the Queen; hit her | pass: Quick status and the combat log say **Wasp Queen**, not Cursed Wasp | new: True -- *added after the 1.0 classification*
- [ ] `RM5` (qa.md:7057) **NEW** where: **Regression**, before Montserrat | steps: Click Relican, and again after talking once | pass: First click: his opening; later clicks: the return dialogue, as before | new: True -- *added after the 1.0 classification*
- [ ] `SX1` (qa.md:7103) **NEW** where: Montserrat, a route that calms the snakebreed (Grove, Druid Council 1 or 2) | steps: Hover over and click a calmed one | pass: A **talk** cursor and the same *"sentry passive"* line as before. He is not attacked | new: True -- *added after the 1.0 classification*
- [ ] `SX6` (qa.md:7108) **NEW** where: **Regression**, the Grove gate parley | steps: Attack a snakebreed during the sentry's parley | pass: `sentry draws` as before: the garrison comes back and the gate packs spawn (`TR1`) | new: True -- *added after the 1.0 classification*

## 3 Montaillou (231)


**01 Hamlet Exterior**

- [ ] `TK13` (qa.md:1965) step: Montaillou, Hamlet Exterior, the Pain and Nanghaithya exchange | say: Try to walk away while it plays | expect: **You cannot.** The scene holds the controls for its thirteen seconds and the demons are held with you
- [ ] `RG1` (qa.md:5496) step: As a Knight of Saladin, meet the Montaillou gate guard **before** visiting the church | say: - | expect: The vanilla welcome: *"you are an ally of the Templars - and thus welcome here"*
- [ ] `RG4` (qa.md:5499) step: Leave, and give the guard the same Saladin answer again | say: - | expect: The **cold** version. He still lets you pass; he is no longer pleased about it
- [ ] `RG6` (qa.md:5501) step: As a Knight of Saladin, never speak to the Bishop, and use the guard repeatedly | say: - | expect: The warm welcome every time. The cost is only paid if you introduce yourself
- [ ] `DV1` (qa.md:5635) step: Carrying only the **Ring of the Prophet**, cross the Prophet Polygon in the hamlet | say: - | expect: `4 Ring`: *"You bear a powerful relic, mortal. Something of the prophet Zarathustra's if I'm not mistaken."* In vanilla this played the Amulet's line instead
- [ ] `DV2` (qa.md:5636) step: Carrying only the **Amulet**, same approach | say: - | expect: `4 Amulet`, unchanged: *"Ah, you have a bauble from that accursed prophet."*
- [ ] `DV3` (qa.md:5637) step: Carrying **both** relics | say: - | expect: The Amulet's line. The fork checks the Amulet first, so it wins the tie
- [ ] `DV4` (qa.md:5638) step: Carrying **neither** | say: - | expect: The scene does not trigger at all, exactly as before -- the outer check is unchanged
- [ ] `DV5` (qa.md:5639) step: Fail to kill the Daeva in Montaillou and let it break off | say: - | expect: `3 Undefeated`: *"this exertion has left me ravenous... that lake town has all of my favorite flavors."* In vanilla it left in silence
- [ ] `DV7` (qa.md:5641) [eyes + save] step: In act 1, get **Faust lured to the demon** so it frees itself, then reach the Daeva in Montaillou with **no relic** | say: - | expect: The clone loop stops, the true form comes up, and **the Daeva of Pain arrives and fights it**. HP 900 / AC 200, tagged `Player Friend` -- *Needs the act 1 Inquisition Pit choice: wizard lured to the demon.*
- [ ] `DV7a` (qa.md:5642) [eyes + save] step: Watch exactly where the Daeva of Pain appears on the Faust route | say: - | expect: At the **Giants Cave mouth, (280,260)**, behind you and facing the fight -- **not** inside the shapeshifter. He spawned on the true form's own point until this was caught
- [ ] `DV7b` (qa.md:5643) step: Watch the arrival to the end without acting | say: - | expect: A **cutscene**: camera moves to (421,345), and the two of them trade three barbs -- his, hers naming him **Aeshma**, then his -- before the sequence ends and they fight. He should not be clickable during it -- *She now names him Boruta, not Aeshma (0.99.1).*
- [ ] `DV7c` (qa.md:5644) step: Try to click him during or after the barbs | say: - | expect: Nothing. The inherited `GetCloseThenTriggerAndFight` specifier is gone; on this route he is a combatant, not a conversation
- [ ] `DV9a` (qa.md:5645) [eyes + save] step: On the **lesser** debt route, walk to where your spirit warns you something is ahead | say: - | expect: He is **sitting there**, at (1377,1058), waiting and not fighting. The spirit's warning and the informant are the same beat
- [ ] `DV9b` (qa.md:5646) [eyes + save] step: Talk to him | say: - | expect: `1 the warning`, then `2 the name`. Taking the name sets `Fixt knows Nanghaithyas name`
- [ ] `DV9c` (qa.md:5647) step: Refuse him at `3 declined`, then reach the shapeshifter with Speech 95+ | say: - | expect: **No Speech reply.** The route now needs the name to have actually been given, not merely the demon freed
- [ ] `DV9d` (qa.md:5648) [eyes + save] step: On the **Faust** route, check the wall at (1377,1058) | say: - | expect: Nobody there. The informant seat is gated on the lesser debt **and not** the larger, so the two routes never both fire
- [ ] `DV8` (qa.md:5649) step: Check the true form is killable on that run | say: - | expect: It should die and stay dead. It is the bound template: same race and 2750 XP, with the 20-25 HP/sec heal removed
- [ ] `DV9` (qa.md:5650) step: Instead **break the crosses yourself**, then reach it with **no relic and Speech under 95** | say: - | expect: The loop still breaks and the bound form comes up, but no ally arrives
- [ ] `DV10` (qa.md:5651) step: Break the crosses yourself, then reach it with **no relic and Speech 95+** | say: - | expect: A new reply: *"Nanghaithya. A demon in a Barcelona cell gave me your name, and it owed me the favour."* It opens `2000 using speech`, which was relic-only
- [ ] `DV11` (qa.md:5652) step: **Kill** the demon in act 1 instead, then fight the Daeva with no relic | say: - | expect: Nothing changes. The loop is unbreakable and the fight cannot be finished, exactly as vanilla
- [ ] `DV12` (qa.md:5653) step: Never visit the demon at all, then fight with a relic | say: - | expect: Unchanged vanilla behaviour: `Prophet Polygon` puts up the ordinary healing true form
- [ ] `DV13` (qa.md:5654) step: Watch what happens on the wave where the debt fires | say: - | expect: Expect the last clones to spawn **alongside** the true form. The debt check is first in `Form Relay` but deactivating a relay mid-array may not abort it. Note whether that reads well or badly -- *Judgement row.*
- [ ] `BA26d` (qa.md:5860) [eyes + save] step: Attack the **shepherd's son** in Montaillou | say: - | expect: He screams, `Player hurt the son` and `Make Maury mad for hurting son` activate as in vanilla, and the title is granted
- [ ] `MO1` (qa.md:5953) step: Fresh Montaillou, walk in from the east | say: - | expect: A knight stops you: *"You there! What business do you have in Montaillou?"*; once only
- [ ] `MO2` (qa.md:5954) step: MO1 as an Inquisitor / male Templar / female Templar / Knight of Saladin | say: The matching claim | expect: *"Forgive me Inquisitor"* / *"Forgive me brother"* / *"Forgive me sister"* / *"A Knight of Saladin? ... then you are an ally of the Templars"*; each claim is offered only to that faction
- [ ] `MO3` (qa.md:5955) step: MO1 as anyone | say: *"I'm on an urgent mission to protect the relics of this region."* | expect: The relic answer, no dead link
- [ ] `MO4` (qa.md:5956) step: MO1 | say: *"My business is my own."* -> *"Why is this town under investigation?"* | expect: The heresy answer, then the goodbye; the reply never loops back on itself
- [ ] `MO5` (qa.md:5957) step: After MO1, click either knight | say: - | expect: *"What can I help you with, stranger?"*, not *"Halt, and state your business"*
- [ ] `MO8` (qa.md:5960) step: Montaillou, Andre, Lethos quest accepted, Speech 50+ / Outwit 8+ | say: *"Go back to them and say it to their faces"* / *"Walk in under a truce"* | expect: The success nodes, with no [REMOVED FROM GAME] in the text; below the skill, the written refusals, which still offer the fight
- [ ] `MO9` (qa.md:5961) [eyes + save] step: MO8 success | say: - | expect: Andre leaves Montaillou; the mneme quest reads *"allow Lucius to live"*; *Kill the Titans of Toulouse* completes; pacifist XP
- [ ] `MO11` (qa.md:5963) step: Montaillou, Andre, first meeting | say: *"I want to talk to you."* | expect: `20 Introductory`, with the gatekeeper, the gullible line and his story
- [ ] `MO12` (qa.md:5964) step: Andre, a return visit, having seen the corpse | say: *"There is a gruesome corpse..."* | expect: `02 corpse` -- the same answer, but the hearts, the accusations and Michel are still offered
- [ ] `MO13` (qa.md:5965) step: MO12 having heard both the mayor's story and Esclarmonde's | say: *"I spoke to a woman from Toulouse... and the mayor..."* | expect: `800 Both lies`: he admits the lie and asks you to keep his secret
- [ ] `MO21` (qa.md:5973) step: Maury the shepherd, his questions hub | say: *"Is there anyone here I should be careful of?"* | expect: The warning about Guillaume Belibaste
- [ ] `MO23` (qa.md:5975) step: Montaillou square, the Relaxed Thug, as a friend of Juanita's guild / a Master Thief / a Thief | say: The matching reply | expect: `80 guild`; he stands down, keeps his coins-speech, warns you off his patch; afterwards he greets you as a friend. Only one of the three replies is ever offered
- [ ] `MO24` (qa.md:5976) step: Arrive at Montaillou as a member of the Goblin Horde | say: *"I ride with the Horde of the Khan..."* | expect: `100 horde`; the knight does not draw but says you will be watched; the reply is absent to anyone not of the Horde
- [ ] `MO30` (qa.md:5982) step: Maury at PE 7+, asking about the Inquisition | say: *"You look at the church door every time you say the Bishop's name."* | expect: `131 careful`, his voice dropped, then back to his questions hub

**02 Hamlet Burned**

- [ ] `TS1` (qa.md:4216) [eyes + save] step: **The row this exists for.** Act 3, `02 Hamlet Burned`, on a save that has **not** been in that map. Find the dead Knight Templars and search them | say: - | expect: **Two** of them carry a **Helm of the Templars** and a **Spirit Templar Shield** alongside the amulet they always had. Neither item has ever appeared in this game
- [ ] `TS10` (qa.md:4235) step: Judge whether the placement reads | say: - | expect: A battle-weary helm on a fallen Templar in a burned hamlet. If it feels like loot scattered at random rather than something left on a body, say so -- the alternative was a scripted scene rather than a corpse
- [ ] `HR1` (qa.md:7498) **NEW** where: Hamlet Burned, first visit | steps: Walk toward the middle of the village | pass: A Druid War-Priest speaks to you before the fight. "Then I will cut them loose myself" starts it | new: True -- *The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `HR2` (qa.md:7499) **NEW** [eyes + save] where: The same | steps: Kill the War-Priest | pass: The log says his hold breaks. Every English soldier on the map stands down, says a dazed line about France, and can be talked to. Hit one: only his band turns | new: True
- [ ] `HR3` (qa.md:7500) **NEW** [eyes + save] where: The same, Speech 75 | steps: Take the parley reply | pass: He vanishes in a flash and the soldiers stand down as in HR2. He does not come back | new: True -- *The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `HR4` (qa.md:7501) **NEW** [eyes + save] where: The same, Tribal 75 and at least 20 mana | steps: Take the wrest reply, walk away, wait, come back | pass: Your mana is gone, the band around him stands down. Coming back after 20 seconds, he speaks again ("Back again"), and each cast frees one more band, four in all | new: True -- *The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `HR5` (qa.md:7502) **NEW** [eyes + save] where: The same, a Cathar friend of the Weird Woman | steps: Ask her to call the bears off | pass: The bears stop hunting you, including those later fights bring. Without the promise the reply is absent | new: True -- *The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `HR6` (qa.md:7503) **NEW** [eyes + save] where: The same | steps: Reach the fight4 or fight6 squad, kill its priest | pass: That squad's soldiers stand down. A squad whose priest has not spawned yet does not stand down early | new: True

**02 Hamlet Burned / Montserrat**

- [ ] `TS8` (qa.md:4226) step: Search the **other** dead Templars in that map and in Montserrat | say: - | expect: **Only the amulet.** Templars 1 to 4 are untouched, so the set stays rare

**02 Hamlet Burned / act 7 shrine chambers**

- [ ] `EH10` (qa.md:4494) step: Act 3 `02 Hamlet Burned` and the act 7 shrine chambers, which also place Priests | say: - | expect: Same behaviour. The can is shared, so this is not act-6-only -- unlike the mana change in the same release

**02 Hamlet Burned / sieges**

- [ ] `DN17` (qa.md:4919) [save] step: Any anonymous Templar -- the dead ones in `02 Hamlet Burned`, the siege Templars, the two bar patrons, the cathedral guard | say: - | expect: **"Knight Templar"**, with no tier number. Five races stopped leaking it -- *0.60.3 found the log prints the can's User Assigned Name, not the race name this release edited. Expected names here came from race names, but 0.60.3 found the log prints the can's User Assigned Name (a hat goblin logs Goblin Striker). A different name is not a failure on its own; check it against the can.*

**04 Inn Interior**

- [ ] `TB1` (qa.md:5505) step: As a **Knight Templar** with 150+ gold, eat in the Montaillou tavern and let the Cathar toughs start on you | say: - | expect: The line *"I'm not a priest, nor are they my friends"* is **absent**
- [ ] `TB2` (qa.md:5506) step: Take the reply that is there instead | say: - | expect: *"No. I am a knight of the Temple, and I have eaten at the mayor's table this week."* then `61 the knights`
- [ ] `TB3` (qa.md:5507) [eyes + save] step: Pay the hundred and fifty | say: - | expect: `100 Welcome`, no fight, and **150 gold gone**
- [ ] `TB4` (qa.md:5508) step: Repeat carrying **less than 150 gold** | say: - | expect: The paying reply is absent. Only the two answers that start the brawl remain
- [ ] `TB5` (qa.md:5509) step: Take either of those instead | say: - | expect: `40 Super Insult` and the brawl, as every other wrong answer in that tree does
- [ ] `TB6` (qa.md:5510) step: Repeat the whole scene as an **Inquisitor** | say: - | expect: Unchanged: his own reply, and the disclaimer still closed to him as in vanilla
- [ ] `TB7` (qa.md:5511) step: Repeat as a **Wielder** | say: - | expect: Unchanged -- he still talks his way to `100 Welcome` for free at `70 Challenge Answer`
- [ ] `TB8` (qa.md:5512) step: Repeat carrying **no order** | say: - | expect: The disclaimer is available exactly as in vanilla, and no Templar reply appears
- [ ] `MO26` (qa.md:5978) step: The Cathar toughs' challenge, as an Inquisitor / as a Wielder | say: *"I am the Inquisition, and I am standing in your tavern"* / *"the Church burns my kind first"* | expect: Their own hostile node / their own welcome; neither reply shows to anyone else
- [ ] `MO27` (qa.md:5979) step: The inn's Inquisition agent, as an Inquisitor | say: *"Who are you reporting to, brother?"* | expect: `36 brother`: he explains the meat test and tells you to stop drawing eyes

**05 Church Interior**

- [ ] `RG2` (qa.md:5497) step: Go to the church and talk to the Bishop of Pamiers | say: - | expect: A new reply: *"Your grace. I am a sworn knight of the Order of Saladin."*
- [ ] `RG3` (qa.md:5498) step: Take it | say: - | expect: He writes you down. The quill does not stop
- [ ] `RG5` (qa.md:5500) step: Repeat RG2 as a sylvant, a feralkin and a demokin | say: - | expect: The introduction is offered on all four openings, including the untainted one, which offers no order introduction at all in vanilla -- *Needs sylvant, feralkin and demokin characters.*
- [ ] `RG7` (qa.md:5502) step: As a **Templar** or an **Inquisitor**, do RG2 | say: - | expect: Their own introductions, unchanged, and no register entry
- [ ] `RG8` (qa.md:5503) step: Carrying no order, talk to the Bishop | say: - | expect: His vanilla openings, unchanged
- [ ] `RG9` (qa.md:5504) step: After RG3, check the Bishop's other business still works -- the witch, the mayor, the gem | say: - | expect: All unchanged. The register is a flag, not a gate
- [ ] `MO32` (qa.md:5931) step: Montaillou, accept the Inquisitor's mayor task, speak to the mayor, return to the Bishop | say: *"I have spoken to the Mayor - he is a heretic and an adulterer."* | expect: Whether this reply appears answers whether an empty canned requirement fails open or closed -- it is still gated on one, deliberately, as the control case. Report which -- *Diagnostic: tells whether an empty canned requirement fails open or closed.*
- [ ] `MO18` (qa.md:5970) step: Montaillou church, take the witch task or report the mayor | say: *"Is there anything else in this district that troubles the Inquisition?"* -> *"What is it, your grace?"* | expect: The offer, then the barred cave with the aura of magic; both replies return to his hub
- [ ] `MO19` (qa.md:5971) step: Montaillou church as a Sylvant / Feralkin / Demokin, no faction | say: *"My blood is what it is. Is there nothing a tainted soul can do for the Church?"* | expect: *"Well then tainted one, have you come to cleanse yourself of sin?"* and the offer of service
- [ ] `MO25` (qa.md:5977) step: Montaillou church as a Necromancer, ask about the heresy | say: *"You have missed one, your grace..."* | expect: `61 the ninety-ninth`; leaving ends it, *"Find them now, then"* starts the fight; the reply is absent without the title

**06 Witch Interior**

- [ ] `MO14` (qa.md:5966) step: Witch hut, after she restores Beatrice | say: Talk to her again | expect: *"No chickens this time? Perhaps a weasel or stoat who is really the King of Persia..."*; the not-promised variant if you never promised
- [ ] `MO15` (qa.md:5967) step: Witch hut as a sworn Inquisitor, having promised | say: - | expect: *"Greetings your holiness..."* rather than the plain return
- [ ] `MO16` (qa.md:5968) step: Witch hut, ask about the Cathars | say: *"And when the Inquisition has finished writing its book...?"* -> *"I must know what sort of *aid* you intend to give."* | expect: Her answer about the allies, then the secret stash offer
- [ ] `MO17` (qa.md:5969) step: Witch hut after speaking to Nostradamus about her | say: *"The seer told me what you were, and what you did."* | expect: `300 confront the weird woman 1`; the reply is absent before the seer

**Brother Michel and Andre**

- [ ] `LE10` (qa.md:7732) where: **Fresh spawn.** Kill Andre, then attack Michel | steps: - | pass: *"By God you are a fiend that doesn't deserve life!"*
- [ ] `LE11` (qa.md:7733) where: Attack Michel with Andre alive | steps: - | pass: *"Brothers! Help me!"* as always

**DaVinci**

- [ ] `DL1` (qa.md:7687) where: Montaillou, first talk to DaVinci | steps: Take *"A pity you survived the crash."* | pass: His usual *"It pains me to see a dark nature..."*, as vanilla
- [ ] `DL2` (qa.md:7688) where: Talk again, *"What are you doing here?"*, then *"Why are you checking on my progress?"*, then *"And what makes you think..."* | steps: - | pass: You **hear** *"I have suffered quite enough of your insolence..."*, and afterwards he resumes his muttering at the flying machine. Only one copy of the reply shows
- [ ] `DL4` (qa.md:7690) where: **The regression.** A polite character in Montaillou | steps: Ask for his help once, never insult him | pass: *"Youth today..."* is the only route to any rebuke, and `320 general surly response 3` cannot appear on the first one
- [ ] `LE1` (qa.md:7723) where: Montaillou, DaVinci, the gem is with the Inquisitor | steps: Reply *"I could try to speak with the Inquisition about the gem."* | pass: You **hear** *"Ah, I would owe you a great debt..."* and the conversation ends. It must not be his goodbye. Fails with goodbye: the retarget did not ship
- [ ] `LE2` (qa.md:7724) where: Same, via *"I could not, in good conscience, oppose the Inquisition"* | steps: Take the same reply from `320 no to inquisition` | pass: Same line. The reply appears in two places and both were moved
- [ ] `LE3` (qa.md:7725) where: Same, after LE1 | steps: Talk to him again | pass: He is still there and still talkable, and the gem quest is unchanged. `10 Goodbye` used to run here, so this is the row that proves it did nothing he needed
- [ ] `LE4` (qa.md:7726) where: DaVinci, holding the Spirit Transfer Gem | steps: Hand it over, either reply | pass: You **hear** *"You've returned with a feisty spirit!"*, then 3001's silent text follows with no click on a blank reply
- [ ] `LE5` (qa.md:7727) [eyes + save] where: Same | steps: Finish the scene, count your gold | pass: **1000** gold, once. If you see 1400, 340's payout survived

**DaVinci's workshop**

- [ ] `DL3` (qa.md:7689) where: Workshop, press a coloured button on the steam engine three times, and a fourth | steps: Watch DaVinci | pass: First press only hisses. Second: *"No! Not that button!"* Third and fourth: fire, 25 damage, and **you hear** *"Don't touch that button again!"*

**Gate District, Quinn (return trip)**

- [ ] `NR10` (qa.md:3756) [eyes + save] where: **The brew.** Carry the root back to Quinn | steps: - | pass: He takes it without asking where it came from, grinds it, and gives you the **Hangover Cure Potion** -- an item referenced by nothing in the shipped game. The root is **consumed**

**Machiavelli**

- [ ] `MA1` (qa.md:2042) step: **The betrayal.** Take her ring, then kill her, then reach Machiavelli in Montaillou | say: - | expect: `233` or `303`, depending on whether you saved him in Barcelona. He approves -- the keeping-faith line from chapter 18
- [ ] `MA3` (qa.md:2044) step: **The blunt kill.** Kill her without ever taking the ring, then reach him | say: - | expect: `234` or `304`: *"Those who rely simply on the lion do not understand what they are about."* On the ambush path **the assassins still come**
- [ ] `MA4` (qa.md:2045) step: **Regression.** Take the ring, leave her alive, then reach him | say: - | expect: The existing `232` / `301`, unchanged

**Machiavelli ambush path**

- [ ] `MA2` (qa.md:2043) step: On the ambush path, after the betrayal | say: - | expect: The ambush is called off. He fires `machiavelli leaves`

**Montaillou (Brother Michel)**

- [ ] `S6` (qa.md:1049) where: Brother Michel, Montaillou | pass: 3 new replies
- [ ] `MS17` (qa.md:1308) where: Michel, Montaillou | steps: After questioning the assassin | pass: *"I know who attacked Montserrat..."* replaces the vanilla question; `141 out of the east`
- [ ] `PM17` (qa.md:1347) where: PM16, Montaillou, Brother Michel, Advice | steps: *"...Their captain sent me north with this"* | pass: *"A snake eating its tail..."*; the reply absent without the ring
- [ ] `CR27` (qa.md:1390) where: Montaillou, Brother Michel, ask how the complex was sealed, with Divine **or** Tribal magic at 80+ | steps: *"A seal like that is not a wall, it is a promise..."* | pass: `161 how a seal is broken`; he admits the order used borrowed desert magic. Absent below 80 in both schools; present from either of his two seal nodes
- [ ] `BM5` (qa.md:2575) step: **Regression, and the important one.** On the peaceful route, go on to Montaillou and talk to Brother Michel | say: - | expect: He recognises you and the act proceeds. His entry tests `SAXRA7U2` seven times, which is why the route keeps that state
- [ ] `BM6` (qa.md:2576) step: Do the same having fought through | say: - | expect: Michel behaves identically
- [ ] `NQ1` (qa.md:2715) [eyes + save] step: **The row that matters.** Take DaVinci's quest, go to Montaillou, ask Michel about the Caverns and follow it through to his warning | say: any reply on *"But if you go, take care"* | expect: The **Caverns of Nostradamus appear on the world map**, and the quest step changes to *"Brother Michel has shown you the location of the Cave of Nostradamus"*
- [ ] `NQ3` (qa.md:2717) [save] step: **The no-rewind check.** Get the location from the witch **first**, then go through Michel's warning | say: - | expect: The quest step does **not** change back. His reveal is gated on the quest still sitting at DaVinci's step
- [ ] `NQ4` (qa.md:2718) step: **Regression.** Michel's other conversations: the Crypt, the demon, his prayers, the Montaillou quests | say: - | expect: All unchanged. Only two replies on one node gained an action
- [ ] `BM1` (qa.md:2897) step: Talk to Michel and take *"You're a demokin, aren't you?"* | say: - | expect: His answer as before, and a new option among the replies: **"Is that why you pray in private?"**
- [ ] `BM2` (qa.md:2898) step: Take it | say: - | expect: **With voiceover.** *"One of the reasons why I prefer to pray in private, away from the cold stares and sneers of strangers. All my life I have strived to overcome the burden of my heritage - it took extraordinary...patience to endure the tests for knighthood, made all the more difficult because of my appearance."*
- [ ] `BM3` (qa.md:2899) step: **The row that matters.** Click through his answer | say: - | expect: You land on *"You are a good person, and I can only wish there were more in this world like you. Is there something I can help you with?"* and can carry on. Not dropped out of the conversation
- [ ] `BM4` (qa.md:2900) step: **All four variants.** Repeat BM1 on a human, on an Inquisitor, on a Sylvant or Feralkin, and on a demokin Knight or Inquisitor | say: - | expect: The new option is on every one of the four. They are chosen by race and order, and only one is reachable per character
- [ ] `BM5` (qa.md:2901) step: **Regression.** Take the other replies on that node | say: - | expect: Unchanged: the Montserrat quest hands over, the sympathetic one and the Lucius one still reach their own answers, the hostile one still annoys him
- [ ] `BM6` (qa.md:2902) [eyes + save] step: **Regression, karma.** Take the new reply and check your karma did not drop | say: - | expect: It fires `Good karma`, which is what both of its neighbours fire

**Montaillou (DaVinci's flying machine)**

- [ ] `SN8` (qa.md:2939) step: **DaVinci, needs a save that has not been to Montaillou's hamlet.** Stand near him while he works on the flying machine and listen to the rotation | say: - | expect: Five lines become six, the new one being *"Oh, there is so much damage...Where to begin?"* -- *Needs a save that has not visited Montaillou's hamlet.*

**Montaillou (Esclarmonde)**

- [ ] `TD5` (qa.md:2706) step: **Esclarmonde's bubble** | say: - | expect: She stops asking for help once Thierry is accounted for, alive or dead

**Montaillou / English Shrine**

- [ ] `MN10` (qa.md:4584) where: **Act 3 Montaillou** and **act 7 English Shrine** | steps: Play any English fight | pass: **Unchanged.** No can was edited, so no drop behaviour anywhere in the game moved

**Montaillou church**

- [ ] `PK13` (qa.md:3660) [save] where: **The regression. Do this one first if you only do one.** Kill **Inquisitor Fournier** in Montaillou's church while at least one of his three quests is active | steps: Check the quest log | pass: **All three quests still fail** -- `Find the Witch for the Inquisitor`, `Talk with The Mayor for the Inquisitor`, `Purify the Shadow Dryad` -- **and** you gain Enemy of the Inquisition. If the quests no longer fail, a wrap replaced an action instead of adding to it

**Montaillou grove**

- [ ] `MO20` (qa.md:5972) step: Montaillou grove, approach the warden without watching the bear change | say: - | expect: *"What are you doing here? I do not take kindly to trespassers in my grove."*; after watching the change, the *"What did you see?"* greeting instead

**Montaillou hamlet**

- [ ] `FP5` (qa.md:7675) [eyes + save] where: FP3, go to Montaillou | steps: - | pass: Thierry is at the north of the hamlet, once. Esclarmonde thanks you. His reward works

**Montaillou inn**

- [ ] `TD10` (qa.md:1233) [eyes + save] where: Montaillou inn | steps: Save Machiavelli in Barcelona, then enter the inn | pass: He is **at the bar**, greets you with `300`, and the speech runs through to *"Beware the Old Man from the east"*. **500 gold** is paid
- [ ] `TD11` (qa.md:1234) steps: Refuse his partnership in Barcelona (`215 reject offer`), then enter the inn | pass: He is at the bar on the customer side. He gloats -- *"you forced me to seek aid from those that seek to do us harm"* -- then **walks out the door**, and **two assassins** come in behind him and attack at once. They wear the game's assassin model, not the snake-women, and hit harder than Montaillou's guards. **PASSED** on the reporting save
- [ ] `TD11b` (qa.md:1235) steps: During that fight, cast spirit magic within sight of the Inquisition agent at the far table | pass: He shouts *"Heretic!"* (or one of its variants) and **turns hostile**. **This is expected, not a bug**: the agent runs the shipped `Detect Spellcast` reaction that 107 Inquisitors and guards across the game share, and no vanilla spell-detect exempts an Inquisition member. Fight with steel and he stays a bystander
- [ ] `TD12` (qa.md:1236) steps: Let him die, or kill him yourself, then enter the inn | pass: He is **absent**. No ghost, no error
- [ ] `TD13` (qa.md:1237) steps: Never take his bodyguard job at all | pass: He is absent
- [ ] `PM21` (qa.md:1351) where: Holding the ring, Montaillou inn, saved Machiavelli | steps: After his supplies line, *"You have seen this before"* | pass: `301`/`302`; the reply absent without the ring
- [ ] `PM22` (qa.md:1352) where: Holding the ring, Montaillou inn, refused Machiavelli | steps: *"Before your friends come in"* | pass: `232`; he walks out alone, no assassins; without the ring the 0.9.0 ambush as before

**Montaillou road (Andre)**

- [ ] `AG1` (qa.md:3817) where: **Baseline, no betrayal.** Meet Andre on the Montaillou road, keep his secret, come and go several times | steps: - | pass: Normal dialogue throughout -- `02 Return Dialogue`, or `03 Return accepted Lethos quest` once the Mneme quest is active. **Neither `900` line appears**
- [ ] `AG2` (qa.md:3818) where: **Betray him, no money taken.** Never accept his gold; tell the mayor; return to Andre | steps: - | pass: *"You are a very, very bad man and you lead a trite and meaningless existence. Now leave me alone."* **And you should hear it** -- 96 KB that never played
- [ ] `AG3` (qa.md:3819) where: After AG2, approach him repeatedly | steps: - | pass: Same brush-off each time. He does not attack and does not revert to normal dialogue
- [ ] `AG4` (qa.md:3820) where: **The row to walk. Take his money, then betray him.** Accept gold at `830 Extortion`, then tell the mayor, then return to Andre | steps: - | pass: *"I paid you your blood money and still you betray me! I have had all I can stand from you, runt!"* -- audible (84 KB) -- **and then he attacks you.** That `CGoToCombatAction` has never fired in this game
- [ ] `AG5` (qa.md:3821) where: Survive or flee AG4, then re-approach | steps: - | pass: He stays hostile. He must not fall back into dialogue mid-fight
- [ ] `AG6` (qa.md:3822) where: **Both map paths.** Repeat AG2 and AG4 having reached him by the *other* route -- fighting past him versus talking past him | steps: - | pass: Identical behaviour. The two selectors (`Lucius Wrasslin`, `Talked past Lucius`) were edited identically and must agree
- [ ] `AG7` (qa.md:3823) where: **Order check.** Take his gold **and** betray him, with the titan hunt **unfinished** | steps: - | pass: The extorted line wins, not the generic brush-off. Extortion-then-betrayal outranks everything
- [ ] `AG8` (qa.md:3824) [eyes + save] where: **The regression guard.** Betray him (no gold taken), **complete `Kill the Titans of Toulouse`**, then return | steps: - | pass: He uses **`1003`** -- *"I think our dealings are at an end, fleshling"* -- **not** the generic `900` brush-off. If the brush-off appears instead, 0.42.0 has shadowed 0.41.0's wiring and must be pulled
- [ ] `AG9` (qa.md:3825) where: As AG8 but **with** gold taken | steps: - | pass: The extorted line and the fight still win. Combat outranks the post-quest dismissal
- [ ] `AG10` (qa.md:3826) where: **The shipped cascade survived.** Without betraying him, verify `02 Return Dialogue`, `03 Return accepted Lethos quest`, `1100 Surrender`, `120 Andre Defeated` and `3000 Unlocked the door` all still work as before | steps: - | pass: Unchanged. The whole shipped chain was demoted inside the new tests and must be byte-identical in behaviour
- [ ] `AG11` (qa.md:3827) where: **Hand over the hearts** after betraying him, where he is not hostile (AG2 path) | steps: - | pass: `1002 Hearts in Hand but Lucius betrayed` still fires, as 0.41.0 intended. The two releases must compose
- [ ] `LU1` (qa.md:3851) where: **The secret.** Meet Andre on the Montaillou road, get through to `805 Sticky Situation` and hear his story | steps: - | pass: Unchanged from vanilla. He asks you to keep his secret and kill the Toulouse titans
- [ ] `LU2` (qa.md:3852) where: **Keep the secret.** Take `820 PC Saves the day`, never speak to the mayor | steps: - | pass: Unchanged
- [ ] `LU3` (qa.md:3853) [eyes + save] where: **Take his money.** `830 Extortion` | steps: - | pass: You get gold and the `Lucius extorted` marker sets, as in vanilla
- [ ] `LU6` (qa.md:3856) [eyes + save] where: Do LU5 **without** betraying him | steps: - | pass: He uses `1000 Hearts in Hand` and pays you, exactly as vanilla did. The two replies are mutually exclusive -- **never both**
- [ ] `LU9` (qa.md:3859) where: **The regression that matters.** Keep the secret, complete `Kill the Titans of Toulouse`, then return to Andre | steps: - | pass: He must **not** say *"I think our dealings are at an end, fleshling."* In vanilla he always did. A loyal player gets normal return dialogue
- [ ] `LU10` (qa.md:3860) where: Do LU9 **after** betraying him | steps: - | pass: Now he **does** use `1003` -- and you should hear it (55 KB)
- [ ] `LU11` (qa.md:3861) where: **`1001 Lucious Exposed`.** Reach the node where he explains whose hearts you brought | steps: - | pass: Audible -- 293 KB that never played. *"These cold hearts belonged to the other elders of my tribe, the ones who forced me to run for my life."*
- [ ] `LU14` (qa.md:3864) where: **The extortion combination.** Take his gold (LU3) **and then** betray him (LU4), then return with hearts | steps: - | pass: `1002` fires. Note that Andre's own angrier `900 Lucius extorted and thrown out of town` greeting is **still not wired** -- that is known and deliberate, not a failure of this row

**Montaillou street**

- [ ] `CT7` (qa.md:3362) [eyes + save] step: After any peaceful ending, walk up to a Cathar tough and talk to him | say: - | expect: *"Welcome to town."* and **nothing else happens** -- no XP, nobody despawns, no sequence ends. This is vanilla's greeting and it must stay inert. Getting this wrong was this release's first attempt

**Montaillou tavern and street**

- [ ] `CT1` (qa.md:3356) step: As a **Templar**, eat meat with the Inquisitor in the Montaillou tavern, then leave and let the toughs stop you | say: - | expect: `61 the knights` -- *"What is a winter worth, brother?"*
- [ ] `CT2` (qa.md:3357) step: Pay the 150 gold | say: - | expect: **The scene ends and you get control back.** The gears must stop. This is the whole report
- [ ] `CT3` (qa.md:3358) step: `CT2`: watch the three toughs | say: - | expect: They stand down and walk off, the same way they do if you frighten them off as a Wielder. They must not stand there frozen
- [ ] `CT4` (qa.md:3359) [save] step: `CT2`: check your purse | say: - | expect: 150 gold gone. The reply is gated on having it, so it is absent if you cannot pay
- [ ] `CT5` (qa.md:3360) step: As a **Wielder**, reach `70 Challenge Answer` and give the Wielder reason | say: - | expect: Same ending, same release. This route has been hanging since 0.14.0 and nobody reported it
- [ ] `CT6` (qa.md:3361) step: Refuse instead, by any of the insult replies | say: - | expect: The fight starts and control returns. Those four exits always worked and must still

**Montaillou witch hovel (Na Roqua)**

- [ ] `TD4` (qa.md:1227) where: Na Roqua, Montaillou witch hovel | steps: Promise no harm will come to the Cathars, leave the hut, return | pass: She greets you with **`100 Favorable Return`** -- *"Welcome spiritbearer and Cathar friend"*. **PASSED**
- [ ] `TD5` (qa.md:1228) steps: Same, as an Inquisitor using *"I am willing to spare the Cathars"* | pass: Same greeting. An Inquisitor who spares them counts as a friend. **PASSED** (the reporting character is an Inquisitor)
- [ ] `TD6` (qa.md:1229) steps: Refuse or never make the promise | pass: You get `03 Return Dialogue if Heard 50` as before. **Unchanged from vanilla**
- [ ] `TD7` (qa.md:1230) steps: On the favourable greeting, ask about the shapeshifting Daeva your spirit named | pass: She admits *"we once hunted together"* and describes the periapt in her cave. **PASSED**. The ask needs `met the demon` and vanishes once the cave is open
- [ ] `TD8` (qa.md:1231) steps: Take that branch to its end | pass: The **cave opens** -- she says *"Step through the fire"* -- exactly as the other phrasing of the question already does. **PASSED** -- the relay fires

**Montaillou, Brother Michel's house**

- [ ] `LU7` (qa.md:3857) where: **Brother Michel.** After LU4, find him in the house interior and talk to him | steps: - | pass: He meets you with *"Lucius, despite his flaws, was a harmless, lonely soul. Your meddling has cast him out of the only home he is likely ever to have."* Audible (149 KB). Talk again: *"Leave. Now."* (25 KB)
- [ ] `LU8` (qa.md:3858) where: Talk to Brother Michel **without** betraying Lucius | steps: - | pass: Normal dialogue. And if Andre is dead, his shipped `05`/`07` Andre-Slain greetings must still work -- that chain was demoted to the `Else` and must be intact

**Montaillou, the mayor**

- [ ] `LU4` (qa.md:3854) [eyes + save] where: **Betray him.** Go to the mayor, take *"I've spoken with Lucius. He has been lying"* through to `951 Furious Mayor` and the reply that gets you hired | steps: - | pass: The mayor is furious. **This now sets a flag that persists** -- in vanilla it activated nothing

**Montaillou, the weird woman**

- [ ] `NR3` (qa.md:3749) where: **The row that proves the gate fix.** Get the quest to the nightshade step, travel to **Montaillou**, and talk to the weird woman | steps: - | pass: A `Quest Icon` reply about nightshade root appears. **This is a gate file living in Barcelona's global requirements folder being read by an act-3 dialogue tree** -- if the reply is missing, the gate is resolving as nothing
- [ ] `NR8` (qa.md:3754) [eyes + save] where: **The root.** Take the witch's reply | steps: - | pass: She gives it **free** -- *"a thing like this is given or it is nothing"* -- with the warning that a thimble quiets a man and a spoon quiets him permanently. You receive **Nightshade Root**

**Montaillou, witch's interior**

- [ ] `NQ1` (qa.md:3299) step: Enter the witch's interior in Montaillou carrying the **Ancestral** spirit | say: - | expect: Your spirit names her *Druj*; she answers *"...not since we clashed so long ago as bitter enemies"*, then *"I am no longer Druj... I am Na Roqua, and I have atoned for my past"*, then *"I have a new life here among the folk of Montaillou... otherwise leave in peace."*
- [ ] `NQ2` (qa.md:3300) step: **The report. Do this one if you do only one.** The same scene carrying the **Beast** spirit | say: - | expect: **Her answer to the beast**: *"...the beast spirit within you knew me long ago when I was *different*, when I lived in darkness. But seasons turn, and I travel a new path, one of atonement..."* In the shipped game she plays the **elemental** line here, to everyone who brought a beast spirit
- [ ] `NQ3` (qa.md:3301) step: The same scene carrying the **Demonic** spirit | say: - | expect: He recognises her and reminisces about corrupting mortals together; **then her answer to him**: *"...you should beware of this impish spirit you keep as counsel, he has deceived others before you."* Then her two closing lines, then **his parting shot**: *"Oh, who to trust? Your dutiful spirit companion, or the witch of lies?"*
- [ ] `NQ4` (qa.md:3302) step: In **every** arm, watch the scene to its end | say: - | expect: **Control comes back.** The whole scene runs inside a non-interactive sequence and each arm must release it exactly once. A freeze here is the Cathar hang of 0.55.0 all over again
- [ ] `NQ5` (qa.md:3303) step: Count her lines in any arm | say: - | expect: Five of hers: the two introductions, her spirit-specific answer, and both closing lines. **No line twice**, and no silence between them
- [ ] `NQ6` (qa.md:3304) step: After the scene, talk to Na Roqua normally, and leave and re-enter | say: - | expect: Unchanged. Only the scripted scene was edited; her conversation was not touched

**Port District tavern (return trip)**

- [ ] `NR11` (qa.md:3757) [eyes + save] where: **The delivery.** Take the potion to the drunkard | steps: - | pass: He drinks it in one go, goes quiet, and teaches **Clear Head**: +3 Find Traps and Secret Doors. The potion is consumed and the quest completes
- [ ] `NR13` (qa.md:3759) [save] where: **No double perk.** After NR11, check your perk list, then talk to him again | steps: - | pass: **One** `Clear Head`, and he does not re-offer. The grant is guarded by a `CHasPerkExpression`

**Secret chamber**

- [ ] `DL6` (qa.md:7692) [eyes + save] where: Secret chamber, hand him the rotary gear | steps: *"Your rotary gear. Your engine cut it."* | pass: You **hear** *"Ah! There! It is complete."*, then with no click the silent `902` text. The gear leaves your inventory and the quest completes once

**Titan Village**

- [ ] `DV6` (qa.md:5640) step: Compare with the Toulouse escape on Titan Village | say: - | expect: `35 teleport out of toulouse` still plays there. The two lines are a pair and should now read as one chain
- [ ] `TO1` (qa.md:5907) [eyes + save] step: Toulouse, Lethos, reach `50 Lucius is the fugitive` by any of the five routes (nodes 20, 22, 22-tainted, 23, 24) | say: - | expect: Nothing visible; the flag `PC is told Toulouse was harboring Lucius` is now set on every one of them
- [ ] `TO2` (qa.md:5908) step: TO1, then reach Thierry in the pen and ask about the town harbouring one of their kind | say: *"The titans said this town was harboring one of their kind, is that true?"* | expect: `30 Lucius` -> `32 Lucius 2` -> `34 Alexander eaten`; offered from both `20 Questions` and `25 The rest of the townspeople`; absent to a player who never heard Lethos say it
- [ ] `TO3` (qa.md:5909) step: Toulouse, Iapetus, walk the caged-humans chain to `35 Humans not informed` | say: *"I want to talk to the prisoners."* | expect: He refuses (`37`); afterwards Poimaino offers the bluff. Without asking Iapetus, the bluff reply is absent
- [ ] `TO4` (qa.md:5910) step: TO3, then Poimaino at Speech 95+ / below 95 | say: *"It's okay, Iapetus said I could speak with the prisoners."* | expect: `30 bluff SUCCESS` -- he stands down and the pen is enterable without him turning hostile / `30 bluff FAILURE`, he refuses; exactly one of the two replies is ever offered
- [ ] `TO5` (qa.md:5911) [eyes + save] step: Toulouse, get the flask from the rock (Mathuo's `10 Shapeshifter` -> *"Where were you when the attack occurred?"* first), then Poimaino at Speech 50+ | say: *"...Wouldn't a little mercury be good right about now?"* | expect: `40 Mercury SUCCESS`; the mercury leaves inventory; he stops challenging you and answers *"Leave me alone, runt"*; the pen is enterable
- [ ] `TO6` (qa.md:5912) [eyes + save] step: TO5 with Speech under 50 | say: The same reply | expect: `40 Mercury FAILURE` -- *"I won't take a drink from the likes of *you*... You'll have more luck with Mathuo"*; the flask is **not** taken and the Mathuo route still works
- [ ] `TO7` (qa.md:5913) step: Carrying no mercury, talk to Poimaino | say: - | expect: Neither mercury reply is offered (the old Wine-gated version is gone)
- [ ] `TO8` (qa.md:5914) step: TO5, then free the prisoners through Thierry (`100 See you in Montaillou`) | say: - | expect: `Prisoners escape` runs as it does on the Mathuo route; the rescue completes and Thierry can be met in Montaillou
- [ ] `TO9` (qa.md:5915) step: Toulouse, Iapetus, reach `60 It feeds off titan magic` as any spirit-bearing character | say: *"I carry a bound spirit of my own..."* | expect: `61 your spirit`: it would take the spirit and leave you standing empty; the three replies out all work. A Pureblood must not see the reply
- [ ] `TO10` (qa.md:5916) step: Toulouse, Iapetus, `65 Forms`, as a Feralkin or Sylvant | say: *"A bear leaves a bear's tracks..."* | expect: `66 tracks`: the spoor by the rocks in the southeast cul-de-sac; a human or Demokin never sees the reply
- [ ] `TO11` (qa.md:5917) [eyes + save] step: Toulouse, Iapetus, `75 Mercenary help`, at Barter 40+ | say: *"Put gold beside the gems..."* | expect: `77 haggle`, then *"Agreed"*; kill the Daeva and return: three Expensive Gems **and** 2,000 gold. Below Barter 40 the reply is absent, and without the bargain the payout is gems only -- *Needs Barter 40.*
- [ ] `TO12` (qa.md:5918) step: Toulouse, Rhea, walk the History branch to `30 History 3`, as an Ancestral / Beastial / Demonic spirit-bearer | say: The matching reply | expect: Exactly one of the three is offered, matching your spirit, each with its own answer, then back to `30 Utnapishtim`. **This is the first `CHasSpirit` in a dialogue requirement in the game: check it fires at all, and that it fires for the right spirit** -- *Needs one spirit-bearer of each kind.*
- [ ] `TO13` (qa.md:5919) step: TO12 as a Demokin with a Demonic spirit | say: *"The thing bound to me is neither an ancestor nor a beast."* | expect: `30 spirit demonic`. `Spirits/Demonic` is extrapolated from the model name -- if this reply never appears while TO12's other two do, that value is wrong
- [ ] `TO14` (qa.md:5920) step: Toulouse, Rhea, `30 Utnapishtim`, as a sworn Inquisitor | say: *"Utnapishtim was the first Inquisitor, then."* | expect: `31 the first inquisitor`; absent to everyone else
- [ ] `TO15` (qa.md:5921) step: Toulouse, Rhea, Memory branch to `53 Sacrifice`, carrying the Necromancer title | say: *"You cut a crystal out of a living elder..."* | expect: `53 necromancer`; she steps back; the three replies out all land; absent without the title
- [ ] `TO16` (qa.md:5922) step: Toulouse, Mathuo, `10 Shapeshifter`, at PE 7+ | say: *"Unready. You were deep in the mercury..."* | expect: `11 drunk`; afterwards the flask is in the rocks (the reply fires `mercury relay`), so `25 Mercury` and the pickup both work. Below PE 7 the reply is absent
- [ ] `TO17` (qa.md:5923) step: Toulouse, Tereo's first challenge, as a sworn Inquisitor | say: *"I am the Inquisition..."* | expect: `51 the Inquisition`; he grants the offices are alike; the four replies out all land. Absent to anyone not of the Inquisition
- [ ] `TO18` (qa.md:5924) step: Toulouse, Tereo, reach `24 A titan must earn his name`, carrying the Child Killer title | say: *"They call me a killer of children."* | expect: `25 the name you have earned`; he steps back and refuses your birth-name
- [ ] `TO19` (qa.md:5925) step: TO18 carrying Goblin Champion instead | say: *"The goblins of the Crossroads named me their champion."* | expect: `25 a name that was earned`; he approves. Carrying both titles, both replies show; carrying neither, neither does
- [ ] `TO20` (qa.md:5926) step: Toulouse, Tereo, `22 Titans aren't named at birth`, as a Feralkin, Sylvant or Demokin | say: *"My kind was named twice..."* | expect: `23 named twice`; a human never sees the reply
- [ ] `TO21` (qa.md:5927) step: Toulouse, Tereo, `41 Ogres`, at Outwit 7+ | say: *"One human, or two?"* | expect: `43 counting`: two, perhaps three, and the ogres are not watched closely. Below Outwit 7 the reply is absent
- [ ] `TO22` (qa.md:5928) step: Toulouse, Lethos, `101 Lucius must die`, as a tainted or demokin character with Speech under 50 | say: *"Your tribe decided what he is..."* | expect: `120 Nonviolent help` -- the negotiated ending opens without the Speech check; a human under Speech 50 still cannot get there
- [ ] `TO23` (qa.md:5929) step: Toulouse, Lethos, `140 Explanation for the very dim`, as a Wielder | say: *"My order binds spirits into stones..."* | expect: `141 a Wielder reads the mneme`; he denies the comparison; the three replies out land. Absent to non-Wielders
- [ ] `TO24` (qa.md:5937) step: **Fresh Toulouse.** Walk into the prisoner pen past Poimaino without the bluff or the bribe | say: - | expect: *"Stop, you are entering the human pen. If you insist on proceeding I'll have the pleasure of squashing you."* over Poimaino, and then he and Mathuo turn on you as before. After the bluff or the bribe, crossing the line does neither -- *Line now ends 'the pleasure of killing you'.*
- [ ] `TO25` (qa.md:5942) step: Toulouse, talk to Ephebos (the young titan beside Rhea) | say: Each of his four openings in turn | expect: `10 the chain` / `11 no name yet` / `12 Tereo` / `40 the pen` / `41 like me` all land; the mercury reply is absent without the flask, and the *"Rhea caught you"* reply is absent until you have overheard Rhea's lecture
- [ ] `TO26` (qa.md:5943) [eyes + save] step: TO25 carrying Titan Mercury, give it to Ephebos | say: *"I am carrying a flask of quicksilver..."* | expect: `30 mercury`: he takes it, the flask leaves inventory, and he gives up Baktron and Klao. Mathuo and Poimaino can then **not** be given it
- [ ] `TO27` (qa.md:5944) step: Toulouse, the prisoner pen: talk to the man, the woman, and the child | say: Each reply in turn | expect: The man on the bait and on running; the woman on her neighbour's voice at the fence and the deer that did not run; the child's count of when nobody is watching. **The child is a new placement -- check he is in the pen and not standing outside it**
- [ ] `TO28` (qa.md:5945) step: TO27 as a Feralkin, Sylvant or Demokin | say: The woman's and the child's extra replies | expect: `64 the face` and `66 the child and the devil`; a human sees neither
- [ ] `TO29` (qa.md:5946) [eyes + save] step: Toulouse, carrying a skin of wine, talk to an ogre | say: *"I have a skin of wine. What is it worth to you?"* | expect: The wine leaves inventory, `51 wine` -> `52 what the ogre saw` -> `53 where`: the deer that walked on two legs, and the rocks in the southeast. Without wine the reply is absent
- [ ] `TO30` (qa.md:5947) step: Toulouse, walk into the cul-de-sac in the south-east | say: - | expect: One balloon about churned ground; at PE 7+ a second line about deer slots with no stride. Fires once only
- [ ] `TO31` (qa.md:5948) step: Toulouse, Iapetus, `65 Forms` | say: *"Is there anything that can pin such a thing into one shape?"* | expect: `67 the prophets`: a relic of Zarathustra strips a Daeva's shape. Then fight the Daeva **carrying the Amulet of the Prophet** and confirm its own `31 amulet speech` branch fires
- [ ] `TO33` (qa.md:5950) step: Toulouse, attack any titan | say: - | expect: Menoetius turns hostile with the rest of the tribe (the alarm relay could not reach him before)
- [ ] `TO34` (qa.md:5951) step: Toulouse, walk past Baktron and Klao at the north end until their argument plays, then talk to each | say: Their new replies | expect: `02 the plot` / `03 patience` from Baktron, `02 patience is not obedience` from Klao. Before overhearing them, neither reply is offered
- [ ] `MO6` (qa.md:5958) step: Titan Village, after Rhea, Speech 50+ | say: Ask if it can end without killing -> *"Hear a proposal before you spend him."* | expect: `120 Nonviolent help`; the press is absent below Speech 50
- [ ] `MO7` (qa.md:5959) step: MO6, Outwit 8+ / under 8 | say: The proposal | expect: `121 Nonviolent success` / `122 Nonviolent failure`; both then let you name your price as the killing route does
- [ ] `MO10` (qa.md:5962) step: MO9, back to Lethos | say: *"Memnos is coming back to you."* | expect: `502`; the reward paid; the titans pack up and leave Toulouse as they do for the crystal
- [ ] `MO22` (qa.md:5974) step: Toulouse, Lethos, before Rhea | say: *"What is it you want of me, then?"* -> *"I will speak with Rhea."* | expect: `60 Go speak to Rhea`; a second visit then opens *"Hello again"* rather than the first meeting again

**Toulouse**

- [ ] `TD6` (qa.md:2707) step: Walk past the prisoner pen with Thierry alive | say: - | expect: His prompt still works. The prompter also tests whether he is alive and was deliberately left alone
- [ ] `FP1` (qa.md:7671) [eyes + save] where: Talk Lethos into leaving with Thierry alive | steps: Watch the fade | pass: The titans go. **The prisoners and Thierry are still in the pen afterwards**, and nobody attacks -- *Needs a save that has not entered Toulouse.*
- [ ] `FP2` (qa.md:7672) where: FP1, click a villager man or woman | steps: - | pass: *"The ogres have gone, and nobody will say why..."*, not the old downcast line. The child says *"Is it over?..."*
- [ ] `FP3` (qa.md:7673) where: FP1, click Thierry | steps: *"The titans have gone. All of them. You are free to go."*, then *"Then go..."* | pass: *"Follow me, brothers!"*, then he **and all three villagers walk** out along the path. If they stand still, the AI Done did not land
- [ ] `FP4` (qa.md:7674) [eyes + save] where: FP3, follow them | steps: Wait 30 seconds | pass: They disappear at the end of the path and do not stand there forever. Clicking one mid-walk does nothing
- [ ] `FP7` (qa.md:7677) where: **Thierry dead.** Kill him or let him die, then FP1 | steps: Click a villager man or woman | pass: *"Thierry is dead..."*, then *"You are free to go."* Everyone walks. No balloon, and Esclarmonde still offers the dead-husband reply. The child never offers this
- [ ] `FP8` (qa.md:7678) where: **The regression.** Any other ending: free them through Thierry, kill the titans, or Memnos | steps: - | pass: Exactly as before. `TD3`-`TD4` still pass, and no villager uses the new lines

**Toulouse (Andre)**

- [ ] `TG7` (qa.md:2829) step: **Regression.** Andre's errand in Toulouse | say: - | expect: Still wants the four named Stone Hearts. Neither of these stones is one of them

**Toulouse (Lucius)**

- [ ] `TC6` (qa.md:2843) step: **Regression.** Lucius' Mneme, from Toulouse | say: - | expect: Still **violet**, unchanged. It shares the original icon; only the loot copy was recoloured

**Toulouse, then Montaillou**

- [ ] `TD4` (qa.md:2705) [eyes + save] step: Same for the other three resolutions: the prisoners escaping, the quest completing normally, and Memnos returning to his tribe | say: - | expect: Thierry alive sends him home; Thierry dead records it. All four behave the same way now

**Toulouse, then Montaillou road**

- [ ] `LU5` (qa.md:3855) where: **The row that proves it.** After LU4, kill the four Toulouse titans, return to Andre and hand over the four stone hearts | steps: - | pass: He uses **`1002 Hearts in Hand but Lucius betrayed`**: *"I've heard that you exposed me to the mayor despite the agreement we reached... you'll get not one more ounce of gold from me."* **And you should hear him say it** -- 306 KB of recording that never played

**Toulouse; Montaillou**

- [ ] `FP6` (qa.md:7676) [eyes + save] where: **Walk away.** FP1, leave Toulouse without talking to him, go to Montaillou, come back | steps: - | pass: Thierry is in Montaillou, and the pen is empty on your return. **He must not be in both**

**Witch cave**

- [ ] `TD9` (qa.md:1232) [eyes + save] where: Witch cave | steps: Walk through the fire, open the chest | pass: You get the **Ring of the Prophet**, and it kills the shapeshifting Daeva permanently. **PASSED** as far as the Ring; the permanent kill is vanilla and untested here

**inn and church**

- [ ] `HH47` (qa.md:6164) [eyes + save] where: Same, then Montaillou | steps: The inn and the church | pass: The Inquisitor Agent and Fournier attack. The siege is unchanged later

**anywhere in the act**

- [ ] `MA13` (qa.md:3696) where: **The Montaillou payoff.** Much later, meet him again in Montaillou | steps: - | pass: `300 machiavelli helps you in montaillou` still fires. Nothing in this release touches that chain, and it must not have broken
- [ ] `NR16` (qa.md:3762) where: Judge the **writing**, which no check can settle | steps: - | pass: Does the drunkard read as pitiable rather than comic? Is Na Roqua's warning about the dose unsettling? And is `Clear Head` a joke that lands, or one that explains itself too much?
- [ ] `LU13` (qa.md:3863) [save] where: **No duplicate journal.** Check the quest log through all of the above | steps: - | pass: Only `Retrieve the Crystal Mneme from Lucius` appears. `Help Andre the Titan with his tasks` is a superseded duplicate and must **stay** dormant
- [ ] `PO3` (qa.md:4394) [eyes + save] step: Hit a soldier **once** for light damage, well above 40% | say: - | expect: **Nothing.** It does not waste the draught on a scratch. This is the half that the health gate buys, and the reason the potion is not simply in series position
- [ ] `PO5` (qa.md:4396) [eyes + save] step: Fight a **`Soldier1`** or **`Soldier2`** of any variant | say: - | expect: **No draught.** Only the Soldier3 and Soldier4 tiers carry one
- [ ] `PO6` (qa.md:4397) [eyes + save] step: Fight each of the twelve: `Soldier3` ×3, `Soldier4` ×3, `Soldier4 Bow` ×3, `Soldier4 Mace` ×3 | say: - | expect: All drink, scaled to their own maximum -- 35 at the bottom of the ladder, 72 at the top
- [ ] `PO7` (qa.md:4398) step: **The regression row.** Listen to the veterans in a long fight | say: - | expect: Their **barks still work**. The first build of this destroyed the bark bank on all twelve cans; they were restored, but this is the row that proves it in play rather than in a diff
- [ ] `PO8` (qa.md:4399) step: Watch a soldier's attacks after it drinks | say: - | expect: **Unchanged.** The draught is in `Damaged Script Action`; the attack bank in `Shoot Completed` was not touched, and `Skill to select` counts are identical to before
- [ ] `PO9` (qa.md:4400) step: Judge whether it changes the fight | say: - | expect: A veteran should feel like it has **one more round in it** than before, not like a different enemy. If a `Soldier4 Super` now feels spongy, the dial is the 35% fraction or the 40% threshold -- say which direction -- *Judge against the 0.98.0 fidget-and-spill version.*
- [ ] `PO11` (qa.md:4402) [eyes + save] step: Check the drops after killing one | say: - | expect: **Unchanged.** No drop table was touched; the veterans still drop no spirit energy, which is a separate note in the act 6 section
- [ ] `MO28` (qa.md:5980) step: Fabrisse as a Feralkin, Sylvant or Demokin | say: *"...a face like mine on your street"* | expect: `25 tainted`; she does not step back; a human never sees the reply
- [ ] `MO29` (qa.md:5981) step: Aidan at Barter 40+ | say: *"...you are already charging war prices."* | expect: The peace price, then the shop opens 20% cheaper; below Barter 40 the reply is absent
- [ ] `DR1` (qa.md:6426) **NEW** where: A Montaillou hamlet not yet entered (`beforemontaillou`), Maury under attack | steps: Kill all five Vodyanoi at once (a wand or an area spell), then talk to him | pass: His thanks plays once; afterwards he shows a talk cursor and gives his return greeting, without a reload | new: True -- *added after the 1.0 classification*
- [ ] `DR3` (qa.md:6428) **NEW** where: The burned hamlet not yet entered, the attackers near the portal | steps: Kill them all at once | pass: The knight walks to the portal once and says *"Come"* once, not stacked | new: True -- *added after the 1.0 classification*
- [ ] `PD5` (qa.md:6444) **NEW** where: A new game: break the crosses yourself, then reach the hamlet | steps: Walk to where your spirit warns you something is ahead | pass: The Daeva of Pain sits on the wall at (1377,1058) and talks (`1 the warning`), as DV9a | new: True -- *added after the 1.0 classification*
- [ ] `UD1` (qa.md:6450) **NEW** where: A hamlet not yet entered (`beforemontaillou`) | steps: Kill the shapeshifter's true form | pass: It dies without a word: no *"...an excellent and unusual aperitif. Adieu."* (`tools/build_shapeshifter_farewell.py`) | new: True -- *added after the 1.0 classification*
- [ ] `MY6` (qa.md:6481) **NEW** where: MY5, walk out to the hamlet | steps: Look for Maury, click his son Henri | pass: Maury is gone; Henri says *"They took my father to the church. He only ever talked about sheep."* as a balloon, every click | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*

## 4 Crypt (106)


**02 Hamlet Burned**

- [ ] `CR6` (qa.md:5906) [eyes + save] step: Take the quest, then let Montaillou burn (`02 Hamlet Burned`) | say: - | expect: The vanilla failure sweep fails it, as it always tried to -- now against a quest that has states to fail

**02 Hamlet Burned / world map**

- [ ] `BU23` (qa.md:4835) step: Reach the Crypt or Nostradamus, return to the burned hamlet, then try to travel to any Wilderness map | say: - | expect: **You cannot.** Confirm where the world map stops offering them. Everything in acts 1-4 is one-way after this point, and all 780 goblins live behind it

**1 Crypt Entrance / The Garrison's Camp**

- [ ] `CR14` (qa.md:1377) where: **A save that has never entered `1 Crypt Entrance`.** Walk to the sealed shrine door; a stairwell now stands beside it | steps: Step onto the stair | pass: You arrive in **The Garrison's Camp**. **Check the stair is visible, reachable, and not inside the door's own polygon**
- [ ] `CR15` (qa.md:1378) where: In the camp, walk back into the transition polygon | steps: - | pass: You return to `1 Crypt Entrance` at the stair, not at `Start Here` and not into a wall
- [ ] `CR16` (qa.md:1379) where: In the camp, look around | steps: - | pass: No zombies, terrors or festering undead spawn: the four horde spawners inherited from `3 Misc Crypt 1` are stood down. Three Templar knights are standing there
- [ ] `CR17` (qa.md:1380) where: Talk to the camp sentry | steps: *"I'm not here to steal the relic, I'm here to protect it."* | pass: `10 relic` -> *"Are you a Knight? Have you been sent to reinforce us?"* -> the quest opens (CR1), now reachable **before** the Doomed Plateau
- [ ] `CR18` (qa.md:1381) where: Talk to the knight at the fire, and to the one on the wall | steps: Each branch in turn | pass: `1 the fire` through `12 Jehanne`, and `1 the wall` through `41 what we are`. He sends you to Jehanne on the plateau and tells you to speak to her Council first
- [ ] `CR19` (qa.md:1382) where: CR18 after taking the quest from the Spirit Council (state `CRY2CURS`) | steps: *"I am here to end it."* / *"I may be him."* | pass: `30 end it` and `42 the order` -- both absent without the quest state
- [ ] `CR20` (qa.md:1383) where: CR18 after speaking to the Spirit Council at all | steps: *"Your commander says the Council has not spoken to her in a long while."* | pass: `20 the council`; absent to a player who has not been to the Council
- [ ] `CR21` (qa.md:1384) where: Attack any of the three camp knights | steps: - | pass: He goes to combat and gives the garrison's *"You will be destroyed!"*, as the forward knight does

**2 Retreat of Souls**

- [ ] `CR10` (qa.md:1373) where: **A save that has never entered `2 Retreat of Souls`.** Walk in from the Retreat of Souls Entry and head south-east towards the first zombies | steps: - | pass: A Templar knight is standing at (3060, 2140), in the open ground the zombies spawn into. **Check he is on floor and reachable, and that the horde attacks him**
- [ ] `CR11` (qa.md:1374) where: CR10, talk to him | steps: *"I'm not here to steal the relic, I'm here to protect it."* | pass: `10 relic`: *"Are you a Knight? Have you been sent to reinforce us?"* -- then the Templar answer, the lie, or the honest refusal, and the quest opens (CR1)
- [ ] `DP16` (qa.md:5686) step: Check `2 Retreat of Souls` | say: - | expect: Its three `Second Guardian` spawns are now at the restored strength too. They are weight 1, so they stay rare

**7 Doomed Plateau**

- [ ] `CR13` (qa.md:1376) where: Doomed Plateau, talk to the knight by the entrance repeatedly | steps: - | pass: The barks vary across the nine written lines rather than repeating *"Evil things lurk in the darkness"* every time
- [ ] `CV1` (qa.md:3332) step: Enter `7 Doomed Plateau` with **Joan of Arc** as a companion and fight | say: - | expect: She calls out while fighting, **in her recorded voice**: *"Hold strong, brothers!"*, *"En nom Dieu!"*, *"Fight bravely! Pour la France, pour Dieu!"*, *"Is there no end to these abominations?"* or *"These creatures must not steal the relic!"* Roughly one per eight of her own attacks
- [ ] `CV3` (qa.md:3334) step: Stand with Joan while nothing is fighting | say: - | expect: **Silence.** The bank hangs off completed attacks, so an idle companion says nothing
- [ ] `CV4` (qa.md:3335) step: **The regression row for the cutscene.** Arrive on the plateau for the first time and watch the Joan sequence | say: - | expect: Unchanged: `420 wait`, then `421 Now`, then *"These creatures must not steal the relic!"*, **and control returns**. That line is now also in her bark pool; the scene must still play it in its place and end
- [ ] `CV5` (qa.md:3336) [eyes + save] step: Check the dialogue log after a fight with Joan | say: - | expect: Her barks are **not** logged. The cutscene lines still are. Barks repeat, and the log is not for repeats
- [ ] `BL1` (qa.md:5454) step: Fight the **Bonecaller** on the Doomed Plateau | say: - | expect: Roughly one attack in four is a summon: a spellcast animation, then ghouls rising beside him with a summoning effect
- [ ] `BL2` (qa.md:5455) step: Count what the base Bonecaller raises across a whole fight | say: - | expect: Four ghouls, then no more. Tough raises five, Super six -- *0.26.0 also adds a one-time 3-5 ghoul burst below 40% (PH1), so the total is higher than four.*
- [ ] `BL3` (qa.md:5456) [eyes + save] step: Check what comes up | say: - | expect: Ghoul Male and Ghoul Female and their Tough/Super variants -- the Plateau's existing `ghoul clone generator`, not a new creature
- [ ] `BL4` (qa.md:5457) step: Kill the Bonecaller mid-summon | say: - | expect: No orphaned clone generator is left behind and nothing keeps spawning
- [ ] `BL5` (qa.md:5458) step: Talk the Bonecaller down instead, as 0.21.0 allows | say: - | expect: He stops summoning along with everything else. The stand-down is unaffected
- [ ] `DP1` (qa.md:5664) step: Enter `7 Doomed Plateau` and find the Bonecaller, north-east of the slope | say: - | expect: A lich in rotted mail that **does not attack on sight**: `1 the bonecaller`, *"you are the first new thing on this plateau in ninety years"* -- *Line now reads 'in longer than I can count', not 'ninety years'.*
- [ ] `DP2` (qa.md:5665) step: Talk to it as a **Wielder**, or with **Divine 80+**, or **Speech 80+** | say: - | expect: A route into `10 bound`. Each order of approach has its own line; all three reach the same node
- [ ] `DP3` (qa.md:5666) step: Ask *"What are you?"* first | say: - | expect: `5 the answer` -- it raises what falls, the knights cut it down, and tomorrow it raises them again
- [ ] `DP4` (qa.md:5667) step: At `10 bound`, use **Speech 110** or **Divine 80** | say: - | expect: `20 stands down`. It stops, and is retagged into the other army
- [ ] `DP5` (qa.md:5668) [eyes + save] step: Watch it after it stands down | say: - | expect: **The horde attacks it and it fights back.** It is retagged `Scripted Custom 2,Undead` and pointed at `Enemy`, which is what all 81 horde generators target and what every horde spawn carries
- [ ] `DP5a` (qa.md:5669) [eyes + save] step: Check the journal XP after standing it down | say: - | expect: **2000 XP**, from the anchor part `Fixt Talked the Bonecaller Down XP`. If the horde then kills the Lich, that kill XP is theirs, not yours -- 2000 is the whole of the peaceful route's award
- [ ] `DP5b` (qa.md:5670) step: On a character with **karma under 600**, reach `10 bound` | say: - | expect: A third reply: *"Keep your orders. I will open the keep for you, and you will owe me the spear."* -> `21 the bargain`. A high-karma character does not see it -- *Needs karma under 600.*
- [ ] `DP5c` (qa.md:5671) [eyes + save] step: Take the bargain | say: - | expect: 2000 XP from `Fixt Sworn to the Bonecaller XP`, and the Lich is retagged `Player Friend,Undead` pointed at `Undead`
- [ ] `DP5d` (qa.md:5672) step: Walk it toward the keep | say: - | expect: **The Templar garrison attacks it** -- they target `Player,Player Friend` -- and the horde ignores its own commander. It fights the knights
- [ ] `DP5e` (qa.md:5673) step: After the bargain, talk to an Undead Templar | say: - | expect: *"Are you a Knight? Have you been sent to reinforce us?"* has **no good answer left**: all three recruitment replies are gone, including the `<Lie>`. Only *"No, I came to destroy you"* remains
- [ ] `DP5f` (qa.md:5674) step: On a separate run, release the Lich instead, then talk to a Templar | say: - | expect: Recruitment still works. `Fixt sworn to the Bonecaller` is only set by the bargain
- [ ] `DP5g` (qa.md:5675) step: On a **high-karma** character, check the release arm is still offered | say: - | expect: Yes. The release arm is ungated by karma on purpose -- anyone may free it, only the wicked may recruit it
- [ ] `DP6` (qa.md:5676) step: Refuse it, or say you have nothing to say to the dead | say: - | expect: It fights. HP 385/462/520 by party level, AC 80 -- easy to hit, huge pool, **immune to cold, poison and disease, and weakest to fire**
- [ ] `DP7` (qa.md:5677) [eyes + save] step: Kill it | say: - | expect: 1500/2000/2500 XP by tier. This is the first time anything in the game has spawned a `Boss Lich`: three races, a sprite and seventeen animations shipped with no template pointing at them
- [ ] `DP8` (qa.md:5678) step: Find the Bonewright, mid-slope west | say: - | expect: `100 the bonewright` as it plants its standard, and the fallen around you start getting up
- [ ] `DP9` (qa.md:5679) step: Stand and fight near it for a minute without killing it | say: - | expect: Waves keep arriving, roughly every 22 seconds. They are `Greater Skeleton` tiers from a generator it switches on
- [ ] `DP10` (qa.md:5680) step: Kill the Bonewright | say: - | expect: `101 the bonewright falls`, and **the waves stop** -- the relay and its generator are both shut off permanently
- [ ] `DP11` (qa.md:5681) step: Check the Bonewright's own strength | say: - | expect: HP 250/400/600, AC 175/215/300. In vanilla it ran on `Ghoul Male Large` at 150/200/275 while its own race sat unused
- [ ] `DP12` (qa.md:5682) step: Find the Revenant Sergeant, east of mid-slope | say: - | expect: `110 the sergeant`. It is fighting the Templar knights and **has not looked at you**
- [ ] `DP13` (qa.md:5683) step: Bring it below **66%** | say: - | expect: `111 the sergeant rallies` -- its section leaves the knights and closes on you
- [ ] `DP14` (qa.md:5684) [eyes + save] step: Bring it below **33%** | say: - | expect: `112 the sergeant fixates`. It abandons the battle: `Valid Targets` narrows to `Player` and it comes through its own dead
- [ ] `DP15` (qa.md:5685) step: Check the Templar garrison still works | say: - | expect: `UndeadTemplar` unchanged: it still mistakes you for a monster, still recruits a Templar, still says *"Find Jehanne"*
- [ ] `CR2` (qa.md:5902) [eyes + save] step: CR1, then the Spirit Council on `7 Doomed Plateau`, hear the wish out to `40 Pious Child` | say: *"I will see what I can do."* | expect: State 2. Also reachable from `30 Efreet`. A player who never talks to a knight should still get the quest here
- [ ] `CR5` (qa.md:5905) [eyes + save] step: Kill Jehanne, then talk to the Spirit Council | say: - | expect: Its Joan-dead curse plays and the quest **fails** if it was active. If she dies before you ever met a knight, the quest was never active and nothing should appear in the journal

**7 Doomed Plateau (Jehanne)**

- [ ] `CR9` (qa.md:1372) where: Do **not** convince her; return and talk again | steps: - | pass: Still *"I warn you, monster, leave this crypt with haste"*. The warm greeting must not open for a player who never spoke for the Council
- [ ] `CR31` (qa.md:1394) where: Crypt, Jehanne, as a **Templar**: claim the Lance for the order, then press her | steps: *"look at the shield properly, commander"* | pass: `43 the successor` -> `44 what we became`. She stops, will not call you a liar again, and still refuses the Lance
- [ ] `CR32` (qa.md:1395) where: As an **Inquisitor** | steps: *"I hold the Church's writ over the unquiet dead"* | pass: `45 jurisdiction`: Rouen, and then the practical point. `46 the same enemy` from the conciliatory reply -- *0.99.1 removed the Rouen history from her lines; match by node, not text.*
- [ ] `CR33` (qa.md:1396) where: As a **Knight of Saladin** | steps: *"A Saracen of my order stood where I am standing"* | pass: `47 the lamp` -> `48 undo it`. Then the Spirit Council's `31 the Saracen was yours` from its wish account -- *0.99.1: she no longer knows the lamp at a first meeting; check node only.*
- [ ] `CR34` (qa.md:1397) where: As a **Wielder without** the Necromancer title | steps: *"It was not a curse. It was a contract, badly worded."* | pass: `49 the binder`. The Dark Wielder reply must **not** be offered
- [ ] `CR35` (qa.md:1398) where: As a **Wielder carrying** the Necromancer title | steps: *"Your Council is right about me."* | pass: `50 she was right` -> `51 not your knights`. The plain Wielder reply must **not** be offered: the two are mutually exclusive
- [ ] `CR36` (qa.md:1399) where: As a member of the **Goblin Horde**, or carrying Goblin Champion | steps: *"I ride with the Horde of the Khan"* | pass: `52 the khan` -> `53 nothing to weigh`; offered from her first meeting, her hostile return and `10 jehanne`
- [ ] `CR47` (qa.md:1410) where: Recruit Jehanne on the Doomed Plateau | steps: - | pass: She says *"Let us cleanse this place of evil."* over her own head as she joins -- **the first time this line has ever played**
- [ ] `CR48` (qa.md:1411) where: Talk to her as a companion, answer *"No, wait here for my return"* | steps: - | pass: `600 Companion Wait`: *"If that is your order, I will wait and guard here until you return."* Then the reply *"Hold this ground until I return."* closes the conversation. **Check it closes cleanly rather than hanging**
- [ ] `CR57` (qa.md:1420) where: Ask Jehanne *"Tell me about yourself"* as a **female** Scion | steps: *"They burned you for wearing a man's armour..."* | pass: `54 the same armour`. As a **male** Scion, *"What was the charge, in the end?"* -> `55 the charge`. Never both -- *0.99.1 rewrote her trial lines; nodes 54/55 remain, text differs.*
- [ ] `CR58` (qa.md:1421) where: From `54`/`55`, take each of the three routes out | steps: - | pass: `100 spoke to counsel` (only when the Council has been spoken to), `50 Counsel`, `5 Goodbye`

**8 Ante Chamber, 9 Burial Chamber**

- [ ] `CV2` (qa.md:3333) step: `CV1`: keep her through `8 Ante Chamber` and `9 Burial Chamber` | say: - | expect: The line **varies**. All five should turn up over a long fight; one line repeating means the pool is not wired as a pool

**9 Burial Chamber**

- [ ] `AF5` (qa.md:5578) step: In `9 Burial Chamber`, secure the relic, then re-enter Jehanne's polygon | say: - | expect: She reacts to the relic being secured
- [ ] `CR3` (qa.md:5903) [eyes + save] step: CR2, find the lamp of Jah'roosh in `9 Burial Chamber` and talk to the Efreeti | say: *"<Say nothing yet, and look at the lamp.>"* | expect: State 3, whose text warns that the garrison is undead too. The reply loops back so the wish menu is still available
- [ ] `CR4` (qa.md:5904) [eyes + save] step: CR3, wish the curse undone | say: *"I wish to undo the curse laid upon Jehanne's soul..."* | expect: `100 save inga`; the quest completes and pays 2,500 XP; the existing relays (`Wished to Save Inga and Knights`, `Efreet goes away`) still fire
- [ ] `TS6` (qa.md:6098) [eyes + save] where: **Act 4, `9 Burial Chamber`.** Carry the Lion Shield in | steps: Free the knights: *"I wish to undo the curse laid upon Jehanne's soul..."* | pass: The Lion Shield is **taken** and the Holy Shield given, with a combat-log line. The quest completes and its XP still arrives
- [ ] `TS7` (qa.md:6099) [save] where: Same, **without** the Lion Shield | steps: Make the same wish | pass: Quest completes, XP arrives, **no shield**. The grant is gated on carrying it and must not fire empty-handed
- [ ] `TS8` (qa.md:6100) [eyes + save] where: Same | steps: Reach the wish via the clever route -- *"I've heard stories of your kind"* or *&lt;Read the wish itself.&gt;* -- then spend the true wish on the knights | pass: Identical outcome to TS6. Both routes land on the same node
- [ ] `TS9` (qa.md:6101) [save] where: Same | steps: Wish **selfishly** instead: stronger, richer, smarter, or tell him to get lost | pass: No shield, and no quest completion. Only the selfless wish frees them

**Burial Chamber**

- [ ] `CR49` (qa.md:1412) where: Take her into the Burial Chamber and **attack a garrison templar** | steps: - | pass: She turns on the player (`601 Joan Leaves party and Attacks Player`). **This has never fired in vanilla; it is the one thing in tier 9 most worth watching**
- [ ] `CR50` (qa.md:1413) where: CR49 without her -- enter the Burial Chamber alone and attack a templar | steps: - | pass: Nothing of hers fires, no error. The check now asks whether she is alive on the map, so an absent companion must read as absent
- [ ] `CR51` (qa.md:1414) where: Take the Bleeding Lance with her beside you, then walk away from the plinth | steps: - | pass: *"the relic is *safe* at last. I may finally...rest..."* Fires **once**: walk back in and out again and it must not repeat
- [ ] `CR52` (qa.md:1415) where: CR51 without her, and CR51 without picking up the Lance | steps: - | pass: Silence in both cases

**Burial Chamber (assassin)**

- [ ] `PM23` (qa.md:1353) where: Holding the ring, Crypt Burial Chamber assassin | steps: *"Your captain at Montserrat sent me north under this"* | pass: `21 her mark`, then the vanilla vanish-and-fight exactly as `20 threat`; the reply absent without the ring

**Crypt**

- [ ] `AT9` (qa.md:2922) step: **Regression.** Take Joan as an ally into the Crypt and fight beside her | say: - | expect: Her combat banter from 0.56.0 still plays

**Crypt (Efreeti)**

- [ ] `CR26` (qa.md:1389) where: Crypt, the Efreeti, with any Thought magic skill at 80+ | steps: *"<Read the wish itself.>... Grant mine straight."* | pass: `211 true wish` -- the same node IN 6 + Speech 95 reaches. Below 80 the reply is absent, and the social route still works

**Crypt (Joan of Arc)**

- [ ] `S7` (qa.md:1050) where: Joan of Arc, the Crypt | pass: 3 new replies, including claiming the Bleeding Lance for the Order

**Crypt (any trap)**

- [ ] `CR22` (qa.md:1385) [eyes + save] where: Crypt, any trap, with `Lockpick Disarm Traps` **40 or better** | steps: Click the trap | pass: It disarms as before: the sound, *"Disarmed Trap"*, 75 XP, and the trap's polygon goes dead
- [ ] `CR23` (qa.md:1386) where: The same trap with the skill **under 40** | steps: Click the trap | pass: *"The mechanism is beyond you"*, and the trap is still armed -- walking over it still triggers it
- [ ] `CR24` (qa.md:1387) where: CR23, then raise the skill to 40+ and click the same trap again | steps: - | pass: It disarms. **`Trigger Only Once` was 1 in vanilla, so without this release's change to 0 the failed attempt would have locked the trap forever**

**Crypt / Alamut maps**

- [ ] `WD1` (qa.md:4028) [eyes + save] step: **The row this exists for.** Play act 4 or act 8 -- the Crypt, Alamut's Maw of the Assasin, Chamber of Torment, Dark Temple -- and look at what drops | say: - | expect: **Magic rings, amulets, belts, bracers, cloaks and helmets.** 40 enchantments that have never appeared on those slots in this game. Previously only the plain versions dropped
- [ ] `WD2` (qa.md:4029) step: Compare against a vanilla install in the same maps | say: - | expect: Plain equipment still dominates -- it keeps its weighting of 17 against the magic branch's 2. If plain gear has become scarce, the weighting is wrong

**Crypt camp**

- [ ] `TF1` (qa.md:3368) step: Ask the knight at the fire in the Crypt camp how the war goes, at each of the three tide states | say: - | expect: `60 the line has moved`, `61 the line has slipped`, `62 the line is where it was`. **Unchanged.** Three superseded drafts were deleted from `The Fronts`, and this is the report that survives

**Doomed Plateau**

- [ ] `AT4` (qa.md:2917) step: Attack Joan of Arc on the Doomed Plateau | say: - | expect: *"So be it, monster. We will send you back to the fires of perdition."*
- [ ] `PH1` (qa.md:5356) step: Fight a Bonecaller down past **40%** health | say: - | expect: It raises a burst of ghouls once, with the summoning effect. 3, 4 or 5 by tier
- [ ] `PH2` (qa.md:5357) step: Keep fighting below 40% | say: - | expect: The burst does **not** repeat. It is a threshold crossing, not a state
- [ ] `PH3` (qa.md:5358) step: Kill one from above 40% in a single burst of damage | say: - | expect: Crossing below still fires it, or it dies first. Either is acceptable; note which
- [ ] `PH4` (qa.md:5359) step: Judge whether the Plateau is still winnable | say: - | expect: The row that decides whether this stays. The only item that adds enemies mid-fight

**Joan's gallery**

- [ ] `CE3` (qa.md:2588) [eyes + save] step: **The repair.** Walk into Joan's gallery in the Crypt without talking her down, and level up | say: - | expect: **No balloon and no grant.** On 0.72.0 she gained +5 HP and +3 AC per level while still hostile

**Misc Crypts 1-4**

- [ ] `CR38` (qa.md:1401) where: **A save that has never entered the Misc Crypts.** Walk into each of the four | steps: - | pass: Each map now says what it is, once, as you enter: the rear passage, the stone door, the last coffin's walls, the three crypts. **Check each voice fires where the polygon is and not through a wall**
- [ ] `CR39` (qa.md:1402) where: `3 Misc Crypt 1`: throw the lever by the wooden door | steps: - | pass: *"The bar drops into its brackets"*; the door closes visibly (it starts Open); tide +1
- [ ] `CR40` (qa.md:1403) where: `4 Misc Crypt 2`: pass the stone door, then throw the lever behind it | steps: - | pass: *"The counterweight drops and the stone seats itself"*; `Door1` closes; tide +1. **Check the door can still be reopened normally so nobody is sealed in**
- [ ] `CR41` (qa.md:1404) where: `5 Misc Crypt 3`: throw the lever by the last coffin | steps: - | pass: All thirteen protect walls open at once; tide -1
- [ ] `CR42` (qa.md:1405) where: `6 Misc Crypt 4`: throw vanilla's crypt-opening switch | steps: - | pass: The three crypts open and spawn as they always did, plus *"whatever the garrison was keeping in here is loose"*; tide -1

**Retreat of Souls / Doomed Plateau / Ante Chamber / Burial Chamber (coffins)**

- [ ] `CR28` (qa.md:1391) where: Crypt, find the broken coffins on `2 Retreat of Souls`, `7 Doomed Plateau`, `8 Ante Chamber`, `9 Burial Chamber` **without** Necrosage or the Necromancer title | steps: Click each | pass: Bones and dust -- one plain line each. **Check each marker is visible and clickable where it stands**
- [ ] `CR29` (qa.md:1392) where: CR28 carrying **Necrosage** | steps: Click each | pass: The four readings: died twice, killed nine times, opened from the inside, and the untouched original tenants
- [ ] `CR30` (qa.md:1393) where: CR28 carrying the **Necromancer** title instead | steps: Click each | pass: The same four readings: the check is Necrosage OR Necromancer

**Spirit Council**

- [ ] `CR53` (qa.md:1416) where: Ask the Spirit Council *"Who do you think I am?"* as each spirit | steps: - | pass: Ancestral -> `11 we see your dead`; Beastial -> `12 we see the beast`; Demonic -> `13 we see the pit`. **Exactly one of the three should ever be offered**
- [ ] `CR54` (qa.md:1417) where: CR53, then *"Then tell me the rest of it."* | steps: - | pass: Lands on `20 The Wish Explained` and the vanilla story runs normally from there
- [ ] `CR55` (qa.md:1418) where: Reach `40 Pious Child` with karma **1200+** | steps: *"You are asking a great deal of a stranger."* | pass: `41 we know what you are`. With karma **800 or less**, `42 we asked anyway`. Between the two, neither reply is offered and the node is exactly as vanilla left it
- [ ] `CR56` (qa.md:1419) [eyes + save] where: CR55 -> *"I will see what I can do."* | steps: - | pass: Quest state `CRY2CURS` activates, same as vanilla's own reply on that node

**The Garrison's Camp (knight at the fire)**

- [ ] `CR43` (qa.md:1406) where: With tide **positive**, ask the knight at the fire how the line stands | steps: *"How does the line stand today?"* | pass: `60 the line has moved`. With tide negative, `61 the line has slipped`; at zero, `62 the line is where it was`. Exactly one of the three replies should ever be offered
- [ ] `CR44` (qa.md:1407) where: Free the knights (CR4) with tide **positive** | steps: - | pass: *"freed in good order"* -- they go out from the corridors you shut first
- [ ] `CR45` (qa.md:1408) where: CR44 with tide **negative** | steps: - | pass: *"freed into a ruin"*
- [ ] `CR46` (qa.md:1409) where: CR44 having touched no lever at all | steps: - | pass: *"freed from a stalemate"* -- the siege stops having two sides. **This is the vanilla-equivalent path: confirm a player who ignores tier 8 entirely still completes the quest normally**

**anywhere in the act**

- [ ] `PS5` (qa.md:2322) step: Carry it through the **Crypt** (act 4) | say: - | expect: Effectively a plain weapon for that whole act. This is intended, and is why its number is higher than any unconditional suffix
- [ ] `GS4` (qa.md:2368) step: A weapon of **Exorcism** against the Crypt's undead | say: - | expect: Noticeably larger than before, about 12.6 on a 6,000 gold weapon. Undead are 85% of act 4, so this is the easiest of the three to feel
- [ ] `WD8c` (qa.md:4038) step: **The Crypt onward, mojo above 16** | say: - | expect: The full **40**, including Very Rare and Unique. A `Ring Metal Fist` or `Helmet Sylvant` is fair here and was not in act 1
- [ ] `TS13` (qa.md:6108) [eyes + save] where: **The regression.** Play a non-Templar through the Crypt | steps: Finish the act normally | pass: Nothing about the Doomed Knights questline changed: same dialogue, same quest states, same XP. The only addition is one conditional action that does nothing without the Lion Shield

## 5 Nostradamus (110)


**01 Heart Entrance**

- [ ] `HJ1` (qa.md:7656) [eyes + save] where: `01 Heart Entrance`, reach Huko without fighting if you can | steps: *"I have come to help the Prophet."* | pass: The Hujark **standing around you** stop attacking at once. This row proves the retarget. If they keep swinging, the names or the spawn timing are wrong

**01 Heart Entrance (English ogres)**

- [ ] `NO26` (qa.md:1447) where: **A save that has never entered act 5.** Stand near the English ogres on the Heart Entrance for a minute | steps: - | pass: They bark every five seconds or so, eight lines shuffled: *"Engage the savages!"*, *"Press on for England, men!"*, *"For the Queen!"* and so on. **None of these has ever played -- their speaker did not exist and the relay was fired by nothing**
- [ ] `NO27` (qa.md:1448) where: Watch where the English barks appear | steps: - | pass: Over one particular ogre (`English loser`, from the `Big Fight` at 2096,1418), not over the player and not over a Hujark

**01 Heart Entrance (Huko)**

- [ ] `NO1` (qa.md:1422) [eyes + save] where: **A save that has never entered act 5.** Walk in from the wilderness | steps: - | pass: Huko, General to the Hujark, and his guard are standing up the path. **Check first that he is on the floor and can walk to you** -- this spawn point has never run in the shipped game
- [ ] `NO2` (qa.md:1423) where: Stand still after arriving | steps: - | pass: Within a second or two he crosses the ground towards you and opens *"Where do you stand, stranger? Have you come to harm the Prophet, or help us save him from the Druids?"* He must **talk, not attack**
- [ ] `NO3` (qa.md:1424) where: Walk away before he reaches you, then click him | steps: - | pass: Same conversation, `1 Conversation Start`. His talk specifier had no action at all in vanilla
- [ ] `NO4` (qa.md:1425) where: Close the conversation without choosing, then click him again | steps: - | pass: `3 Return Dialogue`: *"You return? Have you changed your stance?"* -- **never reachable in the shipped game**
- [ ] `NO6` (qa.md:1427) [eyes + save] where: Instead answer *"If getting to the Prophet means killing you, then you're my enemy"* | steps: - | pass: The quest **Defeat the Hujark defenders and capture Nostradamus** enters the journal, he says *"Then I will kill you with my own hands!"*, and the fight starts
- [ ] `NO7` (qa.md:1428) where: As an **Inquisitor**, reach any of his nodes | steps: *"In the name of the Inquisition, your cult dies here."* | pass: Replaces the ordinary fight reply -- the two are gated `Inquisitor IS` / `Inquisitor NOT` and never both
- [ ] `NO8` (qa.md:1429) [eyes + save] where: Attack Huko or his guard without talking at all | steps: - | pass: The damaged-script fires: the English quest enters the journal and both turn on you
- [ ] `NO10` (qa.md:1431) [save] where: Leave the act to the wilderness and come back | steps: - | pass: Exactly one Huko. `Already Generated=0` must not produce a second
- [ ] `NO11` (qa.md:1432) where: Stand near Huko for half a minute before talking | steps: - | pass: He barks the Hujark lines every five seconds or so (`HujarkWarriorCanned`, eight nodes). Confirm they position over **his** head
- [ ] `NO60` (qa.md:1481) where: Ask Huko *"Who are the Hujark?"* as a **Feralkin**, **Sylvant** or **Demokin** | steps: - | pass: `41 driven out as we were` -- he looks at you properly for the first time
- [ ] `NO61` (qa.md:1482) where: The same as a **Human** | steps: - | pass: `42 you wear a face they accept`. Never both, and never neither
- [ ] `NO62` (qa.md:1483) where: Reach `10 explanation` with karma **1300+** | steps: *"Then let me say where I stand, and judge it as you like."* | pass: `43 you ask to be believed`. At **700 or below**, `44 you ask to be believed anyway`. Between them, neither reply is offered and the node is exactly as vanilla left it
- [ ] `NO63` (qa.md:1484) where: From each of Huko's four new nodes, take *"I have come to help the Prophet."* | steps: - | pass: `50 help prophet`, and the Hujark quest activates as in NO5
- [ ] `NO64` (qa.md:1485) where: From each of them, take the fight reply | steps: - | pass: The English quest activates and the fight starts, as in NO6. As an **Inquisitor** the reply is the Inquisition's version instead -- never both
- [ ] `NO78` (qa.md:1499) where: **A save that has never entered act 5**, with Speech **below 75**. Talk to Huko | steps: - | pass: Only the two vanilla doors. The third reply must not be offered
- [ ] `NO79` (qa.md:1500) where: The same with Speech **75 or better** | steps: *"I am not here for your Prophet and not here for the Druids."* | pass: `46 safe conduct`. Offered from `1 Conversation Start`, `3 Return Dialogue` and `10 explanation`
- [ ] `NO87` (qa.md:1508) where: **A save that has never entered act 5**, carrying the **Child Killer** title. Let Huko approach, or click him | steps: - | pass: `47 not from you` -- he has the sword up before a word is said. He must **never** open `1 Conversation Start` for this character, from either hook
- [ ] `NO88` (qa.md:1509) where: NO87: look for any way to offer him help, from every node you can reach including `30 Prophet` | steps: - | pass: There is none. All fifteen replies that reach `50 help prophet` are closed to the title. **The first cut of this tier leaked through `30 Prophet`**
- [ ] `NO89` (qa.md:1510) where: NO87 with Speech 75+ | steps: - | pass: The safe conduct is still offered and still works -- he wants you gone, and that is a deal he will take
- [ ] `NO90` (qa.md:1511) where: NO87 without Speech | steps: - | pass: Ask about the Prophet, or fight. Those are the only doors left
- [ ] `NO91` (qa.md:1512) where: Without the title, talk to Huko | steps: - | pass: `1 Conversation Start`, exactly as before. Nothing about the ordinary path changes
- [ ] `NO92` (qa.md:1513) where: Ask Huko *"Who are the Hujark?"* with **Tribal magic at 80+** | steps: - | pass: `48 your magic is ours` -- he looks at your hands rather than your face

**01-04 and caves**

- [ ] `NO34` (qa.md:1455) where: Side with Huko (NO5), then fight through `01`, `02`, `03`, `04` and the caves | steps: - | pass: **English soldiers and bowmen** (`Nos Soldier1/2/3`, `Nos Soldier2 Bow`) instead of Hujark swordsmen. 99 generator parts across nine maps; `02` has the most (34)
- [ ] `NO36` (qa.md:1457) where: NO34: count enemies against NO33 on the same map | steps: - | pass: Roughly the same. If the Hujark path feels heavier, the pacify branch is not firing; if much lighter, the English parts are not activating
- [ ] `NO38` (qa.md:1459) where: NO34 anywhere: wound an English soldier past half health | steps: - | pass: **No snake.** Tier 2's trigger is stripped from every English twin
- [ ] `NO39` (qa.md:1460) where: NO34: check the cave fauna | steps: - | pass: Snakebreed, spirits and vodyanoi attack you on both paths. They were deliberately left alone
- [ ] `NO80` (qa.md:1501) [eyes + save] where: Take it, then cross `01`, `02`, `03`, `04` and the caves | steps: - | pass: **The Hujark ignore you and the English hunt you.** No escort, no commentary line, and **nothing in the journal** -- neither quest activates
- [ ] `NO86` (qa.md:1507) where: Side with the English (NO6), then cross the act | steps: - | pass: Unchanged from tier 3b: Hujark hostile, no English, an English escort, the capture quest

**02 Clan of the Hand A or 04 Clan of the Skull B**

- [ ] `HW1` (qa.md:7530) **NEW** [eyes + save] where: Clan of the Hand or Skull, first visit, fighting the Hujark | steps: Arrive | pass: The log says the acolytes are chanting a ward over their warriors. Warriors are harder to hit while acolytes live | new: True
- [ ] `HW2` (qa.md:7531) **NEW** [eyes + save] where: The same | steps: Kill every acolyte on the map | pass: The log says the ward breaks, and within seconds the warriors are as easy to hit as before | new: True

**02 or 03**

- [ ] `HJ3` (qa.md:7658) where: **The war.** HJ2, stand back on 02 or 03 | steps: Watch | pass: English and Hujark fight each other without you

**02, 03 Tourniquet of Pain, 04**

- [ ] `HJ2` (qa.md:7657) [eyes + save] where: HJ1, walk on to `02`, `03` and `04` | steps: - | pass: No Hujark attacks you. `03 Tourniquet of Pain` is the map that failed most

**02, 03, 04, 08, 09, 10 (escort)**

- [ ] `NO72` (qa.md:1493) where: **A save that has never entered act 5.** Side with Huko, then enter `02`, `03`, `04`, `08`, `09` and `10` in turn | steps: - | pass: A Hujark soldier is standing with you on each, and about a second and a half after you land he calls the stage of the advance -- *"Thank you for your help!"*, then *"You must get to the Seer before the Druids do!"*, and so on to *"Protect the Seer!"*. **Twelve of these lines have never played**
- [ ] `NO73` (qa.md:1494) where: NO72: watch what the escort does | steps: - | pass: He fights the English and **never the player**. An escort swinging at you is the bug to report
- [ ] `NO74` (qa.md:1495) where: Side with the English instead, then cross the same six maps | steps: - | pass: An English soldier escorts you and calls the English series -- *"We must bring the savages to their knees!"* through *"Hurry! We have almost broken through."*
- [ ] `NO75` (qa.md:1496) where: Never commit to either side, then cross those maps | steps: - | pass: Neither escort appears and no line plays. Both ship inactive
- [ ] `NO76` (qa.md:1497) where: Re-enter any of the six maps after hearing its line | steps: - | pass: No repeat. `the advance has been called` holds it per map
- [ ] `NO77` (qa.md:1498) where: NO72 and NO74: confirm you only ever hear one side's line on a map | steps: - | pass: The Hujark line if you sided with Huko, the English line if you sided against him, never both

**02, 04, 08, 09, 10 (summoners and shamans)**

- [ ] `NO67` (qa.md:1488) where: Wound a **shaman** past half health on `08 Cave 3`, `09 Cave 4` or `10 Cave 5` | steps: - | pass: A snake erupts beside it. Those three maps carried the checker and the clone source and had nothing to trigger them
- [ ] `NO68` (qa.md:1489) where: NO67 while carrying **Sahar's ring** | steps: - | pass: No snake, and the *"nothing comes up out of it"* line once per map. Shamans are gated exactly as the swordsmen are
- [ ] `NO69` (qa.md:1490) where: Wound a **Snakebreed Summoner** to a quarter health on `02 Clan of the Hand A` or `04 Clan of the Skull B` | steps: - | pass: It calls in something much worse than a snake -- a Mongol archer or an ogre for a weak party, up to a **Rock Titan** for a strong one
- [ ] `NO70` (qa.md:1491) where: NO69 while carrying **Sahar's ring** | steps: - | pass: It still summons. The ring stops serpents, not rock titans. **If the ring silences the summoners too, the gate has been put in the wrong place**
- [ ] `NO71` (qa.md:1492) where: Kill a summoner outright from above a quarter health | steps: - | pass: Nothing. The trigger is a crossing below 25%

**03 Tourniquet of Pain**

- [ ] `NO81` (qa.md:1502) where: NO80 on `03 Tourniquet of Pain` specifically | steps: - | pass: The map is **full of English**. It has no cave fauna at all, so if the English are not coming on, this is the map that will be empty and the whole design has failed

**05**

- [ ] `HJ5` (qa.md:7660) where: **The seer.** Ally, reach `05`, kill the Assassin and the English guard only | steps: - | pass: You can talk to Nostradamus **without touching the shaman or the Hujark guard**

**05 (the seer)**

- [ ] `EF6` (qa.md:7648) who: Ally with Huko and reach the seer | steps: - | pass: *"Thank you! Now quickly come with me."* now appears over the shaman

**05 Nostrodomus Demesne**

- [ ] `NO9` (qa.md:1430) [save] where: After NO5 or NO6, reach `05 Nostrodomus Demesne` | steps: - | pass: The active quest completes on arrival. **In vanilla this completion fired against a quest that had never been activated**
- [ ] `NO28` (qa.md:1449) where: Side with Huko (NO5), then fight through to `05 Nostrodomus Demesne` | steps: - | pass: After the arrival cutscene the assassin attacks **alone**. The Hujark Shaman says *"The Seer has been expecting you. You may enter now."*, the guard follows with *"Thank you! Now quickly come with me."*
- [ ] `NO29` (qa.md:1450) where: NO28, then stand around for twelve seconds without entering | steps: - | pass: The shaman adds *"Do not keep the Seer waiting."*
- [ ] `NO30` (qa.md:1451) where: Reach the Demesne having sided with the **English** (NO6/NO8) | steps: - | pass: Vanilla behaviour exactly: assassin, then the shaman 1.5s later, then the guard, all hostile
- [ ] `NO31` (qa.md:1452) where: Reach the Demesne having **never met Huko** | steps: - | pass: Same as NO30. The checker is off unless the Hujark flag fired
- [ ] `NO32` (qa.md:1453) [save] where: NO28, then check the journal | steps: - | pass: Only *Protect Nostradamus from the invading English forces* should be active -- confirm siding with the Hujark has not also activated the English quest
- [ ] `NO82` (qa.md:1503) where: NO80, then reach the Demesne | steps: - | pass: The shaman stands aside and says the Seer has been expecting you, exactly as for an ally. Huko's word covers his own men all the way to the door

**05 Nostrodomus Demesne (Nostradamus)**

- [ ] `NO41` (qa.md:1462) where: **A save that has never entered act 5.** Reach Nostradamus and hit him once | steps: - | pass: He opens `30 Combat` -- *"Fool, you cannot fight your fate"* -- then taunts with `1001 Goto combat`, and four seconds later starts casting lightning at you from across the room. **In the shipped game he stood there and took it**
- [ ] `NO42` (qa.md:1463) where: NO41, then hit him again several times | steps: - | pass: No repeat of the opening conversation. The `the seer has laughed once` checker holds it
- [ ] `NO43` (qa.md:1464) where: NO41, then kill him | steps: - | pass: *"I have already transcended this mortal coil... Your failure has been foreseen."* and then the portal opens as it always did
- [ ] `NO44` (qa.md:1465) where: Talk to him without ever attacking | steps: - | pass: No combat, no taunt. The whole thread hangs off the first blow
- [ ] `NO45` (qa.md:1466) where: Ask him **"The Hujark call you their Prophet. What are you to them?"** | steps: - | pass: `10 Nostradamus`: *"To the Hujark, I am a prophet... But I was not always like this."* Offered from both `5 questions` and `3 Return Dialog`, and **never reachable before**
- [ ] `NO46` (qa.md:1467) where: Ask *"What are you?"* as well | steps: - | pass: Still `35 Prophet` -> `35 prophet 2` -> `45 element of prophecy`, unchanged
- [ ] `NO47` (qa.md:1468) where: From `70 dangers`, take *"Tell me about the Betrayer."* and *"Tell me about the serpent."* | steps: - | pass: `70 Betrayer` and `100 Dragon Prophecy`. These were spelled in lowercase in vanilla; if they worked before they still work, and if they did not they do now
- [ ] `NO48` (qa.md:1469) where: NO41 while **sided with the Hujark** (NO28) | steps: - | pass: The shaman and guard stood aside at the door, and the seer still defends himself. Confirm attacking him does not un-pacify the Hujark
- [ ] `NO58` (qa.md:1479) where: Reach `45 element of prophecy` with each of the three spirits | steps: - | pass: Ancestral -> `46 the crowded joining`; Beastial -> `47 the unspeaking joining`; Demonic -> `48 the burning joining`. **Exactly one of the three should ever be offered**, and act 5 has never had a spirit check
- [ ] `NO59` (qa.md:1480) where: NO58, then take each route out | steps: - | pass: `60 visions`, `5 questions`, and goodbye. No dead ends
- [ ] `NO83` (qa.md:1504) where: NO80, then ask Nostradamus *"I took no side to get in here. Does that show, in your visions?"* | steps: - | pass: `49 the one who owed nobody`. Offered only while the safe conduct holds
- [ ] `NO93` (qa.md:1514) where: Ask the seer his questions with **Divine 80+**, then **Thought 80+** | steps: - | pass: `51 the church would burn you` and `52 what you are becoming`. Each offered only to its own specialist
- [ ] `NO94` (qa.md:1515) where: The same carrying the **Necromancer** title | steps: - | pass: `53 the same trade`: *"The difference is not skill and it is certainly not mercy. It is that I asked."*
- [ ] `NO95` (qa.md:1516) where: Ask him about his visions carrying **Stargazer** | steps: - | pass: `54 the stars you read`. This perk is read in exactly one other place in the game
- [ ] `NO96` (qa.md:1517) where: Reach the seer with none of those four | steps: - | pass: None of the four replies is offered and his conversation is exactly as vanilla left it

**06 Cave 1**

- [ ] `NO37` (qa.md:1458) where: NO34 on `06 Cave 1` | steps: - | pass: Unchanged -- that map fields no Hujark, only the apprentice set-piece and fauna

**06 Cave 1 / 02 Clan of the Hand A**

- [ ] `NO65` (qa.md:1486) where: **A save that has never entered act 5.** On `06 Cave 1`, let the Frightened Apprentice flee, then go to `02 Clan of the Hand A` | steps: - | pass: He is there, as he always was. That path is unchanged
- [ ] `NO66` (qa.md:1487) [eyes + save] where: NO65 but **kill him on Cave 1**, then go to `02 Clan of the Hand A` | steps: - | pass: He is **not** there. In the shipped game he was waiting on the next map having just died in front of you

**07 Cave 2 / 09 Cave 4**

- [ ] `NO54` (qa.md:1475) where: Enter `07 Cave 2` from either direction | steps: - | pass: *"The passage narrows and keeps narrowing..."* -- **once**, then never again on that save
- [ ] `NO55` (qa.md:1476) where: Reach the far end of `07 Cave 2` where the loot is | steps: - | pass: *"The crack ends. Whatever the Hujark wanted out of this cave they stopped wanting some time ago..."*
- [ ] `NO56` (qa.md:1477) where: Enter `09 Cave 4`, then find the `Hidden Treasure` | steps: - | pass: *"A store cave, or it was..."* on arrival, and at the cache *"Somebody hid this and did not come back for it."*
- [ ] `NO57` (qa.md:1478) where: Re-enter either cave a second time | steps: - | pass: No repeat of the arrival line

**10 Cave 5**

- [ ] `BW1` (qa.md:2380) [eyes + save] step: **New character, never been to act 5's caves.** Reach `10 Cave 5` and find the Hidden Treasure | say: - | expect: It yields the **Bow of Fiery Smite**, not a random item, and still awards **50 XP**
- [ ] `BW2` (qa.md:2381) step: **The row that proves it is still a secret.** Walk past the spot without searching | say: - | expect: Nothing appears. It is a `CAISecretReveal` and must still require detection, not be lying on the floor
- [ ] `BW4` (qa.md:2383) [save] step: The combat text when it is found | say: - | expect: Still "You have found an item buried at the base of the pole." The line was deliberately not rewritten, because it is as true of a bow as of anything else

**10 Cave 5; Chamber of Torment (act 8)**

- [ ] `BW9` (qa.md:2388) step: **Regression, the one that would be expensive to miss.** In `10 Cave 5`, check the act 5 quest content still works, and in the Chamber of Torment check the Knight of Saladin escort still appears | say: - | expect: Both intact. Each map already carried Fixt work, 2,227 changed lines and 164, and the swap had to layer on top of it rather than revert it

**Caverns of Nostradamus**

- [ ] `NQ5` (qa.md:2719) [save] step: Go to the Caverns and finish the act | say: - | expect: The quest completes and pays its experience on arrival at Nostradamus' demesne, as before

**Clan of the Hand / Skull maps**

- [ ] `HW3` (qa.md:7532) **NEW** [eyes + save] where: The same, on the Hujark alliance or safe conduct | steps: Walk through | pass: Nothing changes: the warriors are not hostile, and no English invader is warded on any route | new: True

**English in Caverns of Nostrodomus**

- [ ] `EH15` (qa.md:4499) step: Fight the **Nostradamus Priests** in act 5 (`English in Caverns of Nostrodomus`) | say: - | expect: **No healing.** A separate can family that casts the plain `Magical Shield` and rotates six selections rather than four; it needs its own pass rather than the same edit

**Heart Entrance, 02 Clan of the Hand A**

- [ ] `NO20` (qa.md:1441) where: **Carrying Sahar's ring**, enter act 5 and wound a helmeted swordsman past half health | steps: - | pass: No snake. Instead, once per map: *"The Hujark strikes the floor with the flat of his blade and calls... Nothing comes up out of it."*
- [ ] `NO21` (qa.md:1442) where: NO20, then wound a second and third helmeted swordsman on the same map | steps: - | pass: No snake and **no repeat of the line** -- `the mark has been read` holds it after the first
- [ ] `NO22` (qa.md:1443) where: NO20, then cross into `02 Clan of the Hand A` and wound a helmeted swordsman | steps: - | pass: The line plays once there too. The mark is set on all five summoning maps from the Heart Entrance, through `COtherMapAction`
- [ ] `NO23` (qa.md:1444) where: Enter act 5 **without** the ring | steps: - | pass: Snakes as in NO12. This is the path that must stay unchanged
- [ ] `NO24` (qa.md:1445) where: Sell or drop the ring before entering act 5, then enter | steps: - | pass: Snakes. The check is made on arrival at the Heart Entrance, so what matters is what you are carrying when you walk in
- [ ] `NO25` (qa.md:1446) where: Enter act 5 with the ring, having **killed** Sahar rather than taken her word | steps: - | pass: Not reachable: the ring is only given at `50 her word`. Worth confirming there is no other source

**Heart Entrance, 02, 03, 04, 07 Cave 2**

- [ ] `NO12` (qa.md:1433) where: **A save that has never entered act 5.** Fight the Hujark on the Heart Entrance and wound a **helmeted** swordsman past half health | steps: - | pass: A snake erupts from the floor within about 75 units of him and joins the fight. **This is the whole of tier 2: if no snake ever appears, the clone is not resolving `$Trigger` and the act simply fights as it always did**
- [ ] `NO13` (qa.md:1434) where: NO12 on `02 Clan of the Hand A`, `03 Tourniquet of Pain`, `04 Clan of the Skull B` and `07 Cave 2` | steps: - | pass: The same. 03 has the most summoners of any map (13 generators)
- [ ] `NO14` (qa.md:1435) where: Wound an **unhelmeted** swordsman, a shaman, or a snakebreed past half health | steps: - | pass: Nothing. Only shield-helmet swordsmen summon
- [ ] `NO15` (qa.md:1436) where: Wound **Huko's guard** past half health during the opening conversation | steps: - | pass: Nothing -- he is a named character and was deliberately excluded. A snake appearing mid-conversation would be the bug
- [ ] `NO16` (qa.md:1437) where: Kill a helmeted swordsman in one blow from full health | steps: - | pass: No snake: the trigger is a crossing below 50%, not a death
- [ ] `NO17` (qa.md:1438) where: Let the same swordsman summon, then check he does not summon again | steps: - | pass: One snake per swordsman per crossing
- [ ] `NO18` (qa.md:1439) where: Watch the party level a snake is summoned at | steps: - | pass: `Snakebreed Venom` for a weak party, `Venom Tough` for a stronger one -- the source generator's four `Max Party Mojo` groups should still scale
- [ ] `NO19` (qa.md:1440) where: **Balance read.** Cross a whole map fighting normally and count the snakes | steps: - | pass: If the act feels longer rather than more varied, the fix is one number (`Constant Value=50`) or one checker per map. Record which map felt worst

**any act 5 map**

- [ ] `NO84` (qa.md:1505) where: NO80, then **strike any Hujark** | steps: - | pass: He fights back, and from then on every Hujark that spawns is hostile again -- on this map **and the next one**. The reply NO83 unlocks should also stop being offered
- [ ] `NO85` (qa.md:1506) where: Side with Huko normally (NO5), then strike one of his men | steps: - | pass: The same revocation. Siding with him and then cutting his men down has to cost the alliance

**any act 5 map (traps)**

- [ ] `NO49` (qa.md:1470) where: **A save that has never entered act 5**, with a **low** Find Traps / Lockpick skill. Cross any map | steps: - | pass: Traps fire: a fire circle, an electrical burst or an ice ring, then damage scaled by Mojo. **Act 5 has never had a trap of any kind**
- [ ] `NO50` (qa.md:1471) where: The same ground with **Lockpick Disarm Traps at 50 or better** | steps: - | pass: The trap is spotted before it fires, and can be disarmed for 250 XP. Below 50 on the disarm attempt: *"The mechanism is beyond you"*
- [ ] `NO51` (qa.md:1472) where: Walk back over a trap that has already fired | steps: - | pass: Nothing. `Trigger Only Once=1`
- [ ] `NO52` (qa.md:1473) where: Count traps per map against the table in the notes | steps: - | pass: 43 across ten maps, heaviest on `02` (6). If a trap seems to be inside rock or unreachable, report the map and rough position -- they are placed on monster spawn points, which should all be walkable
- [ ] `NO53` (qa.md:1474) where: Compare trap damage against a Mojo-30 and a Mojo-15 character | steps: - | pass: 30-45 versus 15-25. The first cut of this tier shipped the Crypt's weaker numbers by mistake; these should be the higher ones

**anywhere in the act**

- [ ] `HJ4` (qa.md:7659) where: Hit an allied Hujark | steps: - | pass: He turns on you, as before. Note whether the rest do
- [ ] `HJ6` (qa.md:7661) [eyes + save] where: **Safe conduct**, Speech 75 | steps: Walk the whole act | pass: Same as HJ1, HJ2 and HJ5
- [ ] `HJ7` (qa.md:7662) where: **The regression.** Ignore Huko, or fight him | steps: Walk the act | pass: Hujark attack as always. No English appear
- [ ] `HJ8` (qa.md:7663) where: **Judgement.** Compare a full walk on the ally route with the ignore route | steps: - | pass: The ally route should now feel like choosing a side. Note if the two armies leave too little to do, or too much -- *Judgement row.*

## 6 Barcelona Attack (124)


**Blacksmith map**

- [ ] `BA7` (qa.md:5842) step: **A save that has never entered act 6.** Find the blacksmith during the siege and ask where Galileo and Leonardo are | say: *"Where are Galileo and Leonardo? Their workshops are open to the street."* | expect: He puts the hammer down and says they were taken west with a guard who had a list. **Find Galileo and DaVinci** enters the journal -- a quest that shipped with a blank name and no states
- [ ] `BA8` (qa.md:5843) [eyes + save] step: BA7, then check the journal | say: - | expect: One entry, one state. Not an empty or unnamed quest line
- [ ] `BA13` (qa.md:5848) step: Ask the blacksmith for supplies as before | say: - | expect: His vendor path is unchanged, and his three recorded voice-over lines still play
- [ ] `BA48` (qa.md:5892) step: As a Templar, then as an Inquisitor, talk to the blacksmith | say: - | expect: Both get `30 the orders` -- what the two orders lost in the district
- [ ] `BA49` (qa.md:5893) step: As a Feralkin or Sylvant, talk to the blacksmith | say: - | expect: `40 no flinching`. He has no attention left for a tainted face today
- [ ] `BA50` (qa.md:5894) step: Holding **Slayer of Innocents** (BA22), talk to the blacksmith | say: - | expect: `50 the reports`. He sells to you and tells you not to come back after the city is standing
- [ ] `BA51` (qa.md:5895) step: As a plain human with no order and no title | say: - | expect: None of the three appear, and his vanilla replies are unchanged

**Church Crypt Interior Siege**

- [ ] `BA52` (qa.md:5896) step: Enter `Church Crypt Interior Siege` and look around | say: - | expect: Hover lines for the room and for one slab in the wall. **This map had thirteen parts and nothing to do**
- [ ] `BA53` (qa.md:5897) step: Walk toward the chest at 560,600 without any Traps skill | say: - | expect: Poison gas, 25-40, once
- [ ] `BA54` (qa.md:5898) step: The same with Traps/Perception enough to spot it (`Skill Adjustment=10`) | say: - | expect: The trap is revealed and can be disarmed at Lockpick 40
- [ ] `BA55` (qa.md:5899) step: Open the chest behind it | say: - | expect: Locked at -40. The sacristan's plate
- [ ] `BA56` (qa.md:5900) step: Use the dead guard on the stair | say: - | expect: A line about his sword and which way his feet are pointing

**Crossroads Siege**

- [ ] `EH9` (qa.md:4493) step: `Crossroads Siege` -- where the nearest soldier generator is **308** away, beyond the radius | say: - | expect: The Priest heals **only itself**. Expected, not a bug: 7 of the 24 Priest placements are out of reach of anyone else
- [ ] `MN1` (qa.md:4575) where: **Crossroads Siege**, as a mage, on a save that has **never entered act 6** | steps: Fight the siege normally and do not go out of your way to hunt pickups | pass: You run dry **noticeably less** than before. This is the row the whole change exists for, and it is a feel question -- report whether it still runs out, not whether you saw the orbs
- [ ] `MN2` (qa.md:4576) where: The same map, same character | steps: Count roughly how often a spirit orb is within reach of a fight | pass: Mana now appears **where the fighting is**, because every new fount sits inside an enemy spawn area. If orbs feel like they are in empty ground instead, say so
- [ ] `MN6` (qa.md:4580) where: Any new orb | steps: Walk over it | pass: It is picked up and credits mana like any other. The blocks are copies of vanilla's own fount, so a difference here means the template is wrong
- [ ] `MN7` (qa.md:4581) where: Watch for an orb inside a wall or on unreachable ground | steps: - | pass: None. Placement is inside generator ovals only, but *walkable is not reachable* -- if one is stranded behind geometry, report the map and roughly where
- [ ] `MN8` (qa.md:4582) where: Two orbs stacked on the same spot | steps: - | pass: None. All 36 positions are distinct and checked against the existing founts
- [ ] `MN9` (qa.md:4583) where: A **melee** character through Crossroads Siege | steps: - | pass: No worse than before. Nothing was removed and no enemy changed; the only risk is orbs cluttering a fight visually
- [ ] `BA14` (qa.md:5849) step: **A save that has never entered act 6.** Cross from `Gate District Siege` into `Crossroads Siege` | say: - | expect: About a second after landing: *"The crossroads is not a crossroads any more..."* **This map had no balloon, no conversation and no dialogue tree at all**
- [ ] `BA16` (qa.md:5851) step: Reach the road to England at the western end | say: - | expect: *"The road west, and the ruts in it are fresh..."*
- [ ] `BA17` (qa.md:5852) step: BA16 **without** having asked the blacksmith (BA7) | say: - | expect: The plain line, and no XP. The evidence is what the blacksmith's answer turns the ruts into
- [ ] `BA18` (qa.md:5853) [eyes + save] step: BA16 **after** BA7, with *Find Galileo and DaVinci* active | say: - | expect: The longer line -- the cracked lens and the wax tablet -- and **1500 XP, once**
- [ ] `BA19` (qa.md:5854) [eyes + save] step: Walk back over the western end again | say: - | expect: No repeat and no second payment
- [ ] `BA20` (qa.md:5855) step: Fight anywhere on the map for a minute | say: - | expect: English soldiers shout: *"Press forward, men!"*, *"Attack! For England!"*, *"For the Queen!"* Six of the thirty-four generators are armed
- [ ] `BA21` (qa.md:5856) step: Compare the volume against `Gate District Siege` (BA4) | say: - | expect: Similar. This map has no defenders, so only the English are heard
- [ ] `XS22` (qa.md:7602) where: Crossroads Siege, on a save that has not entered it | steps: Walk the road to the junction | pass: The stand is at the junction just west of the catapult rocks, whole, and nothing is drawn over it. You can walk up to it from the road and click it. The description fires as you approach -- *Needs a save that has not entered Crossroads Siege.*
- [ ] `XS23` (qa.md:7603) where: The same, with Jehanne or the golem, and soldiers still alive around you | steps: Take that route | pass: They reach the base of the stand before they die. If frozen men block them, the 12 second timer still ends the scene
- [ ] `XS2` (qa.md:7613) where: Click it, with none of the routes | steps: - | pass: The description and only *<Leave it.>*
- [ ] `XS3` (qa.md:7614) [eyes + save] where: Thought 150 | steps: *<Obliterate it.>* and click on | pass: Fire, lightning, ice, shake. **All mana gone, about half your health.** The standard vanishes and a burn mark stands in its place
- [ ] `XS3a` (qa.md:7615) [eyes + save] where: The same | steps: Compare your mana before and after | pass: It is **zero**. 0.98.0's first draft took nothing, because a take larger than the pool fails
- [ ] `XS4` (qa.md:7616) [eyes + save] where: **The row this exists for.** After any route | steps: Stand among the soldiers | pass: **Every English soldier stops attacking** and you can walk through. Stay among them for a minute, near bowmen and near melee men: barks keep coming from individual soldiers on screen, *"This is Spain..."*, and they keep coming as you walk Druids, golems and wolves still attack. If soldiers keep swinging, the names or the pacify failed
- [ ] `XS5` (qa.md:7617) [eyes + save] where: Divine 150, Tribal 150, and ST 10 with EN 8 | steps: Each in turn | pass: Each with its own text and effects. Brute force takes about two thirds of your health and no mana
- [ ] `XS6` (qa.md:7618) [eyes + save] where: Joan with you | steps: *<Look to Jehanne.>*, *Do it.* | pass: She **walks to the standard** before the light takes her, her body stays there, the soldiers wake, and the ending shows `900 friend joan standard`. **Refusing keeps her** and the standard stands
- [ ] `XS6a` (qa.md:7619) where: **The cutscene.** XS6 or XS7, in the thick of the fight | steps: - | pass: **Nothing moves but the one walking, and you take no damage.** The camera follows them to the standard and holds on the body, then returns to you with your controls back. **If you are left unable to move, that is the bug this row exists for**
- [ ] `XS7` (qa.md:7620) [eyes + save] where: War Golem with you | steps: *<Order the golem to destroy it.>* | pass: It **walks to the standard**, then explodes, and the ending shows `900 friend golem standard`
- [ ] `XS8` (qa.md:7621) where: **Wounded.** At 60% health, and again below 25%, any route | steps: - | pass: You survive it, and **nothing hits you during the scene**. Controls come back afterwards
- [ ] `XS9` (qa.md:7622) where: **Judgement.** A mage at the Siege | steps: What is your level, and your school total? | pass: Is 150 a main school rather than a hybrid? -- *Judgement row.*
- [ ] `XS11` (qa.md:7624) [eyes + save] where: **The price.** After any route | steps: Attack one woken soldier in melee, then one with a bow or spell | pass: He alone fights back in **both** cases. The rest stand. **Karma falls by 50 per kill.** XP and the drop still arrive
- [ ] `XS21` (qa.md:7631) where: **Waking.** Stand among soldiers and break the standard | steps: - | pass: Within about three seconds of the scene ending, every man in view says a bewildered line once, not all in the same instant, with none of them in the log. After that it settles to the occasional line
- [ ] `XS20` (qa.md:7632) where: **The stand.** Find it at the crossroads before breaking it | steps: - | pass: A dark twisted druid lamp-stand, whole and fully visible with nothing drawn over it, and the opening text calls it a lamp-stand. The charm effect pulses at its lamps every four to six seconds, silently, and stops the moment it breaks. After it falls the burn scar sits under where its base was, and sacrifices walk to its base -- *Find it at the junction per 0.98.1, not the 0.98.0 spot.*
- [ ] `XS19` (qa.md:7633) where: **Talking to them.** After the standard breaks, hover and click several English soldiers. Then force attack one | steps: - | pass: The cursor shows talk, not attack, on a man you have not hit. The player walks up and he says one of the eight waking lines over his own head. Force attack still works. A soldier you have damaged fights back. Your attack stops after that first hit, and one more click on him then attacks continuously as normal, without stopping at each swing
- [ ] `XS14` (qa.md:7634) [eyes + save] where: **Save and reload.** Save just after the break, reload, leave the map and return | steps: - | pass: Soldiers stay stood down. If barks stop after a reload that is minor; note it. Karma and the slide flag survive

**Crossroads to England**

- [ ] `DF1` (qa.md:2965) step: Leave the Crossroads siege, cross the road map and walk up to the portal at the far side | say: - | expect: Your spirit's summoning effect plays, the spirit appears beside you, and your controls lock
- [ ] `DF2` (qa.md:2966) step: Listen | say: - | expect: The finale, **with voiceover**, in your own spirit's register. Beast: *"Now the wolf has shed its false coat"*. Demonic: *"...placing the world in *check*. Perhaps we should pursue with haste before he declares *mate*"*. Elemental: *"Now our *true* adversary has moved against us directly"*
- [ ] `DF3` (qa.md:2967) step: **The row that matters most.** Take any reply through to its end | say: - | expect: The spirit plays its disappear animation and **your controls come back**. This scene runs inside a non-interactive sequence and four of its exits ended nothing
- [ ] `DF4` (qa.md:2968) step: Elemental only: take *"Do you know the identity of our adversary?"* | say: - | expect: Two more nodes, the Daeva and the Disjunction, then three karma replies
- [ ] `DF5` (qa.md:2969) step: Elemental only: from there take *"Agreed, we must pursue our enemy and recover the relics."* | say: - | expect: *"Your valor inspires strength and hope within me, rivaling even King Richard's courage."* Vanilla pointed this reply at a node that does not exist in that tree
- [ ] `DF6` (qa.md:2970) step: Beast only: take *"Agreed, we must pursue our enemy and recover the relics."* | say: - | expect: *"Let us continue our hunt for the truth."* **Not** *"Be wary! Such instincts have led many to ruin"*, which is what both replies used to fire
- [ ] `DF7` (qa.md:2971) step: After the scene, walk out of the area and back to the portal | say: - | expect: Nothing fires a second time
- [ ] `DF8` (qa.md:2972) step: Click the portal | say: - | expect: You relocate to the English Shrine as before
- [ ] `DF10` (qa.md:2974) [save] step: **Regression.** Check your quest log on that road | say: - | expect: *"The Druid force is falling back west through the crossroads, and the True Cross is going with them. Follow it."* unchanged from 0.32.0
- [ ] `MN3` (qa.md:4577) [eyes + save] where: **Crossroads to England map** | steps: Walk it end to end | pass: Eight founts rather than one. This map had the worst ratio in the act at 1.2 mana per spawn

**Crossroads to England map**

- [ ] `ES54` (qa.md:5756) step: Carrying **Servant of the Queen** from act 1, talk to Surrey O'Connell at `Crossroads to England map` | say: - | expect: A third reply, about the service the Queen set her hand to. He goes cold: *"Do not say my name where anybody writes things down."* -- *Needs Servant of the Queen from act 1.*
- [ ] `ES55` (qa.md:5757) step: Open the Regent's chest after ES54 | say: - | expect: No shout, no guards. Same outcome as the clover and the Holy Office -- all three set `Surrey looks away`
- [ ] `ES56` (qa.md:5758) step: Tell him *"You have nothing to fear from me, Surrey."* | say: - | expect: *"No. No, I have not, and I have not from the last four either, and here I still am weighin' out bolts on the wrong road."*
- [ ] `ES57` (qa.md:5759) step: Carrying the clover **and** the title | say: - | expect: Both replies offered. They are different reasons, not ranked alternatives; either works
- [ ] `ES58` (qa.md:5760) step: Carrying neither, and no Inquisitor rank | say: - | expect: Only his vanilla replies plus the PE 8 and Speech 70 routes. Unchanged
- [ ] `BA9` (qa.md:5844) [eyes + save] step: Reach `Crossroads to England map` | say: - | expect: **Pursue the Retreating Druid Forces and Recover the True Cross** enters the journal about a second after you land
- [ ] `BA10` (qa.md:5845) [eyes + save] step: Leave and re-enter that map | say: - | expect: No second copy of the entry. `the pursuit has been called` holds it
- [ ] `BA43` (qa.md:5887) step: **A save that has never entered act 6**, carrying the Clover from the Port District Irish sailor. Talk to Surrey O'Connell | say: - | expect: A new reply offering the clover. He stops grovelling and tells you to take what you need off the Regent's pile
- [ ] `BA44` (qa.md:5888) step: BA43, then open the Regent's chest | say: - | expect: **No shout, no guards, and Surrey stays friendly.** In vanilla only Sneak 100 avoided the alarm
- [ ] `BA45` (qa.md:5889) step: The same without the clover and without Sneak 100 | say: - | expect: He shouts *"That's the Regent's loot!"*, the `chest guards generator` wakes and he turns on you -- unchanged
- [ ] `BA46` (qa.md:5890) step: As a sworn Inquisitor, talk to Surrey | say: - | expect: *"The Spanish -- no. No, guvna', I never --"* and the same look-away
- [ ] `CO1` (qa.md:7538) **NEW** [eyes + save] where: Crossroads to England, having broken the standard, on a save that has not walked the road | steps: Walk it | pass: Two archer groups do not attack. Clicking one gives a deserter line. Without the standard broken they fight as before | new: True
- [ ] `SH9` (qa.md:7584) **NEW** [eyes + save] where: Crossroads to England | steps: - | pass: Three of the archer pairs are druids | new: True

**Gate District Siege**

- [ ] `MN4` (qa.md:4578) where: **Gate District Siege** | steps: Play it | pass: **Unchanged.** 19 founts, 1,077 mana. If this map feels different, something leaked and the change is wrong
- [ ] `BA1` (qa.md:5836) step: **A save that has never entered act 6.** Stand in the fighting on `Gate District Siege` for a minute | say: - | expect: Both sides shout. Spaniards: *"To Hell with these accursed druids!"*, *"God save Barcelona!"*; English: *"Attack! For England!"*, *"For the Queen!"* **Nineteen lines across three trees, none of which has ever played**
- [ ] `BA3` (qa.md:5838) step: Watch where the balloons appear | say: - | expect: Over the soldiers themselves, not over the player. They position on `$Trigger`
- [ ] `BA4` (qa.md:5839) step: Listen for about a minute on either map | say: - | expect: Roughly one line per armed soldier every eight seconds, plus a steadier defender line every twenty-four. **If it reads as a wall of text, the count to reduce is the six-per-side cap** -- *Judgement row on volume.*
- [ ] `BA5` (qa.md:5840) step: Listen for the steadier defender lines specifically | say: - | expect: *"We must remain vigilant."*, *"The gall of these druids!"*, *"Spain is too powerful for the druids!"* One of the six is *"I'll secure this area."*, which can land mid-fight -- known, and noted in the release
- [ ] `BA6` (qa.md:5841) step: Kill every English soldier near an armed defender | say: - | expect: The defender keeps talking. There is no end-of-fight event on these maps, so the lines are timed rather than triggered
- [ ] `BA27` (qa.md:5871) step: **Without** the title, enter `Gate District Siege` and talk to the man calling for Phillipe | say: - | expect: He asks you to look for a boy in a red cap. **Vanilla gave every player the accusation instead**
- [ ] `BA28` (qa.md:5872) step: **With** the title, do the same | say: - | expect: *"Leave me alone! Haven't you done enough?!"* -- the shipped line, now on the shipped condition
- [ ] `BA29` (qa.md:5873) step: Walk past him without talking | say: - | expect: The old polygon bark still fires: *"Phillipe! Where are you?!"*
- [ ] `BA30` (qa.md:5874) step: Find Phillipe around 2694,1251, behind a barrel, **before** speaking to his father | say: - | expect: He talks, but the reply that sends him home is not offered
- [ ] `BA31` (qa.md:5875) [eyes + save] step: Speak to the father first, then find Phillipe | say: - | expect: The reply is offered; he runs; **1000 XP, once**, and a closing line about the man who stops saying one word
- [ ] `BA32` (qa.md:5876) step: Go back to where Phillipe was | say: - | expect: He is gone, and no second payment
- [ ] `BA33` (qa.md:5877) step: **A save that has never entered act 6.** On `Gate District Siege`, find the woman around 2551,1520 and talk to her | say: - | expect: An ordinary Barcelona citizen greeting. **She did not exist; the map's relay was positioning a balloon over her name**
- [ ] `BA34` (qa.md:5878) step: Murder her, or murder the man searching for Phillipe, while she is alive to see it | say: - | expect: *"Ayudame! Help me! Guards!"* and about two seconds later **the whole garrison turns on you**, with a +40% AC buff -- the same consequence vanilla gives for attacking a guard
- [ ] `BA35` (qa.md:5879) step: Murder the man searching for Phillipe **after** killing her | say: - | expect: No scream and no turn. The witness has to be alive
- [ ] `BA36` (qa.md:5880) step: Let the English kill defenders all around you without lifting a hand | say: - | expect: Nothing happens. The scream is armed on civilians only, so the garrison never blames you for the siege
- [ ] `BA37` (qa.md:5881) step: Attack a defender directly, as in vanilla | say: - | expect: The garrison turns, as before. Unchanged
- [ ] `BA38` (qa.md:5882) [eyes + save] step: Find the `Generic Gaurd NPC` body at 1618,845 and use it | say: - | expect: *"Stranger...here...take my gold. Don't let those English have it..."* and **250 gold**, once
- [ ] `BA39` (qa.md:5883) step: Find the `Soldier1` body at 1678,2914 | say: - | expect: *"I am sorry Espana...I do not know why we came with swords drawn and bloodlust in our hearts..."*
- [ ] `SG1` (qa.md:7522) **NEW** [eyes + save] where: Gate District Siege, on a save that has not entered it | steps: Kill every druid priest on the map | pass: Within seconds the English soldiers stop fighting, each says a waking line ("This is Spain. Why am I in Spain?"), and clicking one talks | new: True
- [ ] `SG2` (qa.md:7523) **NEW** [eyes + save] where: The same, after the stand-down | steps: Force attack one soldier | pass: Every English soldier on the map turns hostile again | new: True

**Gate District Siege / Temple District Siege**

- [ ] `EH1` (qa.md:4486) step: **The row the feature exists for.** `Gate District Siege` or `Temple District Siege`, a fight with a **Priest and soldiers together**. Wound a soldier, do not kill it, and watch the Priest | say: - | expect: The soldier's health **goes back up**. This is the first time anything in Lionheart has healed an enemy, and it is the one thing that cannot be proved statically

**Temple District Siege**

- [ ] `MN5` (qa.md:4579) where: **Temple District Siege** | steps: Play it | pass: **Unchanged.** 30 founts, 2,087 mana. Same test as MN4
- [ ] `BA2` (qa.md:5837) step: BA1 on `Temple District Siege` | say: - | expect: The same, quieter -- that map has one defender generator and three attacker generators still standing
- [ ] `BA40` (qa.md:5884) step: On `Temple District Siege`, walk the length of the map using bodies | say: - | expect: Six of them speak, three Spanish and three English, spread west to east. **Vanilla had 62 bodies and zero talkable ones on this map**
- [ ] `BA41` (qa.md:5885) [eyes + save] step: The dying Spaniard on the Temple District | say: - | expect: Also pays 250, once
- [ ] `SG3` (qa.md:7524) **NEW** [eyes + save] where: Temple District Siege | steps: Repeat SG1 and SG2, and check the siege still plays to its end | pass: Same results, and nothing in the siege waits forever on English deaths | new: True

**anywhere in the act**

- [ ] `BF1` (qa.md:3612) where: Act 6 or 7, find ordinary English infantry (`Soldier1`) | steps: Hit one once, then watch it | pass: A visual effect plays over it, and it becomes **more durable** than its unhit companions for about 20 seconds
- [ ] `BF2` (qa.md:3613) where: **The row that proves it.** Any of the seven archetypes | steps: Hit it and watch for the effect over its head | pass: **Something visibly happens.** If no effect ever plays on any archetype, the hook is not firing and nothing else in this section is testable
- [ ] `BF3` (qa.md:3614) where: `Soldier1` again | steps: Keep hitting the same one well past 20 seconds | pass: The buff **does not re-apply**. One per creature, ever
- [ ] `BF4` (qa.md:3615) where: Swordsmen / axemen (`Soldier2`, `Soldier2 Axe`) | steps: Wound one to **below half health** | pass: Only *then* does it buff -- it should hit noticeably harder and faster afterwards, not from the first blow
- [ ] `BF5` (qa.md:3616) where: Same, but kill one quickly from full health | steps: - | pass: It **never** buffs. The trigger is a health threshold, so a fast kill should skip it entirely
- [ ] `BF6` (qa.md:3617) where: English archers (`Soldier2 Bow`) | steps: Hit one once, then back off and let it shoot | pass: It fires **faster** and should hit more often. This is the one buff whose effect is easiest to misread -- watch the rate, not the damage
- [ ] `BF7` (qa.md:3618) where: English priests or priestesses | steps: Hit one once, then let it cast | pass: It casts **faster**. Compare against an unhit one beside it if you can
- [ ] `BF8` (qa.md:3619) where: War golems -- fire, cold or electricity | steps: Wound one below 40% | pass: It buffs, and the effect differs by element: venting, riming, arcing
- [ ] `BF9` (qa.md:3620) where: **The element check.** Bring the matching damage type to a golem -- fire against a fire golem | steps: Wound it below 40%, then keep using that element | pass: It gets **harder to hurt with its own element specifically**, not with everything. If all three golems feel identical, the per-element resistance is not landing
- [ ] `BF10` (qa.md:3621) where: Fight a mixed English group | steps: - | pass: Buffs fire **independently per creature**. One soldier bracing must not brace the others, and must not consume their one-shot
- [ ] `BF11` (qa.md:3622) where: **The timing.** Trigger a buff, then disengage and wait ~30 seconds | steps: Re-engage | pass: The buff has **expired**. These are windows, not permanent upgrades. If it never wears off, the duration is not being applied
- [ ] `BF12` (qa.md:3623) where: Any buffed creature | steps: Let it buff, then check it is not healing | pass: These 36 cans buff and do **not** heal. Healing belongs to the 12 veteran cans only
- [ ] `BF13` (qa.md:3624) where: The two excluded cans | steps: Find `Priest Near Death` and a deactivated war golem | pass: Neither buffs. Both were deliberately left out
- [ ] `BF14` (qa.md:3625) where: **The regression.** Find a veteran soldier from 0.34.0 (`Soldier3` / `Soldier4` lines) | steps: Wound it to 40% health | pass: **It still drinks and heals, exactly as in 0.34.0, and gains no buff.** Those 12 cans were meant to be untouched by this release
- [ ] `BF15` (qa.md:3626) where: **The control.** Fight any non-English enemy -- goblins, undead, thugs | steps: - | pass: Nothing changed anywhere outside the English army
- [ ] `BF16` (qa.md:3627) where: Judge the **feel**, which no check settles | steps: Fight several English groups | pass: Does the army read as reacting to you, or as arbitrarily getting stronger? The two trigger styles were chosen so stiffening-on-contact and escalating-near-death feel different. If they are indistinguishable in play, the triggers want rethinking rather than the numbers
- [ ] `PO10` (qa.md:4401) step: Fight a **mixed group**: a Priest plus veteran soldiers | say: - | expect: The Priest heals them *and* they drink their own draught. That stacking is intended but has never been seen -- if it makes a group unkillable, this is the row that will say so
- [ ] `EH2` (qa.md:4487) step: Fight a Priest **alone** and wound it | say: - | expect: It heals **itself** -- the Priest is `Category=Enemy` like everything else, so it is inside its own oval
- [ ] `EH6` (qa.md:4490) step: Watch a Priest over a long fight and count | say: - | expect: Roughly **one cast in four** is a heal; the other three are Fire Orb, Spike or Lightning Bolt. If healing feels relentless, the bank weighting is the dial -- say so rather than guessing a number
- [ ] `EH7` (qa.md:4491) step: **Does it change how you fight?** Take the same Priest-and-soldiers fight twice: once ignoring the Priest, once killing it first | say: - | expect: Killing the Priest first should be **noticeably better**. That is target priority, and it is the entire point -- the first thing in this game that makes *your* behaviour change rather than the enemy's
- [ ] `EH8` (qa.md:4492) step: Judge the magnitude: about **11-18 HP** per trigger, up to twice per cast | say: - | expect: Enough to matter, not enough to make a soldier unkillable. If it out-paces your damage, the race preset of 150 is the dial
- [ ] `EH11` (qa.md:4495) [eyes + save] step: Kill a Priest and check the drops | say: - | expect: **Unchanged.** `English Priest Drop Action` was not touched; it carries no spirit energy, which is a separate note in the act 6 section
- [ ] `EH12` (qa.md:4496) step: Fight **`Priest Tough`**, then **`Priest Super`** | say: - | expect: Both heal, and **harder**: presets 200 and 250 against the base tier's 150, so roughly **14-22** and **17-26 HP** per trigger. If a Super Priest out-heals your damage outright, that is the row to report and the preset is the dial
- [ ] `EH13` (qa.md:4497) step: Compare the three tiers side by side if you can | say: - | expect: The heal should scale with the tier the same way their shield already does -- the presets are copied from `ENEMY Magical Shield`'s own 150/200/250 ladder on these exact cans, not chosen freshly
- [ ] `EH14` (qa.md:4498) step: Fight **`Priest Near Death`** | say: - | expect: **No healing.** It selects no skill at all in vanilla and is a scripted one-off, so it was left alone
- [ ] `ES28` (qa.md:5812) [save] step: Check your titles after act 6 has failed the conspiracy quest | say: - | expect: **The title survives.** Act 6's bulk quest-fail is `IfActive`, so a completed conspiracy is untouched
- [ ] `BA42` (qa.md:5886) step: Re-use any body that has already spoken | say: - | expect: Nothing. Each specifier is once-only, and no second payment
- [ ] `LR11` (qa.md:6650) **NEW** where: The Surrey vendor, siege: *"Nevermind. Goodbye."* | steps: - | pass: the conversation ends with no fight | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `RB7` (qa.md:6719) **NEW** where: An endgame map with these guards (`END GAME Calle Perdida`, the siege) | steps: A guard's greeting | pass: No summon reply | new: True -- *added after the 1.0 classification*
- [ ] `FB1` (qa.md:7468) **NEW** where: Temple Initiate, Stone Chamber or Antechamber, or a Barcelona siege after its druids appear, first visit | steps: Wound an English soldier below a third of his health while a druid lives | pass: He shouts and runs toward the druids, not fighting back while he runs, then returns healed | new: True -- *added after the 1.0 classification*
- [ ] `BF1` (qa.md:7477) **NEW** where: Gate or Temple District Siege, first visit | steps: Fight until a druid priest appears, kill every one | pass: The soldiers keep fighting until the last druid falls, then stand down and wake. Arriving alone does NOT stand them down | new: True -- *added after the 1.0 classification*

## 7 English Shrine (110)


**01 Outside Shrine**

- [ ] `SU3` (qa.md:5435) step: Meet Grace O'Malley on the act 7 landing beach and let her fight | say: - | expect: She survives it -- 190 AC, 165 HP, OneHandedMelee 110, Evasion 55, which is what 0.19.0's review intended
- [ ] `AL51` (qa.md:5746) step: Recruit Grace in act 7 and dismiss her on `01 Outside Shrine` | say: - | expect: Unchanged from 0.19.0. Her switch replies are goto-only from the arrival conversation on that map, so they were never at risk
- [ ] `ES38` (qa.md:5773) [eyes + save] step: **A save that has never entered act 7.** After ES37, land at `01 Outside Shrine` | say: - | expect: **Grace is on the beach at 505,639**: *"You have found me! First you spared me in Barcelona and now you have come so far to rescue me."* Her generator shipped inactive, unnamed and with no AI
- [ ] `ES39` (qa.md:5774) step: Ask her about the druids | say: - | expect: *"Once they fought the English with us, but now they have formed an alliance with the Queen."* **The shipped text saying what Sir Roger says in tier 3**
- [ ] `ES40` (qa.md:5780) step: With **Grace's Regard**, accept her in act 7 with *"My dear, your companionship is most welcome."* | say: - | expect: *"Together we cannot fail. My heart and my sword are yours!"* and **she joins as a companion**
- [ ] `ES40a` (qa.md:5781) step: **Without** Grace's Regard, check her act-7 replies | say: - | expect: The romantic acceptance is **not offered**. She still declares herself -- she is voiced and that line is hers -- but the routes left are the sword without the heart, and refusal
- [ ] `ES41` (qa.md:5782) step: Accept with *"Your sword is welcome, but I have no use for your heart."* | say: - | expect: *"I will honor it, and serve you not for love, but for duty."* She joins anyway
- [ ] `ES42` (qa.md:5783) step: Refuse with *"Sorry, I work alone."* | say: - | expect: *"Do not worry - we will not cross paths again."* No companion
- [ ] `ES43` (qa.md:5784) [eyes + save] step: Instead reach act 7 having **driven her off or turned her in to the Duke** | say: - | expect: **She is not on the beach at all.** The shipped `Captain Isabella fled` checker is what act 1 sets in both cases
- [ ] `ES44` (qa.md:5785) step: Instead reach act 7 having **taken her bribe, or lied, or never accused her** | say: - | expect: `500`: *"if I can't kill the English, I will settle the score with you"* -- and she attacks
- [ ] `ES45` (qa.md:5786) step: With her as a companion, talk to her again | say: - | expect: *"Are you ready to continue our quest?"*
- [ ] `ES50` (qa.md:5793) step: Talk to Grace while she is a companion | say: - | expect: *"Are you ready to continue our quest?"* -- **and you should now hear it**, because the node was renamed back to match its recording
- [ ] `ES51` (qa.md:5794) step: Tell her *"Wait here. I will come back for you."* | say: - | expect: *"If that is your desire. I will await your return here."* She stops following
- [ ] `ES52` (qa.md:5795) step: Come back and talk to her | say: - | expect: *"Let us continue our quest."* -- the second renamed recording -- and she rejoins
- [ ] `ES53` (qa.md:5796) step: Check she is not still following after ES51 | say: - | expect: She should stay put until ES52

**02 Temple Initiate**

- [ ] `SN1` (qa.md:5598) [eyes + save] step: At Sneak 25, enter 02 Temple Initiate and open the secret door at the south-west wall | say: - | expect: A balloon about two lines of wear in the flagstones, **250 XP**, the room revealed, the strongbox usable
- [ ] `SN2` (qa.md:5599) step: After SN1, walk to the far end of that room | say: - | expect: A passage that relocates straight to 05 Exalted Chambers, skipping 03 and 04
- [ ] `SN3` (qa.md:5600) step: At Sneak 10-19, open the same door | say: - | expect: Only the draught balloon. No strongbox, no passage
- [ ] `SN4` (qa.md:5601) step: At Sneak 9 or below, open the same door | say: - | expect: Nothing at all, exactly as vanilla
- [ ] `SN9` (qa.md:5607) step: Come back into 02 from 05 the vanilla way, having never passed a Sneak check | say: - | expect: The secret opens on arrival as it always did, and no Fixt balloon plays
- [ ] `ES24` (qa.md:5808) step: Carrying the title, talk to **Sir Roger** in act 7 -- first meeting or any return | say: - | expect: A new reply about the Queen owing you a service. He tells you **the Queen keeps druids**, and that his Order came to the shrine **without her leave**
- [ ] `ES25` (qa.md:5809) step: Press him on it | say: - | expect: *"she will call it hers when it is done, and the men who stopped it will have been brigands."* Both nodes lead into `10 accept`, so it is a way into the alliance
- [ ] `ES26` (qa.md:5810) step: Without the title, check Sir Roger's replies | say: - | expect: The new reply is not offered, on any of his six entry nodes, and everything else is as vanilla
- [ ] `ES27` (qa.md:5811) step: Carrying the title, ask the Templar camp surgeon for healing as a plain human with no order | say: - | expect: Healed free. A servant of the Queen counts as a knight to him
- [ ] `ES9` (qa.md:5813) [eyes + save] step: **A save that has never entered act 7.** Accept Sir Roger's offer of help, then look around the entrance of `02 Temple Initiate` | say: - | expect: A Templar post: a quartermaster, a field surgeon and a guard, around 2820,1300. **Act 7 had no merchant on any of its eleven maps**
- [ ] `ES10` (qa.md:5814) [eyes + save] step: **Refuse** his help instead -- *"I am not interested in help from any Englishman"* -- and look in the same place | say: - | expect: **Nothing there.** No camp, no shop, no surgeon. That reply cost nothing at all before this
- [ ] `ES12` (qa.md:5816) step: Talk to a camp guard | say: - | expect: *"My sword is yours."* **The one dialogue tree in the act that nothing opened**
- [ ] `ES13` (qa.md:5817) step: Buy from the quartermaster with **none** of Quinn's three errands done | say: - | expect: One "Show me what you have" reply. Potions, 40 bolts, 40 arrows, hard leather, a medium shield
- [ ] `ES14` (qa.md:5818) step: The same having done **one or two** of Quinn's errands | say: - | expect: The reply mentions a herbalist who owes you, and the stock adds **Great Healing** potions
- [ ] `ES15` (qa.md:5819) step: The same having done **all three** | say: - | expect: The reply says you did the herbalist some favours, and the stock adds **Superior** and **Supreme Healing** -- the potions 0.4.0 unlocked, six acts earlier
- [ ] `ES16` (qa.md:5820) step: Count the "Show me what you have" replies in any of ES13-ES15 | say: - | expect: **Exactly one, ever.** The first draft would have shown three identical replies to a player who had done all three errands
- [ ] `ES17` (qa.md:5821) step: As a **Templar**, then as a **Knight of Saladin**, ask the surgeon for help | say: - | expect: Healed to full, free. He treats both orders as brothers
- [ ] `ES18` (qa.md:5822) [eyes + save] step: As a sworn **Inquisitor** | say: - | expect: He heals you, and **charges the 200** like anyone else. Deliberate: the Inquisition is Spanish and ecclesiastical, not his brotherhood
- [ ] `ES19` (qa.md:5823) step: With fewer than 200 gold and no order | say: - | expect: The paid reply is not offered
- [ ] `ES20` (qa.md:5824) step: Ask the surgeon how many he has lost, and the quartermaster whose stock it is | say: - | expect: Two answers about the twenty who held the gate. Neither is a shop
- [ ] `TS10` (qa.md:6102) [eyes + save] where: **Act 7, `02 Temple Initiate`.** Meet **Sir Roger Templeton** carrying the Holy Shield, as a Templar | steps: Take the reply that shows him the shield | pass: He speaks the relic line, and *"Then let it be seen raised."* takes the Holy Shield and gives the **Aegis**. He should then recruit normally, exactly as the ordinary Templar greeting does -- *Since 0.93.2 the reply needs the Holy Shield WORN (Fixt Wearing Templar Shield), and he notices it rather than you showing it.*
- [ ] `TS11` (qa.md:6103) where: Same, **without** the Holy Shield, or as a non-Templar | steps: Talk to him | pass: The shield reply is **absent** and the conversation is unchanged in every other respect. Nothing fires -- *Since 0.93.2 'without' means not wearing it.*
- [ ] `TS11b` (qa.md:6104) where: **The cutscene check.** Finish that conversation through the relic branch | steps: - | pass: The scene ends and you regain control. The greeting runs inside a non-interactive sequence, and 0.9.0 soft-locked one for two years with a reply that did not exit properly. **If control is not returned, this release is broken and nothing else matters**
- [ ] `TS11c` (qa.md:6105) [eyes + save] where: Refuse Sir Roger at the greeting, then talk to him again | steps: Take the shield reply on the **return** dialogue | pass: Same result. The branch is on all four greeting nodes, so one refusal must not lose the shield
- [ ] `HN1` (qa.md:7546) **NEW** [eyes + save] where: 02 Temple Initiate, first visit, on a save that has not entered it | steps: Open the journal | pass: Under the druid quest, "The Spellbound Soldiers" says they fight as though spellbound. It tells you nothing to do. With Sir Roger along he says something has hold of them | new: True
- [ ] `SH3` (qa.md:7578) **NEW** where: 02, Sir Roger, Servant of the Queen perk | steps: Reach "The Queen keeps druids" and answer "That changes nothing. Stand aside." | pass: The scene ends and you can move; he can be spoken to again. Before this you were stuck | new: True -- *The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `SH4` (qa.md:7579) **NEW** [eyes + save] where: 02 at Sneak 25 | steps: Take the second passage, go on to 05, then come back the vanilla way | pass: One payment of the passage XP and balloon, on the way in only | new: True

**02, 03 or 04**

- [ ] `SH7` (qa.md:7582) **NEW** [eyes + save] where: 02, 03 or 04 | steps: Kill every druid on the map, leave the soldiers | pass: Within a few seconds every soldier on that map stops fighting and says one dazed line; clicking one talks. A map with druids alive keeps fighting | new: True
- [ ] `SH8` (qa.md:7583) **NEW** [eyes + save] where: The same, after the stand-down | steps: Force attack one soldier | pass: Every soldier on that map turns hostile again, not just the one; the first hit stops your attack and one more click carries on. No Karma lost | new: True

**02, 03, 04**

- [ ] `SH5` (qa.md:7580) **NEW** [eyes + save] where: 02, 03, 04 | steps: Look at the enemies | pass: Some are druids in robes casting spells, not soldiers standing still until struck. None stands idle while his friends fight | new: True

**03, 04, 05**

- [ ] `SH10` (qa.md:7585) **NEW** where: 03, 04, 05 with Roger and Grace | steps: Enter each map the first time | pass: Each says one line, Roger first. Neither says it twice, and with one of them absent the other still speaks | new: True

**04 Antechamber of Lore**

- [ ] `ES11` (qa.md:5815) [eyes + save] step: Reach `04 Antechamber of Lore` after accepting | say: - | expect: A second post around 5880,1560. It is opened from `02` by a `COtherMapAction`, so it should already be there when you arrive

**05 Exalted Chambers**

- [ ] `PC3` (qa.md:5447) step: Fight a **Priestess Super** in `05 Exalted Chambers` | say: - | expect: Fire Orb, Lightning Bolt, Spike or Static Charge, varying
- [ ] `PC6` (qa.md:5450) step: Judge the Exalted Chambers approach as a whole | say: - | expect: Meaningfully harder: eleven Priestesses and six Supers in that room now cast. **This is the row that decides whether the tier stays** -- *Judgement row: decides whether the tier stays.*
- [ ] `PC8` (qa.md:5452) step: Watch one **Priestess Super** over four or more casts | say: - | expect: She works through all four spells before repeating any. She should not cast the same one twice running
- [ ] `DS1` (qa.md:5590) step: Reach the Druid Master at Speech 130 and take *"And what kind of power do you offer?"* first | say: - | expect: No Speech reply on the temptation node. The route is on the lore branch only -- *Needs Speech 130.*
- [ ] `DS2` (qa.md:5591) step: Ask *"How are you going to raise the dragon?"*, then sit through `30 ley lines` and `40 ley lines 2` | say: - | expect: A Speech-icon reply about Richard's blood and the grave nine paces away
- [ ] `DS3` (qa.md:5592) step: Take it | say: - | expect: `50 the bloodline`: *"If you are wrong I lose a night of work. If you are right I lose the hill"*
- [ ] `DS4` (qa.md:5593) [eyes + save] step: Press it home | say: - | expect: She calls the fires out, `51 the fires out` plays as a balloon, **3,000 XP**, and **no fight starts**
- [ ] `DS5` (qa.md:5594) step: After DS4, walk the chamber | say: - | expect: Controls work, the camera has let go, the ambush door stays shut, no golems, and she does not attack
- [ ] `DS7` (qa.md:5596) step: Repeat at Speech 129 or below | say: - | expect: The Speech reply is absent; the three vanilla replies and the four faction refusals are unchanged
- [ ] `DS8` (qa.md:5597) step: On `50 the bloodline`, take the other reply instead | say: - | expect: The normal fight, ambush and all
- [ ] `SN5` (qa.md:5602) step: Reach 05 at Sneak 20+ **with sneak mode switched on** and cross the floor in front of her | say: - | expect: A fifth reply on her opening node naming the men behind the wall
- [ ] `SN5a` (qa.md:5603) step: Cross that same floor at Sneak 20+ **not** sneaking, then step back out, switch sneak on and cross again | say: - | expect: No reply the first time; the reply is there the second time. The check retries
- [ ] `SN6` (qa.md:5604) [eyes + save] step: Take it | say: - | expect: The fight starts and her golems appear, but **the ambush door stays shut and no soldiers come out of it**. 500 XP
- [ ] `SN7` (qa.md:5605) step: Repeat SN5 as a sylvant, a feralkin and a demokin | say: - | expect: The same reply on each of the three race openings, each node's own refusals still reading correctly
- [ ] `SN8` (qa.md:5606) step: Reach 05 at Sneak 19 or below, sneaking | say: - | expect: No fifth reply. The vanilla fight, ambush included -- the toggle alone is not enough
- [ ] `DM1` (qa.md:5616) step: Reach the Druid Master as an **Inquisitor** and hear her temptation, then look at the replies | say: - | expect: A refusal no one else gets: *"You have just offered the destruction of the Holy Office to a sworn officer of it."*
- [ ] `DM2` (qa.md:5617) step: The same as a **Wielder** | say: - | expect: *"You are offering me the one thing I have ever wanted, and you are offering it with a dragon."*
- [ ] `DM3` (qa.md:5618) step: The same as a **Templar** | say: - | expect: *"My Order crossed a sea to keep a relic out of your hands, and you have just told me why."*
- [ ] `DM4` (qa.md:5619) step: The same as a **Knight of Saladin** | say: - | expect: *"You are promising to settle a quarrel I am not in."*
- [ ] `DM5` (qa.md:5620) step: The same carrying **no order** | say: - | expect: Her three vanilla refusals and the question about the ley lines. None of the four new lines appear
- [ ] `DM6` (qa.md:5621) step: Pick any of the four | say: - | expect: The fight starts exactly as it does from her vanilla refusals -- same `Fighting the Druids Last Chamber` relay, same Fight Icon
- [ ] `DM7` (qa.md:5622) step: Check her **race** greetings still work: arrive as a Sylvant, a Feralkin, a Demokin and a human | say: - | expect: Four different openings, unchanged from vanilla. The race layer is hers, not ours
- [ ] `DM8` (qa.md:5623) step: Ask *"How are you going to raise the dragon?"* first, then refuse with a faction line | say: - | expect: `30 ley lines` then `40 ley lines 2` as before, and the faction refusals are still offered afterwards
- [ ] `ES4` (qa.md:5764) step: Reach `05 Exalted Chambers`, the Druid Master's chamber | say: - | expect: **Priestesses**, including `Priestess Super`. All three Priestess templates were fielded nowhere in the entire game, while the Druid Master herself has the race `Priestess Super`
- [ ] `ES7` (qa.md:5769) step: Fight the Druid Master | say: - | expect: **A real boss fight now.** She shipped on the rank-and-file `Priestess Super` race at HP 95 / AC 150 / no resistance -- weaker than her own guards, and against an `Assasin Master` on the same map at HP 400 / AC 305. She is now HP 350 / AC 300 / 65% resist, four spells at 130 and Evasion 60
- [ ] `ES7a` (qa.md:5770) [eyes + save] step: Check the XP for killing her | say: - | expect: **2,500**, up from 1,100. She shipped paying less than the 1,949 her own attendant priestesses pay
- [ ] `ES7b` (qa.md:5771) step: Fight a rank-and-file `Priestess Super` in the same room | say: - | expect: Distinctly weaker than the Master: HP 135 / AC 310. They no longer share a race
- [ ] `SH1` (qa.md:7576) **NEW** where: 05 Exalted Chambers | steps: Talk to the Druid Master | pass: She is voiced: her lines play aloud. Before this she was silent | new: True

**06-08 Meditation Chambers**

- [ ] `ES3` (qa.md:5763) step: Fight through the three Meditation Chambers | say: - | expect: Druids alongside the golems and priests. These rooms had no soldiers at all in vanilla -- *The slots now hold real Druid/Druidess cans (0.99.0).*

**10 Inner Sanctum**

- [ ] `ES29` (qa.md:5797) step: **A save that has never entered act 7.** Enter `10 Inner Sanctum` from the Antechamber | say: - | expect: About a second in: *"There is a great deal of wall for a room this size -- and the wall does not ring the same all the way round."* **This map had no tree, no balloon and no label printer at all** -- *Line now opens 'Whatever the druids do here...'; the wall sentence follows.*
- [ ] `ES30` (qa.md:5798) step: Cross to the western corner, around 1500,1400, and look at the wall | say: - | expect: *"Three stones are set into the wall here at shoulder height, worn paler than the rest..."* The hover covers all three switches
- [ ] `ES31` (qa.md:5799) step: Click the switch at 1482,1379 | say: - | expect: A panel opens in the **eastern** wall on two strongboxes with the Temple's mark, and you are told so -- the door is 800 units away and vanilla gave no feedback whatsoever
- [ ] `ES32` (qa.md:5800) [eyes + save] step: Open those two chests | say: - | expect: Good weapons and arrows/bolts, on `Chest Generator Good`. **The best loot in the act outside a boss, behind an unmarked switch in vanilla**
- [ ] `ES33` (qa.md:5801) step: Click the switch at 1620,1364 | say: - | expect: Grinding to the **north** and *"a great many boots"* -- an ambush of soldiers, bowmen and druids
- [ ] `ES34` (qa.md:5802) step: Click the switch at 1508,1471 | say: - | expect: Grinding to the **south**, hot iron and wet stone -- war golems, a priest, a druid and a priestess
- [ ] `ES36` (qa.md:5804) step: Check that the doors, ambushes and chests behave as before | say: - | expect: Unchanged. Only balloons were added to the three relays; every vanilla action on them is intact
- [ ] `SH2` (qa.md:7577) **NEW** [eyes + save] where: 10 Inner Sanctum | steps: Pull the three stones in any order | pass: Each opens what it opens, then a separate line counts down: two left, one left, the last of them. Not "Two stones left" three times | new: True

**10 Inner Sanctum, 09 Secret Chamber**

- [ ] `PC7` (qa.md:5451) step: The Inner Sanctum (14 of them) and the Secret Chamber (12) | say: - | expect: The same change, and the same question

**England to Alamut**

- [ ] `DS6` (qa.md:5595) [eyes + save] step: Walk out to the Alamut crossing without touching her | say: - | expect: `Stop the Druids` completes and the 4,000 XP fires exactly as it does after killing her

**English Shrine (Sir Roger)**

- [ ] `S8` (qa.md:1051) where: Sir Roger, English Shrine | pass: 7 new replies -- the largest single block

**Shrine, then England to Alamut and the ending**

- [ ] `SH11` (qa.md:7586) **NEW** [eyes + save] where: Finish the shrine four ways: talk her down; spoil the ambush and kill her; kill her; walk on with her alive | steps: Reach England to Alamut with Roger, then the ending | pass: Roger says the line for that outcome, and the ending shows the matching Shrine slide with the Druid Master on the stage, before the companions | new: True -- *Four playthrough branches; the slide is read at the ending.*

**anywhere in the act**

- [ ] `MN11` (qa.md:4585) where: **Act 7**, find a Mana Tome and use it repeatedly | steps: - | pass: Declining grants, then an *"empty"* balloon forever. This is vanilla behaviour, measured but **not modified** -- confirm it matches the description above
- [ ] `DN13` (qa.md:4915) [save] step: **Sir Roger Templeton** as a companion, taking a hit | say: - | expect: **"Sir Roger Templeton"**, not "Knight Templar 5" -- *0.60.3 found the log prints the can's User Assigned Name, not the race name this release edited. Expected names here came from race names, but 0.60.3 found the log prints the can's User Assigned Name (a hat goblin logs Goblin Striker). A different name is not a failure on its own; check it against the can.*
- [ ] `BK4` (qa.md:5286) step: Act 7, English soldiers: a Super and a Bow | say: - | expect: Officer *"Not one step back, do you hear me!"* against archer *"Nock and draw!"* -- and no thief line from either
- [ ] `PC1` (qa.md:5445) step: Fight a **Priestess** in act 7 | say: - | expect: She casts **Spike** at you instead of only closing to melee
- [ ] `PC2` (qa.md:5446) step: Fight a **Priestess Tough** | say: - | expect: Fire Orb or Spike, varying between casts
- [ ] `PC4` (qa.md:5448) step: Watch a Priestess of any tier over several attacks | say: - | expect: She does **not** cast `ENEMY Magical Shield` -- that is the Priests' opener, and no Priestess race knows it
- [ ] `PC5` (qa.md:5449) step: Fight a **Priest**, **Priest Tough** or **Priest Super** | say: - | expect: Unchanged: shield first, then Fire Orb / Spike / Lightning Bolt -- *Priests also heal since 0.33.0/0.34.0; the shield-then-spells opener is unchanged.*
- [ ] `PC9` (qa.md:5453) step: Watch a **Priestess Tough** | say: - | expect: Fire Orb and Spike alternate rather than randomly repeating
- [ ] `ES5` (qa.md:5765) step: Fight priestesses at all three tiers | say: - | expect: They should feel like priests who hit harder and shield less. The shipped ladder had AC **260 / 80 / 150** and no damage resistance at any tier; it is now 260 / 280 / 310 with 50 / 60 / 65%
- [ ] `ES5a` (qa.md:5766) step: Hit a priestess with cold, electrical or fire damage | say: - | expect: It resists, 50-65% by tier. In vanilla no priestess resisted anything
- [ ] `ES6` (qa.md:5768) step: Check XP gain across the act against your notes, if you have any | say: - | expect: Roughly **+15% act-wide**, concentrated in `05`, `09` and `10` (+40-54%). A Druid pays 950 where the identically-statted Soldier1 pays 348. **Report if this feels like too much; the weights are one table** -- *The druid XP figures predate 0.99.0's can swap.*
- [ ] `ES46` (qa.md:5787) step: With Grace as a companion, fight for a minute | say: - | expect: She shouts *"For Ireland."*, *"We cannot fail."*, *"I need healing!"* **Never played in vanilla**
- [ ] `ES47` (qa.md:5788) step: Let her drop below about 60% health, then below 25% | say: - | expect: *"I require aid!"* then *"I will not survive much longer...Help me!"* -- **both are recorded lines that had no trigger**
- [ ] `ES48` (qa.md:5789) step: With Sir Roger along, fight for a minute | say: - | expect: *"For England!"*, *"For The Queen!"*, *"For The Templars!"*, *"We shall Prevail!"*, *"On my honor!"* Five authored barks, opened by nothing in vanilla
- [ ] `ES49` (qa.md:5792) step: Take a companion through a map transition and keep fighting | say: - | expect: Barks still play. They ride on the character's own AI list, not a relay belonging to one map
- [ ] `PZ1` (qa.md:7005) **NEW** where: English Shrine, `05 Exalted Chambers` (or `06`-`10`), any Priestess tier | steps: Look at her | pass: A woman in a navy robe with a gold yoke, a gold front panel and copper belts, under a navy hood edged in gold. **Not a Terror** | new: True -- *added after the 1.0 classification*
- [ ] `PZ5` (qa.md:7009) **NEW** where: `05 Exalted Chambers`, the Druid Master | steps: Look at her | pass: **Unchanged**: she has always used the male Priest model, and this does not touch her | new: True -- *added after the 1.0 classification*
- [ ] `GT1` (qa.md:7390) **NEW** where: DaVinci's secret chamber | steps: Walk up to the tank before fitting the gear | pass: Vanilla's description | new: True -- *added after the 1.0 classification*
- [ ] `AL1` (qa.md:7455) **NEW** where: Temple Initiate, first visit (kit: "Take me to Sir Roger") | steps: Walk the route toward the Stone Chamber exit and fight the archers by it | pass: They stand where they are and shoot, while the swordsmen close; they do not walk into the melee | new: True -- *added after the 1.0 classification*
- [ ] `BF2` (qa.md:7478) **NEW** where: Temple Initiate, Stone Chamber, Antechamber | steps: Walk the main route | pass: You meet a druid post on the route in each map; killing both of a room's druids stands its soldiers down | new: True -- *added after the 1.0 classification*
- [ ] `BF4` (qa.md:7480) **NEW** where: Exalted Chambers, Secret Chamber, Inner Sanctum | steps: Fight the priestesses | pass: At a low level no Super priestess appears; at a high level no base one | new: True -- *added after the 1.0 classification*
- [ ] `SH6` (qa.md:7581) **NEW** [eyes + save] where: Any act 7 map | steps: Bring a druid under half health | pass: The log says she calls a wolf, a wolf appears beside her with a summoning flash, and she does it once only | new: True

## 8 Alamut (112)


**01 Desert Sprawl**

- [ ] `BU19` (qa.md:4710) [eyes + save] step: Be the Khan's **Champion**, leave him **alive**, **do not** side with Hrargrub, then reach `01 Desert Sprawl` | say: - | expect: Unchanged from 0.30.0: the **Rumjun Khan appears** and **Grumdjum joins as a companion**
- [ ] `BU20` (qa.md:4711) [eyes + save] step: Same run, but **hand Hrargrub the book** first | say: - | expect: **Neither appears.** A mid-game choice in an optional cave costs a late-game companion. This is the row the whole feature exists for
- [ ] `BU21` (qa.md:4712) [save] step: Check the marker is doing it and not something else | say: - | expect: `Sided with Butu's heir` lives in `01 Desert Sprawl` itself, `Active=0`, flipped from Ravine Cave East by `COtherMapAction`. It is **not** in the Wilderness, because the expiry door closes those maps before act 8
- [ ] `BU22` (qa.md:4713) [eyes + save] step: **Open question, and it predates this build.** Kill Plumjum Khan in act 1, then reach `01 Desert Sprawl` as his Champion | say: - | expect: He should **not** appear. But `Goblin Khan is Dead` lives in `Inquisition Chambers2` and `Grumdjum Dead` lives in `Lake`, and **both maps are expired** by `3 Montaillou/02 Hamlet Burned`'s `From Crypt or Nostro Portal` spawn point before act 8. If the Khan turns up in Persia anyway, those markers are being read out of expired maps and Fixt's act 8 gate has never worked -- *0.99.3 moved the act 8 gate to Fixt Khan Slain, so the expired-map question is likely moot.*
- [ ] `SR16` (qa.md:5545) step: As **any** Knight of Saladin (rank does not matter), talk to the desert merchant in `01 Desert Sprawl` | say: - | expect: A new first reply about riding for the Sultan's house, then `40 the order`
- [ ] `SR17` (qa.md:5546) step: Buy something, then compare with a non-Saladin character | say: - | expect: Visibly cheaper: his multiplier drops 2.0 to 1.5
- [ ] `SR18` (qa.md:5547) step: Talk to him again, take the Saladin reply's node a second time | say: - | expect: The reply is gone -- the discount lands once, not once per conversation
- [ ] `SR19` (qa.md:5548) step: As a Knight of Saladin with Barter 40 and then 95, haggle after taking the discount | say: - | expect: Both haggle steps still work and stack on top: 1.5, then 1.4, then 1.3
- [ ] `SR20` (qa.md:5549) step: Open his shop as anyone at all | say: - | expect: `Great Healing` x3, `Superior Healing` x2 and `Supreme Healing` x1 on the shelf -- Quinn's tiers, available in act 8 for the first time
- [ ] `SR21` (qa.md:5550) step: Buy and drink a Supreme Healing bought from him | say: - | expect: Heals as the herbalist's does. It is the same addition on the same base potion
- [ ] `SR22` (qa.md:5551) step: As a Knight of Saladin, walk up to Fazeem in `01 Desert Sprawl` **without** having spoken to the merchant | say: - | expect: A first reply about the men in black who use this road. The Speech 70 route is still absent until the merchant mentions them
- [ ] `SR23` (qa.md:5552) step: Take it, then answer his challenge truthfully | say: - | expect: `31 the bargain`, and the bird men turn on the Assassins -- the same outcome the con produces
- [ ] `SR24` (qa.md:5553) [eyes + save] step: Check your gold before and after | say: - | expect: **No payment.** The con's gold is on the Barter branches only; the honest route pays nothing
- [ ] `SR25` (qa.md:5554) [eyes + save] step: Check XP | say: - | expect: The same `Talked Fazeem into Fighting Assassins XP` award the con gives
- [ ] `SR26` (qa.md:5555) step: Afterwards, walk into the Assassins on that map | say: - | expect: Fazeem and the bird men near him fight them, as they do after the con
- [ ] `SR27` (qa.md:5556) step: As a Knight of Saladin with Speech 70 who **has** heard the merchant | say: - | expect: Both routes offered. The Saladin reply sits above the Speech one and does not replace it
- [ ] `SR28` (qa.md:5557) step: Take the new route's "I think I will kill you instead" or its exit reply | say: - | expect: `Make All Bird Men Attack`, exactly as every other exit in that tree
- [ ] `SR29` (qa.md:5558) step: Approach Fazeem carrying no order | say: - | expect: The vanilla encounter, unchanged
- [ ] `AL15` (qa.md:5710) [eyes + save] step: Reach **Goblin Champion** (`Goblin Rank` 3) with the Horde, leave the goblin Khan **alive**, then enter `01 Desert Sprawl` from England | say: - | expect: Grumdjum is waiting near where you arrive. `300 companion`: *"Greetings, goblin friend... since my Khan has tasked me to aid with your quest, let us seek the Old Man in Alamut"*
- [ ] `AL16` (qa.md:5711) step: Ask *"Why do you want to help me?"* | say: - | expect: `300 kill old man` -- the Great Khan's warriors died trying, and he wants the Old Man's brain as his fee
- [ ] `AL17` (qa.md:5712) step: Accept from either node | say: - | expect: He joins as a companion. `300 companion quips 3` plays. Both accept replies now carry `CSetCompanionAction`
- [ ] `AL18` (qa.md:5713) step: Fight alongside him for a minute | say: - | expect: `300 companion quips 1/2/3` shuffle roughly every 13 seconds, in rhyming couplets, anchored over him and not over you
- [ ] `AL19` (qa.md:5714) step: Let him drop below half health, then below a fifth | say: - | expect: `300 grumdjum hurting` then `300 grumdjum hurting 2`. Each fires once
- [ ] `AL20` (qa.md:5715) step: Talk to him while he is your companion | say: - | expect: `300 player speaks to goblin as companion`: *"What can Grumdjum do for you?"* -- not the recruitment node again
- [ ] `AL21` (qa.md:5716) step: Dismiss him with *"I work alone. Leave."* | say: - | expect: `300 companion leaves you`, he stays put, and he calls `300 grumdjum asks to rejoin` as you pass
- [ ] `AL22` (qa.md:5717) step: Talk to him again | say: - | expect: `300 companion joins you` **with two replies** -- it was recorded reply-less, asking a question nobody could answer. Accepting plays `300 grumdjum rejoins`
- [ ] `AL23` (qa.md:5718) step: Tell him *"I'd rather kill you where you stand"* | say: - | expect: He actually fights. This reply had a Fight Icon and no action in vanilla
- [ ] `AL24` (qa.md:5719) step: Walk a little further in with the Khan alive | say: - | expect: Rumjun Khan is there too, as a cameo: `500 Start in Persia`, **and it is voiced** -- all three Persia nodes shipped with the VO flag off and the recordings present
- [ ] `AL25` (qa.md:5720) step: Accept the Khan's offer, then decline on another run | say: - | expect: `501 Excellent` and `502 Too bad`. He is not a companion either way -- he sows his own destruction, or takes his brethren east
- [ ] `AL26` (qa.md:5721) [eyes + save] step: On a character who **killed the goblin Khan** for Torquemada in act 1, enter act 8 | say: - | expect: **No goblin at all.** Neither generator activates. The gate reads vanilla's own `Goblin Khan is Dead` checker -- *Gate now reads Fixt Khan Slain (0.99.0), not the vanilla checker.*
- [ ] `AL27` (qa.md:5722) [eyes + save] step: On a **Goblin Chum or Blooded** (rank 1 or 2), Khan alive | say: - | expect: **Neither goblin appears.** Both are gated on `Goblin Horde Highlevel`, the same can the Khan gates his own top-tier replies on -- the Khan tasks a warrior to his Champion, not to an acquaintance
- [ ] `AL28` (qa.md:5723) [eyes + save] step: As a Goblin Champion who killed Grumdjum at the Lake | say: - | expect: The Khan appears; Grumdjum does not. The gate reads `Grumdjum Dead`, the marker his own vanilla generator sets -- *Gate now reads Fixt Companion Goblin Grumdjum >= 2 (0.99.0).*
- [ ] `AL29` (qa.md:5724) [eyes + save] step: As a Goblin Champion who never met Grumdjum at all | say: - | expect: He still comes. Champion standing is the whole gate -- the Khan sent him, and his *"once again"* is the Horde's camp, not the lake

**01, 02**

- [ ] `AT11` (qa.md:7566) **NEW** [eyes + save] where: 01, 02 | steps: Look at the packs | pass: Roughly one pack in four is Sand Spirits instead of beasts | new: True

**02 Shifting Dunes**

- [ ] `SR1` (qa.md:5530) step: As an Exalted **male** knight, meet the Knight of Saladin in the dunes | say: - | expect: *"Salaam - Exalted... Command me, Brother"* -- not the vanilla "You do much honor to Saladin's name"
- [ ] `SR2` (qa.md:5531) step: The same as an Exalted **female** knight | say: - | expect: The same greeting, addressed Sister
- [ ] `SR3` (qa.md:5532) step: Ask what the order says about this place | say: - | expect: `24 the standing order`: the oath every Aswaran takes, and that you are the one who is nearest
- [ ] `SR5` (qa.md:5534) step: Repeat SR1 as a knight who took the initiation but **not** all five crystals | say: - | expect: The vanilla Brother/Sister greeting. No Exalted line, no standing order, no second Old Man reply
- [ ] `SR6` (qa.md:5535) step: Repeat as a **Templar** | say: - | expect: The vanilla Knight Templar greeting and the tribute reply, unchanged
- [ ] `SR7` (qa.md:5536) step: Repeat carrying **no order** | say: - | expect: `1 Conversation Start`, unchanged
- [ ] `SR8` (qa.md:5537) step: As an Exalted knight, dismiss the companion and pick him up again | say: - | expect: `666 Rejoin` and `3 Return` behave exactly as before; the rank greeting is a first-meeting only, as vanilla's are
- [ ] `SR9` (qa.md:5538) step: As an Exalted knight, take `24 the standing order` and then *"Then come the whole way in"* | say: - | expect: `25 the order rides`, and he agrees to come as far as the Old Man's door
- [ ] `AL30` (qa.md:5725) step: Meet the Knight of Saladin on `02 Shifting Dunes` and ask *"What is inside Alamut?"* | say: - | expect: `20 alamut` answers. Five replies pointed at `20 Alamut` with a capital A against a lowercase node
- [ ] `AL31` (qa.md:5726) step: Recruit him the **first** time you meet him, via *"Let's carry the battle to Alamut, then"* | say: - | expect: He **follows you**. In vanilla this path set the companion flag without the escort AI, so he stood where he was
- [ ] `AL32` (qa.md:5727) step: Talk to him while he is following | say: - | expect: `3 Return`, *"Salaam. May the Prophet give us strength"* -- **not** *"Do you need my help again?"*, which is what vanilla opened for an already-recruited companion
- [ ] `AL33` (qa.md:5728) step: Tell him *"Hold this ground and wait for me."* | say: - | expect: He is released and stays. Vanilla had no dismissal for him anywhere in the tree
- [ ] `AL34` (qa.md:5729) step: Talk to him again | say: - | expect: `666 Rejoin`. *"Yes, please rejoin me"* restores the escort AI as well as the flag; *"No, wait here"* now does the right thing, because he is waiting
- [ ] `AL36` (qa.md:5731) step: Recruit him on a **return** visit instead, via `3 Return`'s *"Let's go."* | say: - | expect: Same result as AL31. Both recruit paths now give the escort AI and open `3 Return` afterwards
- [ ] `AL45` (qa.md:5740) step: Greet the Knight of Saladin on `02 Shifting Dunes` as a **Templar** | say: - | expect: A fourth reply about the two orders' arrangement, leading to `22 the tribute`
- [ ] `AL46` (qa.md:5741) step: Greet him as a **Knight of Saladin**, male or female | say: - | expect: A fourth reply, *"They sent knives into Saladin's own tent. Twice."*, leading to `23 the tent`
- [ ] `AL47` (qa.md:5742) step: Greet him carrying **no order** | say: - | expect: His three vanilla replies only. `1 Conversation Start` is unchanged

**03 Sand Dragon, 04 Maw of the Assasin**

- [ ] `SR10` (qa.md:5539) [eyes + save] step: Walk on into 03 Sand Dragon, then 04 Maw of the Assasin | say: - | expect: A Knight of Saladin is standing at each arrival and fights with you. He is talkable and gives `3 Return`

**03 to 07**

- [ ] `AT13` (qa.md:7568) **NEW** [eyes + save] where: Act 8 with the Knight of Saladin from Exalted | steps: Walk 03 to 07 | pass: Only one Knight of Saladin. If two appear, report it with a save | new: True

**04 Maw of the Assasin**

- [ ] `SR15` (qa.md:5544) step: Reach the Maw as a Templar or with no order | say: - | expect: No escort, no ride reply, no Exalted greeting
- [ ] `AL35` (qa.md:5730) step: Fight beside him in `04 Maw of the Assasin` or later | say: - | expect: He survives contact. Repaired to HP 220 / AC 215 from 150/145, with `OneHandedMelee 200` untouched
- [ ] `AL48` (qa.md:5743) step: Recruit Grumdjum on `01 Desert Sprawl`, walk him to `04 Maw of the Assasin` or later, then dismiss him there | say: - | expect: He is released **and** his interaction switches to `300 companion joins you`. Before the review pass the switch sat on a relay that only exists on `01 Desert Sprawl`
- [ ] `AL49` (qa.md:5744) step: Talk to him on that far map after dismissing him | say: - | expect: `300 companion joins you`, answerable, not *"What can Grumdjum do for you?"*

**04 Maw of the Assasin and others**

- [ ] `AT7` (qa.md:7562) **NEW** where: The Maw's Assassin Master, the Elemental Spirit, DaVinci's evil lines, Galileo's survival line, the Old Man's Inquisition scene | steps: Hear them | pass: Each speaks aloud where it was silent | new: True

**04 to 07**

- [ ] `AT10` (qa.md:7565) **NEW** [eyes + save] where: 04 to 07 | steps: Bring several Assassin Masters under half health | pass: About half whistle up two guard dogs, with a log line; none does it twice | new: True

**05 Acid Wash**

- [ ] `AL1` (qa.md:5696) step: Enter `05 Acid Wash` from `04 Maw of the Assassin` and walk west along the channel | say: - | expect: `1 the channel` arrives **before** any acid: the cut channel and its fall to the west, the stone eaten smooth like a streambed, and the bowmen on the terraces who have no intention of being in it
- [ ] `AL2` (qa.md:5697) step: Keep going until the first wash fires | say: - | expect: `2 the first sluice` as it launches -- it lets go up-slope to the east, and the channel is ready again about ten seconds later. The wash is unchanged: 20-40 Acid, `Defend Against=1`, so acid resistance still applies
- [ ] `AL3` (qa.md:5698) step: Stand clear, wait, then cross the same spot again | say: - | expect: The wash fires again. `First Trap Trigger` is still `Trigger Only Once=0`, so the hazard cycles exactly as it shipped -- but neither balloon repeats
- [ ] `AL4` (qa.md:5699) step: Reach the western gate's trigger | say: - | expect: `3 the second sluice`. The trigger polygon is vanilla's own, byte for byte
- [ ] `AL5` (qa.md:5700) step: Walk up to the switch beside the spiked gates | say: - | expect: `4 the sluice control`: an iron switch at waist height, rock worn pale by hands, and the gates standing closed across the passage
- [ ] `AL6` (qa.md:5701) step: Press it | say: - | expect: All five of vanilla's own effects -- the `Spike Door near Switch` gates open, the coffin-lid sound plays, both wash triggers deactivate, and **Disarmed trap** prints emphasised -- and then `5 the gates open` as a sixth
- [ ] `AL7` (qa.md:5702) step: Walk back over both wash triggers | say: - | expect: Neither fires. Vanilla's two `CDeactivateAction`s are untouched
- [ ] `AL8` (qa.md:5703) step: Press the switch again | say: - | expect: Nothing happens. The relay is `Trigger Only Once=1`, as it shipped
- [ ] `AL9` (qa.md:5704) step: On a fresh character, enter instead from `06 Chamber of Torment` and walk east | say: - | expect: All four triggers still fire when crossed from that side, but the ordering is only guaranteed on the forward path: approaching from the west, `2 the first sluice` can arrive before `1 the channel`. Worth knowing whether that reads badly -- *Needs a fresh character entering from 06.*
- [ ] `AL10` (qa.md:5705) [save] step: Check the combat log after AL1-AL6 | say: - | expect: All five balloon texts are in the log. Every node carries `Include In Log=1`
- [ ] `HN3` (qa.md:7548) **NEW** where: 05 Acid Wash | steps: Walk the channel without the search skill, then with it | pass: No valve line without it. With it, the line plays as the valve is revealed | new: True
- [ ] `AT8` (qa.md:7563) **NEW** where: 05 Acid Wash | steps: Lure an assassin into the channel as a sluice fires | pass: The acid hurts him too. A companion standing in it is hurt as well | new: True
- [ ] `AT9` (qa.md:7564) **NEW** where: 05 Acid Wash, near the entrance | steps: Search for secrets (a good trap and secret skill) | pass: A hidden valve is revealed; using it shuts both sluices and opens the spiked gates, as the far switch does. Without the skill it stays hidden | new: True

**05 Acid Wash, 06 Chamber of Torment, 07 Dark Temple**

- [ ] `SR11` (qa.md:5540) [eyes + save] step: Continue through 05 Acid Wash, 06 Chamber of Torment and 07 Dark Temple | say: - | expect: The same on each. He is the 220 HP / 215 AC companion race, not a citizen

**05 Acid Wash, 07 Dark Temple**

- [ ] `AT12` (qa.md:7567) **NEW** where: 05 and 07 with the Knight of Saladin and Grumdjum | steps: Enter each the first time | pass: Each says one line, the knight first; neither repeats | new: True

**06 Chamber of Torment**

- [ ] `BW5` (qa.md:2384) step: **New character, never been to the Chamber of Torment.** Trigger `secret 05` in act 8 | say: - | expect: **Two** items still drop, not one: a roll from the MASTER ALL list and a random magic item. If only one appears, the swap dropped a slot
- [ ] `BW6` (qa.md:2385) step: The same secret, watching what else happens | say: - | expect: The guards still spawn with it: two spirits, an assassin and a guard dog. Eight entities share that name, so one trigger must still do all of it

**08 Final Encounter**

- [ ] `DN12` (qa.md:4914) [save] step: The endgame **Leonardo** in `08 Final Encounter` | say: - | expect: **"Leonardo DaVinci"**, not "Leo" -- *0.60.3 found the log prints the can's User Assigned Name, not the race name this release edited. Expected names here came from race names, but 0.60.3 found the log prints the can's User Assigned Name (a hat goblin logs Goblin Striker). A different name is not a failure on its own; check it against the can.*
- [ ] `SR4` (qa.md:5533) step: Reach the Old Man and read the replies at `40 ruse` | say: - | expect: **Two** Saladin lines: the vanilla-era *"I am what came back"* and the new standing-order one. Both lead to the fight
- [ ] `SR12` (qa.md:5541) step: Enter 08 Final Encounter | say: - | expect: **He does not follow.** The finale plays exactly as vanilla, with no extra body in the scripted scene
- [ ] `AL12` (qa.md:5707) [eyes + save] step: Enter `08 Final Encounter` carrying **Find Galileo and DaVinci** from act 6's blacksmith | say: - | expect: It completes. DaVinci speaks in the opening cinematic, through `DaVinci Ending / 100 Respond ask about Tank`, so the find is dramatised and not only a journal tick
- [ ] `AL13` (qa.md:5708) [eyes + save] step: Enter it carrying **Pursue the Retreating Druid Forces**, activated at act 6's crossroads | say: - | expect: It completes when `Cross Regret for Player generator` hands over the `TRUE CROSS` -- the relics the Old Man is using in the ritual are the ones stolen in act 6
- [ ] `AL37` (qa.md:5732) step: Reach `40 ruse` in the final confrontation as a **Knight of Saladin** | say: - | expect: A sixth reply: *"Twice your knives found Saladin's tent, and twice they found nothing in it. I am what came back."* Leads to `45 combat` like the rest
- [ ] `AL38` (qa.md:5733) step: The same as a **Templar** | say: - | expect: *"The Temple has sent you coin for sixty years to keep your knives out of our chapter houses."*
- [ ] `AL39` (qa.md:5734) step: The same as an **Inquisitor** | say: - | expect: *"I have put men to the fire for a tenth of the heresy you have spoken since I walked in."*
- [ ] `AL40` (qa.md:5735) step: The same as a **Wielder** | say: - | expect: *"Something else lives in me, and it has never once lied to me about what it wants."*
- [ ] `AL41` (qa.md:5736) step: The same as a **Goblin Champion** | say: - | expect: *"The Great Khan sent proud warriors after you once and not one of them came home."* This is the Khan's attempt that `300 kill old man` describes
- [ ] `AL42` (qa.md:5737) step: Reach `40 ruse` with **no order and no goblin rank** | say: - | expect: Exactly vanilla's five replies. None of the new ones show
- [ ] `AL43` (qa.md:5738) step: Carry two of those at once, e.g. Templar **and** Goblin Champion | say: - | expect: Both replies offered. They are alternatives, not ranked
- [ ] `AL44` (qa.md:5739) step: Check the Speech path is untouched: reach `200 begin non combat solution path` at Speech 100 | say: - | expect: Still gated on Speech 100, then 130, then 180, with karma branching at 600. Nothing about the talk-down route changed

**10 Cave 5 and 06 Chamber of Torment**

- [ ] `BW7` (qa.md:2386) step: **Regression.** The Bow of Fiery Smite must not exist twice | say: - | expect: It is in Cave 5 and **nowhere** in act 8. This was a relocation, not a duplication

**END GAME Calle Perdida**

- [ ] `AT2` (qa.md:7557) **NEW** where: A dark ending (Calle Perdida) | steps: Finish it | pass: After Nostradamus the game goes to the stage, plays the slides this character earned, then the credits. Before this the dark endings showed no slide | new: True

**Final Encounter**

- [ ] `AT6` (qa.md:7561) **NEW** where: Final Encounter | steps: Let the Old Man escape | pass: The escape plays through: camera, spirits, then the ending. Nothing stops at his disappearance | new: True

**the Demesne**

- [ ] `AT3` (qa.md:7558) **NEW** where: The Demesne, before either ending | steps: Press Escape on Nostradamus | pass: The scene continues to the right ending map | new: True

**the three ending maps**

- [ ] `AT1` (qa.md:7556) **NEW** where: Any good ending | steps: Press Escape on each Nostradamus line after the battle | pass: The ending carries on exactly as clicking would, and reaches the stage. Nothing stalls | new: True

**anywhere in the act**

- [ ] `DN8` (qa.md:4877) [save] step: Grumdjum as a companion, taking damage | say: - | expect: **"Goblin Grumdjum"**, with the d. Vanilla's race spelled it *Grumjun* while all twelve of his map entity names and his whole dialogue tree spell it Grumdjum -- *0.60.3 found the log prints the can's User Assigned Name, not the race name this release edited. Expected names here came from race names, but 0.60.3 found the log prints the can's User Assigned Name (a hat goblin logs Goblin Striker). A different name is not a failure on its own; check it against the can.*
- [ ] `GB17` (qa.md:4982) [eyes + save] step: **Grumdjum as a companion**, with a fire-casting player | say: - | expect: He is `Goblin Grumjun`, so fire-vulnerable too -- but at the boss tier's **-10**, not -25. If he still burns down noticeably faster than other companions, say so: the taper exists for this and can go further
- [ ] `KS1` (qa.md:5380) step: Meet him, do **not** recruit, then talk again | say: - | expect: Only *"Let's go."* is offered. **No** "Hold this ground" -- he is not with you to dismiss
- [ ] `KS2` (qa.md:5381) step: Recruit him, then talk | say: - | expect: Only *"Hold this ground and wait for me."*. **No** "Let's go."
- [ ] `KS3` (qa.md:5382) step: Dismiss him, then talk | say: - | expect: *"Do you need my help again?"* with "Yes, please rejoin me." -- the `666 Rejoin` node
- [ ] `KS4` (qa.md:5383) step: Rejoin, then talk | say: - | expect: Back to only the dismiss line
- [ ] `KS5` (qa.md:5384) step: Recruit him the first time through `30 go` | say: - | expect: Works as before; that node still has its default reply
- [ ] `KS6` (qa.md:5385) step: Cycle dismiss and rejoin three times, then talk | say: - | expect: Still exactly one of the two replies, never both and never neither. The variable must not drift
- [ ] `KS7` (qa.md:5386) [save] step: `python tools/savecheck.py grep "Saladin Knight Follows" --save latest` | say: - | expect: 1 while he follows, 0 or absent otherwise
- [ ] `SR13` (qa.md:5542) step: Do **not** take the ride reply, then walk in | say: - | expect: No escort on any of the five maps. The act is unchanged
- [ ] `SR14` (qa.md:5543) step: Take the ride reply, then walk *backwards* to a map you already crossed | say: - | expect: No escort there until you leave and re-enter -- the checker is read on arrival. Recorded, not a defect
- [ ] `AL14` (qa.md:5709) step: Reach act 8 with Grace O'Malley recruited in act 7 | say: - | expect: She follows and has nothing to say, exactly as Sir Roger does. This is parity with vanilla, not a gap
- [ ] `AL50` (qa.md:5745) step: Recruit the Knight of Saladin, walk him off `02 Shifting Dunes`, dismiss him there | say: - | expect: Same: released, and his interaction switches to `666 Rejoin` on whatever map he is standing on
- [ ] `GW6` (qa.md:6898) **NEW** where: Alamut, Desert Sprawl | steps: A Goblin Champion sworn to an order, the Khan alive, not Butu's side | pass: Rumjun Khan is there and offers to come with you (*"Hello, Goblin morsel..."*). Without the Champion title he is not | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `CL4` (qa.md:7370) **NEW** where: Any Crypt or Alamut floor trap | steps: Spring one | pass: The real spike trap is unchanged: the tall needle still shoots up | new: True -- *added after the 1.0 classification*
- [ ] `BF5` (qa.md:7481) **NEW** where: Alamut, the Knight of Saladin | steps: Ask about the tribute and the tent | pass: No sentence repeats | new: True -- *added after the 1.0 classification*
- [ ] `BF7` (qa.md:7483) **NEW** where: Desert Sprawl, through the goblin gate | steps: Click Rumjun Khan, choose "accompany me" | pass: He talks rather than fights; after the reply he attacks the desert's enemies and not you | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `AT5` (qa.md:7560) **NEW** where: Dismiss Grumdjum, then click him | steps: - | pass: He says "Are you ready to continue our quest - to put the Old Man to rest?" aloud before the rejoin conversation | new: True

## Ending (60)


**epilogue stage**

- [ ] `ES20` (qa.md:7592) **NEW** where: Finish the game, or `Ending tests` then `As I am` | steps: - | pass: After Javier the screen goes black and the stage opens with no visible pan. No crash on the teleport | new: True
- [ ] `ES21` (qa.md:7593) **NEW** where: The same | steps: Read through | pass: Every slide this character earned plays, in order, with the right figure centre-stage and none left over from the slide before. Slides with no figure (the pits, the Savage Heart, the woodcutter, no allegiance) play on the empty stage | new: True
- [ ] `ES22` (qa.md:7594) **NEW** [eyes + save] where: The same, having talked Ahriman into death | steps: - | pass: The Templar slide is the one that says the order was never sworn to him: the flag survived the teleport | new: True
- [ ] `ES23` (qa.md:7595) **NEW** where: The same | steps: Press Escape on a slide | pass: It advances to the next slide, and the credits still roll at the end | new: True
- [ ] `ES24` (qa.md:7596) **NEW** where: With companions alive | steps: - | pass: Nobody you travelled with wanders into frame, and every figure stands still, including the golem and Fang | new: True
- [ ] `EF4` (qa.md:7646) who: A character with no slide for several steps in a row | steps: Watch the gaps | pass: No visible hang: empty steps pass in a blink. If there is a long blank pause, tell me how long
- [ ] `EF5` (qa.md:7647) who: **Judgement.** A full character | steps: Read the whole ending | pass: Does it drag? Up to about 30 slides can now play -- *Judgement row.*

**anywhere in the act**

- [ ] `CE2` (qa.md:2587) step: **The row that proves the record, not the slide.** Recruit Cervantes, lose him in a fight, finish the game | say: - | expect: His **died in your service** slide, not his surviving one
- [ ] `CE4` (qa.md:2589) step: Talk Jehanne down and leave her holding the Lance, then finish the game | say: - | expect: The slide where she raises the gate and goes back to standing where she stood
- [ ] `CE5` (qa.md:2590) step: Free Jehanne and her knights with the lamp, then finish the game | say: - | expect: The **released** slide. Her knights go in the same minute, down the corridor, without being told
- [ ] `CE6` (qa.md:2591) step: Kill her for the Lance instead | say: - | expect: The **killed** slide, and not the released or passed one
- [ ] `CE7` (qa.md:2592) step: Judge the Cortes and Shylocke dispute for Shylocke, never recruit Cortes, finish | say: - | expect: *"here I thought you would vindicate me"*, the ship sold inside a month
- [ ] `CE8` (qa.md:2593) step: Take the Dark Inquisitors' contract on Bishop Diego and finish the game | say: - | expect: The **sold** slide, not his ordinary death
- [ ] `CE9` (qa.md:2594) step: Never free Darsh from the goblin camp, report it to Raphael, finish | say: - | expect: The Warrens argue about the red spice against the grey
- [ ] `CE10` (qa.md:2595) step: Save Juan, keep Fernand, finish | say: - | expect: The slide with the small boat that leaks. Then fail to save Juan on another run and get the other one
- [ ] `CE13` (qa.md:2598) step: **Regression on Grace.** Recruit Grace, let her die, finish the game | say: - | expect: Her death slide, and **not** `900 order omalley` claiming she took prizes for twenty years
- [ ] `ES2` (qa.md:2787) step: Look at the box the slides appear in | say: - | expect: **No name and no portrait.** If it says *Nostrodomus*, the wrong tree is being spoken and 0.70.0 is still installed
- [ ] `ES3` (qa.md:2788) step: **Regression.** Watch Nostradamus's own prophecy and all four of Javier's lines | say: - | expect: Unchanged, in the same order, same pacing. His tree is vanilla again apart from one previously-empty field
- [ ] `ES5` (qa.md:2790) step: Finish as a **Templar** who did **not** talk Ahriman to death | say: - | expect: Javier swears the order; three tiers by rank. A Templar who has also killed Templars gets a different paragraph again, ending *"struck out by a hand nobody signed for"*
- [ ] `ES7` (qa.md:2792) step: **The Wielders, three ways.** Finish (a) as a Wielder with the city intact, (b) having told Raphael where La Calle Perdida was, (c) having used Relican's ring | say: - | expect: Three different paragraphs. (b) also fires an Inquisition slide, since you did them a service. (c) calls you Dark Lord of a place that no longer existed
- [ ] `ES8` (qa.md:2793) step: **The Horde, five ways.** Chum, Blooded, Champion, `Goblin Traitor`, and none of them | say: - | expect: Highest standing wins, and the traitor paragraph beats all of them. Remember the titles accumulate: a Champion still carries Chum and Blooded, so the order of testing is what makes this correct
- [ ] `ES9` (qa.md:2794) step: **Enemy of the ...** Finish as an Inquisitor, Knight of Saladin or Wielder who has killed that faction's own | say: - | expect: The hostile paragraph rather than the ordinary one. These are 0.47.0's titles, so they are earned by killing a member anywhere in the game
- [ ] `ES10` (qa.md:2795) step: **The Savage Heart.** Take Raylark's contract and finish; then on another character take it and kill him for the Khan | say: - | expect: Two different paragraphs. A character who never took the contract gets neither
- [ ] `ES11` (qa.md:2796) step: **England.** Finish carrying `Servant of the Queen`, and separately `Grace's Regard` | say: - | expect: One paragraph each, and **both** if you hold both
- [ ] `ES12` (qa.md:2797) step: Finish as a character who joined **nothing** and holds none of the fate titles | say: - | expect: *"All four accounts survive in the archives, and not one of them is true."* And **only** that one -- if any other slide also fires, a gate in the no-allegiance chain is wrong -- *Shrine and companion slides now play too; check only that no order slide fires.*
- [ ] `HH14` (qa.md:6131) where: Finish the game, HH11's character | steps: Watch the slides | pass: `900 order inquisition dark`, and not the `killer` slide
- [ ] `HH15` (qa.md:6132) where: Finish the game, HH12's character with no faction | steps: Watch the slides | pass: `900 order inquisition broken`, and **not** the no-allegiance slide. Then a Templar killer: broken **and** their own order's slide
- [ ] `HH17` (qa.md:6134) where: No cult dealings at all, finish the game | steps: Watch the slides | pass: **No** cult slide, and the series carries on. This is the regression: a missing branch here would hang the ending
- [ ] `HH18` (qa.md:6135) [eyes + save] where: Kill all five without ever meeting Diego, finish the game | steps: - | pass: `900 order cult ended`. If it is absent, the fifth-death write did not run
- [ ] `HH19` (qa.md:6136) [eyes + save] where: Finish Diego's quest, report to Torquemada, finish the game | steps: - | pass: `900 order cult told`
- [ ] `HH20` (qa.md:6137) where: Destroy them **and** kill Torquemada | steps: - | pass: `900 order cult ended dead`, after his own slide
- [ ] `HH21` (qa.md:6138) where: Kill Diego for them, finish the game | steps: - | pass: `900 order cult served`, with Diego's `sold` slide in its usual place
- [ ] `HH23` (qa.md:6140) where: Kill Diego for them, collect, then kill all five | steps: - | pass: `ended`, **not** `served`. There is no cult left to prosper
- [ ] `HH24` (qa.md:6141) where: Templar, knights freed, no Aegis, finish the game | steps: - | pass: `900 order templar relic`, straight after the Templar slide
- [ ] `HH25` (qa.md:6142) [eyes + save] where: Templar, take the Aegis from Sir Roger, finish the game | steps: - | pass: `900 order templar aegis`. Check the handover scene still exits through `10 accept` and gives you control back
- [ ] `HH26` (qa.md:6143) where: Templar who passed through the Crypt or killed Jehanne, finish the game | steps: - | pass: **No** shield slide, and the series carries on
- [ ] `HH27` (qa.md:6144) where: Non-Templar who freed the knights, finish the game | steps: - | pass: **No** shield slide. Jehanne's `released` slide is theirs
- [ ] `HH28` (qa.md:6145) where: Knight of Saladin, Shard route, riddles, finish the game | steps: - | pass: `900 order saladin shard scholar`, straight after the Saladin slide. Then combat instead: `shard dervish`
- [ ] `HH29` (qa.md:6146) where: Scimitar route, riddles, finish the game | steps: - | pass: `900 order saladin scimitar scholar`. Then combat instead: `scimitar dervish`, the burning blade
- [ ] `HH30` (qa.md:6147) [eyes + save] where: Scimitar route, hand Amir the Shard unasked, finish the game | steps: - | pass: The `unasked` version, with the closing line about the coin. Also check the scene itself still ends normally
- [ ] `HH31` (qa.md:6148) where: Not a Knight of Saladin, finish the game | steps: - | pass: **No** slide here, and the series carries on
- [ ] `HH32` (qa.md:6149) where: Finish `Hunt down Relican` for Cedric, finish the game | steps: - | pass: `900 order relican hunted`, after the Wielder slide. Then cure Brambles too: `hunted cured`
- [ ] `HH33` (qa.md:6150) [eyes + save] where: Refuse the ring, finish the game | steps: - | pass: `900 order relican refused`. The scene itself must still end normally, and it needs a save that has not yet refused
- [ ] `HH34` (qa.md:6151) where: Cure Brambles, no Cedric, any faction | steps: - | pass: `900 order relican cured`
- [ ] `HH35` (qa.md:6152) where: Use the ring and complete Relican's service, with Quinn joined and Leonardo agreed | steps: - | pass: `900 order relican dark joined joined`, straight after `900 order wielder ring`
- [ ] `HH36` (qa.md:6153) where: The same, Quinn killed and Leonardo refused | steps: - | pass: `dark killed refused`
- [ ] `HH37` (qa.md:6154) where: Use the ring and take no rank from Relican. Then, separately, do none of this | steps: - | pass: **No** Relican slide in either case, and the series carries on
- [ ] `HH38` (qa.md:6155) [eyes + save] where: Kill the Khan **without** Torquemada's quest, on a save that has not entered the Warrens | steps: Finish the game | pass: `900 order goblins khan`. This is the row that proves the flag is in the right slot
- [ ] `HH40` (qa.md:6157) where: Earn `Goblin Slayer`, Khan alive, then return the poems | steps: Finish the game | pass: `900 order goblins count poems`
- [ ] `HH41` (qa.md:6158) where: Bring Rakeb the eyes and kill Esteban for the patrol | steps: Finish the game | pass: `900 order goblins eyes esteban`, as one slide
- [ ] `HH42` (qa.md:6159) where: Do none of this, in any faction | steps: Finish the game | pass: Neither slide, and the series carries on. Then read the Khan's greeting: *Plumdjum*
- [ ] `HH43` (qa.md:6160) where: Give Fawkes the plans, decline the Duke, finish the game | steps: - | pass: `900 order england`, unchanged
- [ ] `HH44` (qa.md:6161) where: Lure the Duke to the gunpowder, finish the game | steps: - | pass: `900 order england duke`, with the keg line
- [ ] `HH45` (qa.md:6162) where: Kill Fawkes for the Duke of Medina, finish the game | steps: - | pass: `900 order spain`, and the England slide does not fire
- [ ] `HH56` (qa.md:6173) where: Finish the game, HH50's character | steps: Watch the slides | pass: `900 order inquisition dark`: Raphael in the chair
- [ ] `HH57` (qa.md:6174) where: Finish the game, HH51's, then an outsider who never reached him | steps: - | pass: `donated`, then `broken`
- [ ] `HH58` (qa.md:6175) where: Finish the game, HH55's, member and outsider. Then one who served the cult | steps: - | pass: `dark sede` and `broken sede`. The cult slide is `inherited` only here, and `contested` when Raphael lives
- [ ] `XS10` (qa.md:7623) [eyes + save] where: **The regression.** Finish the game without breaking it | steps: - | pass: No `900 order standard` slide, and Joan's and the golem's usual slides
- [ ] `XS12` (qa.md:7625) [eyes + save] where: XS11, then finish the game | steps: - | pass: `900 order standard blood`, not the plain slide
- [ ] `SP12` (qa.md:7713) where: Finish the game after SP7, SP8 and SP9 in turn | steps: Watch the slides | pass: Exactly one `900 order pits` slide, matching the choice, none if you never decided. With `Fixt Inquisition Hostile` set, no buyer and no Sell reply -- *Three runs or reloads; with Fixt Inquisition Hostile set, check the buyer is absent in the yard.*

## Anywhere (945)


**Cervantes, Cortes as enemies**

- [ ] `FB12` (qa.md:1781) step: **Negative, the one that could break the game.** Fight Cervantes or Cortes as enemies, and watch for whatever their own damaged action does | say: - | expect: It still fires. Four of the fifteen cans already had something in that slot and were **wrapped**, not overwritten -- their `CRandomAction` and `CMultipleActionsAction` survive beside the new call -- *Could break the game*

**English soldiers**

- [ ] `XS16` (qa.md:7628) [eyes + save] where: **Draught, undisturbed.** Hit a Royal Guardsman, English Captain, English Lieutenant and English Bowmaster to under 40% health, then stop damaging that man for three seconds | steps: - | pass: Each logs *"reaches for a healing draught"*, stands fidgeting and does not attack or move, then logs *"drinks a healing draught"* with visibly more health and the Divine Strength effect, and goes back to fighting. A bowman's fidget is sped up, not cut off
- [ ] `XS17` (qa.md:7629) [eyes + save] where: **Draught, spilled.** Same four, but land any hit inside those three seconds | steps: - | pass: About 40% of hits log *"is struck and spills the draught"*: health does **not** rise, and he attacks again at once rather than finishing the fidget. The rest log *"takes the blow and keeps drinking"* and he still heals at the end unless a later hit spills it. Bring him under 40% again: he never reaches for another
- [ ] `XS18` (qa.md:7630) [eyes + save] where: **Killing blow.** Take one from above 40% to dead in a single hit, and kill another mid-fidget | steps: - | pass: The first plays his death and stays down with no *"reaches for"* line; the second stays dead with no heal or effect afterwards

**English soldiers and War Golems**

- [ ] `XS15` (qa.md:7627) [eyes + save] where: **Fresh spawns.** Fight a Royal Guardsman, a Sergeant, a Bowman and a War Golem down past half | steps: - | pass: Each ability prints a line in the log naming the enemy and what it did, once per enemy, and no English bark mentions a shield

**Fernand**

- [ ] `HV6` (qa.md:1848) step: Hover **Fernand** while he is hurt | say: - | expect: `Fernand Desoto (Injured)`. His scripting name is `Distressed Sailor` and only the display name changes, so the label must read the name his dialogue uses. If his hover read something else before, this release changes it

**Gate District; Plains; act 3 Secret Cave**

- [ ] `BW8` (qa.md:2387) step: **Regression.** The other three bows | say: - | expect: Composite Long Bow in the Gate District, Icy Carnage in the Plains, Maelstrom in act 3's Secret Cave, all unchanged at Ranged 50, 85 and 105

**Mongol vendor village; deactivated war golem**

- [ ] `FB11` (qa.md:1780) step: **Negative, the shared cans.** Fight a Mongol vendor-village goblin or a deactivated war golem that is **not** your companion | say: - | expect: They behave exactly as before. Two companion cans are shared with non-companions, and the hook does nothing unless `Fixt Companion Stance` is 2, which a non-companion never has

**Mountain Pass, Alamut or Montaillou**

- [ ] `MB12` (qa.md:2430) step: **Regression, the whole point of the release.** Travel with the boots to a map where Marco has not yet spoken | say: - | expect: He still speaks. Five of the seven are once-only, so pick one you have not triggered: the Mountain Pass, Alamut or Montaillou

**Playtest kit**

- [ ] `TS2` (qa.md:6094) where: Same | steps: Take the **Helm of the Templars**, equip it | pass: Same: it renders at all. It wears `Helmet1`, which is the icon it already had
- [ ] `TS3` (qa.md:6095) where: Same | steps: Equip the helm **and** either Templar shield, and watch AC | pass: **+4 AC** over wearing one of them. This is `Number of Templar Items == 2` in the AC attribute's own Expression. If AC does not move, the set counter is not seeing both
- [ ] `TS5` (qa.md:6097) where: Same | steps: Take the **Aegis**, compare against the Holy Shield | pass: Gold cross where the Holy Shield's is red-outlined, brighter steel, and **two gold lions flanking the stem**. Check the inventory icon and the on-body model agree -- both carry lions

**Port District, Slave Pits, Clan of the Hand A, Cave 3, Hamlet Exterior and others**

- [ ] `FB15` (qa.md:1784) step: **The filter repair.** In Clan of the Hand A, Cave 3, the Slave Pits, Hamlet Exterior, Clan of the Skull B, Hamlet Burned, the Troll Pit, Inquisition Chambers2 or the Port District, stand a companion nearer an enemy than yourself | say: - | expect: That enemy can now attack the companion. **35 pickers** that allowed `Player` alone were widened to `Player,Player Friend`, which is what 547 other pickers in the game already allow

**Sewers / Alamut / Shrine traps**

- [ ] `CR25` (qa.md:1388) where: A trap in any act **outside** the Crypt (the Sewers, Alamut, the Shrine) with no skill at all | steps: Click it | pass: It still disarms for free: the 241 shared-can uses elsewhere in the game are untouched

**Snakebreed Boss, Assassin Master, Bird Man King, Thug Boss, Aka Manah**

- [ ] `FB16` (qa.md:1785) step: **Negative, the bosses.** Fight the Snakebreed Boss, the Assassin Master in the Slave Pits or the Burial Chamber, the Bird Man King, the Juanita shakedown Thug Boss or Aka Manah | say: - | expect: They still focus **you**. Nine boss pickers were left `Player`-only deliberately. Also unchanged: the chickens, the tortured prisoners, the Surrey merchant, the cloned guards, Joan of Arc, the Knight of Saladin, and the **Lost Knight**, who is a recruitable companion

**animals; Sewers creatures**

- [ ] `PS4` (qa.md:2321) step: The same weapon against a **wolf or bear**, and against a **sewer** creature | say: - | expect: Also nothing. Animals and the Sewers are immune too, which is less obvious than the undead and is the part a player is most likely to report as a bug

**any locked chest**

- [ ] `WN9` (qa.md:1539) step: Read **Lockpicking**'s description, then use it on a locked chest | say: - | expect: It says the lock still has to be picked and the wand only makes you better at it. It raises Lockpick for a duration; it does not open anything. Its old text claimed it "will open most non-magical locks", which it never did

**any map with English draught soldiers**

- [ ] `HN2` (qa.md:7547) **NEW** where: Any act with the English draught soldiers | steps: Bring one under 40% health | pass: `<Reaches for a potion>` appears over him as he starts his fidget | new: True

**bonus level**

- [ ] `SN1` (qa.md:5334) [eyes + save] step: Fight a **Super** bow thief, save, run `savecheck events latest --combat` | say: - | expect: Critical hits from the archer, far more often than from a base or Tough bow thief
- [ ] `SN4` (qa.md:5337) step: Judge whether the bonus level is now unfair at range | say: - | expect: **The row that decides whether this stays.** 100 bow thieves stand there

**chests and shield drops**

- [ ] `BK7` (qa.md:6049) where: **The regression that matters.** Open chests and take shield drops away from merchants | steps: Watch what shields appear | pass: Only **Small, Medium and Large**. The buckler is merchant-only by design, so a buckler out of a chest means the `All Shields` can was modified and every drop site in the game is affected

**every wasp map**

- [ ] `QS2` (qa.md:1917) [save] step: **The floor that matters.** A character **above mojo 5** who clears every wasp in the game and the Queen, then counts | say: - | expect: At least five. Before this the worst legal roll gave that player **four**, because the upper bands trade whole-tainted groups for mixed ones with no floor. It is now exactly five, so **do not** let a companion take any of the kills

**goblin camp, Mongol patrol or Troll Pit**

- [ ] `BV2` (qa.md:3495) where: **The row that proves it.** A fight where you are surrounded -- a goblin camp, a Mongol patrol, the Troll Pit | steps: Let a group engage you and watch the hover text | pass: **Noticeably less chatter than before.** There should rarely be two balloons up at once, where previously a crowd produced them faster than once per swing-round

**main menu**

- [ ] `SU1` (qa.md:5433) step: Launch the game | say: - | expect: It reaches the main menu. No "DataCrash Explanation - Fatal Not Found Error" dialog naming `Skills/Fighting/Melee` -- *Launch check; the whole release.*

**shield merchants (Blacksmith, Alvaro, Mauldo, Pierre, Aidan, Traveling Merchant)**

- [ ] `BK1` (qa.md:6042) where: Any shield merchant: the Blacksmith, Alvaro at the Crossroads, Mauldo on the Plains, Pierre, Aidan, the Traveling Merchant | steps: Look at the stock, revisiting if needed | pass: A **Buckler** appears, at roughly one shield in four. If several merchants across a few visits never show one, the placement did not take

**spirit companion: dragon warning, druid finale**

- [ ] `LE6` (qa.md:7728) where: Demonic spirit, karma 800 or below. The dragon warning, and the druid finale | steps: Take any of the three exits | pass: *"Lead the way, O Dark One."* and **you get control back**: the node has to end the spirit's scene. Then repeat above 800: unchanged, and exactly **one** copy of each exit is offered

**thieves, sewer thieves, assassins**

- [ ] `SP1` (qa.md:7701) where: Any `Theif`, `Sewer Theif` or `Assasin`, melee | steps: Hit one until it drops a patch | pass: You **see** spikes on the ground. If you see nothing, the model or `Cur Sequence` is wrong
- [ ] `SP2` (qa.md:7702) where: Same | steps: Stand on the patch | pass: A hit about a second later, with the Spike Hit effect, and the patch is gone
- [ ] `SP3` (qa.md:7703) where: Same | steps: Step off before the tick | pass: No damage, and the patch stays armed

**anywhere in the act**

- [ ] `H10b` (qa.md:186) steps: Same, on a character already sworn to an order (Templar, Inquisition, Wielder or Saladin) | pass: `Goblin Chum` title perk only: no goblin stat bonus, and the order's faction and rank are still on the sheet -- *added after the 1.0 classification*
- [ ] `G10` (qa.md:204) [save] where: Character sheet with `Goblin Champion`, sworn to no order | steps: Sum the three tiers | pass: Sneak +30, Barter +14, Poison res +35, Disease res +10, Agility +1, carry weight +30
- [ ] `G10b` (qa.md:205) where: A character sworn to an order, holding `Goblin Champion` | steps: Character sheet, then the goblin patrol leader at the Crossroads | pass: No goblin bonuses on the sheet and the order's rank unchanged; the patrol leader still offers *"I am listening."* at `10 recognised`. Before 0.99.37 a sworn Champion read as no standing at all -- *added after the 1.0 classification*
- [ ] `G11` (qa.md:206) [save] where: Character sheet after **each** rank | steps: Check the perk list, not just the stats | pass: A TITLE PERK appears at every rung: `Goblin Chum`, `Goblin Blooded`, `Goblin Champion`
- [ ] `F2` (qa.md:235) [save] do: Sworn to no order: compare the sheet after each title to the one before | expect: Each tier is the running total of everything beneath it: Blooded keeps Chum's Sneak, Poison and carry weight; Champion keeps Blooded's Disease resistance and Barter
- [ ] `F6` (qa.md:239) where: Anywhere | do: Read the rank titles you hold | expect: Each describes standing, not a deed you may not have done
- [ ] `P6` (qa.md:300) where: Inventory | steps: Move the pie to a HotKey slot | pass: It is accepted (vanilla could not be slotted at all)
- [ ] `P7` (qa.md:301) steps: Eat it at full health | pass: Poison damage ticks over roughly a minute; not instantly lethal
- [ ] `P8` (qa.md:302) steps: Drop it | pass: Ground pickup model appears and can be picked back up
- [ ] `SR11` (qa.md:826) [save] where: Journal | steps: After SR10 | pass: A quest **Steal from A Noble of the Temple District** with the entry *"Find location in Temple district to thieve"*
- [ ] `Q11b` (qa.md:1016) steps: Same, after Speak for the Trolls completes | pass: *"The herbalist in the city needs the hide of a lava troll. I would rather not take one from a living one."* -> `133 the hide`; a hide given. Absent with a hide in hand -- *added after the 1.0 classification*
- [ ] `S9` (qa.md:1052) where: Any of the above, **not** a Saladin | pass: All of those replies are **absent**. This is the gate-failing-open check
- [ ] `S27` (qa.md:1083) steps: Compare the two blades | pass: Sacred+Flame must still beat Crescent+Flame -- the Crescent never gains the base +5 critical or +10 piercing
- [ ] `MS21` (qa.md:1312) [save] where: Any vodyanoi spawned after install, with the Anatomist perk | steps: Hit one | pass: A second damage entry per landed hit, 4-10 Piercing, in the combat log and on screen. **PASSED** from the save's log
- [ ] `WN2` (qa.md:1532) [eyes + save] step: Cast Lesser Healing from the spell list with charges in hand | say: - | expect: You and a nearby ally heal, the combat log says **The wand discharges.**, and exactly one Wand Charge leaves your pack
- [ ] `WN3` (qa.md:1533) [eyes + save] step: Cast it with **no** charges | say: - | expect: **The wand has no charges left**, and nothing is spent. The silent failure is gone
- [ ] `WN4` (qa.md:1534) [eyes + save] step: **The counting row.** Note how many Wand Charges you hold, then cast until the message changes | say: - | expect: The number of successful casts equals the number of charges you held. If you get fewer, something consumes without delivering; if more, something delivers without consuming
- [ ] `WN11` (qa.md:1541) step: Read **The Swarm**'s description, then look for the spell it names | say: - | expect: It names **Insect Plague**, which is what the wand casts and what the spell calls itself. It used to name "Swarm", and no skill by that name exists anywhere
- [ ] `WI1` (qa.md:1569) step: **The release.** Hold each wand in turn and open the skill window | say: - | expect: **Every wand spell has an icon.** Eight had none: Lightning Bolt, Spike, Fire Circle, Poison Ring, Insect Plague, Ice Storm, Slow and Fear. Their `Image=` had been repointed into `Fake Wand Spells`, where no art exists -- *WI1 proves the release*
- [ ] `WI2` (qa.md:1570) step: Look at the three headers under **Wand Magic** | say: - | expect: Three *different* icons: Fortitude for Charged Spells, Fire for Charged Elements, Wounding for Charged Afflictions. All three were the wand icon before, so the window showed three identical headers
- [ ] `WI3` (qa.md:1571) step: Count the spells under each of the three branches | say: - | expect: **Five each**, no more. No vanilla branch holds more than five and only differentials 0/24/49/74/89/109 exist; Charged Spells held six, the sixth off the ladder at 134
- [ ] `WI4` (qa.md:1572) step: Find **Poisonous Touch** in the skill window | say: - | expect: Under **Charged Afflictions**, bottom row, not under Charged Spells. It moved to a free row; its pin moved with it, 164 to 139, so it still rests uncastable and still lifts to +30 with the wand in hand
- [ ] `WI5` (qa.md:1573) [eyes + save] step: **Negative.** Cast Poisonous Touch after the move, with and without a charge | say: - | expect: Unchanged from 0.88.1: 6 poison a tick for 20 seconds with a charge, **The wand has no charges left** without one. Only its row and its pin changed
- [ ] `WE1` (qa.md:1588) [eyes + save] step: **The release.** Take **Fireball Minor** and charges, equip it, and cast | say: - | expect: A fireball, **The wand discharges.**, one charge gone. This wand has never cast anything: its plugin was disabled before the first cast and its pin read nothing
- [ ] `WE2` (qa.md:1589) step: Cast **Fireball Major** and compare the damage with Minor | say: - | expect: Major hits harder. Minor casts at skill level 5 and Major at 25, which is what vanilla's `skilllevel` always meant, and the pin now sets it
- [ ] `WE3` (qa.md:1590) [eyes + save] step: **Negative.** Cast any of the twelve with no charges | say: - | expect: **The wand has no charges left**, nothing happens, nothing spent
- [ ] `WE4` (qa.md:1591) step: Look in the skill window with a converted wand held | say: - | expect: Three branches under **Wand Magic**: Charged Spells, Charged Elements, Charged Afflictions. The spell your wand grants is in one of them and nothing else is
- [ ] `WE5` (qa.md:1592) step: **The unequip row.** Cast a wand spell, then swap to a different wand | say: - | expect: The spell leaves your list. Each rests below zero and only its own wand's pin lifts it
- [ ] `WE6` (qa.md:1593) [eyes + save] step: Cast **Slowing**, **Poison Rings**, **Fire Circles**, **Spikes** (both), **Lightning Bolts** (both) | say: - | expect: All cast, all spend exactly one charge, all print on success
- [ ] `WE7` (qa.md:1594) [eyes + save] step: **Fire and Ice.** Equip it and look at your spell list | say: - | expect: **Two** wand spells, Fireball and Ice Storm, both castable, each spending a charge. It carried two plugins and nearly lost one in conversion
- [ ] `WE8` (qa.md:1595) step: **The Mage.** Equip it and check your magic skills | say: - | expect: Lightning Bolt and Fear are both castable as wand spells, and **every base magic skill you possess reads 4 higher**. That bonus has never applied: its pin read an expression class that returns nothing
- [ ] `WE9` (qa.md:1596) step: Check Fire and Ice's and The Mage's resistances on the character screen | say: - | expect: Fire and Cold +15 for Fire and Ice; Fire, Cold and Electrical +10 for The Mage. These never applied either, for the same reason
- [ ] `WE10` (qa.md:1597) [eyes + save] step: **The Swarm.** Cast it, and check your piercing resistance | say: - | expect: Insect Plague at skill level 30, one charge, and the ranged damage resistance applies. Its range is preserved as a range, not flattened to one number
- [ ] `WE11` (qa.md:1598) [eyes + save] step: **The regression row.** Equip **Rigor Mortis** with exactly **one** charge. Cast it, spend the charge, then cast again | say: - | expect: The second cast does nothing but say the wand is empty. **Before this it still froze**, because its launcher carried a second copy of the freeze with no charge check. On the first cast the freeze should also apply **once**, not twice
- [ ] `WE12` (qa.md:1599) step: **Negative.** Cast a real Fireball or Lightning Bolt you have actually learned | say: - | expect: Unchanged. The copies are separate skills; your own spells read your own skill and cost mana as before
- [ ] `WE13` (qa.md:1600) step: **Negative.** Check that no wand costs mana | say: - | expect: None does. A wand supplies its own power, so `ManaUse` is cleared on every copy
- [ ] `WE14` (qa.md:1601) step: **The area row.** Cast **Fire Circles**, **Fireballs**, **Poison Rings**, **The Swarm** or **Fire and Ice**'s Ice Storm into a *group* of enemies | say: - | expect: **Everything standing in the circle takes damage**, not just one target and not nothing. These five are aimed at the ground, so their damage had to move inside an area manager; placed at the top of the payload it reached no creature at all and the wand would have spent a charge, said **The wand discharges.** and done nothing -- *WE14 proves the area conversion*
- [ ] `WE15` (qa.md:1602) [eyes + save] step: Cast one of those five at bare ground with nobody near it | say: - | expect: A charge is spent and the message prints, and nothing takes damage. That is correct, and it is also what a broken area spell looks like, so judge this one by `WE14` rather than by this row
- [ ] `WP1` (qa.md:1633) [eyes + save] step: **The release.** Take Poisonous Touch and charges, equip it, and cast at an enemy | say: - | expect: The enemy is poisoned, the effect plays **on it** rather than on you, **The wand discharges.**, one charge gone. 6 poison every 5 seconds for 20 seconds, 24 in all
- [ ] `WP2` (qa.md:1634) step: Count the ticks | say: - | expect: Four of them, five seconds apart, 6 damage each. If the number is 0 the effect is reading an expression off the wrong object again, which is the defect this release found in its own predecessor
- [ ] `WP3` (qa.md:1635) step: Read Poisonous Touch's description against what WP2 showed | say: - | expect: It promises exactly 6 points every 5 seconds for 20 seconds. The numbers are constants on both the skill and the addition precisely so the text and the effect cannot disagree
- [ ] `WP5` (qa.md:1637) step: **Negative.** Try to attack with any wand equipped | say: - | expect: You cannot, and that is vanilla. A wand has no attack behaviour. No wand description promises a strike any more; two did before
- [ ] `WP6` (qa.md:1638) step: **The unequip row.** Equip Poisonous Touch, select its spell, cast, then swap to another wand and try again | say: - | expect: The spell is gone from your list. It rests at -134 and only the wand's pin lifts it. This is the bug reported against 0.87.0 -- *Pin is now 139, not 134, after 0.88.2; the pass condition is unchanged*
- [ ] `WP9` (qa.md:1641) step: **Negative.** Cast Lesser Healing, Greater Healing, Lockpicking, Revelation | say: - | expect: All four unchanged. Only their differentials were touched, and then put back
- [ ] `SG1` (qa.md:1665) step: Get any cloak and drop it on the floor | say: - | expect: A dark crumpled garment, **not an open book**. Plain and enchanted cloaks all resolve to `Cloak_PU`, so every one of the seven enchantments shows it
- [ ] `SG2` (qa.md:1666) step: Drop a cloak and a **chain mail** on the same patch of floor | say: - | expect: They read as the same kind of object at the same scale: 40x31, 562 opaque pixels, luminance 55 against 58, warmth 25 against 25. The cloak borrows that sprite's envelope, so if one looks out of place beside the other the fit is wrong
- [ ] `SG3` (qa.md:1667) step: Look at the drop point | say: - | expect: The cloak sits on the ground, neither floating nor sunk. Hotspot (24, 17), taken from `ChainMail_PU` at the same dimensions
- [ ] `SG4` (qa.md:1668) step: **The row that matters.** Hover the dropped cloak, then pick it up | say: - | expect: The **green pickup cursor**, and it goes back in the pack. The first build of this sprite rendered correctly and could not be picked up -- a spinning cursor -- because a from-scratch icon declares buffers 4/5 empty and **no shipped pickup is single-plane**. The hit test at `0x0055f2a0` needs them. Rendering is not the test; interacting is -- *The row that matters*
- [ ] `SG5` (qa.md:1669) step: Open the inventory with a cloak in it | say: - | expect: Unchanged. Only the ground sprite was touched; the inventory images (`Cloak`, `Cloak Decorated`, `CloakExtra`, `Cloak DecoratedGreen`, `Cloak Special`) are all vanilla and all still resolve
- [ ] `SG6` (qa.md:1670) step: **Negative.** Drop a book, and any armour: chain mail, hauberk, plate, full plate, leather, hard leather | say: - | expect: Every one unchanged. The fix is one file. `Book_PU` in particular must still be a book -- it was the donor the broken cloak was cloned from, and it is used by 14 items including every history book and Shakespeare's works
- [ ] `SD1` (qa.md:1697) step: Buy or find a **Scroll of Healing**. Take damage to roughly half health and read it | say: - | expect: **24-28 points plus 10% of your maximum health**, in one jump. At 100 max HP that is about 36
- [ ] `SD2` (qa.md:1698) step: Read a Scroll of Healing at **full** health | say: - | expect: Nothing is consumed into nothing: the absolute-maximum message, same as a potion. The cap is `1.5 x maxHP - current`, so a full-health read has no headroom
- [ ] `SD4` (qa.md:1700) step: **The row that proves the repair.** On one character, read a Scroll of Healing and drink an **Extra Healing potion** at the same max HP, noting both numbers | say: - | expect: The scroll heals **more** (24-28 + 10% against 18-22 + 10%). Before this it healed *less* (12-14 + 5%) while costing 50 against the potion's 22. If the scroll still heals less, the retune did not take and every other row here still passes
- [ ] `SD5` (qa.md:1701) step: **The row that proves the chain.** Read a **Scroll of Mending** at low health and watch the health bar for twenty seconds | say: - | expect: **Four separate jumps** of 9-11 plus 3% of max HP, five seconds apart, starting immediately. Total about 40 + 12%. **One jump means the delay chain broke** and only the first tick fired, which SD6 and SD7 would not catch -- *One jump means the delay chain broke*
- [ ] `SD6` (qa.md:1702) step: Read a Scroll of Mending, then **keep fighting** through the twenty seconds | say: - | expect: The ticks keep arriving while you swing. This is the case the item exists for, and the one an instant potion cannot cover
- [ ] `SD7` (qa.md:1703) step: Read a Scroll of Mending at **full** health, then take a hit after ten seconds | say: - | expect: The early ticks heal nothing and are **not wasted**: the cap is re-checked per tick, so the ticks after the hit still heal. No absolute-maximum message, by design -- four of them would be spam
- [ ] `SD8` (qa.md:1704) step: **Die** during a Mending chain, or read it and then let a companion die mid-chain | say: - | expect: No crash and no healing of a corpse. Each tick is wrapped in `CIsAliveAction`, the guard `Wound Constrictor` uses
- [ ] `SD9` (qa.md:1705) step: **The risk row.** Read a Scroll of Mending, then **change map** before the twenty seconds are up | say: - | expect: Unknown and untested: nothing in the game runs a delay chain from an item across a transition. Losing the remaining ticks is acceptable; a crash or a stuck effect is not. `Wound Constrictor` proves a delayed heal works from an item, not that it survives a map change -- *Risk row: losing ticks is fine, a crash or stuck effect is not*
- [ ] `SD10` (qa.md:1706) step: With a companion beside you, read a **Scroll of Mass Healing** | say: - | expect: **Both** of you heal 16-20 plus 8% of max HP. Radius 200, categories `Player,Player Friend`. It used to heal the identical amount to its own potion at 75 against 30
- [ ] `SD11` (qa.md:1707) step: With a companion beside you, read a **Scroll of Renewal** | say: - | expect: Both of you heal **four times**, five seconds apart, 7-9 plus 2.5% each. An ally who walks into range after the first pulse is picked up by a later one, because each pulse re-reads who is nearby
- [ ] `SD14` (qa.md:1710) step: **Negative.** Buy or find each of the five ward scrolls -- Acid, Cold, Electrical, Fire Protection, Strength | say: - | expect: Unchanged in every respect: 40 resistance, their own durations, Very Rare and Unique, prices 125 and 350. Only the healing entries were touched
- [ ] `SD15` (qa.md:1711) step: Play a **Demokin with Vampiric Fury** and read each of the four scrolls | say: - | expect: Every heal is **halved** -- 12-14 + 5% for Healing, 8-10 + 4% for Mass Healing, 4-6 + 1.5% per Mending tick, 4-5 + 1.25% per Renewal pulse. Every healing item in the game carries this branch and all four mirror it -- *Needs a Demokin with Vampiric Fury*
- [ ] `SD16` (qa.md:1712) step: Compare a **Scroll of Mending** (110) against a **Superior Healing potion** (150) at around 100 max HP | say: - | expect: Mending totals a little more, about 52 against 48, and takes twenty seconds to deliver it. That is the whole trade the scroll line is built on, and the reason the total is allowed to exceed an instant potion: no tick overheals
- [ ] `FB3` (qa.md:1746) step: *(re-walk, 0.85.1's fix)* Set a companion to **Only fight back**, then let something hit **them** rather than you | say: - | expect: They swing back at what hit them. The forced target decays on their next pick, several times a second, so a burst then a pause is a pass; standing still and taking it is not -- *Re-walk of FB3 under 0.85.2's forced-target fix*
- [ ] `FB1` (qa.md:1770) step: Talk to a companion | say: Let's talk about how you fight. | expect: A second screen, *"How should they handle a fight?"*, offering **Only fight back**, **Fight as you see fit** and **Never mind**
- [ ] `FB2` (qa.md:1771) step: **The row that proves the release.** Set *Only fight back*, then attack something yourself and leave them out of it | say: Only fight back. | expect: They **do not join in**. Confirmed in play: *"fang didn't participate in the wolves i was fighting"*
- [ ] `FB4` (qa.md:1773) [eyes + save] step: **The defect FB3 hid.** After they have fought back, wait, then attack something else yourself and leave them out of it | say: - | expect: They stand down again and stay out of it. The first cut took their filter back and **never gave it up** -- the save showed `Valid Targets=Enemy` with the stance still reading 2, so the menu promised *"Do not start anything"* and after one blow they started things for the rest of the game. They now stand down 8 seconds after the last blow
- [ ] `FB5` (qa.md:1774) step: Set *Only fight back*, then change your mind mid-fight | say: Fight as you see fit. | expect: They resume picking their own targets at once. The stand-down re-checks the stance before firing, so a late timer cannot un-do an order you have just given
- [ ] `FB6` (qa.md:1775) [eyes + save] step: Set a stance on one companion while travelling with two | say: - | expect: Only that one changes. The stance is held **on the companion**, one variable per instance, not fifteen player-scoped flags
- [ ] `FB7` (qa.md:1776) [save] step: Set *Only fight back*, save, reload | say: - | expect: It survives. Read it from the save as `Game Scripting Variables/Fixt Companion Stance=2`
- [ ] `FB8` (qa.md:1777) [eyes + save] step: **Regression.** Release a companion, and ask one how they are holding up | say: Release Companion | expect: 0.84.0's replies are untouched: the report still prints four lines and releasing still prints *"A companion has left your party"*
- [ ] `FB9` (qa.md:1778) step: **Negative.** Check the attributes window | say: - | expect: `Fixt Companion Stance` does not appear. `Display In Attributes Window=0`, cloned from `Fixt Companion Fang`
- [ ] `FB10` (qa.md:1779) step: Recruit each of the fourteen companions in turn and set a stance | say: - | expect: All fourteen obey. Six of them have cans that are **not** named after them -- Bishop Diego is `Diego`, Goblin Girl is `Mongol Vendor Village`, Darsh is `Inquisitor Darsch`, the Golem is `Wargolem Deactivated`, Grace is `Grace OMalley`, Cortes is `Cortez` -- and matching on scripting names alone missed every one -- *Six companions' cans are not named after them*
- [ ] `HV1` (qa.md:1843) [save] step: Click a companion to open the order menu | say: How are you holding up? | expect: The conversation closes and the combat log carries **one line from each group**: how hurt, `Health at full strength: N.`, `Armor class: N.`, a best-weapon line, `Fighting skill: N.` Five lines, no duplicates within a group. **Updated 0.99.21:** the ranges became exact numbers and armor was added (CX1); `Experience: level N` was cut long before
- [ ] `HV2` (qa.md:1844) [save] step: HV1 at full health | say: - | expect: `Not a scratch on me.` and nothing else from the health group
- [ ] `HV3` (qa.md:1845) step: **PASSED.** Open the order menu to sync the label, then heal the companion past 75% and open it again | say: - | expect: `Fang (Injured)` and then plain `Fang`. Confirmed in play: *"the injured status was there and then got removed after healing"*. **`CSetCharacterDisplayNameAction` is repeatable** -- it fired twice on one entity in both directions, which no vanilla use does; all six rename the player once inside a conversation -- *Passed in play already*
- [ ] `HV4` (qa.md:1846) step: Drive the same companion below 40%, then below 15% | say: - | expect: `(Badly Injured)` then `(Near Death)`. Healing back up walks the same three states in reverse
- [ ] `HV7` (qa.md:1849) step: **Negative, the one that could break the game.** After a companion has been renamed, level up and watch for the growth balloon | say: - | expect: It still appears over them. The balloon anchors on `Name of Position=Fang` and every quest lookup uses `Name To Check For=Fang`; only the *display* name is rewritten, so nothing that resolves a companion by name may break
- [ ] `HV9` (qa.md:1851) [eyes + save] step: Open the menu on one companion, then immediately on a second | say: How are you holding up? | expect: The second report describes the **second** companion. `Character to get attributes from=$Trigger` must resolve to whoever you clicked
- [ ] `HV10` (qa.md:1852) [eyes + save] step: Report a companion's level against your own | say: - | expect: Plausible, and not stuck at `level 1` for someone who has travelled with you for ten. `CVariableCharacterLevel` has never been read off a non-player character in this project
- [ ] `HV12` (qa.md:1854) [eyes + save] step: Open the menu twice on the same companion and release and re-recruit between | say: - | expect: One watcher, not two. The per-companion `Fixt Companion Health Watch <name>` guard blocks the second install
- [ ] `HV13` (qa.md:1855) step: **The hole HV3 first fell into.** Arm the watcher while the companion is *already* below 75%, then hover without healing them | say: - | expect: The label is correct **immediately**, from the ungated current-band sync. Without that sync nothing appears: `CAIHealthPercentThresholdTrigger` is edge-triggered, so a watcher armed on a wounded companion records their percent as its baseline and fires nothing until they heal past a threshold and come back down. Fang sat at `Previous Health Percent=57.0512` with `Is Valid=1`, a correct six-threshold watcher, and no band at all
- [ ] `HV14` (qa.md:1856) step: Open the order menu twice at different health levels | say: - | expect: The label resyncs each time. The sync is deliberately **ungated** so a missed crossing cannot leave a stale label forever
- [ ] `HV16` (qa.md:1858) step: HV15 on each of the fourteen companions | say: - | expect: All fourteen `Fixt Companion Joined/<name>.can` files now call both installers, outside their own `Fixt Companion <name> == 0` test so a re-recruit arms too. Both installers are internally guarded, so arming twice is a no-op
- [ ] `HV17` (qa.md:1859) step: **Regression on the growth watcher's target.** Level up with a companion present | say: - | expect: The companion gains the modifiers. The growth installer's `CAddAIAction` now targets `Player1` instead of `$Instigator`, because `$Instigator` is only the player when the can is called from a dialogue reply -- pinning it is what lets the Joined cans call it at all. `CXRPGAITriggerWhenLevelUp` must sit on the **player**
- [ ] `HV18` (qa.md:1860) step: Check the attributes window | say: - | expect: None of the fifteen `Fixt Companion Health Watch <name>` variables appear. They carry `Display In Attributes Window=0`, cloned from `Fixt Companion Fang`
- [ ] `WV2` (qa.md:1888) [save] step: Find a fresh stack, in a shop or as loot | say: - | expect: **Two** charges, not five. Vanilla's own pattern: Arrow and Bolt stack 50 at 1 gold, Gem is 1 at 25, so a 50-gold item belongs near the Gem end
- [ ] `WV3` (qa.md:1889) [save] step: Buy or loot several stacks | say: - | expect: They **merge without limit**, as before. `Maximum Count` is still 999 and that is deliberate -- accumulation is fine, and merging is what makes charges work as ammunition at all
- [ ] `WS5` (qa.md:1938) step: Kill a wasp that a **companion or a summon** finishes without you ever damaging it | say: - | expect: **No stinger**, and that is correct, not a bug: the drop is gated on `CWasDamagedByPlayerAction`. Worth knowing before reporting a bad rate
- [ ] `WS8` (qa.md:1941) step: **Negative.** The **Wolf Trapper** perk, with wasps | say: - | expect: **No effect on stingers whatsoever.** It is wolf-specific -- its own checker attribute and its own `Wolf Pelt Perk Quality` item -- and never touched wasps in vanilla or in Fixt
- [ ] `TK1` (qa.md:1953) step: Any character, a cloak and any body armour in the pack | say: Equip the armour, then the cloak | expect: **Both worn at once.** The cloak occupies its own slot; the armour is not displaced. Expect no paper-doll square for it -- equip from the item list, where the equipped background marks it
- [ ] `TK2` (qa.md:1954) step: TK1, holding a second cloak | say: Equip the second cloak | expect: It **replaces** the first. Two cloaks must never both be worn
- [ ] `TK3` (qa.md:1955) step: TK1, holding a second armour | say: Equip the second armour | expect: It **replaces** the first and leaves the cloak alone. **Nothing turns red and nothing becomes unclickable** -- if an item cannot be taken off, the build has regressed to the requirement guard that trapped armour on
- [ ] `TK5` (qa.md:1957) step: Belt of the Thief, then Cloak of the Thief | say: Equip belt first, then cloak | expect: Stealth **+8**, Evasion **+8**, Find Traps = the belt's own figure **plus 15**
- [ ] `TK6` (qa.md:1958) step: The same two items | say: Equip **cloak first**, then belt | expect: Identical to TK5. This is the order that fails if the conditional is read only at equip rather than live
- [ ] `TK7` (qa.md:1959) step: TK5 or TK6 | say: Remove either piece | expect: The cloak drops back to **+4 Stealth, +4 Evasion, +0 Find Traps**; the belt keeps its own bonus
- [ ] `TK8` (qa.md:1960) step: TK5 | say: Equip and unequip each piece **six times**, reading all three skills each time | expect: Every figure returns to exactly its previous value. **Any upward creep in any of the three is the leak** -- 0.83.0's first build added 15 Find Traps and subtracted 0 on every cycle, and a row that only checked "the bonus applies" would have passed it -- *Any upward creep is the leak*
- [ ] `TK9` (qa.md:1961) step: TK5, reading Armor Class | say: - | expect: AC reads **+3** over bare with the set, not +2. Evasion 23 moves `trunc(1 + 0.2*(Evasion-5))` from 3 to 4. This is correct and must not be "fixed"
- [ ] `TK11` (qa.md:1963) step: Any resistance cloak | say: Read its tooltip, then the character window | expect: The tooltip states a figure between 5 and 15 and the window shows that resistance by that amount. **A zero or a mismatch means the addition is still reading the belt's amount** through its cloned self-reference
- [ ] `SC5` (qa.md:2060) step: **The icon.** Open the skills window and look at the staff group | say: - | expect: Centred in its slot, not hard against the left edge
- [ ] `SC6` (qa.md:2061) step: **Regression.** Every other skill group icon | say: - | expect: Unchanged. Only the staff's canvas was resized; its 541 drawn pixels are byte-identical
- [ ] `SB3` (qa.md:2172) step: **Equip the shell** | say: - | expect: It goes in the weapon slot and swings as a club, 1-3 crushing plus the one-handed ladder. Before this it could not be equipped at all, which is the second half of the report
- [ ] `SB4` (qa.md:2173) step: Character sheet, shell equipped | say: - | expect: **No** skill bonuses and **no** Karma change. Both belong to the spirited sceptre only
- [ ] `SB6` (qa.md:2175) step: **Regression.** Equip the spirited sceptre | say: - | expect: 2-8 crushing, +2 to each of the eight Thought and Tribal branches, and the Karma penalty, unchanged
- [ ] `VD1` (qa.md:2189) step: Find a plain **Belt of Voodoo** and read the description | say: - | expect: It names the figure instead of a hardcoded "1 point": "enhances all Tribal spell skills by N". Same for the necklace, the ring and the helm
- [ ] `VD2` (qa.md:2190) step: **Regression, and the common case.** Check that plain belt on the character sheet | say: - | expect: Still exactly **+1** to each of the four Tribal branches. Nothing should have changed for a single-enchantment belt
- [ ] `VD4` (qa.md:2192) step: A **Ring of Divine Attunement** on a richer ring, and a **Helm of the Sylvant** likewise | say: - | expect: 2 to 3 per Divine branch, and 4 to 5 melee, instead of flat 2 and flat 4
- [ ] `VD5` (qa.md:2193) step: **The row that would catch a real break.** Wear the Belt **and** the Necklace of Voodoo together | say: - | expect: The set bonus still fires: **one extra skill point per level up**, counted once for the pair. `Number of Voodoo Items` was deliberately left a literal 1 on each piece; if it had been scaled, one belt would claim to be two items and the set would misfire
- [ ] `VD6` (qa.md:2194) step: **Regression.** `the Sylvant`'s Armor Class and Unarmed bonuses | say: - | expect: Unchanged. Both are race-gated `CIfExpression` modifiers and only the two plain melee skills were scaled
- [ ] `VD7` (qa.md:2195) step: **Regression.** Armour of **"Magery"** (`Mana Stream`) | say: - | expect: Untouched, and that is intentional: it adds +0.4 to a mana-rate attribute whose base is 0.0334, so it already multiplies regeneration about thirteenfold
- [ ] `VD9` (qa.md:2197) step: **Regression.** `Feral Power`, `Wound Constriction` | say: - | expect: Unchanged. Feral Power's value band is inert, so banding it would have been a no-op
- [ ] `VD10` (qa.md:2198) step: Check prices | say: - | expect: No item should cost differently. Each addition's own `Value` field was left exactly as it was; only the band it is read against changed
- [ ] `AR1` (qa.md:2210) step: Find armour **of the Mage** and read its description | say: - | expect: It now names the skill figure instead of promising "+1": "adds +N to each of the magical skill branches". If it still says "+1 skill point" as fixed text, the description edit did not take
- [ ] `AR3` (qa.md:2212) step: On that dear piece, check the four resistances too | say: - | expect: Acid, Cold, Fire and Electrical all around **14 to 20%**, and reaching 20 at 9,000 rather than never. They always scaled; only their ceiling moved
- [ ] `AR4` (qa.md:2213) step: **Regression.** A **cheap** piece of the Mage | say: - | expect: Identical to before: 5% resistances, +1 skill. The floor was deliberately left alone, checked at 3,000 price points
- [ ] `AR5` (qa.md:2214) step: Armour of **Deepest Winter**, 9,000 gold or more | say: - | expect: The frost aura reaches its full **7** damage. Its band is unchanged at 2/4/7; only the value it is read against moved
- [ ] `AR6` (qa.md:2215) step: **Regression.** A cheap piece of Deepest Winter | say: - | expect: Unchanged, 2 damage
- [ ] `AR7` (qa.md:2216) step: **Regression, and the thing most likely to be wrong.** Check the Mage's **twelve** branches, not just the one you use | say: - | expect: Divine, Elemental and Tribal branches should all move together. Twelve modifiers share the one expression, so if any branch is still stuck at +1 the edit reached only some of them
- [ ] `AR9` (qa.md:2218) step: **Regression.** The three amulet auras from 0.75.2, Icy Fury, Acid Touch and Lava Burn | say: - | expect: Unchanged at 2-7. Deepest Winter shares their plugin and was checked against them rather than raised past them
- [ ] `SC1` (qa.md:2231) step: A **dear** melee weapon of Snakebiting, 7,000 gold or more | say: - | expect: Back to "an extra **6** points of damage every 5 seconds for 20 seconds", not 27
- [ ] `SC2` (qa.md:2232) step: A dear weapon of **Venom** | say: - | expect: Per-tick back in the **4 to 20** range, not 18-91. Chance still reads **50%**
- [ ] `SC4` (qa.md:2234) step: **The other fix that must survive.** Confirm both reach their stated maximum on a 7,000 gold weapon | say: - | expect: They do. Their value ceilings stay at 7,000; vanilla's 10,000 and 10,500 were reached by no melee weapon in any save
- [ ] `SC5` (qa.md:2235) step: Compare Snakebiting against a weapon of **Double Biting** on similar weapons | say: - | expect: Snakebiting a little stronger: 1.20 a second against 0.90. Both are damage-over-time, which earlier notes got wrong about Double Biting
- [ ] `SC6` (qa.md:2236) step: Compare either against a **monster's** poison -- a wasp, a desert beast, a snakebreed's spit | say: - | expect: The same order of magnitude. Monster poisons run 0.20 to 0.60 a second through the game's shared tiers; a weapon suffix sitting at 1.20 is the top of the scale, not a different class
- [ ] `SC7` (qa.md:2237) step: **Still the open question.** On a **100+ hit point** target, hit repeatedly and watch the size of each health-bar drop | say: - | expect: The drops do **not** grow. Re-applying refreshes, it does not stack. Untested in play so far: every wolf died to the first application -- *Still the open question: refresh vs stack*
- [ ] `SC10` (qa.md:2240) step: **Regression.** A **cheap** weapon of either poison | say: - | expect: Unchanged from vanilla. Only the value ceiling and, for Venom, the 0.77.0 damage rewire differ from vanilla at all
- [ ] `DT5` (qa.md:2278) step: **The row most likely to look like a bug.** Kill something weak in two or three swings | say: - | expect: It dies to your melee alone and takes **no poison damage**, because the first application is 5 seconds out. Intended, and why the numbers are deliberately short of parity. You will still see the `infected` line on the hit
- [ ] `DT7` (qa.md:2280) [eyes + save] step: **Regression.** Venom's chance -- and the log measures this one exactly | say: - | expect: Count `infected` lines against your landed hits: about **half** on a dear weapon, 1 in 20 on a cheap one. The chance band is untouched at 5/25/50
- [ ] `DT8` (qa.md:2281) step: **Regression.** Both durations | say: - | expect: Snakebiting still 20 seconds, Venom still 10. Only the per-tick amount moved
- [ ] `PO2` (qa.md:2299) step: A dear weapon of **Venom**, 7,000 gold or more | say: - | expect: Noticeably more poison than before, about 12 a swing against 9
- [ ] `PO6` (qa.md:2303) step: Hit an **undead** with either weapon | say: - | expect: No poison damage at all. Not less, zero. Same immunity shape as Pestilence
- [ ] `PS1` (qa.md:2318) step: Find or buy a **dear** melee weapon of Pestilence, several thousand gold, and read the tooltip | say: - | expect: Promises up to **26**, not 14
- [ ] `PS3` (qa.md:2320) step: **The row that proves the gate.** Hit a bandit or a goblin with it, then hit any **undead** with the same weapon | say: - | expect: The living target takes a large extra hit; the undead takes **nothing at all**. Not "less" -- zero. Undead are 4,334 of the 5,783 immune spawns
- [ ] `PS6` (qa.md:2323) step: **The row that proves nothing got worse.** A **cheap** weapon of Pestilence, a few hundred gold | say: - | expect: Identical to before, not merely close. The median case was held to the digit by keeping vanilla's slope; checked at 904 price points
- [ ] `PS7` (qa.md:2324) step: Compare it against a weapon of **Flame** or **Cold Biting** on a similarly dear weapon, against a **living** target | say: - | expect: Pestilence should hit noticeably harder, 15.5 against 11.0 to 13.5. That is what it is paid for having a 37% blind spot
- [ ] `RC1` (qa.md:2339) step: Find or buy a **dear** melee weapon of Acid, several thousand gold, and read the tooltip | say: - | expect: Promises up to **19**, not 12
- [ ] `RC2` (qa.md:2340) step: A dear weapon of **Cold Biting** | say: - | expect: Up to **24**, not 15
- [ ] `RC3` (qa.md:2341) step: A dear weapon of **Flame** or **Shocking** | say: - | expect: Up to **22** and **21**, not 15
- [ ] `RC4` (qa.md:2342) step: **The row that proves the ceiling is reachable.** Compare the tooltip maximum against the damage you actually roll on a weapon worth about 7,000 or more | say: - | expect: The rolls should reach near the stated maximum. This is the whole point of the release: before it, Flame and Shocking stated 15 at a price band topping at 10,000 that **no melee weapon in any save reaches**, so the number was unreachable
- [ ] `RC5` (qa.md:2343) step: **The row that proves nothing got worse.** A **cheap** weapon of any of the four, a few hundred gold | say: - | expect: The same as before or very slightly better, never worse. Checked at 904 price points against the pristine archive, but this is the one a player would notice
- [ ] `RC6` (qa.md:2344) step: Look at the **low end** of the damage range on a mid-priced weapon | say: - | expect: Unchanged or a touch higher. Raising the band ceiling alone would have dropped it about 1.3%, which is what the min term's output ceiling moving in step prevents
- [ ] `RC7` (qa.md:2345) step: **Regression, and the most important one.** A weapon of **Carnage** | say: - | expect: Completely unchanged. Carnage was deliberately not touched, in either this release or 0.77.0
- [ ] `RC9` (qa.md:2347) step: **Regression.** A weapon of **Ripping** | say: - | expect: Unchanged, 4/12/20
- [ ] `RC13` (qa.md:2351) step: Compare the four against each other on similarly priced dear weapons | say: - | expect: They should feel about equal. After the bestiary they land within 0.11 of each other, which has never been true of this family: cold's bigger number exists because only 81% of cold damage lands, against acid's 99%
- [ ] `GS1` (qa.md:2365) step: Find a weapon of **Hunting** worth about 10,000 and read its tooltip | say: - | expect: Promises up to **30**, not 15
- [ ] `GS2` (qa.md:2366) step: **The row that proves the gate still works.** Hit a bear or a wolf with it, then hit a wererat or a thief with the same weapon | say: - | expect: The animal takes a large extra hit; the wererat and the thief take **none**. If both take it, the category check broke; if neither does, the bonus is not firing at all
- [ ] `GS3` (qa.md:2367) step: **The row that proves the band was rewired, not just the ceiling.** Find a **cheap** weapon of Hunting, a few hundred gold | say: - | expect: Still a small bonus, roughly 5 to 7. If a cheap weapon now hits for 20 the `min` scale's input range did not move with the band
- [ ] `GS6` (qa.md:2370) step: The same Goblin Slaying weapon anywhere outside the Wilderness and Barcelona | say: - | expect: Nothing. It is a swap weapon by design, and that is why its number is the biggest of the three -- *Any map outside the Wilderness and Barcelona*
- [ ] `GS7` (qa.md:2371) step: **Resistance check.** Use any of the three against an enemy with high fire or cold resistance | say: - | expect: The bonus still lands in full. All three deal acid, which only 37 races resist
- [ ] `EL7` (qa.md:2379) step: **Regression.** 0.75.0's three chance-gated suffixes, Demonic Bile, Lightning and Firestorms | say: - | expect: Unchanged from 0.75.0, still landing around 12 a hit
- [ ] `BW3` (qa.md:2382) step: Read the bow's requirement with a low Ranged skill | say: - | expect: Needs **Ranged 125** and cannot be equipped yet. Finding it before you qualify is intended; growing into it is the point of moving it earlier
- [ ] `EL1` (qa.md:2400) step: Find or buy a ring of **Killing Frost** | say: - | expect: +20% Cold Damage, matching Fiery Death's fire. 5 Unique, so shop restocks beat chests
- [ ] `EL2` (qa.md:2401) step: A ring of **Thunderstroke** | say: - | expect: +20% Electrical Damage
- [ ] `EL3` (qa.md:2402) step: **Regression.** A ring of Fiery Death | say: - | expect: Still +20% fire, unchanged
- [ ] `EL5` (qa.md:2404) step: Buy the **Gauntlets of Hoarfrost** and wear them | say: - | expect: +25% Cold Damage **and +5 Cold Damage Threshold** on the sheet
- [ ] `EL6` (qa.md:2405) step: **The row that could come back wrong.** Check the threshold is really applied, not just printed | say: - | expect: No item in the game has ever granted a Cold or Electrical damage threshold. If the number does not move, these two need the threshold removing and only the 25% keeping -- *If the threshold does not move, report it: the release says drop it.*
- [ ] `EL7` (qa.md:2406) step: The **Gauntlets of the Tempest** | say: - | expect: +25% Electrical and +5 Electrical Threshold
- [ ] `EL8` (qa.md:2407) step: **Regression.** Gauntlets of Hellfire | say: - | expect: +25% fire and +5 fire threshold, unchanged, and still first on his list
- [ ] `EL9` (qa.md:2408) step: Look at all six icons together | say: - | expect: Three rings and three gauntlets, each readable as fire, ice or lightning at inventory size. The rings keep their jewel; the gauntlets keep their studs
- [ ] `EL10` (qa.md:2409) step: **Regression.** The six Carnage necklaces from 0.75.1 | say: - | expect: Unchanged, 5-15% each. Nothing in this release touched them
- [ ] `MB9` (qa.md:2427) step: Wear the boots and read the sheet | say: - | expect: Carry weight **+60**, not +20. The tooltip still says 20; that is deliberate, the perk's own text supplies the other 40
- [ ] `MB10` (qa.md:2428) step: **The row that catches the worst failure.** Take the boots off, read the sheet, put them on, read it again | say: - | expect: Off: the bonus is gone **entirely**, including the base 20. On: +60 again and **not +120**. A growing number means the modifier is stacking and the release should be pulled -- *A growing carry weight means stacking: pull the release.*
- [ ] `MB11` (qa.md:2429) step: Walk around with them on and off | say: - | expect: Slightly faster with them on. 5% is small; the sheet is the better check if the game shows it
- [ ] `AT1` (qa.md:2445) step: Find or buy an expensive Belt of Titan Strength or Titan Endurance | say: - | expect: **+3**, where vanilla always said +2. 9000 gold or more
- [ ] `AT2` (qa.md:2446) step: A cheap one | say: - | expect: Still **+2**. Today's value is the floor, so nothing in this release can be worse than vanilla
- [ ] `AT3` (qa.md:2447) step: **The row the rule rests on.** A mid-priced one, around 4000 to 6000 | say: - | expect: +2 or +3. If the game shows a fraction such as **+2.2**, say so: the engine interpolates linearly and whether it floors is the open question behind this whole release -- *Report any fractional value such as +2.2.*
- [ ] `AT4` (qa.md:2448) step: Equip it and read the character sheet, not the tooltip | say: - | expect: The attribute really moves by the number the tooltip claims, and drops back when the item comes off
- [ ] `AT5` (qa.md:2449) step: A Shield of the Charismatic Totem, expensive | say: - | expect: +3 Charisma. All three shield sizes were changed, so check whichever you find
- [ ] `AT6` (qa.md:2450) step: A Necklace of Necromancy | say: - | expect: Up to **+25** Summoning on a dear one, where vanilla always said 10. It reaches its ceiling by about 3500 gold
- [ ] `AT7` (qa.md:2451) step: Armour of Giant Strength, a Gauntlet of Heroic Strength, a Helm of Focused Logic | say: - | expect: Up to +2 each, +1 at the bottom. These were flat +1
- [ ] `AT8` (qa.md:2452) step: A Cloak of Charisma | say: - | expect: +2 rising to +3 by about 3500 gold
- [ ] `AT9` (qa.md:2453) step: **Regression.** Anything with `Mastery`, `Haste`, `Speed` or `Lethargy` | say: - | expect: Unchanged and still flat. Rates and multipliers were deliberately left out
- [ ] `AT10` (qa.md:2454) step: **Regression.** The six Carnage necklaces and the three aura amulets | say: - | expect: Unchanged from 0.75.1 and 0.75.2
- [ ] `AU2` (qa.md:2469) step: Read each tooltip | say: - | expect: *"Inflicts 2-7 points of cold / acid / fire damage to any enemy within melee range of the character."* Vanilla said 1-3
- [ ] `AU3` (qa.md:2470) step: **The row that has never been run, in vanilla or here.** Wear one, stand next to something hostile and do nothing | say: - | expect: It takes damage about every two seconds without you attacking. **If nothing happens, the aura is dead in vanilla too** and that is a separate bug worth a report of its own -- *If nothing ticks, the aura is dead in vanilla too: separate report.*
- [ ] `AU4` (qa.md:2471) [eyes + save] step: Watch the combat log while it ticks | say: - | expect: 2 to 7 of the right damage type, and the figure respects the target's resistance to it
- [ ] `AU5` (qa.md:2472) step: Stand further away | say: - | expect: It stops. The radius is 110 and was not changed
- [ ] `AU6` (qa.md:2473) step: **Regression.** A suit of armour of Deepest Winter, if you have one | say: - | expect: Unchanged, 1-2 to 2-7 every six seconds in radius 80. It was the reference for this release, not a target of it -- *0.79.0 lowered its value ceiling to 9000; the 2-7 range is unchanged.*
- [ ] `AU7` (qa.md:2474) step: **Regression.** `Evasion` and `Luck`, the other two UNIQUE additions | say: - | expect: Unchanged. Only the three aura files were edited
- [ ] `CN1` (qa.md:2484) step: **The row the report is about.** Find or buy an expensive necklace of any Carnage and read it | say: - | expect: 15%, where it used to say 10%. 4000 gold or more for Crushing, Piercing or Slashing; 3500 for Fire, Cold or Electrical
- [ ] `CN2` (qa.md:2485) step: A cheap one, early game | say: - | expect: It **exists**, which it could not before, and reads 5%. The band's floor dropped from 3700 to 400
- [ ] `CN3` (qa.md:2486) step: Wear one and check the damage it names | say: - | expect: The bonus matches the number in its own tooltip. Both are read from the same expression, so a mismatch means the modifier is not reading it
- [ ] `CN4` (qa.md:2487) step: Read the sentence itself | say: - | expect: Unchanged except the number, including the double space in Fire Carnage's *"enhanced  15%"*. If any of the six reads differently from vanilla, the prose edit went too far
- [ ] `CN5` (qa.md:2488) step: **Regression.** The necklace's price in a merchant window | say: - | expect: Still 3700 or 4000. The addition's `Value` was deliberately not touched, only its band
- [ ] `CN7` (qa.md:2490) step: **Regression.** 0.75.0's work, a weapon of Firestorms or Lightning and a Shield of the Frostwyrm | say: - | expect: Unchanged from 0.75.0
- [ ] `IB1` (qa.md:2504) step: **The row the report is about.** Find or buy an expensive weapon of Firestorms or of Lightning and read its tooltip | say: - | expect: The chance is well above the old flat 10% and 5%, up toward 50% on a dear weapon, and the damage range is wider: Lightning to 38, Firestorms to 44
- [ ] `IB3` (qa.md:2506) step: A weapon of Demonic Bile | say: - | expect: Chance up to 12% on a dear one, and the 40 to 105 damage untouched. It is still the lottery the text describes, now priced like one
- [ ] `IB4` (qa.md:2507) step: **Regression, the floor.** A cheap weapon of Firestorms, early game | say: - | expect: Still 10%. The chance scales from today's value, so nothing at the bottom of the curve moved
- [ ] `IB6` (qa.md:2509) step: A Shield of the Frostwyrm | say: - | expect: The tooltip now names three bonuses, and the One-Handed Melee one runs 5 to 20 with the shield's price exactly as the Firedrake's does
- [ ] `IB7` (qa.md:2510) step: Equip it and open the skill window | say: - | expect: One-Handed Melee is higher by the number the tooltip claims, and drops back when the shield comes off
- [ ] `IB8` (qa.md:2511) step: **Regression.** A Shield of the Firedrake | say: - | expect: Unchanged, all three bonuses as before. The Frostwyrm was cloned from it; it was not edited
- [ ] `IB9` (qa.md:2512) step: **Regression.** The Frostwyrm's cold resistance and cold damage | say: - | expect: Unchanged. Only the third modifier was added, and the two curves were not touched
- [ ] `WC1` (qa.md:2540) step: **The row that matters.** Get a newly generated wand of Revelation, Lockpicking, Lesser Healing, Greater Healing or Rigor Mortis, and some Wand Charges | say: Equip the wand, pick its spell out of **Wand Magic > Charged Spells**, cast it | expect: It casts and the effect lands. All five were uncastable in vanilla, gated behind `Display and Cast Requirements=CIsEqualTo(0,1)`
- [ ] `WC21` (qa.md:2545) step: **Charges drop.** Open chests over a long session | say: Watch for Wand Charges | expect: They appear at **weight 2** in `All Misc Items except Potions`, the same weight as a wand, so a stack of five turns up about as often as a wand does -- *Stacks are now 2, not 5 (0.83.4).*
- [ ] `WC19` (qa.md:2546) [eyes + save] step: **A crossbow cannot eat your charges.** Carry Wand Charges and bolts, equip a crossbow and fire it | say: Watch both stacks | expect: Bolts fall, charges do not. The charge sits in no slot at all, `Slot Used In=Character Slot Types/!None`, the shape eight vanilla pack stackables use
- [ ] `WC4` (qa.md:2547) [eyes + save] step: **An empty wand does nothing and says so.** Spend every charge, then cast again | say: Watch for floating text | expect: `The wand has no charges left`, no effect, nothing consumed, and **the wand stays in the pack**. It is useless, not destroyed: nothing in the engine can destroy it at the right moment -- *Overlaps WN3 (line 1517) except the wand-stays-in-pack half.*
- [ ] `WC5` (qa.md:2548) step: **Anyone can use it.** Repeat WC1 on a character with no magic skill at all | say: - | expect: Identical. The pin sets the spell's level, so a fighter casts it exactly as a mage does
- [ ] `WC6` (qa.md:2549) step: **Nobody gets them free. This row caught a real defect in play.** Hold no wand | say: Open the skill window and **read the number** on each of the five | expect: Each reads **0 or negative** and refuses to cast. The resting value is `parent - differential` against a parent pinned at 0. **If any reads 450**, a pre-made character file is still baking it: that number lives in `Preexisting Characters/*.Character.txt`, not in any `.Skill`
- [ ] `WC7` (qa.md:2550) step: **A buffed caster still gets nothing.** Max Divine Protective, take the perks, hold no wand | say: Try to cast | expect: Refused. The five hang off a group whose value nothing can move, so no branch bonus can reach them
- [ ] `WC8` (qa.md:2551) step: **One wand, one spell.** Collect wands from the organ and from chests | say: Read each name | expect: `Wand of <one spell>`, optionally with a non-wand bonus after it such as `, Evasion`. **A second spell, or the same one twice, means the additions are back in `Wand Additions`** and the generator is stacking them
- [ ] `WC10` (qa.md:2553) step: **The sign error.** Rigor Mortis, cast at an enemy | say: - | expect: It stands still about 5 seconds, then moves and attacks **slowly**. Vanilla stored `amount=75` on a percent modifier, which would have made it 75% faster
- [ ] `WC11` (qa.md:2554) step: **The friend filter.** Greater Healing, with an ally beside you and an enemy adjacent | say: - | expect: You and the ally heal 19-23. The enemy does not. The `CCheckCategoryAction{Player,Player Friend}` filter is lifted from the real `Healing.Skill`
- [ ] `WC12` (qa.md:2555) step: **Lesser Healing actually heals.** Take damage, cast it on yourself | say: Watch Hit Points | expect: Up by 10 to 13. It read 0 before, because the amount was fetched from the item rather than declared on the spell
- [ ] `WC13` (qa.md:2556) step: Lockpicking | say: Cast it, then try a lock previously refused as too complex | expect: It opens. +50 covers 188 of the 197 locks carrying a numeric `Lock Pick Adjustment`; the nine it misses sit at -300, the game's not-pickable marker
- [ ] `WC14` (qa.md:2557) step: Revelation | say: Cast it, then read the character sheet | expect: Find Traps/Secret Doors up by **60**, falling back after 30 seconds
- [ ] `WC16` (qa.md:2559) step: **Regression, and the one that would break something invisible.** Fight anything that casts Magical Shield at you | say: - | expect: Still cast. `ENEMY Magical Shield` is parented to `Fake Wand Spells/Cure Major Wounds`, which is why that file was left alone
- [ ] `WC18` (qa.md:2561) step: **The rename.** Look at the Lesser Healing wand and at Divine > Protective | say: - | expect: The item reads **Lesser Healing** and does not collide with the real `Healing` spell in that branch
- [ ] `CG1` (qa.md:2620) step: **The row that decides the feature.** Recruit Cervantes, then level up with him beside you | say: - | expect: He says *"I am writing all of this down. Including the parts where I improve."* If no line ever appears, `CXRPGAITriggerWhenLevelUp` does not fire and the timer fallback is needed
- [ ] `CG2` (qa.md:2621) [save] step: **The row that proves the grant, not just the line.** Level up a few times with him, then `python tools/savecheck.py grep Cervantes --save latest` | say: - | expect: His `Derived Character Attribute Permanent Modifiers` has grown by 9 HP and 8 AC per level
- [ ] `CG3` (qa.md:2622) step: **The row that stops the watcher installing twice.** Click a companion several times, dismiss and re-recruit, then level | say: - | expect: Exactly one line per companion per level, never two
- [ ] `CG4` (qa.md:2623) [save] step: A tier B companion: level up beside Joan of Arc or Grumdjum | say: - | expect: +5 HP and +3 AC, not +9 and +8
- [ ] `CG5` (qa.md:2624) step: Two companions at once | say: - | expect: Both speak, each in their own voice
- [ ] `CG6` (qa.md:2625) [eyes + save] step: **Regression.** Beatrice | say: - | expect: No line, no grant, ever. She is excluded on purpose
- [ ] `CG7` (qa.md:2626) step: **Reaches a save in progress.** On a save that already has a companion, click them once, then level | say: - | expect: The line appears. This is the point of installing from the companion overlay's tree rather than from a map -- *Since 0.84.0 the join cans arm growth, so this is moot on a new game.*
- [ ] `CS8` (qa.md:2776) [eyes + save] step: **Attributes window** | say: - | expect: `Fixt Cathedral Summit Done` does not appear. It is a scripting variable with `Display In Attributes Window=0`, like `Fixt Undead Warning Given`
- [ ] `TG4` (qa.md:2826) step: Sell one of each | say: - | expect: Sphere **100**, crystal **200**. The sphere now matches all four Stone Hearts and Lucius' Mneme; the crystal is double, as the rarer organ
- [ ] `TC2` (qa.md:2839) step: **The row that matters.** Look at it in your inventory | say: - | expect: **Green over the whole icon**, not green at the edges and violet in the middle. The whole-image recolour is the point of this release; a partial one would look exactly like a bug
- [ ] `TC7` (qa.md:2844) step: **Regression.** Check every other inventory icon you own | say: - | expect: Unchanged. An identity recolour reproduces all 259 of the game's icons byte for byte, both planes included
- [ ] `RT3` (qa.md:2855) step: Pick it up and find it in your inventory | say: - | expect: **Blue**, under **Miscellaneous**, not under Quest Items. The four Stone Hearts are the amber version of the same shape and stay amber
- [ ] `AT7` (qa.md:2920) step: Let one of them drop combat and provoke the same character again | say: - | expect: The line plays **once**. The transition is `Trigger=First Time`, which is what Brother Michel's uses
- [ ] `SN1` (qa.md:2932) step: Open a conversation with your spirit and reach its hub, *"do you have other questions for me, or can we resume our journey together?"* | say: - | expect: A new option, **"What is your name?"**, above *"I tire of your counsel"*
- [ ] `SN2` (qa.md:2933) step: Take it | say: - | expect: **With voiceover.** Elemental: *"I am Armati, a divine spirit, one of the amesha spentas of fertility of the earth."* Demonic: *"Moi? I am the patron saint of discontentment... know me as Saurva."* Beast: *"Far to the east I was called Raiju, the thunder beast..."*
- [ ] `SN3` (qa.md:2934) step: **The row that matters.** Click through the answer | say: - | expect: You are **back at the hub**, able to ask the next question. Not dropped out of the conversation, and not stuck with the controls locked
- [ ] `SN4` (qa.md:2935) step: **Beast spirit only.** On the hub, take **"What of good and evil?"** | say: - | expect: *"Such concepts of good and evil are unknown to animals... mortals that fail to achieve perfection in life, return as animals in their next life to help the balance."* With voiceover, then back to the hub
- [ ] `SN5` (qa.md:2936) step: On the other two spirits, count the hub's options | say: - | expect: **Six**, not seven. Only the Beast has the good-and-evil answer recorded
- [ ] `SN6` (qa.md:2937) step: **Regression.** Ask the three questions that were always there | say: - | expect: Unchanged, and each still returns you to the hub
- [ ] `SN7` (qa.md:2938) step: **Regression, inside a scene.** Trigger a spirit scene that locks your controls (a mana pickup, or a cave warning), ask the name there, then leave through *"Thank you, spirit. Let's continue on."* | say: - | expect: Your controls come back. The new answers exit through the hub's own goodbyes, which already end the sequence
- [ ] `DF9` (qa.md:2973) step: **Regression, any save with the Beast spirit.** Talk to it, work to its introduction (*"I am a spirit that has lived in your family for generations"*) and take *"I tire of your counsel. Begone."* | say: - | expect: *"Stay cautious and trust your senses."* Vanilla named a node the beast tree does not have, so the dismissal answered with nothing
- [ ] `DV1` (qa.md:2982) step: Ask him about the Daevas and hear the lecture out to its last part | say: - | expect: A new third option: *"You keep saying *so-called* Divine Ones. What are they?"*
- [ ] `DV2` (qa.md:2983) step: Take it | say: - | expect: 414 KB of him on the Ahura Spentas, the Cherubim and the Ombwiri, ending *"if you ask me, which you did"*. **With voiceover**
- [ ] `DV3` (qa.md:2984) step: From there, ask *"What is a Daeva?"* | say: - | expect: It loops back into the Daeva explanation, which runs on to its last part again. No dead end
- [ ] `DV4` (qa.md:2985) step: **The row that matters most.** Take *"I've heard enough"* from the Divine answer | say: - | expect: The scene ends and your controls come back. This conversation runs inside a non-interactive sequence, and every exit the new path can reach has to fire `end spirit nis`
- [ ] `DV5` (qa.md:2986) step: **Regression.** Count the options on his Divine answer | say: - | expect: **Two**, not three. Vanilla had two identical *"What is a Daeva?"* replies and the second led to a node that does not exist in his tree
- [ ] `HR35` (qa.md:3003) step: **Regression.** Any other map that was fine before | say: - | expect: Fine. The broken file was new in 0.60.5 and is referenced only by the horse -- *Implicit in the whole playtest.*
- [ ] `FN14` (qa.md:3031) [save] step: Take him as a companion and get into a fight | say: - | expect: The log names him Fernand Desoto on every line about him
- [ ] `UE7` (qa.md:3093) step: **Regression.** Pick up a spirit-mana charge for the first time on a fresh character | say: - | expect: The *mana* scene still plays normally. The new can is a copy of it and must not have disturbed it
- [ ] `CV6` (qa.md:3337) step: Travel with **Cortes** after the install and fight beside him | say: - | expect: *"Por Espana!"*, *"You are a fool to attack a conquistador of Espana!"*, *"For God and Espana!"* or *"By my father's sword, I will be victorious!"* About one per ten of his attacks -- *Needs Cortes in the party.*
- [ ] `CV7` (qa.md:3338) step: Let Cortes take hits in a fight | say: - | expect: *"I need assistance!"* or *"I need healing - I will perish soon!"*, about one damage event in twelve
- [ ] `CV8` (qa.md:3339) step: Fight a long stretch beside **Cervantes** | say: - | expect: *"Ah hah! Beast, you will not survive my flashing blade!"* -- **rare on purpose**, about one in sixteen of his attacks, because it is the only attack line he has -- *Needs Cervantes in the party.*
- [ ] `CV10` (qa.md:3341) step: Let an enemy wound Cervantes while he travels with you | say: - | expect: *"Ayudame! Help me squire!"* or a pained grunt, occasionally
- [ ] `WT2` (qa.md:3457) where: A **newly generated** `Revelation` wand (not one you already owned) | steps: Read its description | pass: It says **"The wielder of this wand receives 60 skill points..."** -- not "the target"
- [ ] `WT5` (qa.md:3460) where: **Was known-broken, fixed in 0.52.3 -- this row now means the opposite.** A newly generated Lightning, Fireball, Spikes, Slow, Poison Ring, Fire Circle or Swarm wand | steps: Read its description | pass: It reads **`at skill level 5`** (or 10, 15, 20, 25, 30 -- Lightning/Fireball /Spikes Minor 5, Fire Circle 10, Slow 15, Poison Ring 20, Lightning/Fireball Major 25, Swarm 30). **`(Could not evaluate expression)` is now a FAILURE**, as is a negative number. The wand pins your effective skill to that level while selected, so the number is what you cast at regardless of your own skill
- [ ] `WT6` (qa.md:3461) where: Fire a `Revelation` wand, then check your own character | steps: Look at Find Traps/Secret Doors | pass: **Your** skill went up by 60 for 30 seconds. This confirms the reworded text is the accurate one -- the mechanic was always the wielder
- [ ] `BV1` (qa.md:3494) where: **The pull-trigger row.** Any fight with goblins, thieves, English soldiers, trolls or Snakebreed | steps: Fight for a minute or two | pass: **Barks still appear.** Floating text over a creature's head. Fewer than before, but present -- if none appear at all in several fights, the splice is broken, not the number
- [ ] `BV3` (qa.md:3496) where: One enemy, alone | steps: Fight a single goblin or thief | pass: It still barks, and a solitary fight should feel **much closer to before** than a crowded one does -- the wounded hook was left alone precisely so this case did not go quiet
- [ ] `BV4` (qa.md:3497) where: Wound something and let it live | steps: Hit a creature, back off, hit it again | pass: **Wounded barks fire at exactly their old rate.** This hook was not changed. If these feel rarer than they used to, say so -- it would mean the swing cut is reading as an overall cut and the two hooks need looking at together
- [ ] `BV6` (qa.md:3499) where: Any **archer** can -- Mongol Goblin Archer, Soldier2 Bow, Sewer Theif3 Bow | steps: Fight one at range | pass: It still shoots. `CActionSelectSkill` in the padding is what selects the ranged attack, so an archer that has stopped using its bow would mean the padding was damaged
- [ ] `BV7` (qa.md:3500) where: **The judgement row.** After a few hours | steps: - | pass: Is the swing rate right now? If crowds are still loud, the attack hook comes down again. If crowds are good but the game overall feels too quiet, the wounded hook is the one to *raise* -- it is still at its original 1/6 and is the hook carrying the reactive lines
- [ ] `AM1` (qa.md:3523) where: Anywhere with chests or ammunition drops | steps: Collect ammunition over a normal play session | pass: Arrows and bolts drop as they always did. Most are plain
- [ ] `AM3` (qa.md:3525) [eyes + save] where: Same, for arrows | steps: - | pass: Enchanted **arrows** appear too, outside the Sewers. They were previously reachable from one map in two hundred
- [ ] `AM4` (qa.md:3526) where: Equip an enchanted bolt in a crossbow and shoot something | steps: - | pass: The enchantment does what it says -- extra damage, a better chance to hit, or elemental damage of the right type. These additions are vanilla's own and were always implemented; only the route to them was missing
- [ ] `AM5` (qa.md:3527) [eyes + save] where: **The control, and the one that matters most.** Play normally and pay attention to ammunition | steps: - | pass: **Ordinary arrows and bolts are still the common case** -- roughly ten of eleven. If most ammunition is suddenly magical, the weighting is wrong and should come down. This file is used by 38 maps, so a mistake here is felt everywhere
- [ ] `AM7` (qa.md:3529) where: Check nothing else in loot shifted | steps: Open ordinary chests across a couple of areas | pass: Weapons, armour, potions and scrolls are unchanged. Only the ammunition aggregate was touched
- [ ] `AM8` (qa.md:3530) where: **The judgement row.** After a few hours of play | steps: - | pass: Does roughly one ammunition drop in eleven being enchanted feel right? Too generous makes elemental ammunition unremarkable; too mean leaves these six enchantments as rare as they effectively were. The fix either way is one weighting
- [ ] `FI1` (qa.md:3580) where: Obtain **`Fire and Ice`** (kit, or a magic wand drop) | steps: Look at it in the inventory | pass: It is called *Fire and Ice*, is magical, shows the fire-circle wand icon, and its description reads **15%** fire and cold resistance -- the number is interpolated from the implementation, so if it shows a placeholder or a zero the expression is not resolving
- [ ] `FI6` (qa.md:3585) where: Obtain **`The Mage`** | steps: Look at it | pass: It is called *The Mage*, shows the lightning wand icon, and its description reads **4** skill points and **10%** resistances, both interpolated
- [ ] `FI10` (qa.md:3589) where: Deselect both wands | steps: - | pass: Every bonus goes away cleanly. These are `Modification is permanent=0`, so nothing should stick -- a bonus that persists after deselecting is a real bug and worth reporting at once
- [ ] `FI12` (qa.md:3591) where: **The control.** Collect ordinary wands from the magic pool | steps: - | pass: The other 16 wands still appear and still work. Adding two entries must not have disturbed the pool -- `Array Count` went 16 to 18
- [ ] `PK14` (qa.md:3661) [save] where: Kill a **second** member of a faction you have already angered | steps: - | pass: Nothing happens twice: no duplicate title, no error, no message. The grant checks for the perk before giving it
- [ ] `EB14` (qa.md:3936) where: **The exploit, which must be gone.** Equip `Rod Bone WITH Spirit`, note Thought and Tribal, then **drop it and pick it up** five times | steps: - | pass: Skills do **not** climb. As shipped this granted +2 to eight disciplines per pickup, without limit. If they still climb, the fix did not take
- [ ] `EB15` (qa.md:3937) where: Equip and unequip the spirited Sceptre | steps: - | pass: The +2 to each Thought and Tribal discipline appears **only while equipped**, and is fully removed on unequip
- [ ] `EB16` (qa.md:3938) where: **The set bonus.** Wear the Amulet alone, then the Ring alone, then both, noting Mana Capacity each time | steps: - | pass: +20, +10, and **+40** -- the pair is worth 10 more than the sum. Spell Resistance +5 comes from the amulet only
- [ ] `WD3` (qa.md:4030) [eyes + save] step: **Wands.** Watch for any wand at all dropping | say: - | expect: Wands now appear. In vanilla only `Wand Lightning Major` was placed anywhere, and the random pool was disconnected, so this is 16 enchantments appearing for the first time
- [ ] `WD4` (qa.md:4031) [eyes + save] step: Specifically: a **Wand of Swarm** | say: - | expect: `5 Unique`, summons insects via `Insect Plague`, and confers ranged-damage resistance while it still has charges. Weighting 5 of 255 in the wand pool, so rare -- do not expect it quickly
- [ ] `WD5` (qa.md:4032) step: Try a wand you find | say: - | expect: It casts, and spends a charge. The `CPlugInBehaviorWand` machinery was always complete; only the placement was missing
- [ ] `WD6` (qa.md:4033) step: **The balance row.** Judge whether loot now feels too generous | say: - | expect: Magic equipment is **9%** of one branch of one generator. If the game now rains magic items, that share is the dial. This is the row I would most expect to need adjusting
- [ ] `WD7` (qa.md:4034) step: Check whether magic equipment appears in **shops** as well as drops | say: - | expect: Whatever vanilla does. Merchant inventories were not touched, so if shops draw from the same generator they will stock it too -- worth knowing either way
- [ ] `WD8e` (qa.md:4040) step: Compare against **vanilla armour** drops at the same points | say: - | expect: They should feel consistent -- the thresholds are literally vanilla's own 7 / 16 / 999 from `All Armor`, so magic equipment and armour now step up together
- [ ] `WD9` (qa.md:4041) step: Look for an item that appears **unenchanted but named** as if magic | say: - | expect: None. All 40 enchantments were verified implemented before wiring, unlike the two wand shells
- [ ] `WD11` (qa.md:4043) step: **Potions and scrolls** | say: - | expect: **Unchanged.** Both branches were already connected and their weightings were not touched
- [ ] `WD12` (qa.md:4044) step: The eight **plain** base items | say: - | expect: All still present and still at weighting 17. Verified in the shipped bytes, but this is the row that proves it in play
- [ ] `WD14` (qa.md:4046) step: Boots, gauntlets and necklaces | say: - | expect: Their magic versions still only come from the one map each that references them. Unchanged by design -- if that inconsistency is annoying, it is one entry each to fix
- [ ] `WD15` (qa.md:4047) step: Sell a new magic item to a merchant | say: - | expect: It prices by its enchantment's own value. Nothing here set a price; all values are vanilla's
- [ ] `WD16` (qa.md:4048) step: **The regression row.** Confirm armour and weapon drops are untouched | say: - | expect: `All Armor and Shields` and `All Weapons` are separate branches of the master and were not edited
- [ ] `SM1` (qa.md:4104) step: **The row this exists for.** A Tribal caster with **Monster Summoning at 200+**. Cast it | say: - | expect: A **Rock Titan**, a Desert Beast or a Sand Spirit. No summon above tier 3 has ever appeared in this game
- [ ] `SM2` (qa.md:4105) step: The same caster at **150-199** | say: - | expect: Snake Women, an Ogre variant or a Wererat Boss -- tier 4
- [ ] `SM3` (qa.md:4106) step: At **100-149** | say: - | expect: Guard Dog 03 / Vodyanoi 03 / Wolf 03, exactly as before. **This tier's contents did not change**, it is only bounded above now. If it changed, the splice hit the wrong block
- [ ] `SM4` (qa.md:4107) step: At **under 50**, and then **50-99** | say: - | expect: The two lowest tiers, unchanged. These were not touched at all
- [ ] `SM5` (qa.md:4108) step: **The upkeep row.** Watch your mana while a tier-4 or tier-5 summon is alive | say: - | expect: It drains, at the same rate as a low-tier summon -- **3 mana** per tick. If a high summon is free to maintain, the cloned `CAddAIAction` did not come across and that is a real bug
- [ ] `SM6` (qa.md:4109) step: Let a tier-5 summon expire or die | say: - | expect: It vanishes cleanly like any other summon, and the drain stops. The clone carried the whole lifecycle, not just the creation
- [ ] `SM7` (qa.md:4110) step: **The multi row.** Cast with multi-summon available (high skill) | say: - | expect: Two creatures, and the second draw can now roll any of **9** options including the new six. Previously it drew from 3
- [ ] `SM8` (qa.md:4111) step: Cast single, then multi, then single again | say: - | expect: No interference. The two branches are separate structures in the same file and the edit touched each independently
- [ ] `SM9` (qa.md:4112) step: Judge whether a **Rock Titan** is too strong as a summon | say: - | expect: It is 170 HP against the previous ceiling of a Wolf 03. This is the one number worth arguing about -- the cans are vanilla's own, but nobody has ever fought alongside one. If it trivialises fights, say so
- [ ] `SM10` (qa.md:4113) [eyes + save] step: Check the summon's name in the combat log and on hover | say: - | expect: It will probably read **"Black Wolf"** -- all six races carry that display name in vanilla, copied from the wolf summon and never renamed. **Expected, not a new bug**, but worth confirming so it can be fixed deliberately rather than found by surprise -- *0.60.3 found the log prints User Assigned Name, not race Display Name, so the expected name may differ.*
- [ ] `SM11` (qa.md:4114) step: Try to maintain two summoning spells at once | say: - | expect: Still refused. `CDisableRecastingOfSpellForSpellsDuration` was untouched, and the skill description says you may not
- [ ] `SM12` (qa.md:4115) step: Cast `Raise Undead` and `Spiritual Knight` | say: - | expect: **Unchanged.** They use their own projectiles -- `Raise Undead Instant Hit Projectile` draws `Zombie 01`, `Spiritual Knight` draws the five `Knight Templar` cans. Only Monster Summoning's projectile was edited
- [ ] `SM13` (qa.md:4116) step: A **non-Tribal** character | say: - | expect: Nothing changes. The edit is inside one spell's projectile
- [ ] `SM14` (qa.md:4117) step: Watch for a summon appearing with no model or dropping through the floor | say: - | expect: None. All six cans resolve to real `Cache/Models/*.mdl16` files and `Rock Titan Blue` also has a `Models3D/.../Rock Titan Blue.MODEL.GR2`, so no art is missing. But these have never been spawned, so this is the row that proves it
- [ ] `TS2` (qa.md:4217) step: **The repair row.** Look at the Helm in your inventory | say: - | expect: It looks like a **helmet** -- helmet icon, and a helmet on the ground when dropped. In vanilla it would have shown a large shield. If it still looks like a shield, the art repair did not take
- [ ] `TS3` (qa.md:4218) step: Check where the Helm sorts in the inventory list | say: - | expect: With **armour**, not with shields. Its grouping moved from `Shield Large` to `Armor`
- [ ] `TS6` (qa.md:4221) step: Drop both on the ground and look at them | say: - | expect: A helmet and a shield, two different models. Both previously used the same `LionShield_PU`
- [ ] `TS7` (qa.md:4222) step: **Equip the Helm and watch AC.** Note your Armor Class, put it on, note it again | say: - | expect: **+6** -- double the best plain helmet, and nothing enchanted beats it because `Helmets/Protection` grants +0 AC. As shipped the Helm gave **nothing at all**
- [ ] `TS7b` (qa.md:4223) step: Equip the Shield and watch AC and resistances | say: - | expect: **AC +8**, **Piercing +15, Slashing +12, Crushing +12**, attack speed **-0.03**. That beats `ShieldLarge` (+7, P15 S10 C10) on AC at **half its encumbrance** and with a lighter speed penalty -- the set's identity is protection at medium weight
- [ ] `TS7d` (qa.md:4225) step: Take one piece back off | say: - | expect: The set bonus **goes away** and AC drops by 4 more than the piece itself. If it sticks, the counter is not decrementing and that is a real bug
- [ ] `TS15` (qa.md:4227) step: **Equip the Shield and check your one-handed skill** | say: - | expect: **+5 OneHandedMelee**. Below the +8 that enchantments give, so it should feel like a competent shield rather than a weapon upgrade
- [ ] `TS16` (qa.md:4228) step: **Equip the Helm and check Luck** | say: - | expect: **+1 Luck**. Watch what moves with it -- `Fortune`, `CriticalChance` and the Cold, Fire and Electrical resistances all read Luck, so a single point touches several numbers. **No other item in the game grants a flat attribute**, so if this feels disproportionate, say so: it is the one number here with no vanilla precedent to anchor it
- [ ] `TS17` (qa.md:4229) step: Take the Helm off and confirm Luck returns | say: - | expect: Back to its old value, and the derived numbers that read Luck follow it down. An attribute bonus that sticks after unequipping is a real bug
- [ ] `TS14` (qa.md:4230) step: **The calibration row.** Compare the set against a `ShieldLarge` plus the best helmet you can find | say: - | expect: The set should be **clearly better**, or it is not worth two slots and a unique find. If it still feels outclassed, the numbers are the dial and this is the row that says so
- [ ] `TS11` (qa.md:4232) [eyes + save] step: **The latent-bug row.** Confirm the Helm registers as a helmet | say: - | expect: It now sets `Wearing a Helmet`, which **three shipped files read**, including `Resurrect player.can`. As shipped it did not, so a Templar helm was not a helmet as far as the game was concerned
- [ ] `TS12` (qa.md:4233) step: **The blast-radius row.** Make a character with **neither** piece and check AC against a vanilla install | say: - | expect: **Identical.** The set bonus lives in `(AC) Armor Class`, a core attribute every character uses, so the conditional must return 0 for everyone else. If base AC moved at all, back this out
- [ ] `TS13` (qa.md:4234) step: Check an **enemy's** behaviour in combat after the AC change | say: - | expect: Unchanged. Enemies cannot equip items so the counter stays 0, but `(AC) Armor Class` is in every creature's attribute map and this is the row that proves the edit is inert for them
- [ ] `CT2` (qa.md:4313) step: Wound the same enemy repeatedly | say: - | expect: **One patch only.** If it scatters caltrops every time it is hit, the `CSeriesAction` one-shot is not holding -- the same failure `PO2` watches for, now backed by decompilation showing the index is per-instance, so a failure here would be a build error rather than a wrong assumption
- [ ] `CT3` (qa.md:4314) step: **The safety row.** Lure *other enemies* across a patch | say: - | expect: **They are unharmed.** Only `Triggered By Players` is set. If an enemy triggers it, the trigger flags are wrong
- [ ] `CT4` (qa.md:4315) step: Take a **companion** across a patch | say: - | expect: **Unharmed.** Companions and player friends are both 0. This matters more than CT3 -- a trap that kills Fernand would be a serious fault
- [ ] `CT5` (qa.md:4316) step: Walk around a patch rather than through it | say: - | expect: **Nothing happens.** It is avoidable, and that is the design -- if patches land where you cannot avoid them, say where
- [ ] `CT6` (qa.md:4317) step: Kill the layer, then walk into its patch | say: - | expect: The patch **still works**. It is an independent entity, not tied to its creator's life
- [ ] `CT7` (qa.md:4318) step: Leave a patch untriggered and fight on for a while | say: - | expect: It stays until walked on. It only removes itself after firing, so an unused patch persists for the fight
- [ ] `CT8` (qa.md:4319) step: Leave the map with patches still on the ground, then come back | say: - | expect: Whatever the engine does with the save snapshot. Not a designed behaviour, just worth knowing -- report what you see rather than judging it
- [ ] `CT10` (qa.md:4321) step: Compare the damage against a real map trap in the Crypt or Alamut | say: - | expect: The caltrops should hurt **noticeably less** -- about half -- and scale with your mojo the same way
- [ ] `CT11` (qa.md:4322) step: Try **Find Traps** near a patch | say: - | expect: **Nothing to find.** These are visible by design and carry no `CAISecretReveal`. If that reads as a missed opportunity rather than a kindness, say so -- the machinery exists and could be added
- [ ] `CT12` (qa.md:4323) step: Try to **disarm** a patch | say: - | expect: **Not offered.** Same reason. The map traps' disarm specifier was deliberately not copied
- [ ] `CT13` (qa.md:4324) step: **The regression row.** Listen to the thieves while fighting them | say: - | expect: Barks intact on all 36 thief cans. The assassins never had any, which is why 12 of the 48 are silent and that is not a fault -- *0.97.0 added Montserrat assassins and Assassin Masters as layers.*
- [ ] `CT14` (qa.md:4325) step: Watch an assassin's attacks after it lays a patch | say: - | expect: **Unchanged.** The hurt slot was empty on all 48 and nothing else in any can was touched
- [ ] `EH3` (qa.md:4488) step: **The safety row.** Cast your own **Healing** on yourself with enemies nearby | say: - | expect: It heals **you and your friends only**, exactly as before. The vanilla `Healing.Skill` was not touched and is still gated to `Player,Player Friend`. If your heal is now topping up enemies, stop and report immediately
- [ ] `EH4` (qa.md:4489) step: Open your skill tree and look under Magic Divine / Defensive | say: - | expect: **No `ENEMY Healing` anywhere**, not castable, not listed, no icon. It is reparented under Fake Wand Spells with `Image=!None` and an always-false display requirement
- [ ] `DN18` (qa.md:4920) step: Check Sir Roger, Esteban and Sir Jorge all still fight as they did | say: - | expect: Each got a clone of the tier race they were using, presets carried verbatim; only the name differs -- *Expected names here came from race names, but 0.60.3 found the log prints the can's User Assigned Name (a hat goblin logs Goblin Striker). A different name is not a failure on its own; check it against the can.*
- [ ] `GB28` (qa.md:5062) step: Fight a bow thief, a bow soldier and a Snakebreed Venom | say: - | expect: They should shoot as they always did. **21 archer cans shipped since 0.27.0 with a bark filler selecting `Skills/Fighting/OneHandedMelee` -- a skill not present on their race at all.** Vanilla uses that action in that slot to choose the next attack (`Priest Super` casts its shield, then picks Fire Orb or Spike), so it was never inert. Each is now repointed at its own race's primary. `Soldier4 Bow Super` has Ranged 97 and was told to select melee three attacks in four
- [ ] `GB29` (qa.md:5063) step: Specifically: did bow units get *better*? | say: - | expect: If archers were visibly fumbling before and are not now, that is GB28 landing, and it means the defect was live rather than silently ignored. Worth knowing either way
- [ ] `BK7` (qa.md:5289) [save] step: Check the combat log | say: - | expect: Barks are **not** in it. `Include In Log=0`
- [ ] `SN2` (qa.md:5335) [eyes + save] step: Fight base and Tough bow thieves | say: - | expect: Unchanged. Only the Super pair carries it
- [ ] `SN3` (qa.md:5336) [eyes + save] step: Fight a `Thug3 Bow` or `Thug4 Bow` anywhere | say: - | expect: Unchanged. Thugs do not share the new races
- [ ] `SU2` (qa.md:5434) step: Load any save and check the character screen | say: - | expect: Normal. Nothing about this touched the player
- [ ] `AF6` (qa.md:5579) step: Every one-shot trigger from earlier releases -- the gate parley at the Grove, the Montaillou gate strip, the four Misc Crypt hovers, the two cave hovers, the two Crossroads Siege hovers, the Plains rogue strip | say: - | expect: Unchanged. They still fire exactly once -- *Spans the Grove, Montaillou, the Crypt, the caves, Crossroads Siege and the Plains.*
- [ ] `ES39e` (qa.md:5777) step: The same with Perception **7 or higher** | say: - | expect: The same line, then *"<You notice a small reddish hue in her cheeks.>"*, and **Grace's Regard** appears. The reply is offered **once**, not twice -- *added after the 1.0 classification*
- [ ] `BA26f` (qa.md:5862) [save] step: Keep hitting the same child, or attack a second one after the first | say: - | expect: No duplicate grant. Each hook is `COnlyOnce` and the grant checks the perk first
- [ ] `BA22a` (qa.md:5865) [save] step: Let your own character be killed by anything, at any point in the game | say: - | expect: **No title is granted by dying.** The first pass armed the player's own death by mistake; the hook belongs on the citizen, not on whoever the balloon was talking to
- [ ] `BK2` (qa.md:6043) where: Equip it | steps: Read the character sheet | pass: **+1 AC, +4 Unarmed, +2 Critical Chance.** No damage resistances at all -- that absence is deliberate, not a missing modifier
- [ ] `BK4` (qa.md:6045) where: With it equipped, look at your character | steps: Compare against a Small Shield | pass: A **small round buckler**, visibly not the small shield's kite. Its mesh is 30% smaller than the small shield's. If it looks like a kite shield the `Buckler` mesh name did not resolve; if your arm is **empty**, it resolved to nothing, which is what a missing composite registry name does
- [ ] `BK5` (qa.md:6046) where: A magic buckler, **Better** grade | steps: Equip it, and look at the inventory icon too | pass: A **steel** buckler, in both places -- `BucklerBetter`, authored for this release because the game shipped two skins for three grades. If it shows the copper base in either place, the new art did not reach the build
- [ ] `BK5b` (qa.md:6047) where: A magic buckler, **Special** grade | steps: Equip it | pass: The **gilded** buckler (`BucklerSpecial`). All three tiers should now read as a material ladder: copper, steel, gold
- [ ] `BK8` (qa.md:6050) where: **Judgement, not pass/fail.** Play an unarmed character with and without it | steps: Compare how fists feel | pass: It should be a clear upgrade over an empty hand and still not tempt an armed build. If an armed character wants one, +2 crit is too much and should come down -- *Judgement row.*
- [ ] `BD1` (qa.md:6059) where: Obtain **Bracers of Defense** -- magic bracers from a drop, a chest or a merchant | steps: Look at them in the inventory | pass: Their **own** icon, not the plain bracer picture every other pair wears. A blank square means the path did not resolve
- [ ] `BD2` (qa.md:6060) where: Hold them beside any **other** magic bracers -- of Archery, of Fire Resistance | steps: Compare | pass: Only the Defense pair changed. The others still wear the plain bracer icon, correctly: no art was ever drawn for them
- [ ] `BD3` (qa.md:6061) where: **The regression.** Equip them | steps: - | pass: Unchanged. This release touches one `Inventory Window` field and nothing else -- no stat, no pool, no drop
- [ ] `OA2` (qa.md:6076) where: **Amulet of Dour Tidings** | steps: Look at it in the inventory | pass: Its own icon, not the green opal it shared with eight other amulets. A blank square means the `Images for RED file/` path did not resolve
- [ ] `OA3` (qa.md:6077) where: **Gauntlets of La Mancha** | steps: Compare against an ordinary pair of Gauntlets | pass: ~~A different, spiked icon.~~ **Replaced in 0.92.0 with art painted for it**: the same leather, gilded accents, and a small windmill on the back of each hand. If they look like the Gauntlets of Hellfire without the fire, the 0.90.0 icon is still in the build and the revert did not reach it; if they look like the plain pair, the painted icon did not
- [ ] `OA5` (qa.md:6079) where: A **Wielder Rod of Spirits**, either version | steps: **Drop it on the ground** | pass: Same, and distinct from the Rod of Bone's. Compare against `Scepter of the INQ Chambers`, which already had its own sprite
- [ ] `OA6` (qa.md:6080) where: **The regression.** Any of the five | steps: Use it as you would have before | pass: Unchanged. These edits touch art fields only -- no stat, script, drop or requirement moved. If a rod stopped casting or the amulet stopped granting its bonus, something went wrong that this release had no business touching
- [ ] `TS11d` (qa.md:6106) [eyes + save] where: Complete *Search for the Five Ways Crystals* as any faction | steps: - | pass: Your promotion fires exactly as in vanilla. **No shield appears there any more** -- that grant was removed, and the two maps it lived in are back to their previous state -- *Fires at the fifth crystal.*
- [ ] `TS12` (qa.md:6107) where: **Judgement, not pass/fail.** Equip the Aegis and let something hit you in melee | steps: Watch its health | pass: It should take a visible share back -- 15% -- without the fight becoming trivial. **This number is calibrated against `Dragon Scales` (10%, permanent) and `Backlash` (20-35%, temporary) and has never been measured in play.** If attackers melt, it is too high; if nothing is observable, the attribute may not be read for permanent item modifiers at all -- *Judgement row.*
- [ ] `OB1` (qa.md:6186) **NEW** where: `beforefloor2`, the Plateau | steps: Swear (either route), then strike the Bonecaller | pass: *"The truce is over. The dead turn towards you."*, as before | new: True -- *added after the 1.0 classification*
- [ ] `OB2` (qa.md:6187) **NEW** where: Same | steps: Kill it | pass: *"The Bonecaller falls, and the oath falls with it..."*, then *"The knights' line stands..."* one step higher than before, and the journal's *Doomed Line* matches | new: True -- *added after the 1.0 classification*
- [ ] `OB3` (qa.md:6188) **NEW** where: Same, just after OB2 | steps: Watch the dead | pass: They attack you and the knights. **The open question:** do they also fight each other? Note which. Dead that spawn later attack you and the knights only | new: True -- *added after the 1.0 classification*
- [ ] `OB4` (qa.md:6189) **NEW** where: Same, bound captains first (the master route) | steps: Kill the Bonecaller | pass: The bound captains turn on you too | new: True -- *added after the 1.0 classification*
- [ ] `OB5` (qa.md:6190) **NEW** where: After OB2 | steps: Kill Jehanne and every knight | pass: **No** *"The line breaks..."* line, no 4,000 or 2,000 XP | new: True -- *added after the 1.0 classification*
- [ ] `OB6` (qa.md:6191) **NEW** where: After OB2 | steps: Finish the game | pass: **No** crypt slide | new: True -- *added after the 1.0 classification*
- [ ] `OB7` (qa.md:6192) **NEW** where: After OB2 | steps: Take the Lance in the Burial Chamber | pass: No herald, no debt (as before, the Bonecaller is dead) | new: True -- *added after the 1.0 classification*
- [ ] `OB8` (qa.md:6193) **NEW** where: After OB2 | steps: Walk into the Ante or Burial Chamber | pass: The dead there fight you: the oath is gone | new: True -- *added after the 1.0 classification*
- [ ] `OB9` (qa.md:6194) **NEW** where: After OB2, at Retreat of Souls | steps: Talk to a garrison knight | pass: The join replies show again. Picking one gives *"You knelt to that thing, and then you cut it down..."*, and the journal advances as joining always did | new: True -- *added after the 1.0 classification*
- [ ] `OB10` (qa.md:6195) **NEW** where: Same, a Templar | steps: Look for *"I bring the order's word..."* | pass: **Not offered.** They do not trust you with it | new: True -- *added after the 1.0 classification*
- [ ] `OB11` (qa.md:6196) **NEW** where: **Regression.** Sworn, the knights kill the Bonecaller without you striking it | steps: Watch | pass: No oath-broken line. You stay sworn | new: True -- *added after the 1.0 classification*
- [ ] `OB12` (qa.md:6197) **NEW** where: **Regression.** Never sworn | steps: Kill the Bonecaller | pass: As before: its ground is claimed, +1 tide, no oath-broken line | new: True -- *added after the 1.0 classification*
- [ ] `OB13` (qa.md:6198) **NEW** where: **Regression.** A normal character at Retreat of Souls | steps: Talk to a garrison knight | pass: Node 40, *"Excellent. We can use more swords."*, as before | new: True -- *added after the 1.0 classification*
- [ ] `TI1` (qa.md:6211) **NEW** where: Misc Crypt 1 | steps: Bar the rear door | pass: The door's own line, then *"The knights' line stands forward of where it was."* (or where it was, if something else had pulled it down). The journal gains **The Doomed Line** under the crypt's quest | new: True -- *added after the 1.0 classification*
- [ ] `TI2` (qa.md:6212) **NEW** where: Misc Crypt 3 or 4 | steps: Open the protecting walls, or the three crypts | pass: The room's line, then the standing for the new tide. The journal entry changes to match | new: True -- *added after the 1.0 classification*
- [ ] `TI3` (qa.md:6213) **NEW** where: Any save | steps: Ask the Garrison Camp commander *"How does the line stand today?"* | pass: His answer agrees with the journal: forward, where it was, or giving ground | new: True -- *added after the 1.0 classification*
- [ ] `TI4` (qa.md:6214) **NEW** where: The Plateau | steps: Swear to the Bonecaller | pass: *"The knights' line is giving ground."* after the oath, and the journal says so | new: True -- *added after the 1.0 classification*
- [ ] `TI5` (qa.md:6215) **NEW** where: The Plateau, a Templar | steps: Give the order's word at the door | pass: The line holds, then the forward standing | new: True -- *added after the 1.0 classification*
- [ ] `TI6` (qa.md:6216) **NEW** where: The Plateau, a captain cleared | steps: Clear a captain's ground for the knights | pass: *"...This ground is held."*, then the standing | new: True -- *added after the 1.0 classification*
- [ ] `TI7` (qa.md:6217) **NEW** where: **The recovery.** A save that has not entered the Plateau | steps: Open a corridor or two so the line slips, then shut the other two (bar and bolt) and walk back onto the Plateau | pass: The slip first, as before. On returning at +1: *"Knights come back down the galleries behind the line..."*, the dead that came up behind it fall, three knight groups appear behind the line, and no *"Knights come up from the rear of the keep"* line alongside | new: True -- *added after the 1.0 classification*
- [ ] `TI8` (qa.md:6218) **NEW** where: Same, after TI7 | steps: Walk off the Plateau and back on | pass: Nothing more: the recovery and the hold each fire once | new: True -- *added after the 1.0 classification*
- [ ] `TI9` (qa.md:6219) **NEW** where: **Regression.** A save that has not entered the Plateau | steps: Shut both corridors first, then walk onto the Plateau | pass: The hold, as before, and no recovery line | new: True -- *added after the 1.0 classification*
- [ ] `TI10` (qa.md:6220) **NEW** where: Sworn, then pushed back up to +1 (destroy both captains) | steps: Walk back onto the Plateau | pass: **No** recovery: the dead behind the line are the Bonecaller's, on your side | new: True -- *added after the 1.0 classification*
- [ ] `TI11` (qa.md:6221) **NEW** where: Free the knights through the Efreeti | steps: Open the journal | pass: **The Doomed Line** is finished, and any later lever leaves it finished (no new standing line) | new: True -- *added after the 1.0 classification*
- [ ] `TI12` (qa.md:6222) **NEW** where: Break the line (0.99.64, master or instrument) | steps: Open the journal | pass: **The Doomed Line** is finished | new: True -- *added after the 1.0 classification*
- [ ] `TI13` (qa.md:6223) **NEW** where: A save that never touched the tide | steps: Free the knights | pass: No *Doomed Line* entry appears at all | new: True -- *added after the 1.0 classification*
- [ ] `HO1` (qa.md:6233) **NEW** where: `beforefloor2`, a Necromancer Wielder | steps: Take the herald's truce, then *"I raise the dead too..."* and *"Then follow me."* | pass: The Bonecaller's line names the Sergeant in the north and the Bonewright past the pillars, and the combat text says both must answer to you | new: True -- *added after the 1.0 classification*
- [ ] `HO2` (qa.md:6234) **NEW** where: Same, after HO1 | steps: Click the Revenant Sergeant | pass: Its challenge opens, not one of the dead's lines. Charisma 9 or Speech 100 replies show only if you have them | new: True -- *added after the 1.0 classification*
- [ ] `HO3` (qa.md:6235) **NEW** where: Same | steps: Talk it down (if you can), then *"Hold your section..."* | pass: It goes back to fighting the knights; clicking it again gives *"The section holds. Point, and we go."* | new: True -- *added after the 1.0 classification*
- [ ] `HO5` (qa.md:6237) **NEW** where: Same, during HO4 | steps: Bring it down to about a quarter of its health | pass: It stops, your companions stop, and the kneel conversation opens on its own | new: True -- *added after the 1.0 classification*
- [ ] `HO6` (qa.md:6238) **NEW** where: Same, at HO5 | steps: If you find a way to leave the conversation without choosing, take it, then click the Sergeant | pass: The kneel choice opens again | new: True -- *added after the 1.0 classification*
- [ ] `HO7` (qa.md:6239) **NEW** where: Same, at HO5 | steps: *"No. You end here."* | pass: It stands and fights; killing it pays its XP like any kill | new: True -- *added after the 1.0 classification*
- [ ] `HO8` (qa.md:6240) **NEW** where: Same | steps: Click the Bonewright; with Tribal 80, *"Reach into the ground..."*; without it, fight it to its knees | pass: The same as HO2 to HO5. Destroying it drops its risen, as before | new: True -- *added after the 1.0 classification*
- [ ] `HO9` (qa.md:6241) **NEW** where: Same, both captains dealt with | steps: Watch the combat text | pass: *"Both captains answer to you now..."* prints once | new: True -- *added after the 1.0 classification*
- [ ] `HO10` (qa.md:6242) **NEW** where: Same, after HO9 | steps: Kill Jehanne (her *"Then we draw."*) and every knight left on the Plateau | pass: *"The line breaks..."* prints, with the bound, mixed or by-force wording to match what you did, and 4,000 XP | new: True -- *added after the 1.0 classification*
- [ ] `HO11` (qa.md:6243) **NEW** where: Same as HO10, with a captain still undealt with | steps: Kill Jehanne and every knight, then deal with the last captain | pass: The line breaks when the captain is done, not before | new: True -- *added after the 1.0 classification*
- [ ] `HO12` (qa.md:6244) **NEW** where: `beforefloor2`, not a Necromancer | steps: Swear through the offer (*"Keep your orders..."* or the bargain), then click the Sergeant | pass: *"You are the Bonecaller's, not ours..."* in a balloon, and no challenge | new: True -- *added after the 1.0 classification*
- [ ] `HO13` (qa.md:6245) **NEW** where: Same as HO12 | steps: Kill Jehanne and every knight | pass: *"The line breaks... The Bonecaller owes you nothing."* and 2,000 XP. Taking the Lance still brings the herald for the debt | new: True -- *added after the 1.0 classification*
- [ ] `HO14` (qa.md:6246) **NEW** where: Finish the game after HO10 or HO13 | steps: Watch the end slides | pass: One crypt slide after the Templar slides, with the Bonecaller standing on the stage: master, by force or instrument, matching your route | new: True -- *added after the 1.0 classification*
- [ ] `HO15` (qa.md:6247) **NEW** where: **Regression.** `beforefloor2`, the herald's truce taken but not sworn | steps: Click a captain | pass: One of the dead's ordinary lines, as before | new: True -- *added after the 1.0 classification*
- [ ] `HO16` (qa.md:6248) **NEW** where: **Regression.** Sworn as the master, not dueling | steps: Strike one of the ordinary dead | pass: The truce breaks as before | new: True -- *added after the 1.0 classification*
- [ ] `TN1` (qa.md:6258) **NEW** where: `beforefloor2` with Fang and Fernand, the dead fighting around you when the herald comes | steps: *"I will hear him."*, then stand still for two minutes | pass: Both companions stop fighting within a few seconds and the truce holds: no *"You struck one of the dead..."* | new: True -- *added after the 1.0 classification*
- [ ] `TN2` (qa.md:6259) **NEW** where: Same | steps: Walk to Jehanne's pillars, where the knights fight the dead, and to the Bonewright (TA4, TA5) | pass: The truce still holds when you get there and your companions do not join the knights' fight | new: True -- *added after the 1.0 classification*
- [ ] `TN3` (qa.md:6260) **NEW** where: **Regression.** Same, after TN1 | steps: Strike one of the dead yourself | pass: The truce breaks as before, and your companions fight the dead again | new: True -- *added after the 1.0 classification*
- [ ] `TN4` (qa.md:6261) **NEW** where: **Regression.** Set Fang to *Only fight back* before the herald, then accept | steps: Let something hit Fang after the truce breaks | pass: Fang still holds fire until struck, then answers: the fix never touches the stance | new: True -- *added after the 1.0 classification*
- [ ] `TN5` (qa.md:6262) **NEW** where: **Watch.** Sworn to the Bonecaller with Jehanne beside you | steps: Swear | pass: She leaves the party as before (the oath). Her target is cleared too if she was still your companion when the truce began, so note whether she goes back to fighting the dead afterwards | new: True -- *added after the 1.0 classification*
- [ ] `TA1` (qa.md:6272) **NEW** where: `beforefloor2`, the herald's truce accepted | steps: Walk the middle corridor past Jehanne to the Bonewright and stand beside it for 20 seconds | pass: No fire damage in the log and it does not fight you. Hover: *Bonewright* | new: True -- *added after the 1.0 classification*
- [ ] `TA2` (qa.md:6273) **NEW** where: Same | steps: Stand beside an *Arctic Succubus* or an *Ethereal Succubus* | pass: No acid damage | new: True -- *added after the 1.0 classification*
- [ ] `TA3` (qa.md:6274) **NEW** where: **Regression.** Same, then strike one of the dead to break the truce | steps: Stand beside the Bonewright again | pass: It burns, as before the truce | new: True -- *added after the 1.0 classification*
- [ ] `TA4` (qa.md:6275) **NEW** where: **Watch.** Same as TA1 | steps: Walk up to Jehanne's pillars, where the knights fight the dead, and stay in the fight a while | pass: The truce holds and the dead there do not turn on you. The bot, teleported in, was hit by Zombies under the truce, and then the truce broke with no strike of its own, most likely a companion hitting back. If it happens, note who hit first and whether *"You struck one of the dead..."* printed | new: True -- *added after the 1.0 classification*
- [ ] `TA5` (qa.md:6276) **NEW** where: **Watch.** Same as TA1, companions in the party | steps: Arrive at the Bonewright | pass: The truce still holds when you get there. The bot, teleported into the Bonewright's pack, found the truce broken on arrival | new: True -- *added after the 1.0 classification*
- [ ] `CK1` (qa.md:6284) **NEW** where: `beforefloor2`, sworn to the Bonecaller | steps: Walk back to the arrival door, in through the west opening | pass: Controls lock, the door knight walks out into your path and says *"Stop there. They have stopped pretending with you..."*; nothing else moves while he does | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `CK3` (qa.md:6286) **NEW** where: After CK2 | steps: Walk back in | pass: *"I told you not to come back. To arms!"* over him, and the door's knights and Jehanne take up arms | new: True -- *added after the 1.0 classification*
- [ ] `CK5` (qa.md:6288) **NEW** where: `beforefloor2`, the herald's truce accepted, not sworn | steps: Walk back to the door | pass: He walks out to meet you and opens *"Stand there. I watched you come up through that gallery..."* (the truce's challenge, no longer only on a click) | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `CK6` (qa.md:6289) **NEW** where: Same as CK1 or CK5 | steps: Leave his conversation with **Escape** | pass: The scene ends and your controls return | new: True -- *added after the 1.0 classification*
- [ ] `CK7` (qa.md:6290) **NEW** where: **Negative.** `beforefloor2`, never met the herald | steps: Walk out of the door area and back | pass: Nothing stops you; the knights greet you as before | new: True -- *added after the 1.0 classification*
- [ ] `CK8` (qa.md:6291) **NEW** where: The Plateau, Jehanne | steps: Choose combat in her conversation | pass: Every knight on the Plateau turns on you, the entrance knights included; click one: you attack it, it does not talk | new: True -- *added after the 1.0 classification*
- [ ] `CK9` (qa.md:6292) **NEW** where: Same | steps: Attack and kill her without speaking to her | pass: The knights turn on you as in CK8, the entrance knights included | new: True -- *added after the 1.0 classification*
- [ ] `CK10` (qa.md:6293) **NEW** where: **Negative.** Jehanne in your party | steps: Let the undead kill her | pass: The knights do not turn on you | new: True -- *added after the 1.0 classification*
- [ ] `CK11` (qa.md:6294) **NEW** where: Sworn, a Misc Crypt not yet entered (1, 2 or 4) | steps: Go in | pass: *"The dead here know whose word you carry. They let you pass."* They do not attack; click one and it answers | new: True -- *added after the 1.0 classification*
- [ ] `CK12` (qa.md:6295) **NEW** where: After CK11 | steps: Strike one of them | pass: *"You struck one of the dead, and the dead here turn on you."* and they do | new: True -- *added after the 1.0 classification*
- [ ] `CK13` (qa.md:6296) **NEW** where: `beforefloor2`, any way off the door | steps: When the herald's offer opens, wait a full minute before answering | pass: The herald stays where it stopped until you answer; it does not walk off mid-offer | new: True -- *added after the 1.0 classification*
- [ ] `CK14` (qa.md:6297) **NEW** where: Under the truce or the oath | steps: Walk up to a Disemboweled Gangler, one spawned after install | pass: It does not burst on you | new: True -- *added after the 1.0 classification*
- [ ] `CK15` (qa.md:6298) **NEW** where: After CK14 | steps: Strike one of the dead, breaking the truce, then walk up to a Gangler | pass: It bursts as before | new: True -- *added after the 1.0 classification*
- [ ] `CK16` (qa.md:6299) **NEW** where: **Regression.** No truce, or outside the crypt | steps: Walk up to a Gangler | pass: It bursts, as it always did | new: True -- *added after the 1.0 classification*
- [ ] `CK17` (qa.md:6300) **NEW** where: `beforefloor2`, the Plateau's north corridor | steps: Walk the north arc | pass: The Revenant Sergeant holds its middle: dark iron where the Revenants wear red, gold where they glow teal, a size larger. Hover: *Revenant Sergeant* | new: True -- *added after the 1.0 classification*
- [ ] `CK18` (qa.md:6301) **NEW** where: Same, the middle corridor past Jehanne | steps: Go past her pillars | pass: The Bonewright stands just beyond: pale bone, purple eyes, larger than the large ghouls. Fight it: its risen come up round it, and its death drops them | new: True -- *added after the 1.0 classification*
- [ ] `CK19` (qa.md:6302) **NEW** where: Same, the south corridor | steps: Look for the Bonecaller | pass: Unmoved, behind its dead a short walk from the door, as the herald says | new: True -- *added after the 1.0 classification*
- [ ] `CK20` (qa.md:6303) **NEW** where: Same | steps: Clear a captain, walk away, come back | pass: Knights hold the ground where it stood, as before, at its new place | new: True -- *added after the 1.0 classification*
- [ ] `CK21` (qa.md:6304) **NEW** where: **Regression.** The Plateau | steps: Look at the large ghouls, the Revenants and the herald | pass: They wear their own colours and size, unchanged | new: True -- *added after the 1.0 classification*
- [ ] `CK22` (qa.md:6305) **NEW** where: `beforefloor2`, companions in the party | steps: Fight the dead by the door, and keep fighting while you cross a herald's ground | pass: No herald comes while you or a companion are still hitting the dead | new: True -- *added after the 1.0 classification*
- [ ] `CK23` (qa.md:6306) **NEW** where: After CK22 | steps: Stop fighting and stand still, or step back from the fight | pass: Within about four seconds the herald steps out and the offer opens | new: True -- *added after the 1.0 classification*
- [ ] `CK24` (qa.md:6307) **NEW** where: After CK23 | steps: *"I will hear him."*, then watch for ten seconds | pass: *"The dead let you pass."* and the truce holds: no *"You struck one of the dead..."*, your companions stand down | new: True -- *added after the 1.0 classification*
- [ ] `CK24b` (qa.md:6308) **NEW** where: After CK24, after the first ten seconds | steps: Have a companion attack one of the dead, or strike one yourself | pass: *"You struck one of the dead..."* and the truce ends: only the first ten seconds forgive a companion's blow, and never your own | new: True -- *added after the 1.0 classification*
- [ ] `CK25` (qa.md:6309) **NEW** where: **Regression.** `beforefloor2`, no fight | steps: Walk straight out of the door's area | pass: The herald's offer opens as before, with no extra wait you would notice | new: True -- *added after the 1.0 classification*
- [ ] `CK26` (qa.md:6310) **NEW** where: The Bonecaller, any save | steps: Talk to it | pass: No stage directions, short lines: *"A living guest. How rare..."*. The Speech checks show the Speech icon; the General Divine Skills checks show the Attribute icon | new: True -- *added after the 1.0 classification*
- [ ] `CK27` (qa.md:6311) **NEW** where: The herald, any save | steps: Read its offer | pass: *"My master would speak with you..."*, no stage direction; the replies are as before | new: True -- *added after the 1.0 classification*
- [ ] `WK3` (qa.md:6321) **NEW** where: La Calle Perdida, a Dark Wielder carrying the lifeless Sceptre, the Sceptre quest started | steps: Relican's return dialogue: *"I have the Sceptre, but it is a dead thing..."*, then answer the Herbalist task | pass: The Sceptre XP is paid **once**, when you answer the Herbalist task, not also at the turn-in | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `WK5` (qa.md:6323) **NEW** where: Lord Javier, a Templar killer, or Esteban's killer who took the goblin contract | steps: Open his refusal, leave it with **Escape** instead of *"Then I will go."*, then talk to him again | pass: The refusal is not offered again, and the journal shows every open Templar initiation quest failed | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `WK7` (qa.md:6325) **NEW** where: Montaillou, the mayor's blackmail (MY8) | steps: *"Keep your magic. Pay me, or the Bishop hears this story before supper."* | pass: He pays, and the conversation goes straight on to where Beatrice is (`100 Task 7`), with no blank row to click | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `HX1` (qa.md:6333) **NEW** where: `beforefloor2`, arrive on the Doomed Plateau from Retreat of Souls | steps: Answer the knight's challenge peacefully, then walk west toward the knights' line | pass: A cutscene starts within a few steps of leaving the door area: *"One of the dead steps out of the horde and comes towards you, an empty hand raised."* prints, everything else stops, the camera follows a Herald of the Bonecaller as it walks up and stops in front of you, and its conversation opens: *"The knights have had their say. Now hear ours..."* | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `HX2` (qa.md:6334) **NEW** where: Same, reloaded | steps: Walk away from the door north instead, then on another reload south | pass: The same cutscene and offer each time | new: True -- *added after the 1.0 classification*
- [ ] `HX3` (qa.md:6335) **NEW** where: **Negative.** Same, with companions and summons out and the dead fighting | steps: Watch the cutscene | pass: Nothing moves but the herald; nobody, you included, takes damage while it plays | new: True -- *added after the 1.0 classification*
- [ ] `HX4` (qa.md:6336) **NEW** where: Same | steps: *"I will hear him."* | pass: Control and the camera come back to you; *"The dead let you pass."*; the herald stays put, and the Bonecaller can be walked to unharmed | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `HX5` (qa.md:6337) **NEW** where: Same, reloaded | steps: *"No. Get out of my way."* | pass: Control comes back; *"Then you will meet him the other way."*, and the herald fights you | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `HX6` (qa.md:6338) **NEW** where: Same, reloaded | steps: Press Escape to close the herald's conversation | pass: Control and the camera come back at once and no gears are left spinning. Note whether the refusal played (the herald fights) or the herald just stands | new: True -- *added after the 1.0 classification*
- [ ] `HX7` (qa.md:6339) **NEW** where: Same, a Templar | steps: *"I am a Knight of the Temple. Tell your master no."* | pass: Control comes back, and the refusal plays as in HX5 | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `HX8` (qa.md:6340) **NEW** where: **Negative.** Same, after any answer | steps: Walk to Misc Crypt 4, Misc Crypt 3 and the Ante Chamber gate | pass: No second herald or cutscene | new: True -- *added after the 1.0 classification*
- [ ] `HX9` (qa.md:6341) **NEW** where: **Negative.** `beforefloor2`, an Inquisitor | steps: Condemn the hill at the knight's challenge, then leave the door area | pass: No herald and no cutscene, at the door or at any exit | new: True -- *added after the 1.0 classification*
- [ ] `HX10` (qa.md:6342) **NEW** where: **Negative.** Same as HX1 | steps: Let the herald reach you | pass: Its conversation opens once, not twice, even if it arrives near the 12 second mark | new: True -- *added after the 1.0 classification*
- [ ] `HX11` (qa.md:6343) **NEW** where: **The walk.** Same as HX1 | steps: Watch where the herald stops | pass: In front of you, about a body's length off. If it stalls on the way, the conversation still opens within 12 seconds of the cutscene starting; note where it stood | new: True -- *added after the 1.0 classification*
- [ ] `HX12` (qa.md:6344) **NEW** where: The old circle. A save already on the plateau that never met the herald (the 0.99.58 QuickSave) | steps: Walk from the arrival door straight toward the Bonecaller | pass: 0.99.14's herald still appears there with its old line and no cutscene; the new rings and exits are not in this save | new: True -- *added after the 1.0 classification*
- [ ] `HX13` (qa.md:6345) **NEW** where: **Negative.** `beforefloor2`, each way off the door: west along the knights, north, and south toward the Bonecaller | steps: Leave the door area | pass: The cutscene starts only once you are clear of the door's knights, and the herald comes from the dead's side: it never spawns among the knights or walks through them to reach you. Going toward the Bonecaller, the offer is the cutscene's, not 0.99.14's plain herald | new: True -- *added after the 1.0 classification*
- [ ] `HX14` (qa.md:6346) **NEW** where: **Negative.** Same as HX1 | steps: When the offer opens, wait a full minute before answering | pass: The scene holds: nothing moves and nothing hits you or your companions while the offer is on screen, and the dead stay still until you answer | new: True -- *added after the 1.0 classification*
- [ ] `LW1` (qa.md:6352) **NEW** where: Woodcutter Forest, not yet visited | steps: Find a band's Goblin War Leader and stand back with the archers' range between you | pass: He runs up to you before he hits; no melee hit lands while he stands beside the archers | new: True -- *added after the 1.0 classification*
- [ ] `LW2` (qa.md:6353) **NEW** where: **Negative.** Same | steps: Watch the band before the fight | pass: The leader still holds the band's ground with it, as before | new: True -- *added after the 1.0 classification*
- [ ] `LW3` (qa.md:6354) **NEW** where: Ravine Cave West, not yet visited, a fight with the mine | steps: Turn the post hostile and stand off from the Mine Foreman | pass: He closes to melee before he hits | new: True -- *added after the 1.0 classification*
- [ ] `JV1` (qa.md:6361) **NEW** where: Jehanne, as a Templar, an Inquisitor, a Knight of Saladin, and in node 10 | steps: Take each faction's claim, then the next reply | pass: Every line she says is short, plain and devout, in the register of her vanilla lines (*"Step no further, monster!"*). No stage directions, no *"corpse holding a door"*, and she never says *"Pious Child"* before you have proved you spoke to her Council | new: True -- *added after the 1.0 classification*
- [ ] `JV2` (qa.md:6362) **NEW** where: Jehanne, a member of the Goblin Horde | steps: Read the Horde reply | pass: *"I claim nothing for a church. I ride with the Horde of the Khan, but the Lance is my own business."* Nothing says the Khan sent you | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `PG1` (qa.md:6373) **NEW** where: The 0.99.57 QuickSave on the Doomed Plateau (level 19, Fang and Fernand) | steps: Open Fang's orders | pass: The log lists six perks for each of them, levels 3 to 18 in order: for Fang *Tough Hide*, *Gain Endurance*, *"Fang learns Thickening Hide. He is no longer a cub you could carry."*, *Retribution*, *Lifegiver*, *Damage Resistance*; for Fernand *Dodger*, *Retribution*, *"Fernand learns Sea Legs. ..."*, *More Criticals*, *Gain Agility*, *Dodger*. Each is followed by the game's own *Received ... Perk* | new: True -- *added after the 1.0 classification*
- [ ] `PG2` (qa.md:6374) **NEW** where: Same, then quicksave | steps: - | pass: **From the save:** Fang's one-handed skill 130 (96 plus 2 a level for his 17 old levels), Fernand's 131 (83 plus 3 for 16); `Fixt Progress Fang` and `Fixt Progress Distressed Sailor` 19, both `Fixt Perk Level` 18 | new: True -- *added after the 1.0 classification*
- [ ] `PG3` (qa.md:6375) **NEW** where: Same | steps: Fight a Charred Terror and read the log | pass: Fang and Fernand each land hits on a Super Charred Terror, roughly one swing in three; on a Tough one, most swings. Before this, Fang 2 of 7 and Fernand 0 of 5 | new: True -- *added after the 1.0 classification*
- [ ] `PG4` (qa.md:6376) **NEW** where: **Negative.** Same | steps: Open Fang's orders again, and Fernand's | pass: Nothing more is learned or granted; the skill values from PG2 do not change | new: True -- *added after the 1.0 classification*
- [ ] `PG5` (qa.md:6377) **NEW** where: Same | steps: Gain a level | pass: Each companion shows his growth balloon once, with the new numbers (Fang *+10 health, +8 armor, +5 fighting skill*, Fernand *+8, +6, +6*). At level 21, *"Fang learns Maul. He has learned to go for the throat."* and *"Fernand learns Boarding Cutlass. ..."* | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `PG6` (qa.md:6378) **NEW** where: An earlier save, before the War Golem joins, at level 13 or higher | steps: Recruit him | pass: He arrives caught up: his perks from level 3 up to yours appear in the log at once (*Lightning Rod*, *Tough Hide*, *"The War Golem learns Grounded Plates. ..."*, ...), and he grows from his join level (12), not from level 1 | new: True -- *added after the 1.0 classification*
- [ ] `PG7` (qa.md:6379) **NEW** where: **Negative.** Any save after PG1 | steps: Open your own perk screen at a level-up | pass: None of the companion perks (*Sea Legs*, *Maul*, *Grounded Plates* and the rest) is offered to you | new: True -- *added after the 1.0 classification*
- [ ] `PG8` (qa.md:6380) **NEW** where: **Negative.** Same | steps: Gain a level | pass: No balloon carries the old *+9 health, +8 armor, +3 fighting skill*, and no companion grows twice in one level-up (the old watches are gone) | new: True -- *added after the 1.0 classification*
- [ ] `PG9` (qa.md:6381) **NEW** where: **Negative.** A save before Ernesto joins | steps: Recruit him, then gain a level | pass: He grows once, by his new numbers (*+8 health, +6 armor, +6 fighting skill*), and his perks start; his old watch is not added again | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `CM1` (qa.md:6391) **NEW** where: Arrive at the Crypt Entrance from the world map | steps: Walk straight to the crypt door and click it | pass: You enter `2 Retreat of Souls Entry` (once the seal is open), never the garrison's camp; no stairwell stands by the door | new: True -- *added after the 1.0 classification*
- [ ] `CM2` (qa.md:6392) **NEW** where: Same | steps: Walk to the west of the plateau | pass: A stairwell stands there; you can walk up to it, it shows the green enter-area cursor like every other exit, its hover reads *"Down to the garrison's camp"*, and clicking it takes you to the camp | new: True -- *added after the 1.0 classification*
- [ ] `CM3` (qa.md:6393) **NEW** where: Same | steps: Hover the crypt door | pass: It reads *"Into the crypt"* | new: True -- *added after the 1.0 classification*
- [ ] `CM4` (qa.md:6394) **NEW** where: In the camp | steps: Use its exit | pass: You come back out beside the western stairwell, on open ground, not in a wall | new: True -- *added after the 1.0 classification*
- [ ] `CM5` (qa.md:6395) **NEW** where: In the camp | steps: Look around | pass: No coffin, and nothing wakes when you click about; crates and barrels in the corners, bedrolls by the fire where the knight sits, old bones about; you can walk freely between the fire, the sentry and the exit | new: True -- *added after the 1.0 classification*
- [ ] `CM6` (qa.md:6396) **NEW** where: In the camp | steps: Find the chest | pass: It stands where the coffin was, out in the open; you can walk to it and open it. Nothing is left behind the wall pieces in the east | new: True -- *added after the 1.0 classification*
- [ ] `CM7` (qa.md:6397) **NEW** where: In the camp | steps: Watch for a while | pass: Two more ghostly Templars walk about, one in the middle by where you arrive and one on the east side by the second fire; they wander and stop, and never leave the camp's floor (`tools/build_camp_patrol.py`) | new: True -- *added after the 1.0 classification*
- [ ] `CM8` (qa.md:6398) **NEW** where: Same | steps: Hover each walking Templar, then click him | pass: Hover shows one of the knights' lines (*"We are ever vigilant."* and the like) over him; clicking opens no conversation | new: True -- *added after the 1.0 classification*
- [ ] `CM9` (qa.md:6399) **NEW** where: Same | steps: Hit a walking Templar | pass: He turns on you, as the other camp knights do | new: True -- *added after the 1.0 classification*
- [ ] `GK1` (qa.md:6400) **NEW** where: `beforecrypt`, no oath given yet | steps: Click the knight of the forward post, just inside Retreat of Souls | pass: *"Halt there. Something comes down from the door on its own two feet..."*, not *"Another monster seeking to capture the holy relic?"*; the same four replies follow | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `GK2` (qa.md:6401) **NEW** where: Same | steps: Protect the relic, swear in, take the Jehanne quest; click him again | pass: *"Still walking? Good. Jehanne is below, on the plateau..."* with one reply, *I am going.* No challenge, no second quest offer | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `GK3` (qa.md:6402) **NEW** where: Same, then the camp | steps: Click the camp sentry | pass: *"You have your orders. Rest by the fire if you must..."*, not the challenge | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `GK4` (qa.md:6403) **NEW** where: `beforecrypt`, camp first | steps: Click the camp sentry before meeting the forward post | pass: *"No one comes to this camp who was not carried here. What are you?"*; swear in there, and the forward post then greets you with GK2's line | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `GK5` (qa.md:6404) **NEW** where: Sworn at either knight | steps: Arrive on the Doomed Plateau | pass: The arrival speaks *"Word came down the line of you. Jehanne is ahead, where the fighting is thickest."*; after *I will find her.* the plateau knights bark and stay on your side | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `GK6` (qa.md:6405) **NEW** where: **Negative.** Never sworn (refused or skipped both early knights) | steps: Arrive on the Doomed Plateau | pass: The vanilla challenge, *"Another monster seeking to capture the holy relic?"*, exactly as before | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `GK7` (qa.md:6406) **NEW** where: `beforecrypt` | steps: At the forward post choose *I'll pry the relic from your cold, dead hands*; separately, at the camp | pass: The forward-post knight attacks with *"Heretic, this will be your tomb."*; at the camp all five knights turn, the sentry with that line. Before this both replies did nothing | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `GK8` (qa.md:6407) **NEW** where: An Inquisitor, at the camp | steps: Choose the writ of the Holy Office | pass: The camp turns on you; on reaching the plateau its knights and the Lady are hostile, as if the writ had been read there | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `GK9` (qa.md:6408) **NEW** where: A Templar, at the camp or the forward post | steps: Give the order's word, then go on to the plateau | pass: The three reserve knights stand in front of the line when you arrive (before this, giving the word anywhere but the plateau lost them for good) | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `MG1` (qa.md:6416) **NEW** where: The War Golem in the party, take the hostile route with Fournier in the church, then walk out | steps: Let the golem fight the Montaillou guards | pass: He stays in the party: no "A companion has left your party" for him, and nobody attacks him | new: True -- *added after the 1.0 classification*
- [ ] `MG2` (qa.md:6417) **NEW** where: Same, with Fang and Fernand | steps: Let each of them hit a Montaillou guard | pass: Both stay in the party and on your side | new: True -- *added after the 1.0 classification*
- [ ] `MG3` (qa.md:6418) **NEW** where: Same | steps: Attack a guard yourself | pass: The guards still turn on you, and the reserves still come | new: True -- *added after the 1.0 classification*
- [ ] `DR2` (qa.md:6427) **NEW** where: Same, the Vodyanoi killed one at a time | steps: Talk to him after | pass: As before: thanks once, then his return greeting | new: True -- *added after the 1.0 classification*
- [ ] `DA1` (qa.md:6429) **NEW** where: `beforemontaillou`, the Daeva of Pain fighting beside you (PD3 or PD7) | steps: Watch his health bar as the true form hits him | pass: It goes down; he can die, and then PF2 holds (no farewell) | new: True -- *added after the 1.0 classification*
- [ ] `DA2` (qa.md:6430) **NEW** where: Barcelona's Inquisition Pit, the jailed demon | steps: Attack it | pass: As before (its can is untouched) | new: True -- *added after the 1.0 classification*
- [ ] `PD2` (qa.md:6441) **NEW** where: PD1 carrying the Amulet or the Ring | steps: Same | pass: The Speech reply is offered and leads to `2000 using speech` | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `PD4` (qa.md:6443) **NEW** where: PD3, but the conversation is cancelled or the fight started without a reply | steps: - | pass: Note what happens: the checker is created only by a reply that starts the fight | new: True -- *added after the 1.0 classification*
- [ ] `PD6` (qa.md:6445) **NEW** where: A new game on the Faust route | steps: Same place | pass: Nobody on the wall; the fight goes as PD3 | new: True -- *added after the 1.0 classification*
- [ ] `PD7` (qa.md:6446) **NEW** where: Faust route, carrying the Amulet (or the Ring), `beforemontaillou` | steps: Walk into the hamlet's north-west corner and start the fight from any reply | pass: The relic scene, then the Daeva of Pain arrives at the cave mouth, the three barbs play on him and the true form with neither moving or attacking until they end (about 13 s), and then both fight; the true form dies and stays dead | new: True -- *added after the 1.0 classification*
- [ ] `PD8` (qa.md:6447) **NEW** where: PD7, then talk again or pick another fight reply | steps: - | pass: No second Daeva of Pain and no second barbs | new: True -- *added after the 1.0 classification*
- [ ] `PD9` (qa.md:6448) **NEW** where: Crosses broken yourself, or the demon killed, carrying a relic | steps: Start the fight | pass: No Daeva of Pain: the relic fight as vanilla | new: True -- *added after the 1.0 classification*
- [ ] `PD10` (qa.md:6449) **NEW** where: PD3 or PD7 | steps: Watch the cave mouth (280,260) as he arrives | pass: A summoning flash with its sound, and he appears in it a moment later, not out of nothing | new: True -- *added after the 1.0 classification*
- [ ] `UD2` (qa.md:6451) **NEW** where: Same, carrying a relic, Speech 110 | steps: Talk it down to `2000 using speech 3`, *"we will wait another day"* | pass: Then *"I would enjoy nothing more than staying to play with you longer... Adieu."* over it as it leaves | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `PF1` (qa.md:6452) **NEW** where: PD3 or PD7, the Daeva of Pain alive at the end | steps: Kill the true form | pass: About a second later, over him: *"She is done wearing a mask. My debt to you is paid. Pray we do not meet again."*, in the log too; five seconds on, the summoning flash plays on him and he fades out and is gone (`tools/build_pain_farewell.py`) | new: True -- *added after the 1.0 classification*
- [ ] `PF2` (qa.md:6453) **NEW** where: PD3 or PD7, the Daeva of Pain killed before the true form | steps: Kill the true form | pass: No line, no flash | new: True -- *added after the 1.0 classification*
- [ ] `PF3` (qa.md:6454) **NEW** where: The crosses route, him seated on the wall (PD5) | steps: Kill the true form | pass: He says nothing and stays on the wall | new: True -- *added after the 1.0 classification*
- [ ] `BC1` (qa.md:6464) **NEW** where: Fresh Abandoned Cave, the camp | steps: Look at Peire, then talk to him | pass: He stands clear of the stalagmites, north of the fire (2175,605), and can be clicked; *"Wolf. Second week. The arm is no use to me like this."* | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `BC2` (qa.md:6465) **NEW** where: Bernat, carrying a Healing potion and an older non-healing potion | steps: *"Your man is hurt. He can have one of my potions."* | pass: The OLDEST potion stack loses one (by design: the engine takes the first potion, docs/after-1.0.md); `30`: *"...That was decent of you, messire..."*; no XP; all three heal replies gone after | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `BC3` (qa.md:6466) **NEW** where: Bernat, Divine skill 50+, no potions | steps: *"Let me see the arm. I can mend it."* | pass: A healing effect on Peire; `30`; no item taken, no XP; at Divine 49 the reply is absent | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `BC4` (qa.md:6467) **NEW** where: Bernat, carrying a potion | steps: *"I have a potion. It will cost you two hundred gold."* | pass: One potion taken, +200 gold, karma -50; `31`: *"Two hundred. For one flask..."*; 31's replies work as 30's; Peire healed | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `BC5` (qa.md:6468) **NEW** where: Bernat's greeting, thanks and road line | steps: Read them | pass: No `<...>` stage directions; the thanks no longer offers stock at cost; the road still pays 400 gold, the Tome and 600 XP, the only XP in the camp | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `BC6` (qa.md:6469) **NEW** where: Guilhem | steps: Click him | pass: *"Not me, friend. Bernat pays me to watch that tunnel, and he does the talking. Go on."* | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `OT1` (qa.md:6470) **NEW** where: Kill ogres until one drops an Ogre Tusk (1 in 3, `tools/build_ogre_tusk_ground.py`) | steps: Look at it on the ground, then pick it up | pass: A small ivory tusk with a dark root, not brown fur; the talisman's own ground model is unchanged. Tusks dropped before the install keep the troll hide | new: True -- *added after the 1.0 classification*
- [ ] `NC1` (qa.md:6471) **NEW** where: The Necromancer title, Summoning 80 | steps: Raise, then cast again as soon as the button lights | pass: The second raise is possible **15 s** after the first, not 30 (`tools/build_necromancer_dead.py`, `COOLDOWN`); ND2-ND6 now read 15 s | new: True -- *added after the 1.0 classification*
- [ ] `FO1` (qa.md:6472) **NEW** where: A character who has not entered the Mountain Pass, Ogre Sprawl or Ogre Cave, Aka Manah beaten or talked away | steps: Walk up to an ogre and click it | pass: A talk cursor, not attack; one of ten lines over that ogre (*"Head quiet now."* ... *"Ogre go home now. Long walk."*), a different one on later clicks (`tools/build_freed_ogre_talk.py`) | new: True -- *added after the 1.0 classification*
- [ ] `FO2` (qa.md:6473) **NEW** where: FO1 | steps: Force attack an ogre | pass: He fights back; other ogres stay calm; on leaving and re-entering the map he is calm and talks again | new: True -- *added after the 1.0 classification*
- [ ] `FO3` (qa.md:6474) **NEW** where: FO1, kill an ogre | steps: - | pass: XP as before; the Ogre Tusk still drops 1 in 3 | new: True -- *added after the 1.0 classification*
- [ ] `FO4` (qa.md:6475) **NEW** where: FO1, an ogre spawning after the charm is broken (Sprawl or Cave generators) | steps: Click it | pass: Talks, as FO1 | new: True -- *added after the 1.0 classification*
- [ ] `MY1` (qa.md:6476) **NEW** where: Save Maury from the Vodyanoi, check karma on the character sheet | steps: *"What little coin you have..."*, then *"Just give me the gold and spare me the sob story."* | pass: +1 gold, karma -50, his hostile greeting after (`tools/build_montaillou_karma.py`) | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `MY2` (qa.md:6477) **NEW** where: Fournier's witch task taken, the hut found | steps: Report the witch, check karma before and after | pass: Karma -50 and the quest completes with its XP; no reply can charge it a second time | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `MY3` (qa.md:6478) **NEW** where: Fournier's mayor task taken, the mayor heard | steps: Report the mayor | pass: Karma -50 once, quest and XP as before; taking the task alone costs nothing | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `MY4` (qa.md:6479) **NEW** where: Not having heard Maury confide | steps: Fournier's audience | pass: No reply naming the shepherd | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `MY5` (qa.md:6480) **NEW** where: Maury, *"Sounds like a wise doctrine."* (or, PE 7+, *"You look at the church door..."*), then Fournier | steps: *"The shepherd, Pierre Maury..."* | pass: `41 Fixt maury`; 250 XP, karma -100; the reply is gone afterwards on every hub (Inquisitor, Templar, tainted and plain openings) | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `MY7` (qa.md:6482) **NEW** where: Never name Maury | steps: Talk to Maury and Henri after Fournier | pass: Unchanged: Maury's hub, Henri's *"Merci! Merci..."* | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `MY8` (qa.md:6483) **NEW** where: The mayor's Beatrice story to `90 Task 6`, check gold and karma | steps: *"Keep your magic. Pay me, or the Bishop hears this story before supper."* | pass: `91 Fixt blackmail`, +300 gold, karma -75, then `100 Task 7` and the quest starts; the reply never appears again | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `MY10` (qa.md:6485) **NEW** where: Nostradamus has named Na Roqua as Druj, confront her to `300 confront the weird woman 3` | steps: *"Your flock thinks you a saint..."* | pass: `300 Fixt druj blackmailed`; one miscellaneous magic item at your feet, karma -75; on return the hostile greeting, with no apology reply and no shop | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `MY12` (qa.md:6487) **NEW** where: MY10 before the shapeshifter is dealt with | steps: - | pass: Her daeva advice is gone with her goodwill; the Amulet of the Prophet (Jafar/Amir, hamlet and Titan Village containers) still kills it for good | new: True -- *added after the 1.0 classification*
- [ ] `FR1` (qa.md:6495) **NEW** where: Leonardo's workshop, gears quest completed, on a save that already said the ring line | steps: *"Your ring is on the shaft..."*, then talk to him again | pass: The line is gone. QuickSave: `Fixt DaVinci Inspected=1` under Game Scripting Variables (`tools/build_flags_record.py`) | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `FR2` (qa.md:6496) **NEW** where: Kill Shylocke, then meet his goons on the Plains in the robbery case | steps: Ask who sends them | pass: They speak of him dead (`233`), and the save has `Fixt Shylocke Dead=1` | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `FR3` (qa.md:6497) **NEW** where: Goblin Warrens, meet the Khan | steps: Then the Crossroads patrol leader | pass: The save has `Met the Goblin Khan=1`, and the leader's lines for it are offered | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `FR4` (qa.md:6498) **NEW** where: A new game, earning Goblin Chum | steps: Do a second goblin service | pass: Goblin Blooded is granted; the save has `Fixt Goblin Ladder This Game=1`. A save that already held a goblin title before 0.99.52 stays at it, by decision | new: True -- *added after the 1.0 classification*
- [ ] `FR5` (qa.md:6499) **NEW** where: Esteban killed (any route) | steps: Check the save, then ask Javier to join the Templars | pass: `Esteban Dead=1`; Javier refuses | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `LV1` (qa.md:6508) **NEW** where: Leonardo, a Dark Wielder on Relican's errand | steps: *"I come carrying another man's words..."* | pass: *"Relican! <He sets his tools down, slowly.> Ah. I know the name..."*: warm, no sermon | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `LV2` (qa.md:6509) **NEW** where: Same | steps: Any of the three arguments (the pockets, what you have learned, the well) | pass: *"...We knew, and we did nothing, because doing anything would have cost us something..."*; it reads as an answer to each | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `LV3` (qa.md:6510) **NEW** where: Same, a fresh try | steps: *"Relican is offering you power..."* | pass: His refusal ends *"Turn back while you still can, my friend. My door stays open."*, so your report to Relican (*"...he asked me to turn back"*) is true | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `LS2` (qa.md:6519) **NEW** where: After LS1 | steps: Talk to him again, both from the door and on return | pass: The ring reply is not offered again | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `LS3` (qa.md:6520) **NEW** where: A save with the ring line still offered | steps: Say it, then leave his answer with Escape instead of *"Then find your spirit, Signor Leo."* | pass: Talk again: the ring reply is gone. Before 0.99.51 only that closing reply marked it said | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `EK1` (qa.md:6530) **NEW** where: Kill Esteban for the goblin patrol, collect the pay | steps: Check the save afterwards | pass: `Esteban Dead` is set (`tools/build_patrol_payout_order.py`) | new: True -- *added after the 1.0 classification*
- [ ] `EK2` (qa.md:6531) **NEW** where: A save that killed Esteban for the patrol before this, without `Esteban Dead` (the maintainer's) | steps: Ask Lord Javier to join the Templars | pass: He refuses (*"Sir Esteban is dead."*), as for any Esteban killer (`tools/build_templar_killer_evidence.py`) | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `XP1` (qa.md:6533) **NEW** where: Kill an Inquisition guard (Chambers or Foyer) | steps: The combat log | pass: 85 XP, not 18 (`tools/build_guard_xp.py`) | new: True -- *added after the 1.0 classification*
- [ ] `XP2` (qa.md:6534) **NEW** where: Kill a Cathedral knight | steps: The combat log | pass: 180 XP, not 36 | new: True -- *added after the 1.0 classification*
- [ ] `UV1` (qa.md:6542) **NEW** where: Refuse Raphael and get away alive, then the Temple and Gate Districts | steps: Walk the streets | pass: Inquisitors attack on sight. **Cathedral knights, city guards, citizens and vendors do not** | new: True -- *added after the 1.0 classification*
- [ ] `UV2` (qa.md:6543) **NEW** where: Same | steps: The Inquisition Forest Exterior | pass: Its two Inquisition guards stay out of it | new: True -- *added after the 1.0 classification*
- [ ] `UV3` (qa.md:6544) **NEW** where: Kill Raphael, then the streets | steps: Walk them | pass: Inquisitors stand down: nobody attacks | new: True -- *added after the 1.0 classification*
- [ ] `UV4` (qa.md:6545) **NEW** where: UV3, then the Chambers and the Foyer | steps: Go in | pass: Their guards and Inquisitors are still hostile | new: True -- *added after the 1.0 classification*
- [ ] `UV5` (qa.md:6546) **NEW** where: Take Raphael's deal instead | steps: Anywhere, the Chambers included | pass: Everyone neutral | new: True -- *added after the 1.0 classification*
- [ ] `UV6` (qa.md:6547) **NEW** where: A save whose town maps were entered before this, Raphael killed after installing it | steps: Walk the streets | pass: Calm, the old maps included | new: True -- *added after the 1.0 classification*
- [ ] `UV7` (qa.md:6548) **NEW** where: Refuse Raphael and get away alive, then Montaillou's inn and church, and Bishop Diego on the Plains | steps: Visit them | pass: Fournier, the inn's agent and Diego are not hostile: Barcelona's quarrel stays in Barcelona | new: True -- *added after the 1.0 classification*
- [ ] `UV8` (qa.md:6549) **NEW** where: Take Raphael's deal | steps: Check your perks, then visit the Chambers and the Foyer | pass: **No** Sede Vacante or Inquisitor-killer title; the Chambers and Foyer are neutral | new: True -- *added after the 1.0 classification*
- [ ] `TE1` (qa.md:6555) **NEW** where: Take *Speak for the Trolls*, then kill Enrique (thieves' route, or the Beggar Master quest) | steps: Back to the troll chief | pass: *"Enrique Garcia is dead..."* is offered; his answer, and the quest completes with its XP | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `TE3` (qa.md:6557) **NEW** where: Cure Enrique instead | steps: The chief | pass: The errand as before: *"I can go up. Let me say it for you."*, and Enrique can lift the price | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `TE4` (qa.md:6558) **NEW** where: Take *Speak for the Trolls*, then turn the beggars hostile without killing Enrique | steps: Back to the troll chief | pass: No *"Enrique Garcia is dead..."* reply: he is alive | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `UQ15` (qa.md:6566) **NEW** where: UQ6 again, on 0.99.47: UQ5's character, who killed Torquemada and got out unseen | steps: Finish the game | pass: `900 order inquisition unwitnessed` plays **on the epilogue stage**. On 0.99.46 UQ6 fails: the slide was in the end-game series but the stage, which is what plays, was never rebuilt | new: True -- *added after the 1.0 classification*
- [ ] `PL1` (qa.md:6572) **NEW** where: The Crossroads, after the Muse quest, Shakespeare not crossed | steps: Hear his Richard II pitch, answer *"I'm pleased and flattered, William..."*, then finish the game | pass: `900 friend shakespeare` plays (*"...went home to London with his muse..."*), with his figure on the stage | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `PL2` (qa.md:6573) **NEW** where: Same | steps: Answer *"This place is too dangerous for you. Return to Barcelona."*, then finish the game | pass: He still fades out of the Crossroads as before, and `900 friend shakespeare home` plays (*"You sent William Shakespeare back to Barcelona..."*) | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `PL3` (qa.md:6574) **NEW** where: A character who extorted him for Shylocke first | steps: Meet him at the Crossroads, try to encourage him, finish the game | pass: He refuses to talk, as in 0.83.5, and only `900 friend shakespeare resents` plays | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `PL4` (qa.md:6575) **NEW** where: A character who never met him at the Crossroads and never crossed him | steps: Finish the game | pass: No Shakespeare slide, and the epilogue moves straight on to the next | new: True -- *added after the 1.0 classification*
- [ ] `QR2` (qa.md:6582) **NEW** where: Same, at Galileo | steps: Carry on talking before he explains how a spirit is got, then after | pass: *"Cedric told me to seek you out to obtain a spirit for my wand."* is offered mid-conversation until he has explained, and is gone after: vanilla retires it then (the Inquisition Pit deactivates `Galileo Talked about how get Spirit already`). *Reworded 0.99.60: it read "is still offered" after he explains, which vanilla never intended.* | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `QR4` (qa.md:6584) **NEW** where: Any other faction | steps: Do the same | pass: No *Travel to Montserrat* entry appears | new: True -- *added after the 1.0 classification*
- [ ] `QR5` (qa.md:6585) **NEW** where: Darkwood Cave | steps: Enter, then pick up the Darkwood | pass: *Obtain Darkwood from the Wilderness* completes, and the rod quest still advances | new: True -- *added after the 1.0 classification*
- [ ] `ND1` (qa.md:6593) **NEW** where: `QuickSave` (Summoning 80, the Necromancer title), any fight | steps: Cast Raise Undead | pass: A **Greater Skeleton** rises, not a zombie | new: True -- *added after the 1.0 classification*
- [ ] `ND2` (qa.md:6594) **NEW** where: Same, the skeleton standing | steps: Try to cast again at once, then after 15 s | pass: Greyed out at first; after **15 s** it casts and a **Zombie** rises beside the skeleton. Both fight for you | new: True -- *added after the 1.0 classification*
- [ ] `ND3` (qa.md:6595) **NEW** where: Same, both standing, 15 s after the last raise | steps: Cast again | pass: *"Your dead already stand with you."*, nothing rises, and the spell is locked for another 15 s | new: True -- *added after the 1.0 classification*
- [ ] `ND4` (qa.md:6596) **NEW** where: Same | steps: Let the skeleton die within 15 s of a raise, then cast | pass: Still locked until 15 s after that raise (a death does not skip the wait); then a skeleton again, not a second zombie | new: True -- *added after the 1.0 classification*
- [ ] `ND5` (qa.md:6597) **NEW** where: Same, both standing | steps: Watch mana | pass: It drains twice as fast as with one; when it runs out, they are released | new: True -- *added after the 1.0 classification*
- [ ] `ND6` (qa.md:6598) **NEW** where: Summoning 100 or more | steps: Cast three times, 15 s apart | pass: A Soul Reaver, then a skeleton, then a zombie | new: True -- *added after the 1.0 classification*
- [ ] `ND7` (qa.md:6599) **NEW** where: Two or three raised, with Fang and Fernand | steps: Walk across a map edge, fight, order the party | pass: Everyone follows and fights; note anything odd about several summons at once | new: True -- *added after the 1.0 classification*
- [ ] `ND8` (qa.md:6600) **NEW** where: Cast Undead Energy with your dead standing | steps: - | pass: Each of them takes the buff | new: True -- *added after the 1.0 classification*
- [ ] `ND9` (qa.md:6601) **NEW** where: Mountain Pass, a Rock Titan pack | steps: Raise the skeleton and fight | pass: The skeleton lands hits on a titan, some of the time | new: True -- *added after the 1.0 classification*
- [ ] `ND10` (qa.md:6602) **NEW** where: A character **without** the title | steps: Cast Raise Undead twice | pass: Vanilla: one undead at Summoning minus 49, and the spell locks until it dies | new: True -- *added after the 1.0 classification*
- [ ] `ND11` (qa.md:6603) **NEW** where: Raise Undead's description, with and without the title | steps: Read it | pass: The new last sentence about the Necromancer title | new: True -- *added after the 1.0 classification*
- [ ] `TZ2` (qa.md:6610) **NEW** where: Same | steps: *"I have come to end you, Torquemada..."* | pass: He and his guards fight; no jail | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `TZ4` (qa.md:6612) **NEW** where: `QuickSave`, two Torquemadas in the chambers | steps: Talk to either, *"I have come to end you, Torquemada..."* | pass: Both vanish, **one** returns within a few seconds, and he and his guards fight. No jail | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `TZ5` (qa.md:6613) **NEW** where: After TZ4, leave the chambers and come back | steps: Walk to his chambers | pass: Still one Torquemada | new: True -- *added after the 1.0 classification*
- [ ] `UQ2` (qa.md:6620) **NEW** where: During or after UQ1 | steps: Go up to the foyer | pass: The foyer guards are **neutral**. Raphael comes to you and speaks first: *"I can guess from the noise below what has happened, child..."*, then on Continue the deal (*"A fever took the Grand Inquisitor..."*, or the member line) | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `UQ3` (qa.md:6621) **NEW** where: UQ2 | steps: Take the deal | pass: Everyone neutral, the chambers included on a later visit | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `UQ4` (qa.md:6622) **NEW** where: UQ2, a fresh try | steps: Refuse | pass: Raphael and the guards fight; from then on every Inquisitor is hostile | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `UQ5` (qa.md:6623) **NEW** where: After UQ1, sneaking, high Sneak | steps: Slip past Raphael into the Temple District, then come back | pass: Raphael does not confront you; he is the ordinary Raphael; the chambers are neutral again | new: True -- *added after the 1.0 classification*
- [ ] `UQ6` (qa.md:6624) **NEW** where: UQ5, finish the game | steps: The ending | pass: *"...For once the record was all anyone had..."* (`unwitnessed`) | new: True -- *added after the 1.0 classification*
- [ ] `UQ7` (qa.md:6625) **NEW** where: Leave the chambers by the Forest Exterior after killing him, never entering the foyer | steps: Come back later | pass: As UQ5 | new: True -- *added after the 1.0 classification*
- [ ] `UQ8` (qa.md:6626) **NEW** where: After UQ1, low Sneak | steps: Walk into the foyer | pass: Raphael spots you and confronts you; leaving afterwards does not count as a getaway | new: True -- *added after the 1.0 classification*
- [ ] `UQ9` (qa.md:6627) **NEW** where: Click Raphael instead of letting him spot you | steps: - | pass: The same conversation opens | new: True -- *added after the 1.0 classification*
- [ ] `UQ11` (qa.md:6629) **NEW** where: A save that started Torquemada's fight before this (`aftertorquemada`) | steps: Walk into the foyer | pass: Raphael spots you and **talks**, rather than fighting; the deal clears the hostility everywhere. The guards stay hostile until then | new: True -- *added after the 1.0 classification*
- [ ] `UQ12` (qa.md:6630) **NEW** where: Refuse Raphael's deal (any save) | steps: Click him | pass: An **attack cursor**: you can hit him, and his guards fight | new: True -- *added after the 1.0 classification*
- [ ] `UQ13` (qa.md:6631) **NEW** where: Refuse Raphael (any save), then later re-enter the foyer | steps: Watch his four guards | pass: They come at you **and attack**, with an attack cursor; they do not stop short and stand there | new: True -- *added after the 1.0 classification*
- [ ] `UQ14` (qa.md:6632) **NEW** where: Any Inquisition guard turning on you: the foyer's armed four, Torquemada's chamber guards | steps: Listen as they charge | pass: Their own battle cries (*"For the Holy Office!"*, *"Confess, or die!"* and the like), about two charges in three; never Ernesto's (*"For Spain!"*, *"For my fair maiden Dulcena"*) | new: True -- *added after the 1.0 classification*
- [ ] `LR2` (qa.md:6641) **NEW** where: Fabrisse, Montaillou: *"I should go now."* at the start and on return | steps: - | pass: *"Au revoir!"* and the conversation ends | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `LR4` (qa.md:6643) **NEW** where: Marco Polo, after Jameson: *"Sorry, I don't have the time."* | steps: - | pass: *"Then live your life to the fullest..."* plays and he leaves, and the bridge still reaches the enchanter | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `LR5` (qa.md:6644) **NEW** where: The Conspirator: *"Not right now, thanks."*, and *"No thank you, I don't drink."* on return | steps: - | pass: *"Until our paths cross again. Adios."*, no quest failure | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `LR7` (qa.md:6646) **NEW** where: The Viola Organista, tuned: *"Examine the keys."*; *"What is your name?"* on return | steps: - | pass: the seven-key menu, and the melody works from it; his name | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `LR8` (qa.md:6647) **NEW** where: Raymundo, as a tainted character with Barter 35: *"This town is full of merchants..."* at the bigotry line | steps: - | pass: *"I suppose you are right..."*, and the shop opens. Without Barter 35 the reply is not offered | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `LR10` (qa.md:6649) **NEW** where: Iapetus at Toulouse: any goodbye | steps: - | pass: the conversation ends, and no quest is given | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `LR12` (qa.md:6651) **NEW** where: The Rogue Inquisitor: *"moving along"* as a friend, then as a stranger | steps: - | pass: a friend is let go; a stranger is attacked; neither hangs | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `TW1` (qa.md:6657) **NEW** where: Shakespeare, on the second return line, with Shylocke persuaded: *"I convinced Shylocke to extend your debt."* | steps: - | pass: the quest completes and XP is paid the first time you say it | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `TW2` (qa.md:6658) **NEW** where: Rhea at Toulouse, from *"Might makes right"*: *"Your philosophy sickens me."* | steps: - | pass: karma rises, as it does from her morality line | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `TW7` (qa.md:6663) **NEW** where: The Mayor of Montaillou, first time on Toulouse, ask only *"Is Montaillou in danger?"*; then talk to Esclarmonde | steps: - | pass: she offers the reply that marks Titan Village on the world map (it checks `Spoke to mayor about Toulouse`) | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `TW9` (qa.md:6665) **NEW** where: The Conspirator, on return: take the ale; on another save take the bile; on a third refuse rudely | steps: - | pass: the ale or bile is given, and he remembers the drink or the insult | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `TW10` (qa.md:6666) **NEW** where: The Fish Monger, holding the vodyanoi skull, from his name line: *"I have a vodyanoi skull to sell you."* | steps: - | pass: his shop opens | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `TW12` (qa.md:6668) **NEW** where: Lord Javier, first meeting, 1000 gold or more: donate | steps: - | pass: his faction warning plays first; accepting takes **1000** gold, not 2000; *"I need more time"* takes nothing | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `TW13` (qa.md:6669) **NEW** where: The Viola Organista, tuned, on return: *"Goodbye."* | steps: - | pass: the organ hums and the conversation ends | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `WJ1` (qa.md:6677) **NEW** where: A Lightning wand, Wand Charges in the pack | steps: Cast at an enemy | pass: **A bolt is drawn** and strikes the enemy; the enemy takes the electrical damage, you take none; one charge gone, *"The wand discharges."* | new: True -- *added after the 1.0 classification*
- [ ] `WJ2` (qa.md:6678) **NEW** where: A Spikes wand | steps: Cast at an enemy | pass: The spike flies and hits it: cold damage and the slow on the enemy, not you | new: True -- *added after the 1.0 classification*
- [ ] `WJ3` (qa.md:6679) **NEW** where: A Poison Touch wand | steps: Cast at an enemy | pass: A poison spike flies to it; the enemy is poisoned over time, **you are not** | new: True -- *added after the 1.0 classification*
- [ ] `WJ4` (qa.md:6680) **NEW** where: Fireball, Ice Storm, Insect Plague and Fire Circle wands | steps: Cast at a group some distance away | pass: The effect lands **where you aimed**, not round you, and hurts the enemies there | new: True -- *added after the 1.0 classification*
- [ ] `WJ5` (qa.md:6681) **NEW** where: Any of WJ1-WJ4 with **no** charges | steps: Cast | pass: *"The wand has no charges left"*; the projectile may still be drawn, but it does no damage | new: True -- *added after the 1.0 classification*
- [ ] `WJ6` (qa.md:6682) **NEW** where: One charge left | steps: Cast twice as fast as the game allows | pass: The first hits; the second does nothing | new: True -- *added after the 1.0 classification*
- [ ] `WJ7` (qa.md:6683) **NEW** where: A Poison Ring wand | steps: Cast | pass: Unchanged: the ring round you | new: True -- *added after the 1.0 classification*
- [ ] `WJ8` (qa.md:6684) **NEW** where: The real spells (Lightning Bolt, Fireball and so on) cast from your own skill | steps: Cast | pass: Unchanged | new: True -- *added after the 1.0 classification*
- [ ] `VS1` (qa.md:6690) **NEW** where: Kill a Snakebreed Venom until a sac drops | steps: Look at it on the ground | pass: **Green**, the Woodsman's Liver's shape | new: True -- *added after the 1.0 classification*
- [ ] `VS2` (qa.md:6691) **NEW** where: Drop a Woodsman's Liver | steps: Look at it on the ground | pass: Still red | new: True -- *added after the 1.0 classification*
- [ ] `SK2` (qa.md:6700) **NEW** where: Same | steps: Take it | pass: *"<The leader looks at the others...>"*; no fight, no gold taken, and after it the goons only grunt when clicked | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `SK3` (qa.md:6702) **NEW** where: A new game: borrow, then kill Shylocke | steps: Reach the Plains ambush | pass: **No shakedown**: the plain robbery (*"Quickly! Give me 250 gold, or die!"*) | new: True -- *added after the 1.0 classification*
- [ ] `SK4` (qa.md:6703) **NEW** where: Same | steps: *"Who sends you?"*, *"Two hundred and fifty..."*, the guild reply, the eloquence reply | pass: His death in every answer: *"Nobody, now..."*, *"There's nobody left to count it"*, *"tell her we were civil about it"*, and *"...that you work the road like common thieves"* | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `SK5` (qa.md:6704) **NEW** where: Shylocke alive, never met or debt repaid | steps: The robbery | pass: The old lines, naming him alive. No dead-Shylocke reply anywhere | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `SK6` (qa.md:6705) **NEW** where: Shylocke alive, owing him | steps: The shakedown | pass: No claim reply unless you hold Merchant Slayer from another merchant | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `RB2` (qa.md:6714) **NEW** where: Same | steps: Take the Montserrat report and the journal (NW4, NW5) | pass: Both work from the summoned dialogue | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `RB4` (qa.md:6716) **NEW** where: Same | steps: Summon him from far across the street, or from behind a wall | pass: If he has not arrived in 15 s the dialogue opens anyway, **once**, and he goes back to his own business | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `RB5` (qa.md:6717) **NEW** where: After RB1 | steps: Summon him again | pass: He comes again and the dialogue opens again, once | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `DG1` (qa.md:6725) **NEW** where: The Plains, *Eliminate Bishop Diego* taken from the Dark Inquisitors | steps: *"The Dark Inquisitors have asked me to kill you..."* | pass: He fights, and takes several times the hits he used to (100 HP, 150 AC); his Smite hits harder | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `DG2` (qa.md:6726) **NEW** where: Helped instead, then recruited | steps: Check his stats in the party | pass: Unchanged: 35 HP base and his usual growth | new: True -- *added after the 1.0 classification*
- [ ] `HG1` (qa.md:6732) **NEW** where: The Plains as the Khan's Champion | steps: Walk past the goblins, **shamans included** | pass: None attacks | new: True -- *added after the 1.0 classification*
- [ ] `HG2` (qa.md:6733) **NEW** where: Same | steps: Hover a goblin, then click it | pass: The cursor is **talk**; one of the three Champion lines shows over it | new: True -- *added after the 1.0 classification*
- [ ] `HG3` (qa.md:6734) **NEW** where: Same | steps: Click a shaman | pass: *"The frogs croaked that you would come this way, Champion."* | new: True -- *added after the 1.0 classification*
- [ ] `HG4` (qa.md:6735) **NEW** where: The Lake as the Champion | steps: The shaman by the lake, left side | pass: As HG1 and HG3 | new: True -- *added after the 1.0 classification*
- [ ] `HG5` (qa.md:6736) **NEW** where: Not the Champion | steps: Any band goblin or shaman | pass: They fight, with the attack cursor, as before. With the Khan slain, the shamans attack slower too | new: True -- *added after the 1.0 classification*
- [ ] `MT1` (qa.md:6744) **NEW** where: Ravine Cave West from Scar Ravine, no goblin standing | steps: Walk to Nurg at the mouth | pass: The mouth archers hold fire; hovering Nurg shows **talk**, and clicking opens *"Far enough..."* | new: True -- *added after the 1.0 classification*
- [ ] `MT2` (qa.md:6745) **NEW** where: Same | steps: Take the fight (`70 combat`) | pass: Nurg and every mine goblin attack, the deep posts included | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `MT3` (qa.md:6746) **NEW** where: Same, a fresh visit | steps: Hit one mouth archer instead | pass: As MT2: the whole mine turns; hovering Nurg shows attack | new: True -- *added after the 1.0 classification*
- [ ] `MT4` (qa.md:6747) **NEW** where: Arrive by the crystal teleport from the east cave, no standing | steps: Fight the deep posts, then walk to the mouth | pass: The mouth pack and Nurg are **already hostile** (the report's case). Hit a deep guard far from the mouth first, so this also tests whether the turn reaches goblins away from you | new: True -- *added after the 1.0 classification*
- [ ] `MT5` (qa.md:6748) **NEW** where: First visit as a Chum, Blooded or Champion | steps: Walk the whole mine, both ends | pass: No goblin attacks; Nurg talks, and *"I wear the Khan's mark..."* still opens the mine | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `MT6` (qa.md:6749) **NEW** where: Same, after MT5 | steps: Hit any mine goblin | pass: The whole mine turns | new: True -- *added after the 1.0 classification*
- [ ] `MT7` (qa.md:6750) **NEW** where: Any save, Nurg's challenge | steps: *"Then your people can decide."* | pass: The fight reply now fires the shared turn before its combat orders | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `NW2` (qa.md:6757) **NEW** where: A save past the ring (`buggednomontaillou`), back at Sahar with the ring | steps: *"Which road north?"* | pass: *"<She points with her chin...>"*; Plains enabled; the open Montserrat quest (here *seek out the Crown of Thorns*) completes with 2,500 XP. Talk to her again: the reply is gone | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `NW3` (qa.md:6758) **NEW** where: After NW1 or NW2 | steps: Travel to the Plains, walk through the Mountain Pass | pass: Montaillou appears on the world map | new: True -- *added after the 1.0 classification*
- [ ] `NW7` (qa.md:6762) **NEW** where: Peaceful route, Cedric, Raphael, Amir or Javier | steps: Take the Montaillou reply | pass: The Plains is enabled if it was not already | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `MW2` (qa.md:6770) **NEW** where: Same, a fresh visit | steps: Come at the gate from the other side (the abbey door) | pass: He walks toward that side instead | new: True -- *added after the 1.0 classification*
- [ ] `MW4` (qa.md:6772) **NEW** where: Same, a fresh visit | steps: Come in from the Grove's back door (east) | pass: She walks toward the east side | new: True -- *added after the 1.0 classification*
- [ ] `MW5` (qa.md:6773) **NEW** where: Either scene | steps: Walk along the line between two quarters; and once, stand still the moment the speaker appears | pass: The scene runs once, not twice. If the speaker is blocked, the dialogue still opens within about 5 seconds, once | new: True -- *added after the 1.0 classification*
- [ ] `MW6` (qa.md:6774) **NEW** where: Sahar's first words | steps: Walk in (MW3), then on a fresh visit click her instead of walking into the sanctum | pass: Walking in: *"<She comes down off the reliquary's step to meet you...>"*. Clicked: vanilla's *"<She does not rise from the reliquary's step...>"* | new: True -- *added after the 1.0 classification*
- [ ] `MW7` (qa.md:6775) **NEW** where: Delivered as a prisoner (the escort route) | steps: Arrive at Sahar | pass: The escort's own arrival plays; the quarters stay off and nothing fires a second time | new: True -- *added after the 1.0 classification*
- [ ] `BH2` (qa.md:6784) **NEW** where: Same | steps: Take any route to `90 the book` and choose the book | pass: The conversation runs as `BU13`-`BU15` describe | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `BH3` (qa.md:6785) **NEW** where: Same | steps: Pick the fight (`70 combat`) | pass: He and the red goblins attack; hovering him now shows attack, and he can be hit and killed | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `CA2` (qa.md:6792) **NEW** where: Same, entering from the goblin hut side | steps: As CA1 | pass: As CA1: the hut entrance decides too | new: True -- *added after the 1.0 classification*
- [ ] `CA5` (qa.md:6795) **NEW** where: Same, after CA4 | steps: Hit one goblin | pass: The whole cave turns hostile, including goblins that spawn later | new: True -- *added after the 1.0 classification*
- [ ] `RW2` (qa.md:6803) **NEW** where: Same | steps: Hover and click a red goblin | pass: Talk cursor; one of four lines over him, e.g. *"The heir is at the back. Walk slowly, smooth thing."* | new: True -- *added after the 1.0 classification*
- [ ] `RW3` (qa.md:6804) **NEW** where: Same | steps: Hit one red goblin | pass: The whole tribe and Hrargrub turn hostile; hovering any of them shows attack | new: True -- *added after the 1.0 classification*
- [ ] `RW4` (qa.md:6805) **NEW** where: Same, a fresh visit | steps: Talk to Hrargrub and choose the fight | pass: As RW3: the tribe joins him | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `RW5` (qa.md:6806) **NEW** where: Same, a fresh visit | steps: Hand him the book (`BU15`) and walk the cave | pass: The red goblins stay peaceful (`BU17`) | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `HB1` (qa.md:6812) **NEW** where: Ravine Cave East, Hrargrub, as the Khan's Champion | steps: *"I am the Khan's Champion."*, then *"I will take it off."* | pass: *"Know what that costs before you say it twice..."* names the traitor title, the Khan and Grumdjum; nothing has changed yet (`savecheck.py save latest`: Goblin Champion still held) | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `HB2` (qa.md:6813) **NEW** where: Same | steps: *"I take off his mark. (You lose the Champion title and become a Goblin Traitor.)"* | pass: *"Good. <Red bows lower around you.>..."* then the book; the save now holds Goblin Traitor, and the Khan's Champion replies in the Warrens are gone | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `HB3` (qa.md:6814) **NEW** where: Same, a fresh visit | steps: *"Then I keep it."* / *"Let me think on it."* | pass: The fight, or he lets you walk out; no perk change | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `HB4` (qa.md:6815) **NEW** where: Same, after HB2 | steps: Settle the book | pass: Completes as `BU15`; no second Traitor message or error | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `HB5` (qa.md:6816) **NEW** where: Any route | steps: Read every line | pass: Plain goblin voice, one stage direction at most, the Khan always *Plumdjum*; the opening is a claimant's, not a complaint | new: True -- *added after the 1.0 classification*
- [ ] `OR1` (qa.md:6824) **NEW** where: Crossroads, a new character | steps: Kill Guard Esteban yourself, no contract | pass: Character sheet shows the **Enemy of the Knights Templar** title | new: True -- *added after the 1.0 classification*
- [ ] `OR2` (qa.md:6825) **NEW** where: Crossroads, goblin patrol leader | steps: Take the contract, kill Esteban, *"He does not breathe..."* | pass: Paid 450 as before; the title is granted | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `OR4` (qa.md:6827) **NEW** where: Same | steps: Take it | pass: *"Spare me your words. The goblins at the crossroads boast..."*, then *"Then I will go."* ends it; every open Knights Templar Initiation quest shows failed (`savecheck.py save latest`: `Fixt Templar Order Refused` = 1) | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `OR7` (qa.md:6830) **NEW** where: Armory, Sir Auric, a character from OR3 or OR6 | steps: Ask about the order; return with Benito dealt with | pass: No *"How can I become a knight?"*, no initiation task, no sewer or Benito turn-in | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `OR8` (qa.md:6831) **NEW** where: Cathedral, Javier, a character with neither the title nor the contract | steps: Walk the initiation from Auric's sponsorship to the knighting | pass: Unchanged: every vanilla reply, and 0.10.3's *"Sir Esteban is dead."* if he died some other way | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `JP1` (qa.md:6840) **NEW** where: Ether plane, Jameson, with Relican's Necromancer title | steps: Reach *"*If* I was properly motivated"* | pass: *"I did not come to ask, ghost. The dead answer to me now. Raise the bridge."* is offered above the insult | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `JP3` (qa.md:6842) **NEW** where: Same | steps: Take it, then *"Good. Now be silent."* | pass: *"<The spirit jerks, as if on a chain.>..."*; the bridge piece moves as on the shame route; Karma drops by 50 (`savecheck.py save latest` before and after) | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `JP4` (qa.md:6843) **NEW** where: Same, after JP3 | steps: Talk to him again | pass: `160` cannot be reached again: once the bridge is up, vanilla hides every *"There must be a way out"* that leads there, so the compel reply cannot be paid twice. *Reworded 0.99.60: it asked you to reach `160`, which cannot be done.* | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `NL1` (qa.md:6856) **NEW** where: Ravine Cave East, Butu's warbands | steps: Hover a band's leader; hit him | pass: **Butu War Leader**, not Goblin Striker | new: True -- *added after the 1.0 classification*
- [ ] `NL2` (qa.md:6857) **NEW** where: Same, Hrargrub | steps: Hover and talk to him | pass: **Hrargrub** in quick status and the conversation | new: True -- *added after the 1.0 classification*
- [ ] `NL3` (qa.md:6858) **NEW** where: Anywhere Snakebreed Vipers are | steps: Kill vipers until one drops a Venom Sac | pass: It lies on the ground as the Woodsman Liver, not the Lava Troll Hide; picked up, its inventory picture is unchanged | new: True -- *added after the 1.0 classification*
- [ ] `CW2` (qa.md:6865) **NEW** where: Same, after CW1 | steps: Gain a level | pass: The usual growth balloon, and the combat log adds *"<Your companions grow more dangerous, each in their own way.>"* once, not once per companion | new: True -- *added after the 1.0 classification*
- [ ] `CW3` (qa.md:6866) **NEW** where: Same, any melee companion | steps: Note their hits on one enemy type in the combat log, gain several levels, note again | pass: Hits are about 5% larger per level (10% for Lost Knight and Joan). **The floor every signature sits on**: if hits do not grow, damage percent does not reach companions | new: True -- *added after the 1.0 classification*
- [ ] `CW4` (qa.md:6867) **NEW** where: Fang or Ernesto | steps: Watch a fight before and after several levels | pass: Visibly faster swings | new: True -- *added after the 1.0 classification*
- [ ] `CW5` (qa.md:6868) **NEW** where: Goblin Girl or Grumdjum | steps: Hit a non-undead, non-snake enemy after a few levels | pass: Poison damage appears in their hits in the combat log | new: True -- *added after the 1.0 classification*
- [ ] `CW6` (qa.md:6869) **NEW** where: Fernand, Cervantes or the Knight of Saladin | steps: Several levels in, a long fight | pass: More critical hits than before, with bigger numbers. The weakest lever per point: if crits stay rare, raise `CriticalChance` in the can | new: True -- *added after the 1.0 classification*
- [ ] `CW7` (qa.md:6870) **NEW** where: Lost Knight | steps: Hurt him, then let him fight | pass: His health climbs as he lands blows | new: True -- *added after the 1.0 classification*
- [ ] `CW8` (qa.md:6871) **NEW** where: Grace | steps: Let enemies hit her | pass: Her attackers take damage back | new: True -- *added after the 1.0 classification*
- [ ] `CW9` (qa.md:6872) **NEW** where: Joan of Arc | steps: Let enemies hit her several levels in | pass: Her attackers sometimes burn (fire damage in the log); more often as levels pass | new: True -- *added after the 1.0 classification*
- [ ] `CW10` (qa.md:6873) **NEW** where: The War Golem, Diego, Darsh | steps: Several levels | pass: The Golem's shock and Smite's shock (Diego) or fire (Darsh) part grows faster than the rest | new: True -- *added after the 1.0 classification*
- [ ] `CW11` (qa.md:6874) **NEW** where: Ernesto | steps: Several levels, same enemy | pass: He misses less. His hit roll is two-handed, which his old growth never raised | new: True -- *added after the 1.0 classification*
- [ ] `CW12` (qa.md:6875) **NEW** where: New game | steps: Recruit any companion and gain a level, without opening the orders | pass: CW2's log line appears: the join script armed it | new: True -- *added after the 1.0 classification*
- [ ] `CW13` (qa.md:6876) **NEW** where: Any companion, a few levels after CW1 | steps: *"How are you holding up?"* | pass: After the usual lines, theirs only: *"Weapon damage: N%."* and their signature (*"Attack speed"*, *"Poison on each blow"*, *"Critical strikes"*, *"Life drain"*, *"Returns N% of physical damage"*, *"Burns attackers"* / *"Burn damage"*, or *"Fire power"* / *"Shock power"*). The numbers climb with each level. Before any growth: none of these lines (`build_companion_report_signature.py`) | new: True -- *added after the 1.0 classification*
- [ ] `PV1` (qa.md:6884) **NEW** where: La Calle Perdida | steps: Do not ask Pedro for the lever. Activate Relican's ring, then kill Pedro | pass: A small lever (`Rod Switch working Calle Top Island`) lies by his body. Use it on the northern island's switch: the rock moves into a bridge and the Lost Soul's island can be reached | new: True -- *added after the 1.0 classification*
- [ ] `PV2` (qa.md:6885) **NEW** where: Same, Inquisition route | steps: Bring the Inquisition in instead, without the lever, then kill Pedro | pass: As PV1 | new: True -- *added after the 1.0 classification*
- [ ] `PV3` (qa.md:6886) **NEW** where: Same | steps: Try the switch, ask Pedro for the lever (*"Have you found a small lever around here?"*) and take it. Then kill him | pass: He drops no second lever | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `PV4` (qa.md:6887) **NEW** where: Same | steps: Attack Pedro before ever talking to him, and kill him | pass: He drops the lever | new: True -- *added after the 1.0 classification*
- [ ] `GW1` (qa.md:6893) **NEW** where: Goblin Warrens, the reported quicksave | steps: Load it (Goblin Champion title, a Wielder). Talk to the Khan | pass: *"Great Khan, I would serve the Horde again. What does the war need?"* is offered and leads to the Esteban task (*"...beginning with that fool Guard Esteban"*) | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `GW2` (qa.md:6894) **NEW** where: Goblin Warrens, new game | steps: Bring the Khan the Everlasting as your first goblin service, then talk to him again | pass: The journal shows Goblin Champion and the combat log the Champion bonuses (Sneak +30, Poison Resistance +35). His greeting is *"...The Everlasting is mine because you brought it to me..."*, and the Horde-again reply is offered | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `GW3` (qa.md:6895) **NEW** where: Any goblin service | steps: Swear to the Wielders (or Templars, Inquisition, Saladin) first, then do a goblin service | pass: You keep your order (the journal and Cedric/Javier/Raphael/Amir treat you as before) and gain the goblin title. No goblin stat package is applied | new: True -- *added after the 1.0 classification*
- [ ] `GW4` (qa.md:6896) **NEW** where: Same, unaffiliated | steps: Do two goblin services without joining any order | pass: Chum, then Blooded, each with its bonuses; the log withdraws Chum's package as Blooded's lands | new: True -- *added after the 1.0 classification*
- [ ] `GW5` (qa.md:6897) **NEW** where: Goblin camp, a Champion | steps: Side with Butu's heir | pass: You become a Goblin Traitor (Fallen Champion if unaffiliated, title only if sworn). The goblin camp no longer greets you as a friend, and the Khan does not appear at Alamut | new: True -- *added after the 1.0 classification*
- [ ] `GW7` (qa.md:6899) **NEW** where: Ending | steps: GW6's character finishes the game | pass: The order's own epilogue slide plays, not the Horde's | new: True -- *added after the 1.0 classification*
- [ ] `VG1` (qa.md:6905) **NEW** where: Thieves' den, with companions, not a Thief Friend | steps: Walk up to the vault door man | pass: Your companions do not attack him. He talks (*"Halt! This area is off limits to outsiders."*) | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `VG2` (qa.md:6906) **NEW** where: Same | steps: Slip past him (Sneak 35), take the strongbox, bring it to Skulker | pass: Skulker pays 500 (the quiet offer) | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `VG3` (qa.md:6907) **NEW** where: Same | steps: Hit him once (force attack), then talk to him | pass: Only *"Then I am no outsider..."* and *"My mistake..."* are offered. Your companions now fight him | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `VG4` (qa.md:6908) **NEW** where: Same | steps: Talk past him, then let a companion hit him before you reach the vault; take the box to Skulker | pass: Skulker pays 400, not 500 | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `VG5` (qa.md:6909) **NEW** where: Same | steps: Pick the fight reply instead | pass: He and the den fight as before; Skulker pays 400 | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `RX2` (qa.md:6916) **NEW** where: Same | steps: Choose *"Do it yourself, then."* | pass: His crude bind (*"Empty? Then it is fortunate you brought it to a necromancer..."*), your Sceptre becomes the **Crude Sceptre of Bone** (+1, not +2, to each Thought and Tribal discipline on the sheet when equipped), Karma drops by 25, Create a Rod of Bone completes, and he moves on to the Herbalist. The scepter XP is paid once, when you answer him | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `RX3` (qa.md:6917) **NEW** where: Same | steps: Choose *"I will take it to the enchanter."* instead | pass: The conversation ends with the Sceptre still lifeless. The journal entry now says a mad enchanter beneath the well could bind it, or Relican will. The ether plane's binding (MR rows, EB rows) and Relican's return-dialogue bind both still work | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `RX5` (qa.md:6919) **NEW** where: Same | steps: Carry the spirited Sceptre when he asks | pass: *"I already have the Sceptre"* completes Create a Rod of Bone in the journal; the XP is paid once, at the Herbalist task | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `RX8` (qa.md:6922) **NEW** where: Ether plane | steps: Have the Enchanter bind it instead (the pact, MR rows) and hand it to Relican | pass: The full **Sceptre of Bone** (+2 to each discipline), no Karma from the bind itself; *"I have recovered the Sceptre of Bone."* completes the quest | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `EO1` (qa.md:6928) **NEW** where: Ether plane, the Enchanter | steps: The bargain (Barter 35): reach *"I shall let you live..."* | pass: *"My word was true, and I can do better than words..."* is offered beside *"Very well. Goodbye."*. It leads to the pact; he stays peaceful whichever you answer at *"Name this necromancer..."* | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `EO2` (qa.md:6929) **NEW** where: Same | steps: The crystal argument (no skill): reach *"I shall grant you your life to test your theory..."* | pass: The same pact reply is offered. Take it and refuse at *"Name this necromancer"*: you still have the Amulet of the Trapped Spirit | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `EO3` (qa.md:6930) **NEW** where: Same | steps: The lie (Speech 35, then 45): reach *"What can be done?!"* | pass: A third answer, *"There is one who could put you out of their reach..."*, leads straight to *"Relican. The name is younger than this prison..."* and the pact. He does not kill himself, and is peaceful afterwards | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `EO4` (qa.md:6931) **NEW** where: Same, after EO1-EO3 | steps: Finish the pact | pass: The MR rows' consequences (Karma, Marco, the boots, Jameson for a Templar) and the Ring, as from his second conversation | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `EO5` (qa.md:6932) **NEW** where: Same, not a Dark Wielder initiate | steps: EO1-EO3's moments | pass: No pact reply anywhere; the vanilla answers only | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `MV1` (qa.md:6938) **NEW** where: Montaillou inn, Machiavelli saved in Barcelona | steps: Talk to him | pass: *"I am a man of my word..."*, 500 gold, then his warning about the Old Man | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `MV2` (qa.md:6939) **NEW** where: Same | steps: Talk to him again, several times | pass: No more gold | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `MV3` (qa.md:6940) **NEW** where: Same, new game | steps: Talk to him after MV1 | pass: *"You again. I pay my debts once..."*. The ring and Montserrat replies are still offered when they apply | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `KC1` (qa.md:6946) **NEW** where: Dream plane | steps: Pass the physical trial (all four waves), then leave through the yellow crystal | pass: You wake in the Gate District. Amir treats you as a Favored One (*"Favored one"* greeting and his Montserrat replies), not as someone to retake the trial | new: True -- *added after the 1.0 classification*
- [ ] `KC2` (qa.md:6947) **NEW** where: Same | steps: Pass the riddle trial, then leave through the crystal | pass: As KC1 | new: True -- *added after the 1.0 classification*
- [ ] `KC3` (qa.md:6948) **NEW** where: Same | steps: Use the crystal mid-fight, before winning | pass: A failure, as before: Amir offers the retake | new: True -- *added after the 1.0 classification*
- [ ] `KC4` (qa.md:6949) **NEW** where: Same | steps: Fail once (KC3), retake, win the fight, leave by the crystal | pass: As KC1: the earlier failure is cleared | new: True -- *added after the 1.0 classification*
- [ ] `MR1` (qa.md:6955) **NEW** where: Ether plane | steps: Get Jameson and Marco to build the bridge, refuse Marco's boots, then spare the Enchanter (the crystal argument: *"I have come to tell you how you can escape this place."*). Go back to Marco | pass: He opens with *"I felt you cross my bridge, traveler..."*. Answer *"He has suffered enough here..."* and his usual conversation follows, boots offer included. Talk again: his normal greeting | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `MR2` (qa.md:6956) **NEW** where: Same, wearing his boots | steps: Take the boots first, then spare the Enchanter | pass: As the conversation closes the boots say *"He lives, then. Well..."*. Nothing else changes | new: True -- *added after the 1.0 classification*
- [ ] `MR3` (qa.md:6957) **NEW** where: Same, a Dark Wielder initiate, boots in the pack (not worn) | steps: Spare him, talk to him again and make the pact (*"He will have your service..."*) | pass: The boots say *"No. I will walk a thousand leagues with you..."*. Marco Polo's Boots are gone and a pair of **Walking Boots** is in your pack (no bonuses, *"Ordinary walking boots, well travelled and empty..."*). Karma down 50 | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `MR4` (qa.md:6958) **NEW** where: Same as MR3, **boots worn** | steps: Make the pact | pass: **The row the swap is about.** Either the worn boots are replaced by Walking Boots, or they stay on and **no** Walking Boots appear. Never both pairs. Report which: if they stay, the swap needs the perk fallback | new: True -- *added after the 1.0 classification*
- [ ] `MR5` (qa.md:6959) **NEW** where: Same, no boots taken | steps: Make the pact, then go to Marco | pass: He opens with *"You gave him a master..."*; the only answer is *"Then stay here with him."*, and every later click gives the same. No favour, no boots | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `MR6` (qa.md:6960) **NEW** where: Same, a Templar | steps: Make the pact, then walk to the exit crystal | pass: A whisper: *"<A voice, barely there.> So. I gave up my voice for that bridge..."*, once | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `MR7` (qa.md:6961) **NEW** where: Same, not a Templar | steps: As MR6 | pass: No whisper | new: True -- *added after the 1.0 classification*
- [ ] `MR8` (qa.md:6962) **NEW** where: Same, after MR3 | steps: Walk to a map where Marco would comment (the Mountain Pass, Alamut, Montaillou) | pass: Silence: the Walking Boots are not his | new: True -- *added after the 1.0 classification*
- [ ] `SS1` (qa.md:6970) **NEW** where: Temple District, then Gate District | steps: Be knighted by Lord Javier. Then pass the Dream Djinni's trial, either test, and accept Amir's invitation (*"Of course, I will accompany you."*) | pass: The Cathedral scene runs Javier's welcome to **Amir and the Knights of Saladin** (*"Amir, we are honored..."*), continues to Amir's lines and ends, and control returns. It does not stop after Javier's first line | new: True -- *added after the 1.0 classification*
- [ ] `SS2` (qa.md:6971) **NEW** where: Same | steps: After SS1, check the journal and talk to Amir | pass: The Saladin route continues (Travel to Montserrat) | new: True -- *added after the 1.0 classification*
- [ ] `SS3` (qa.md:6972) **NEW** where: Cathedral, Templar only | steps: A Templar who never did the Djinni's trial: take Javier's route to the Cathedral | pass: The Templar summit plays as before | new: True -- *added after the 1.0 classification*
- [ ] `SS4` (qa.md:6973) **NEW** where: Cathedral, Saladin only | steps: A Saladin initiate with no other faction: accept Amir's invitation | pass: The Saladin summit plays as before (0.80.1's `SA` rows) | new: True -- *added after the 1.0 classification*
- [ ] `AC1` (qa.md:6981) **NEW** where: Doomed Plateau, a map not yet entered | steps: Fight the Bonecaller in melee range | pass: It swings (two different swings over a few attacks). No **GRANNY MODEL** image at any point | new: True -- *added after the 1.0 classification*
- [ ] `AC2` (qa.md:6982) **NEW** where: Same | steps: Let it hit you | pass: Its swings deal damage; the combat log shows its hits | new: True -- *added after the 1.0 classification*
- [ ] `AC3` (qa.md:6983) **NEW** where: Same, Tough and Super tiers (higher party mojo) | steps: As AC1 | pass: As AC1 | new: True -- *added after the 1.0 classification*
- [ ] `AC4` (qa.md:6984) **NEW** where: Nostradamus, the Hujark General | steps: Turn him hostile and stand next to him | pass: He plays a casting gesture when he attacks, never the **GRANNY MODEL** image. Note whether his blows deal damage (unknown before testing) | new: True -- *added after the 1.0 classification*
- [ ] `CZ1` (qa.md:6992) **NEW** where: Main menu | steps: Open the credits, or finish the game | pass: After Interplay's team, a **Lionheart Fixt** section: *Restoration, Implementation and Design*, Eric Heitmuller (EricHype); then *Bug Reports and Playtesting* with ten names; then a thanks to Litmanen | new: True -- *added after the 1.0 classification*
- [ ] `CZ2` (qa.md:6993) **NEW** where: Same | steps: Watch to the end | pass: The third-party logos (Bink, Pixomatic, Granny, zlib, Alienware) and the closing Lionheart logo and copyright still follow. Nothing of the original credits is missing | new: True -- *added after the 1.0 classification*
- [ ] `CZ3` (qa.md:6994) **NEW** where: Same | steps: Read the headers | pass: Formatted like the original roles: header and role lines underlined, names centred | new: True -- *added after the 1.0 classification*
- [ ] `PZ2` (qa.md:7006) **NEW** where: Same | steps: Let her cast, several times | pass: She plays a casting animation every time. **No "GRANNY MODEL" placeholder, no crash.** This is the row the fix exists for | new: True -- *added after the 1.0 classification*
- [ ] `PZ3` (qa.md:7007) **NEW** where: Same | steps: Fight her to death, and let her be hit along the way | pass: Hit and death animations play. She does not freeze in a T-pose | new: True -- *added after the 1.0 classification*
- [ ] `PZ4` (qa.md:7008) **NEW** where: **Regression**, Barcelona, any street with townswomen, after PZ1 in the same session | steps: Look at the townswomen | pass: They still wear their own clothes. The copy is named `Priestess` in its manifest's `Body` slot and its `Short Name`, so nothing should tie the two; if a townswoman shows the navy robe, report it | new: True -- *added after the 1.0 classification*
- [ ] `IC1` (qa.md:7017) **NEW** where: Port District, the Morales murder solved | steps: Get Isabella to confess (Speech 40, *"against England"*), then reach `01 Outside Shrine` | pass: **She is not there.** No ambush at the entrance before Sir Roger Templeton | new: True -- *added after the 1.0 classification*
- [ ] `IC2` (qa.md:7018) **NEW** where: Same character | steps: Tell the ghost of Morales, then reach the Shrine | pass: Still absent. The quest completing does not bring her back | new: True -- *added after the 1.0 classification*
- [ ] `IC3` (qa.md:7019) **NEW** where: **Regression**, report her to the Duke instead | steps: Reach the Shrine | pass: Absent, as before | new: True -- *added after the 1.0 classification*
- [ ] `IC4` (qa.md:7020) **NEW** where: **Regression**, keep her secret | steps: Reach the Shrine | pass: She is there and friendly (*"First you spared me in Barcelona..."*), and can join | new: True -- *added after the 1.0 classification*
- [ ] `IC5` (qa.md:7021) **NEW** where: **Regression**, take her bribe, or never solve the murder | steps: Reach the Shrine | pass: She is there and hostile (*"I will settle the score with you"*), as before. Only the arrest routes changed | new: True -- *added after the 1.0 classification*
- [ ] `EP1` (qa.md:7029) **NEW** where: The trapped ether plane, the Enchanter met | steps: Win the contest (*"Very well. I shall see if I can open the portal..."*) | pass: The crystal's sound plays as he calms. Click the `Teleporter Crystal`: it takes you out | new: True -- *added after the 1.0 classification*
- [ ] `EP2` (qa.md:7030) **NEW** where: Same | steps: Barter with him instead (`45 Barter 3`) | pass: Same: the crystal works | new: True -- *added after the 1.0 classification*
- [ ] `EP3` (qa.md:7031) **NEW** where: Same | steps: Make the Fixt pact for Relican | pass: Same: the crystal works, and the pact still holds (he is not hostile) | new: True -- *added after the 1.0 classification*
- [ ] `EP4` (qa.md:7032) **NEW** where: **Regression**, same | steps: Kill him instead | pass: The crystal works, as before. No doubled sound or second teleporter | new: True -- *added after the 1.0 classification*
- [ ] `EP5` (qa.md:7033) **NEW** where: **Regression**, Marco's route | steps: Take Marco's portal out before meeting the Enchanter | pass: Works as before | new: True -- *added after the 1.0 classification*
- [ ] `RV1` (qa.md:7041) **NEW** where: La Calle Perdida, a Dark Wielder who has started Relican's tasks | steps: Ask *"What of Leonardo...?"*, then *"I will go to him."* | pass: The quest starts. Talk to Relican again: **the Leonardo question is gone** | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `RV2` (qa.md:7042) **NEW** where: Same, after turning Leonardo (he gives his word) | steps: Report *"Leonardo will not stand against you..."* | pass: The quest completes and pays XP, once. Talk again: the report reply is gone, and the Leonardo question has not come back | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `RV3` (qa.md:7043) **NEW** where: Same, Leonardo refuses instead | steps: Report *"Leonardo refused you..."* | pass: The quest completes, once. Talk again: neither reply is offered | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `RM2` (qa.md:7054) **NEW** where: Same | steps: Pick *"Tell me more about the tasks."* | pass: The tasks recap still works | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `RM3` (qa.md:7055) **NEW** where: Same, with Leonardo turned or refused but not yet reported | steps: Click Relican | pass: The Leonardo report is offered and pays once (`RV2`/`RV3`) | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `RM4` (qa.md:7056) **NEW** where: Same | steps: Look for *"Let us talk about the events that transpired in the Church."* | pass: **Not offered**, once its quest is complete. If it appears and pays XP again, report it | new: True -- *added after the 1.0 classification*
- [ ] `RO1` (qa.md:7066) **NEW** where: A **new game**, the ring used in La Calle Perdida | steps: Travel to Slave Pit Exterior | pass: **No Relican there.** He is only in La Calle Perdida | new: True -- *added after the 1.0 classification*
- [ ] `RO2` (qa.md:7067) **NEW** where: A save **already past** the ring, Relican still at the Slave Pit | steps: Talk to Relican in La Calle Perdida, end with *"Goodbye."*, then travel to Slave Pit Exterior | pass: He is gone from the Slave Pit | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `RO3` (qa.md:7068) **NEW** where: Same as RO2, a fresh copy | steps: Ask *"Tell me more about the tasks."* instead, then go | pass: Gone as well | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `RO4` (qa.md:7069) **NEW** where: **Regression**, double-cross Relican (refuse the ring) | steps: Return to Slave Pit Exterior | pass: He is there and attacks (*"You have betrayed the wrong person!"*), as before | new: True -- *added after the 1.0 classification*
- [ ] `RO5` (qa.md:7070) **NEW** where: **Regression**, after RO1 or RO2 | steps: Carry on the Dark Wielder tasks in La Calle Perdida | pass: Relican there still talks and gives tasks | new: True -- *added after the 1.0 classification*
- [ ] `AX2` (qa.md:7079) **NEW** where: Same | steps: Kill a Tough and a Super | pass: 152 each, the same as the base tier, as vanilla families do | new: True -- *added after the 1.0 classification*
- [ ] `AX3` (qa.md:7080) **NEW** where: **Regression**, the Wounded Assassin in the hall | steps: Kill him instead of sparing him | pass: **No XP**, deliberately | new: True -- *added after the 1.0 classification*
- [ ] `AX4` (qa.md:7081) **NEW** where: **Regression**, the snakebreed in the same fights | steps: Kill some | pass: 111 or 152, unchanged | new: True -- *added after the 1.0 classification*
- [ ] `HA1` (qa.md:7089) **NEW** where: Act 5, sided with the Hujark | steps: Hover over and click a Hujark warrior | pass: A **talk** cursor, and he shouts a battle cry (*"Death to the Druid invaders!"*, *"Nostradamus, we shall save you!"*...). He is not attacked | new: True -- *added after the 1.0 classification*
- [ ] `HA2` (qa.md:7090) **NEW** where: Same, a fight with the English nearby | steps: Cast an area spell (Fire Circle, Ice Ring) over Hujark and English together | pass: **The row that decides this release.** The English are hit; the Hujark are not. If the Hujark still take damage, report it: area spells are not filtering on `Enemy` | new: True -- *added after the 1.0 classification*
- [ ] `HA3` (qa.md:7091) **NEW** where: Same, with companions | steps: Watch a fight | pass: Your companions fight the English and leave the Hujark alone | new: True -- *added after the 1.0 classification*
- [ ] `HA4` (qa.md:7092) **NEW** where: Same | steps: Force attack (K) one Hujark | pass: He fights back, and passage is revoked: on later maps the Hujark spawn hostile, and the ones already standing can be clicked to attack again | new: True -- *added after the 1.0 classification*
- [ ] `HA5` (qa.md:7093) **NEW** where: Huko's safe conduct (bought), not allied | steps: Click a Hujark | pass: The same talk cursor and battle cry: safe conduct stands them down too | new: True -- *added after the 1.0 classification*
- [ ] `HA6` (qa.md:7094) **NEW** where: **Regression**, no deal with the Hujark | steps: Click one | pass: He fights, as before | new: True -- *added after the 1.0 classification*
- [ ] `HA7` (qa.md:7095) **NEW** where: Allied, a map with Hujark acolytes | steps: Watch the log | pass: The ward message may still show. It only matters while they are hostile | new: True -- *added after the 1.0 classification*
- [ ] `SX2` (qa.md:7104) **NEW** where: Same | steps: Force attack (K) one | pass: **Every snakebreed on that map turns hostile** and comes for you, not only the one hit. Before this, K did nothing | new: True -- *added after the 1.0 classification*
- [ ] `SX3` (qa.md:7105) **NEW** where: Same, after SX2 | steps: Click any of them | pass: An ordinary attack, as with any enemy | new: True -- *added after the 1.0 classification*
- [ ] `SX4` (qa.md:7106) **NEW** where: Druid Council 2, Sahar's word given | steps: Force attack one | pass: `truce broken` as before, **with** its karma penalty: you broke your word | new: True -- *added after the 1.0 classification*
- [ ] `SX5` (qa.md:7107) **NEW** where: Druid Council 2 or 1, calmed **without** a word given | steps: Force attack one | pass: All turn, and **no** karma change (`KM5`) | new: True -- *added after the 1.0 classification*
- [ ] `SX7` (qa.md:7109) **NEW** where: **Regression**, `4 Undercroft` | steps: Play through the cellar | pass: Unchanged. One field was respelled to vanilla's `Categories to add`, and the creature it touches now really gains its category, if it did not before | new: True -- *added after the 1.0 classification*
- [ ] `HT1` (qa.md:7117) **NEW** where: Act 5, sided with the Hujark, `02 Clan of the Hand A` | steps: Walk the map | pass: Some Hujark camps are fighting English soldiers; others have **no English at all** and the Hujark simply stand guard. Roughly every other camp | new: True -- *added after the 1.0 classification*
- [ ] `HT2` (qa.md:7118) **NEW** where: Same, the caves (`07`-`09`) | steps: Listen | pass: Noticeably quieter than before. **Judge it**: if it is still a wall of screaming, say so | new: True -- *added after the 1.0 classification*
- [ ] `HT3` (qa.md:7119) **NEW** where: Same | steps: Fight through to the seer | pass: The act still plays as a war: there are English to fight on every map but the seer's room | new: True -- *added after the 1.0 classification*
- [ ] `HT4` (qa.md:7120) **NEW** where: **Regression**, `05 Nostrodomus Demesne` | steps: Reach the seer on the Hujark route | pass: His scene plays as before; the room's English twin is untouched | new: True -- *added after the 1.0 classification*
- [ ] `HT5` (qa.md:7121) **NEW** where: **Regression**, side with the English, or with nobody | steps: Play act 5 | pass: Unchanged: the twins never spawn on those routes | new: True -- *added after the 1.0 classification*
- [ ] `GZ1` (qa.md:7130) **NEW** where: A **new** character | steps: Serve the goblins through all three ranks | pass: Chum, then Blooded, then Champion, each once, as before | new: True -- *added after the 1.0 classification*
- [ ] `GZ2` (qa.md:7131) **NEW** where: Export GZ1's character as a **Chum** (or higher) and start a new game with it | steps: Note the perk sheet and stats, then complete a goblin service | pass: **No new rank, no second Goblin Chum perk**, and the stats do not rise. The title and bonuses carried in are kept | new: True -- *added after the 1.0 classification*
- [ ] `GZ3` (qa.md:7132) **NEW** where: Same imported character | steps: Join Butus's line (the traitor route) | pass: No Goblin Traitor perk is granted in this game | new: True -- *added after the 1.0 classification*
- [ ] `GZ4` (qa.md:7133) **NEW** where: **Regression**, a new character on the traitor route | steps: Join Butus's line at each rank | pass: The traitor perk and faction as before | new: True -- *added after the 1.0 classification*
- [ ] `GZ5` (qa.md:7134) **NEW** where: **The export facts.** Export a Chum and re-import, before any service | steps: Read the character sheet | pass: Note whether poison resistance and carry weight came across, and whether a goblin faction is shown. Record it in `engine-notes.md`: it settles what export keeps | new: True -- *added after the 1.0 classification*
- [ ] `PI1` (qa.md:7142) **NEW** where: Goblin Warrens, the woodcutter dead, his liver carried, the Goblin Girl met | steps: Talk to her, give her the liver | pass: After *"Don't leave town, I'll be right back!"* the conversation closes and the screen fades to black for about two seconds. It fades back up and she opens *"Here, I baked you a pie..."* on her own, with no click | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `PI2` (qa.md:7143) **NEW** where: Same | steps: Take the pie, by either the plain reply or the PE/Outwit one | pass: The pie is in your inventory, once | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `PI3` (qa.md:7144) **NEW** where: Same, after PI2, turning down her follow offer | steps: Click her again, and once more after leaving the map and coming back | pass: Both times *"You came back! Did you eat the pie yet?..."*, never *"How many innocents did you kill?..."* | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `PI4` (qa.md:7145) **NEW** where: Same | steps: Pick *"Right behind me, then."* in that greeting | pass: She joins the party | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `PI7` (qa.md:7148) **NEW** where: **Regression**, after PI3 | steps: Provoke the goblins into a fight | pass: She can still be attacked with force attack | new: True -- *added after the 1.0 classification*
- [ ] `MK1` (qa.md:7156) **NEW** where: House of Ilk, Machiavelli's quest accepted, the ambush sprung | steps: Kill the leader (the tough one nearest the door) **first**, then the other three | pass: When the last one falls, Machiavelli's click opens *"Thank you for saving me, you have certainly earned your payment."* (`200`), not *"Help me! Stop these assassins!"*, and the reward and quest completion follow | new: True -- *added after the 1.0 classification*
- [ ] `MK2` (qa.md:7157) **NEW** where: Same, a fresh try | steps: Kill the leader **last** | pass: The same: `200`, reward, quest complete | new: True -- *added after the 1.0 classification*
- [ ] `MK3` (qa.md:7158) **NEW** where: Same | steps: Click Machiavelli while one snakebreed still lives | pass: *"Help me! Stop these assassins!"* as before. The quest does not complete early | new: True -- *added after the 1.0 classification*
- [ ] `MK4` (qa.md:7159) **NEW** where: **Regression** | steps: Let Machiavelli die in the fight | pass: The quest fails as before, and no reward is paid | new: True -- *added after the 1.0 classification*
- [ ] `SY2` (qa.md:7168) **NEW** where: Same, holding the potion | steps: Return conversation | pass: *"Your brother sent me to free you."* is there and still frees him | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `SY4` (qa.md:7170) **NEW** where: **Regression** | steps: Press Escape in the return conversation | pass: The same reply it picked before this change | new: True -- *added after the 1.0 classification*
- [ ] `DC1` (qa.md:7178) **NEW** where: Inquisition Pit3, Faust freed from his cell and sent to the Daeva of Pain | steps: Watch the scene | pass: The view settles above where it used to. The Daeva's *"What a fool! Power corrupts..."* is readable from its **first line**, top edge on screen | new: True -- *added after the 1.0 classification*
- [ ] `DC2` (qa.md:7179) **NEW** where: Same scene | steps: Watch Faust's line before it | pass: *"I have done as you requested..."* and Faust himself are still on screen | new: True -- *added after the 1.0 classification*
- [ ] `DC3` (qa.md:7180) **NEW** where: **Regression** | steps: Let the scene finish | pass: The Daeva teleports away and the camera returns to the party as before | new: True -- *added after the 1.0 classification*
- [ ] `RK2` (qa.md:7182) **NEW** where: The first time the shop opens after install | steps: Look at the stock | pass: About a second's pause, then **magic** stock: potions, scrolls, rings or amulets or wands, a few weapons and armour. No plain Battle Axe | new: True -- *added after the 1.0 classification*
- [ ] `RK3` (qa.md:7183) **NEW** where: Close and reopen at once | steps: Compare | pass: The same items, not a fresh roll | new: True -- *added after the 1.0 classification*
- [ ] `ER1` (qa.md:7194) **NEW** where: Finish the game with Ernesto alive, having travelled with him | steps: Watch the end slides | pass: After Fang's slot, Ernesto stands on the stage and *"Ernesto went home to Barcelona, as he had always meant to..."* plays | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `ER2` (qa.md:7195) **NEW** where: Ernesto died in your party | steps: Finish the game | pass: *"Ernesto died in a bout he had never been told was real..."* instead | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `ER3` (qa.md:7196) **NEW** where: Never freed him, or freed him and sent him home | steps: Finish the game | pass: No Ernesto slide, and the series runs straight on to the next one | new: True -- *added after the 1.0 classification*
- [ ] `ER5` (qa.md:7198) **NEW** where: **Regression** | steps: Finish with Fang and the Golem | pass: Their slides and figures are unchanged, and the series reaches the credits | new: True -- *added after the 1.0 classification*
- [ ] `FK9` (qa.md:7206) **NEW** where: Felipe, after striking or handing over his daughter, Speech 40 or more | steps: *"I searched the forest and found nothing. I am sorry. <Lie>"* | pass: *"<His shoulders drop.> Then she is gone. Thank you for looking. Few strangers would have."* Next visit he greets you as a friend, and the Darkwood is still on offer | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `FK10` (qa.md:7207) **NEW** where: The same, Speech under 40 | steps: The same lie | pass: *"<He looks at you a long time.> You are lying. It is all over you..."*; next visit is the angry greeting, as FK1 | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `FK12` (qa.md:7209) **NEW** where: Woodcutter Forest **not entered yet**, level 8-10 with companions, on Rakeb's eyes quest | steps: Fight Felipe | pass: A real fight: about 150 HP and armor 140, so it takes several rounds, and his axe lands for 5-12. He can still be beaten without dying | new: True -- *added after the 1.0 classification*
- [ ] `FK13` (qa.md:7210) **NEW** where: The same, a level 5 character alone | steps: Fight Felipe | pass: Hard but survivable with potions; if it is not, his numbers are too high | new: True -- *added after the 1.0 classification*
- [ ] `FK14` (qa.md:7211) **NEW** where: FK9-FK11 | steps: Read his answers | pass: Neither node 31 nor 34 mentions the cave; both end with *"Begone..."* | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `GG4` (qa.md:7212) **NEW** where: Mongol Camp, welcomed, Darsh quest active | steps: At the gate greeting, *"I have come to find Inquisitor Darsh."* | pass: *"<The guard shrugs.> The priest? He sits in our pens. The shaman Rakeb set his price..."*. The camp does **not** turn hostile, and later crossings are silent | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `GG5` (qa.md:7213) **NEW** where: **Regression**: a new character, at the first challenge | steps: *"I have come to find Inquisitor Darsh."* from the challenge | pass: Still *"you may join him...In our slave pens!"* and the fight, as vanilla | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `FK1` (qa.md:7223) **NEW** where: Felipe, after striking or handing over his daughter at Scar Ravine | steps: *"I am the reason she did not come home."*, leave, talk again | pass: *"What do you want? What do you think I have to say to *you*?"*, and the only replies are *"<Leave him alone.>"* and, if Rakeb's quest is on, the eyes-and-liver one. No *"Hello again, friend"* | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `FK2` (qa.md:7224) **NEW** where: The same, with the lie | steps: *"I searched the forest and found nothing."*, leave, talk again | pass: As FK1 | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `FK5` (qa.md:7227) **NEW** where: Woodcutter Forest not yet entered, on Rakeb's eyes quest | steps: Let a companion land the killing blow on Felipe | pass: The log shows the eyes and the liver added to **your** inventory, and Darkwood drops as before | new: True -- *added after the 1.0 classification*
- [ ] `FK7` (qa.md:7229) **NEW** where: Holding the eyes and liver yourself, devil fish done | steps: Talk to Rakeb | pass: *"I have the woodsman's eyes and liver."* is the first reply, not three nodes into the job pitch. The companion reply is **not** offered | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `FK8` (qa.md:7230) **NEW** where: Goblin Warrens not yet entered, devil fish done, holding the eyes | steps: Talk to Rakeb | pass: He opens with his return greeting and the turn-in, not *"I knew you would return. I have a job for you."* | new: True -- *added after the 1.0 classification*
- [ ] `KG1` (qa.md:7237) **NEW** where: Titan Village | steps: Let a companion land the killing blow on a Titan | pass: The log shows his stone heart added to **your** inventory | new: True -- *added after the 1.0 classification*
- [ ] `KG2` (qa.md:7238) **NEW** where: Troll Pit, with the peace broken | steps: Let a companion kill the troll chief | pass: The Lava Troll Hide is in your inventory, and Quinn takes it | new: True -- *added after the 1.0 classification*
- [ ] `KG3` (qa.md:7239) **NEW** where: Mongol Camp, on *Slay the Goblins for the Savage Heart* | steps: Let companions take most of the kills | pass: Their kills count: the quest advances after 12 goblins whoever killed them, and Goblin Slayer lands on you | new: True -- *added after the 1.0 classification*
- [ ] `KG4` (qa.md:7240) **NEW** where: Goblin Warrens, on the same quest | steps: As KG3 | pass: As KG3 | new: True -- *added after the 1.0 classification*
- [ ] `KG5` (qa.md:7241) **NEW** where: A merchant, in a map not entered (e.g. Weng Choi's shop) | steps: Let a companion kill him | pass: **You** get Merchant Slayer | new: True -- *added after the 1.0 classification*
- [ ] `KG6` (qa.md:7242) **NEW** where: Woodcutter Forest | steps: Let a companion kill Felipe | pass: -50 karma lands on you | new: True -- *added after the 1.0 classification*
- [ ] `KG7` (qa.md:7243) **NEW** where: **Regression**: any of the above | steps: Land the killing blow yourself | pass: Exactly as before: one item, one title, one count | new: True -- *added after the 1.0 classification*
- [ ] `EC2` (qa.md:7250) **NEW** where: EC1 | steps: Level up again | pass: One balloon and one set of gains per level, not two | new: True -- *added after the 1.0 classification*
- [ ] `EC4` (qa.md:7252) **NEW** where: Ernesto in a fight | steps: Let him take damage | pass: His name reads *Ernesto (Injured)*, then *(Badly Injured)*, then *(Near Death)*, and goes back to *Ernesto* as he heals | new: True -- *added after the 1.0 classification*
- [ ] `EC5` (qa.md:7253) **NEW** where: **Regression** | steps: Level up with Fang or Cervantes along | pass: Their balloons and gains are unchanged | new: True -- *added after the 1.0 classification*
- [ ] `GG1` (qa.md:7259) **NEW** where: Mongol Camp, already let through the gate | steps: Walk to the Warrens and back | pass: *"Greetings goblin friend. What do you want?"* at most once; choose *"Nothing today."* and every later crossing, both ways, is silent | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `GG2` (qa.md:7260) **NEW** where: The same, Speech 40 | steps: Choose *"I have come to seek an audience with your great leader."* | pass: The Khan line plays, and later crossings are silent | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `GG3` (qa.md:7261) **NEW** where: **Regression**: a new character at the gate | steps: Walk up to the camp | pass: The vanilla challenge (*"Conversation Start Gob 1"*) still plays the first time, and its replies still let you through or start the fight | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `GX1` (qa.md:7270) **NEW** where: Main sewer, before taking any job from Juanita | steps: Enter from the Port District, then from the Temple District | pass: No runner at either entrance | new: True -- *added after the 1.0 classification*
- [ ] `GX2` (qa.md:7271) **NEW** where: After Juanita gives you *Help the Thieves Destroy the Beggars Guild* | steps: Enter from the Port District | pass: A **Guild Runner** stands just beside where you arrive, on open floor, not in a wall. He talks, he does not fight | new: True -- *added after the 1.0 classification*
- [ ] `GX3` (qa.md:7272) **NEW** where: The same, from the Temple District | steps: - | pass: A second runner beside that arrival point | new: True -- *added after the 1.0 classification*
- [ ] `GX4` (qa.md:7273) **NEW** where: Talk to either, with 5 gold or more | steps: *"Take me to Juanita."* | pass: 5 gold gone, and you arrive in the Thieves' Congregation within sight of Juanita, with your companions. Nothing in the den reacts to how you arrived | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `GX6` (qa.md:7275) **NEW** where: Refuse Juanita (*"I'll not kill for you again"*), then enter again | steps: - | pass: The runners are gone | new: True -- *added after the 1.0 classification*
- [ ] `GX7` (qa.md:7276) **NEW** where: **Regression** | steps: Enter from the Port District | pass: It still autosaves on arrival. From the Temple District, the entrance thief and beggar battle still starts as before | new: True -- *added after the 1.0 classification*
- [ ] `TT1` (qa.md:7285) **NEW** where: Sewers, the entrance troll | steps: Ask about the lost boy | pass: One short answer in the drones' grammar: *"Small one. Yes. Is in the deep. Not my rock to give. You talk to chief..."* It still says where the chief is and that his people will not touch you | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `TT2` (qa.md:7286) **NEW** where: The Troll Pit, the chief | steps: Walk every branch: the boy, the ore, the field, Enrique, the bell | pass: Every line short, plain, and his. Every fact still there: the 200 price, iron in daylight from the same man, Enrique's name, the rite. No line runs past two or three sentences | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `TT3` (qa.md:7287) **NEW** where: The old chief's field | steps: Look, count, and the three looks | pass: Short narration of what you see. *"Thirteen."* and the wererats-and-thieves inference still there | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `TT4` (qa.md:7288) **NEW** where: **The reported bug.** The ore chest, peace held, not paid, first visit to the pit | steps: Open it | pass: It **does not open**. The chief says *"Not yours. You pay first."* over his head, and stays where he is. Nobody turns hostile | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `TT5` (qa.md:7289) **NEW** where: The same | steps: Open it again | pass: The chief, still standing where he was, speaks: *"That is ours. I told you."* One reply, a fight icon. Then the trolls attack. He never vanishes and no other troll appears in his place | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `TT6` (qa.md:7290) **NEW** where: After paying (`102 word carried`) | steps: Open the chest | pass: It opens, as before. No warning | new: True -- *added after the 1.0 classification*
- [ ] `TT7` (qa.md:7291) **NEW** where: **Regression.** Fought in, no peace | steps: Open the chest | pass: A plain chest, as before | new: True -- *added after the 1.0 classification*
- [ ] `TT8` (qa.md:7292) **NEW** where: **Regression.** Peace held, walk onto the old chief's field after desecrating it | steps: - | pass: The desecration scene still plays there, in the new short text | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `TT9` (qa.md:7293) **NEW** where: Sewers entrance troll, the wererats finished by **any** of the three routes (cured, beggar master killed, guild destroyed with the thieves) | steps: *"The wererats are finished. The beggars' guild is done."* | pass: He makes the connection himself (*"Wererats gone? They take Trolls. In the dark."*), sends you to the chief, and the peace holds. **No hide.** The reply now shows without Quinn's errand too | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `TT10` (qa.md:7294) **NEW** where: The chief, Quinn's hide errand open, wererats finished, Enrique **not** spoken to | steps: *"...I am asking you for one."* | pass: `134 the hide owed`: he treats it as a heavy thing, then gives one Lava Troll Hide. Only one hide reply shows at a time; with Speak for the Trolls done it is the old `133` | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `TT11` (qa.md:7295) **NEW** where: The chief, Tomas still held, **no** Slayer of Innocents | steps: *"Keep him. Nobody up there will miss one beggar boy..."* | pass: `135`: contempt, then **150 gold**, karma **-75**. Afterwards the chief's *"I am looking for a human child"* reply is gone | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `TT12` (qa.md:7296) **NEW** where: After TT11, Marisol | steps: Talk to her | pass: A new answer, *"He is dead. The trolls had him."*: she runs, and **Find the Lost Boy Tomas fails**. *"Yes, I found him"* does not show | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `TT17` (qa.md:7301) **NEW** where: **The double-cross**, a Troll Pit not yet entered | steps: TT11, then search out and open Tomas's chamber (`secret door1`) | pass: The rescue plays exactly as before: the camera, *"Finally!"*, he walks out. As control returns, the chief says *"Coin, and the small one. Both."* and every troll attacks. The 150 gold stays, and so does the -75 karma | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `TT19` (qa.md:7303) **NEW** where: **Negative.** Pay the 200 or talk him down, then open the chamber | steps: - | pass: The rescue, and no troll reaction. Only a sold silence makes freeing him theft | new: True -- *added after the 1.0 classification*
- [ ] `WL1` (qa.md:7312) **NEW** where: **The reported bug.** Lake, Plains or Barcelona Coast, first visit | steps: Walk in and wait a minute, far from any goblins | pass: **No** "Their war leader is dead" line. Before, a band out of sight had no leader yet and the timer called him dead | new: True -- *added after the 1.0 classification*
- [ ] `WL2` (qa.md:7313) **NEW** where: The same map | steps: Find a band with a Goblin War Leader and kill him | pass: The line appears **once, when he dies**. His band **breaks off at once**: they stop attacking and your companions stop chasing them. About **6 seconds** later they come back at you, moving and swinging slower | new: True -- *added after the 1.0 classification*
- [ ] `WL3` (qa.md:7314) **NEW** where: Woodcutter Forest, first visit | steps: WL2 there | pass: The same. This map's leader death also fires vanilla's `monster counter` relay, which stays first in his death script | new: True -- *added after the 1.0 classification*
- [ ] `WL4` (qa.md:7315) **NEW** where: **Regression.** Any WL2 leader | steps: Kill him | pass: XP and drops as before. They live in his own death effect, which the generator does not replace | new: True -- *added after the 1.0 classification*
- [ ] `WL5` (qa.md:7316) **NEW** where: A band whose leader is still alive | steps: Kill some of the others first | pass: No line, no slowdown. Only his death triggers it | new: True -- *added after the 1.0 classification*
- [ ] `WL6` (qa.md:7317) **NEW** where: **The Khan's Champion**, any WL map | steps: Kill a war leader anyway (force attack) | pass: The line and the slowdown, but the band **stays** standing aside after 6 seconds. The rally skips the Champion, so it never undoes the stand-aside | new: True -- *added after the 1.0 classification*
- [ ] `WL7` (qa.md:7318) **NEW** where: After WL2, save | steps: `savecheck dump`, find a surviving goblin of that band | pass: `Derived Character Attributes/Speed/Base Animation Speed Multiplier=-0.25` in its permanent modifiers. The modifier names the band, which the exe resolves to every goblin of it (`0x41f150`) | new: True -- *added after the 1.0 classification*
- [ ] `KX1` (qa.md:7319) **NEW** where: **Khan slain**, then a WL map not yet entered | steps: Walk in, wait, then walk to the **farthest** band | pass: *"Without their Khan, the goblins here fight with less heart."* on arrival, and that far band moves and swings slower when you reach it. Before, only goblins spawned in the first three seconds were slowed | new: True -- *added after the 1.0 classification*
- [ ] `KX2` (qa.md:7320) **NEW** where: After KX1, save | steps: `savecheck dump`, find a goblin from that far band | pass: `Base Animation Speed Multiplier=-0.2` in its permanent modifiers | new: True -- *added after the 1.0 classification*
- [ ] `KX3` (qa.md:7321) **NEW** where: **The Khan's Champion**, a WL map not yet entered | steps: Walk to the farthest band | pass: They stand aside as you arrive, like the near ones. Before, a band out of range at arrival fought you | new: True -- *added after the 1.0 classification*
- [ ] `KX4` (qa.md:7322) **NEW** where: **Neither**: the Khan alive, not his Champion | steps: Any WL map | pass: No line on arrival, goblins at normal speed and hostile | new: True -- *added after the 1.0 classification*
- [ ] `KX5` (qa.md:7323) **NEW** where: **Regression**, Woodcutter Forest | steps: Kill a band goblin, then its war leader | pass: Vanilla's `monster counter` death script still runs on both (it now shares the generator's `After Action` with the Khan check), and WL2 still happens | new: True -- *added after the 1.0 classification*
- [ ] `DX1` (qa.md:7324) **NEW** where: Any goblin fight | steps: Kill several goblins, watching each as it falls | pass: When one shouts on the killing blow it is a **death line**: *"Not... the pot..."*, *"Tell Grum he gets my share."* and the like. Never a fighting line like *"Khan! Khan, it is winning!"* as it dies | new: True -- *added after the 1.0 classification*
- [ ] `DX2` (qa.md:7325) **NEW** where: The same | steps: Hit goblins without killing them | pass: The hurt barks as before, at the same rate, about one hit in six | new: True -- *added after the 1.0 classification*
- [ ] `DX3` (qa.md:7326) **NEW** where: The same | steps: Watch where a death line appears | pass: Over the body, a moment after the blow. It waits 0.1 seconds so the check reads the goblin after the hit | new: True -- *added after the 1.0 classification*
- [ ] `DX4` (qa.md:7327) **NEW** where: **Regression**, a war leader | steps: Hit him, then kill him | pass: His hurt barks and the WL2 break-off both still happen. His bark bank sits beside the Goblin Cave Post charge in the same hook, which is untouched | new: True -- *added after the 1.0 classification*
- [ ] `DX5` (qa.md:7328) **NEW** where: Cortes or Cervantes in the party | steps: Let him fall in a fight | pass: If he speaks as he dies, it is a dying line (*"All that gold... and I never spent it."*, *"Squire... finish the chapter for me."*), never *"I need assistance!"* | new: True -- *added after the 1.0 classification*
- [ ] `DX6` (qa.md:7329) **NEW** where: Sewers thieves, English soldiers, trolls, Snakebreed | steps: Kill a dozen of one family | pass: About a third of them say a dying line as they fall, in their own voice: *"Should have stayed in the alley..."*, *"For... England..."*, *"Rock... takes me back."*, *"Cold... ssso cold..."* | new: True -- *added after the 1.0 classification*
- [ ] `DX7` (qa.md:7330) **NEW** where: The same | steps: Kill one just after it barks on a swing | pass: The swing line may still be fading over the body, and a death line, if one comes, sits **above** it, not on top of it | new: True -- *added after the 1.0 classification*
- [ ] `DX8` (qa.md:7331) **NEW** where: **Regression**: a thief, a soldier captain, the Lava Troll Boss | steps: Hit each | pass: The thief still drops caltrops on the first hit, the captain still reaches for a draught under 40%, and hitting the boss still breaks the troll peace. Each of those hooks now shares its slot with the death check | new: True -- *added after the 1.0 classification*
- [ ] `AZ1` (qa.md:7340) **NEW** where: **PASSED** (pre-release, Woodcutter Forest) | steps: Hold a wand with Acid Touch near enemies without attacking | pass: Acid-only hits of 2 to 7 roughly every 2 seconds, on every enemy in reach. Seen: 5, 2, 6, 6 on wasps, one tick catching two, and a kill | new: True -- *added after the 1.0 classification*
- [ ] `AZ2` (qa.md:7341) **NEW** where: Any random wand drop, or the Bounty Hunter Camp reward | steps: Read the description of a wand or amulet with one of the three auras | pass: *"Creates an aura that deals 2-7 acid damage to nearby enemies every 2 seconds."*, or cold, or fire. Nothing about melee range | new: True -- *added after the 1.0 classification*
- [ ] `AZ3` (qa.md:7342) **NEW** where: **Negative.** A wand or amulet picked up **before** this release | steps: Read its description | pass: Still the old "within melee range" text. Expected: the text was fixed into the item when it was made | new: True -- *added after the 1.0 classification*
- [ ] `AZ4` (qa.md:7343) **NEW** where: Hold an aura item near a companion and a neutral townsperson | steps: Wait | pass: Neither is hurt. The aura has `Trigger if Enemy=1` and `Trigger if Player=0` | new: True -- *added after the 1.0 classification*
- [ ] `AZ5` (qa.md:7344) **NEW** where: Armor with **Deepest Winter**, generated after install | steps: Read its description | pass: *"A magical aura of frost emanates from this armor, dealing N-M cold damage to nearby enemies every 6 seconds."*, with real numbers in place of N and M, not `%i[min]` | new: True -- *added after the 1.0 classification*
- [ ] `CX1` (qa.md:7353) **NEW** where: Any companion | steps: Order menu, *How are you holding up?* | pass: Exact numbers, no ranges: the hurt line, `Health at full strength: N.`, `Armor class: N.`, the best-weapon line, `Fighting skill: N.` Five lines | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `CX2` (qa.md:7354) **NEW** where: Fernand, before and after one level-up | steps: CX1, level up, CX1 again | pass: Health **+9**, armor **+8**, fighting skill **+3**. Health rises **+14** on the level his one-handed skill reaches 50, because the HP formula itself adds 5 at 50 (and again at 100, 150...). Fernand is at 47 in the current saves, so his next level is that one | new: True -- *added after the 1.0 classification*
- [ ] `CX6` (qa.md:7358) **NEW** where: **Negative.** Any companion other than Diego or Darsh | steps: CX1 | pass: No `Celestial Smite` line at all, not `Celestial Smite: 0.` | new: True -- *added after the 1.0 classification*
- [ ] `CX7` (qa.md:7359) **NEW** where: Two different companions in a row | steps: CX1 on each | pass: Each report describes the companion clicked. The lookups run in cans, and `$Trigger` must still be the clicked companion there (the exe forwards the reply's context into a canned action, 0x4f8160) | new: True -- *added after the 1.0 classification*
- [ ] `CL1` (qa.md:7366) **NEW** where: Any thief or assassin fight (the Sewers thieves are the earliest) | steps: Hit one so it drops caltrops | pass: A low cluster of four short iron points nearby, well below knee height. **Not** a needle as tall as a person | new: True -- *added after the 1.0 classification*
- [ ] `CL2` (qa.md:7367) **NEW** where: The same | steps: Look at where the cluster sits | pass: On the ground, not floating or sunk into the floor | new: True -- *added after the 1.0 classification*
- [ ] `CL5` (qa.md:7368) **NEW** where: Hit several thieves in turn, in melee | steps: Watch where each patch lands | pass: Somewhere around the thief, within a couple of paces, and **not** every time exactly under it. Never inside a wall or off the walkable floor | new: True -- *added after the 1.0 classification*
- [ ] `CL3` (qa.md:7369) **NEW** where: The same | steps: Stand on it | pass: It still hurts on the 1.25 second tick and disappears after it lands a hit, as before, and the combat log says *"You stepped on some caltrops."* once for that hit | new: True -- *added after the 1.0 classification*
- [ ] `FS1` (qa.md:7375) **NEW** where: Port District, a new game | steps: Recruit Fernand and walk (do not run) around the district with him | pass: He keeps pace at a walk, about as well as Grace does, and only falls back on sharp turns or crowds | new: True -- *added after the 1.0 classification*
- [ ] `FS3` (qa.md:7377) **NEW** where: The same save | steps: Dismiss and rejoin him three or four more times, then walk | pass: His pace is the same as after the first rejoin, **not faster each time** -- the bonus is granted once | new: True -- *added after the 1.0 classification*
- [ ] `TV1` (qa.md:7383) **NEW** where: The title screen | steps: Watch it cycle through all its paintings | pass: "Fixt" and the installed version in the lower right of every one, readable on each | new: True -- *added after the 1.0 classification*
- [ ] `TV2` (qa.md:7384) **NEW** where: The same, the painting with the menu on the right and low (Background 05) | steps: Look at the lower right | pass: The stamp sits below the last button, not under it | new: True -- *added after the 1.0 classification*
- [ ] `GT2` (qa.md:7391) **NEW** where: The same | steps: Fit the gear at the tank, step away, walk back | pass: The seated-ring description, not vanilla's. Works in a save that had already been in the chamber | new: True -- *added after the 1.0 classification*
- [ ] `GT3` (qa.md:7392) **NEW** where: The same, after DaVinci has the spirit gem | steps: Walk up to the tank | pass: "Something inside the hull is awake... DaVinci has finished it." | new: True -- *added after the 1.0 classification*
- [ ] `WF25` (qa.md:7398) **NEW** where: The Plateau, a save that has not entered it | steps: Kill a knight and read the log; hover several | pass: 187 XP a knight; at Act 4 strength they are the Super tier, noticeably harder than before | new: True -- *added after the 1.0 classification*
- [ ] `WF26` (qa.md:7399) **NEW** where: The Plateau, sworn | steps: Kill Jehanne | pass: "The door is open. Your side of the Bonecaller's bargain is kept." and 5,000 XP; the pillar door opens | new: True -- *added after the 1.0 classification*
- [ ] `WF27` (qa.md:7400) **NEW** where: The Burial Chamber, sworn, Speech 110 | steps: Put off the debt with the lie | pass: 2,500 XP | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `WF28` (qa.md:7401) **NEW** where: The door, a Templar | steps: Be recruited, then give the order's word; talk to a knight again | pass: +1 tide, the reserve comes up at once; the reply is gone the second time. The herald offers a Templar refusal; sworn, Jehanne answers "I wear the same cross" with "You wear the cross, and you sold it to the dead. Draw!" | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `WF29` (qa.md:7402) **NEW** where: The Bonecaller, a Wielder with the Necromancer title, Karma 600 or more | steps: "You will follow me" | pass: It takes the new hand; the oath's effects follow; in the Burial Chamber, taking the Lance calls no debt | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `WF30` (qa.md:7403) **NEW** where: The Bonecaller, a Wielder without the title | steps: At the binding, change take to keep | pass: 4,000 XP; the dead and the knights stop fighting; clicks answer with the new order; striking one starts the war again; Jehanne opens with her sword down | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `WF31` (qa.md:7404) **NEW** where: The same, then the Ante Chamber, the Burial Chamber and the Efreeti | steps: Walk in, click the dead, then free the knights | pass: "The word has come down ahead of you" prints in each chamber and the dead keep; the Efreeti gives the peace line, not the tide's | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `WF32` (qa.md:7405) **NEW** where: The door, an Inquisitor | steps: Condemn the hill | pass: The alarm; the Bonecaller offers no bargain and fights; with Jehanne and it both dead, 4,000 XP | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `WF33` (qa.md:7406) **NEW** where: The Efreeti, a Knight of Saladin | steps: Ask for the wish your elder should have made | pass: Pick a stat; the knights are freed and the stat rises | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `WF1` (qa.md:7414) **NEW** where: The Doomed Plateau, from Retreat of Souls | steps: Walk west past the knights fighting at the door | pass: "One of the dead steps out of the horde..." prints, and the Herald of the Bonecaller comes up and its conversation opens by itself, asking whether you will come | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `WF2` (qa.md:7415) **NEW** where: The same | steps: Accept, and walk among the dead to the Bonecaller | pass: "The dead let you pass" prints; no undead attacks you or your companions, and your companions do not attack them. Note any that do, by hover name | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `WF3` (qa.md:7416) **NEW** where: The same, during the truce | steps: Strike one of the dead | pass: "You struck one of the dead..." prints and the horde turns on you | new: True -- *added after the 1.0 classification*
- [ ] `WF4` (qa.md:7417) **NEW** where: Near the Bonecaller | steps: Walk up to it | pass: It calls you over in a balloon, does not attack you, and a click opens its conversation rather than a fight | new: True -- *added after the 1.0 classification*
- [ ] `WF6` (qa.md:7419) **NEW** where: The same, Speech 110 or Divine 80 | steps: Release it | pass: "The truce is over" prints; the horde turns on it and on you, and it fights them | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `WF7` (qa.md:7420) **NEW** where: The same, Karma under 600 | steps: Swear to it, then walk the rest of the map; later talk to the knights in Retreat of Souls or the Garrison Camp | pass: The dead leave you alone for the rest of the map; no knight offers the "Are you a Knight?" recruitment; the Efreeti later says the knights were freed into a ruin | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `WF8` (qa.md:7421) **NEW** where: The herald | steps: Refuse it | pass: It turns and fights; the Bonecaller still holds its fire and can be talked to | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `WF9` (qa.md:7422) **NEW** where: Misc Crypt 1 or 2 before the Plateau | steps: Bar the rear door or bolt the stone door, then walk onto the Plateau | pass: "Knights come up from the rear of the keep..." prints, and three more knights stand forward of the line | new: True -- *added after the 1.0 classification*
- [ ] `WF10` (qa.md:7423) **NEW** where: Misc Crypt 3 or 4, entered from the Plateau | steps: Open the walls or the crypts, so the tide is below zero, and walk back onto the Plateau | pass: "The dead from the opened crypts..." prints; two knights of the line fall at once and new dead come up behind it | new: True -- *added after the 1.0 classification*
- [ ] `WF11` (qa.md:7424) **NEW** where: The middle of the Plateau, about x 3000 | steps: Watch the line without fighting for a minute | pass: Knights and undead fight each other. Note how fast the line wears down | new: True -- *added after the 1.0 classification*
- [ ] `WF12` (qa.md:7425) **NEW** where: Jehanne's fight scene | steps: Play it through | pass: It completes as before | new: True -- *added after the 1.0 classification*
- [ ] `WF14` (qa.md:7426) **NEW** where: During the truce | steps: Click several of the dead, before and after swearing to the Bonecaller | pass: Each answers in a balloon and none attacks; before swearing they send you to him, after it they tell you to keep your word. After the truce ends, a click attacks again | new: True -- *added after the 1.0 classification*
- [ ] `WF15` (qa.md:7427) **NEW** where: The door, during the truce | steps: Watch the door as you accept the herald, then click the knight at the door | pass: He shouts "The dead are letting it walk!"; the click opens his challenge, not his usual line | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `WF16` (qa.md:7428) **NEW** where: His challenge | steps: Try each answer (reload between) | pass: Speech 100 lie and "I will go" leave him wary but peaceful; the other two set the door's knights, Joan and her line on you; the pillar door still opens when Joan falls | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `WF17` (qa.md:7429) **NEW** where: The tide below zero by swearing only, no crypt or wall opened | steps: Walk through a tide trigger after swearing | pass: The slip line credits the Bonecaller, not opened galleries; with a gallery opened and no oath, it names the galleries | new: True -- *added after the 1.0 classification*
- [ ] `WF18` (qa.md:7430) **NEW** where: During the truce, without having answered the Bonecaller | steps: Walk up to the knights' line | pass: "You walked past him without a word..." prints and the dead turn on you. Sworn, nothing happens | new: True -- *added after the 1.0 classification*
- [ ] `WF19` (qa.md:7431) **NEW** where: The Burial Chamber, sworn, a save that has not entered it | steps: Take the Lance, with the Bonecaller still alive on the Plateau | pass: "Something has followed you down" prints; the herald comes and asks for the spear. Speech 110 lie: it lets you go. Refuse: it and three groups of dead come for you | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `WF21` (qa.md:7433) **NEW** where: The Plateau, sworn | steps: Go to Jehanne, before and after meeting her | pass: She opens with "Stand back! You reek of the necromancer" and offers only to draw or to let you go; drawing starts her fight, and the pillar door opens when she falls | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `WF22` (qa.md:7434) **NEW** where: The Plateau, Jehanne a companion | steps: Swear to the Bonecaller | pass: She leaves the party and turns on you with her vanilla line | new: True -- *added after the 1.0 classification The dialogue part is walked (tools/qa_walk.py); check the rest.*
- [ ] `WF23` (qa.md:7435) **NEW** where: The Ante Chamber and the Burial Chamber, sworn, saves that have not entered them | steps: Enter, click the dead, then strike one | pass: "The dead here know whose word you carry" prints; they leave you alone and answer a click; striking one turns that map's dead on you. In the Burial Chamber, refusing the debt does the same | new: True -- *added after the 1.0 classification*
- [ ] `WF24` (qa.md:7436) **NEW** where: The Plateau, not sworn | steps: Kill the Bonewright, then walk away from where it stood; repeat for the Sergeant | pass: "Knights come up behind you..." prints and two knights stand on the spot. With the tide at zero before, the line now holds on the same walk | new: True -- *added after the 1.0 classification*
- [ ] `WF13` (qa.md:7437) **NEW** where: The Revenant Sergeant, truce not taken | steps: Watch it, then bring it below two thirds yourself | pass: It fights the knights and ignores you, then whistles and comes for you; below a third it fights only you | new: True -- *added after the 1.0 classification*
- [ ] `BW1` (qa.md:7444) **NEW** where: The Doomed Plateau, a save that has not entered it | steps: Hover the captain that raises the dead, and read the log as you fight it | pass: It is named Bonewright, on hover and in the log; its opening line names no standard | new: True -- *added after the 1.0 classification*
- [ ] `BW2` (qa.md:7445) **NEW** where: The same | steps: Let it raise a few, then kill it | pass: The risen fall with it at once, and the line says so | new: True -- *added after the 1.0 classification*
- [ ] `BW3` (qa.md:7446) **NEW** where: Retreat of Souls | steps: Meet the Lance's guardian | pass: It is still the Second Guardian, unchanged | new: True -- *added after the 1.0 classification*
- [ ] `RS1` (qa.md:7447) **NEW** where: The Doomed Plateau, a save that has not entered it | steps: Find the Revenant Sergeant | pass: It reads Revenant Sergeant on hover and in the log; other Revenants still read Revenant. On 0.99.13 it attacks you from the start: it could not reach a knight. 0.99.14 fixes that (WF13) | new: True -- *added after the 1.0 classification*
- [ ] `RS2` (qa.md:7448) **NEW** where: The same | steps: Bring it below two thirds of its health yourself | pass: The whistle line, and undead that were idle nearby come for you, besides the escort that appears. Note if they go for the knights instead | new: True -- *added after the 1.0 classification*
- [ ] `HW3` (qa.md:7449) **NEW** where: Caverns of Nostradamus, a map not yet entered | steps: Read the ward line, then kill the Acolytes but leave a Hujark Shaman alive | pass: The line names shamans and acolytes; the ward holds until the last caster of either kind falls | new: True -- *added after the 1.0 classification*
- [ ] `AL2` (qa.md:7456) **NEW** where: The same | steps: Retreat well out of their bow range | pass: They follow you, then stop and shoot again once in range | new: True -- *added after the 1.0 classification*
- [ ] `DW1` (qa.md:7457) **NEW** where: Doomed Plateau, first visit (kit: "The Doomed Plateau") | steps: Walk west along the path until a skeleton named Deathwatch sees you | pass: The log prints "The Deathwatch raises the alarm!", and within a few seconds a few undead arrive from the north that had not been fighting | new: True -- *added after the 1.0 classification*
- [ ] `DW2` (qa.md:7458) **NEW** where: The same, new attempt | steps: Kill the Deathwatch before it notices you (from behind, or sneaking) | pass: No alarm line; the northern undead stay where they are | new: True -- *added after the 1.0 classification*
- [ ] `DW3` (qa.md:7459) **NEW** where: The same | steps: Approach it head-on in the open | pass: It does not see you until you are well on screen | new: True -- *added after the 1.0 classification*
- [ ] `DW4` (qa.md:7460) **NEW** where: The same, after an alarm | steps: Find and talk to the Bonecaller | pass: It still talks; the alarm did not pull it into the fight | new: True -- *added after the 1.0 classification*
- [ ] `HM1` (qa.md:7461) **NEW** where: Any merchant or loot with magic helmets | steps: Find a Helmet of the Watch, read it, wear it | pass: It says it does not reduce sight; with it on, the clear area around you is as large as with no helmet | new: True -- *added after the 1.0 classification*
- [ ] `HM2` (qa.md:7462) **NEW** where: The same | steps: Wear a Helmet of Farsight | pass: The clear area is visibly larger than with no helmet at all | new: True -- *added after the 1.0 classification*
- [ ] `FB2` (qa.md:7469) **NEW** where: The same | steps: Chase and hit him as he runs | pass: He keeps running; he can be killed on the way | new: True -- *added after the 1.0 classification*
- [ ] `FB3` (qa.md:7470) **NEW** where: The same, with the room's druids dead | steps: Wound a soldier badly | pass: He does not run; he fights on | new: True -- *added after the 1.0 classification*
- [ ] `FB4` (qa.md:7471) **NEW** where: The same | steps: Watch every soldier who ran | pass: Every one comes back and fights again; none stands idle by a post. Report any that does, with the map | new: True -- *added after the 1.0 classification*
- [ ] `BF3` (qa.md:7479) **NEW** where: The same | steps: Watch the stood-down men | pass: None of them is a Priest wearing a soldier's waking line | new: True -- *added after the 1.0 classification*
- [ ] `LE12` (qa.md:7734) where: **Judgement.** Read the Demonic split beside vanilla | steps: Does *"Dark One"* land at 800, or does it want a lower bar? | pass: Karma 1000 is neutral and 0 is the worst there is, so 800 is a moderately bad character. Each of the three exits carries the number twice, in `tools/build_loose_ends.py` -- *Judgement row.*
- [ ] `WM1` (qa.md:7756) [eyes + save] where: **The row that matters.** Any magic melee weapon, from a drop or a merchant | steps: Read its name and tooltip | pass: It has an **enchantment name and a working effect** -- *Long Sword of Snakebiting*, not a bare *Long Sword*. If magic melee weapons have stopped rolling enchantments, the per-base group tree is broken and nothing else in this release matters
- [ ] `WM2` (qa.md:7757) where: A **Better** magic long sword, equipped | steps: Compare against a plain one in hand | pass: The blade is visibly a different, fancier mesh. Both at the same size: the family shares `Render Scaling=0.55`, so the variant reads about 12% longer and no more
- [ ] `WM3` (qa.md:7758) where: A **Special** magic long sword, equipped | steps: Compare against plain and Better | pass: A third distinct mesh, not a repeat of either
- [ ] `WM4` (qa.md:7759) where: A **Special** magic scimitar, on a **male** character | steps: Equip it and look at the blade | pass: It **appears**, and the blade hangs **down**. Both halves are fixes: the mesh was absent from the male registry so it rendered nothing, and the art itself was rotated. If it appears blade-up the rotation axis is wrong; if it does not appear, the registry patch did not take
- [ ] `WM5` (qa.md:7760) where: A **Better** magic war hammer, on a **male** character | steps: Equip it | pass: It appears. This is the second registry entry, and unlike the scimitar its art needed no rotation
- [ ] `WM6` (qa.md:7761) where: A **Great Mace**, magic or not | steps: Look at it in hand | pass: It is **the size it has always been**. An early build of this release shrank it 11% on a pattern match and that was reverted, so a Great Mace that looks smaller than you remember means the revert did not reach the build. A magic one still rolls enchantments but shows no mesh change, because no Great variant art exists
- [ ] `WM7` (qa.md:7762) where: A **Better or Special** magic **Composite** Long Bow | steps: Compare against a plain Composite Long Bow | pass: Same mesh, `BowSpecial`. The Composite's own base art is the best bow in the game, so its copies name `BowSpecial` at both tiers rather than downgrading it to `BowBetter`. **The grade is the whole row.** A Composite carrying a Basic addition such as `of Dodging` has already been held in play and looked right, but Basic additions name no mesh, so that proves only that the Composite's pool delivers. Confirm the enchantment is Better or Special before reading anything into the model
- [ ] `WM8` (qa.md:7763) where: A **Better** magic **plain** Long Bow | steps: Compare against a plain Long Bow | pass: A different mesh at **the same size**. It rendered 1.8x oversize before the scaling fix, so an obviously huge bow means the `MODEL.TXT` edit did not reach the build
- [ ] `WM10` (qa.md:7765) where: **Judgement, not pass/fail.** Collect magic weapons over a stretch of play | steps: Watch the variety of enchantments | pass: It should feel unchanged. Each base weapon's pool is asserted to keep vanilla's 3/20/6 shape with nothing double-weighted, so any felt change in variety is worth reporting as a surprise -- *Judgement row.*
- [ ] `S2` (qa.md:7772) pass: No conflict on any shared file -- *Needs the other tools-repo mods enabled.*
- [ ] `S3` (qa.md:7773) pass: Clean

## Old saves only, not part of the new-game run

- `Q2` (qa.md:1005) where: Wilderness | steps: Kill wolves **without** the Wolf Trapper perk, return | pass: The plain pelts are accepted -- this is the vanilla-perk path and it worked before this release too | old_save: True
- `CR7` (qa.md:1370) where: Crypt `7 Doomed Plateau`: talk to Jehanne, reach `50 Counsel` then `100 spoke to counsel`, and convince her (*"Jehanne, I speak for the Council..."*) | steps: Walk away, leave the map or let the conversation end, then talk to her again | pass: *"You have returned"* -- the civil greeting, with *"Do you know where the efreet is?"* among the replies. **Before this release every return was *"I warn you, monster"* even after convincing her**, because the checker was set nowhere | old_save: True
- `CR8` (qa.md:1371) where: CR7, then say goodbye from the civil greeting | steps: *"No, I will return when I do. Goodbye."* | pass: `5 Goodbye Joan Likes You`: *"Dieu est avec vous."* Unreachable before this release | old_save: True
- `CR12` (qa.md:1375) where: CR10, attack him instead | steps: - | pass: He goes to combat and says *"You will be destroyed!"* (`20 monster`). **Before this release the clone's damaged script fired a relay that does not exist on this map, so he would have died without fighting** | old_save: True
- `CR37` (qa.md:1400) where: Carrying the Bleeding Lance, talk to Jehanne from her **civil** greeting (needs CR7) | steps: *"I have recovered the Bleeding Lance."* | pass: `200 have lance` -> `201 what now`. **Vanilla pointed at a node that does not exist; before this release the reply led nowhere** | old_save: True
- `NO5` (qa.md:1426) where: Answer *"I have come to help the Prophet"* | steps: - | pass: *"Good to hear, friend."* The quest **Protect Nostradamus from the invading English forces** enters the journal, and Huko and his guard walk off, fade and vanish. Neither quest could be entered at all before this release | old_save: True
- `NO40` (qa.md:1461) where: NO34 then reload a save from before the choice and side with the English instead | steps: - | pass: The English parts stay off. The checker is per-map and set only by the Hujark relay | old_save: True
- `HV15` (qa.md:1857) step: **The shipped defect this playtest found.** Recruit a companion and **never open the order menu**. Level up | say: - | expect: The growth balloon still appears. Before this release both installers were invoked from *one* place -- a reply in `Generic Companion Dialog` -- so a player who never clicked a companion got **no growth for the whole game**. A save with Fang in the party for several levels had `Fixt Companion Growth Watch`, `CXRPGAITriggerWhenLevelUp`, `Fixt Companion Health Watch` and `CAIHealthPercentThresholdTrigger` all at zero | old_save: True
- `TK10` (qa.md:1962) step: A character below mojo 7, looting magic misc items | say: - | expect: Cloaks appear, and the only enchantments on them are Cold, Fire or Poison Resistance. Before this release cloaks could not drop in that band at all | old_save: True
- `MA5` (qa.md:2046) step: **Regression.** Never go to the sanctum, then reach him | say: - | expect: The existing default, unchanged. Before this release the blunt kill was indistinguishable from this | old_save: True
- `SB1` (qa.md:2170) step: **The row that proves the release.** Loot the shell from DaVinci's secret chamber *before* Relican names the Sceptre errand. Then take the initiation from him | say: - | expect: The journal entry reads the lifeless-sceptre state, not "recover the fabled Sceptre". Talk to him again: *"I have the Sceptre, but it is a dead thing"* is offered -> `47 Fixt Relican Binds Shell`, the spirited sceptre arrives and the quest completes. Before this release no reply was offered at all and the initiation stopped here | old_save: True
- `VD3` (qa.md:2191) step: **The row that proves the release.** Find a Belt or Necklace of Voodoo that *also* carries another enchantment, so it is worth more | say: - | expect: **1.5 to 2** per Tribal branch instead of a flat 1. Before this release no Voodoo piece ever gave more than 1, however rich the item | old_save: True
- `AR2` (qa.md:2211) step: **The row that proves the release.** Compare a cheap piece of the Mage against a dear one, 6,000 gold or more, on the character sheet | say: - | expect: The cheap one gives **+1** to each magical branch; the dear one gives **3 to 5**. Before this release both gave +1, however expensive the armour | old_save: True
- `PS2` (qa.md:2319) step: **The row that proves the ceiling is reachable.** Check the damage you actually roll on a weapon worth about 7,000 | say: - | expect: Rolls reach near 26. Before this release the band topped at 10,000, which **no melee weapon in any save reaches**, so the stated 14 was never paid either | old_save: True
- `IB2` (qa.md:2505) step: Swing it at something and watch | say: - | expect: It fires on something like half your hits, not one in twenty. Before this release you could finish a fight without ever seeing it | old_save: True
- `BM1` (qa.md:2571) step: **The row that matters.** Take the peaceful route at Montserrat, then report to your patron | say: - | expect: He credits **the assassin**, not Brother Montgomerie. Before this release all three patrons named a man you never met | old_save: True
- `CE11` (qa.md:2596) step: **The two repaired beats.** Talk Don Quixote out of existing at Barcelona Coast | say: - | expect: A feather comes down where he was standing. Before this release the scene ended on nothing at all | old_save: True
- `RJ1` (qa.md:2614) step: Draw on Inquisitor Raphael in the foyer, serve the jail, walk back to the foyer and approach him | say: - | expect: He balloons *"For your sake, I pray your time in prison has soothed your belligerence."* Before this release he said *"Welcome back, child"* | old_save: True
- `SN1` (qa.md:2651) step: Walk up to the Grove sentry on any character with no Outwit and no Demokin or Sylvant blood | say: *"I came to learn what happened to this house."* | expect: The reply is **there**. Before this release a plain character's only way in was *"I am. Take me to your captain."* | old_save: True
- `UC4` (qa.md:2672) step: **The gap.** Pick the lock, then stay in the cell block for two full minutes without crossing into the warden's room | say: - | expect: **Nothing fetches you.** Before this release the warden escorted you upstairs at 100 seconds while the cell door hung open | old_save: True
- `TD2` (qa.md:2703) step: Take that reply | say: - | expect: She answers **"No! No, it can't be!"** and the rescue quest resolves. Before this release the reply never appeared and the quest sat open forever | old_save: True
- `NQ2` (qa.md:2716) step: Check the world map afterwards | say: - | expect: The Caverns are selectable. Before this release only the witch or the titan Menoetius could do that | old_save: True
- `RL4` (qa.md:2730) step: **Regression.** Fight her instead and win | say: `<Draw.>` | expect: Level 2 empties exactly as it did before this release. The death ending is untouched | old_save: True
- `MP8` (qa.md:2759) step: **The funnel.** Reach Sahar with Outwit 7 and Machiavelli's task taken, use the Machiavelli line | say: `I carry Machiavelli's word...` | expect: She answers, and you can still ask her questions or say *"Then send me north"*. Before this release `<Draw.>` was the only reply and the ring was gone for good | old_save: True
- `CS4` (qa.md:2772) step: **The wrong-scene fix.** On a character who has never entered the Cathedral, join the **Wielders** and take Cedric's briefing | say: - | expect: **The Wielder scene**, not the Saladin or Templar one. Before this release the `if wielder` flag was lost in transit and the player got whichever scene the fallback pointed at | old_save: True
- `IQ3` (qa.md:2883) step: **The row that matters.** Check your quest log | say: - | expect: **Investigate the fate of Montserrat** is now active. Before this release no node in the game could start it | old_save: True
- `TS2` (qa.md:2949) step: Note the price of something in his shop **before** begging, then beg and reopen the shop | say: - | expect: The same item is **15% dearer**. Before this release begging cost nothing at all | old_save: True
- `FN13` (qa.md:3030) step: **New character.** Reach the dying sailor on the Port District docks and look at the name over him, then at the combat log | say: - | expect: **Fernand Desoto**, not Sailor. Before this release his template still carried the generic name | old_save: True
- `LJ1` (qa.md:3055) step: **The report.** Reach the Montserrat briefing, and when the conversation opens ask *"Before I go, tell me about the Sacred Lance."* | say: - | expect: He explains the Lance. Say you will go and **the scene ends**: his farewell, the screen fades, controls come back and you are in the Temple District. Before this release the gears spun forever | old_save: True
- `SW6` (qa.md:3075) step: **The row that was broken before it shipped.** On a different character, take *"This place is too dangerous for you. Return to Barcelona."* | say: - | expect: He says farewell **and goes**: he stops being talkable, fades out over a second and a half, and is gone. Before this release the reply had no action and he would have stood there forever | old_save: True
- `GF12` (qa.md:3105) step: On a male character, read which line you got | say: - | expect: *"Signore!"*, and the male text. Before this release the gender read happened in a context with no instigator and every character would have fallen to the female line | old_save: True
- `TR34` (qa.md:3152) step: Go upstairs and talk to the workshop DaVinci | say: - | expect: 0.57.8's reaction is still offered. Two of him being pleased is intended; the chamber one is the scene, the workshop one is the fallback for anyone who finished the quest before this release | old_save: True
- `SM2` (qa.md:3365) step: Count how often it summons across a few fights, against a pre-0.55.0 save if you have one | say: - | expect: **Unchanged.** The bark is inside the summon branch, not a sibling entry, so the rate is identical. If summoning feels rarer, the bark was added in the wrong place | old_save: True
- `SV3` (qa.md:3382) step: Talk to him again | say: - | expect: **The new reply: *"The silver is gone, I know that. Is there enough left for the shield?"*** (or the scimitar). Before this release there was nothing here, which is the whole report | old_save: True
- `SV10` (qa.md:3389) step: Deliver the **first** item and then check the silver errand | say: - | expect: Unchanged. The silver path is byte-identical to before this release; if the first delivery behaves differently, that is a regression | old_save: True
- `SH2` (qa.md:3391) step: `SH1`, then talk to Jafar | say: - | expect: **The new reply: *"I have something that belongs to your Order. Nobody asked me to bring it."*** Before this release the Shard was unreturnable | old_save: True
- `BP13` (qa.md:3424) step: Attack the **chief** first, rather than a drone | say: - | expect: The scene still fires. The three boss cans had no damage hook at all before this release, so this is new ground, not a regression check | old_save: True
- `AM2` (qa.md:3524) where: **The row that proves it.** Keep collecting ammunition | steps: Watch for an enchanted one | pass: **An enchanted bolt appears** -- Acid, Cold, Extra Chance to Hit, Extra Damage, Fire or Poison. Before this release enchanted bolts could not drop anywhere in the game | old_save: True
- `FJ2` (qa.md:3549) where: **The row that proves it.** Keep collecting from `FJ1` past the tenth book | steps: - | pass: **The `Feralkin Journal` is among them.** Before this release it existed in the files and could not be got hold of anywhere in the game | old_save: True
- `MA8` (qa.md:3691) where: Fight them | steps: - | pass: They take a real number of hits rather than dropping instantly, and they land real blows. Before this release they had no armour class or hit points at all | old_save: True
- `MA11` (qa.md:3694) where: Listen during the fight | steps: - | pass: All four speak, the leader included -- hissing barks over their heads. Before this release the leader was the only mute one | old_save: True
- `HR11` (qa.md:3727) where: **The ignore case.** Play the Crossroads normally without touching the horse at all | steps: - | pass: Everything is exactly as it was before this release. Alvaro trades, the bandits behave, nothing else changed | old_save: True
- `CR1` (qa.md:5901) step: Crypt, reach a talking Templar knight (`7 Doomed Plateau` or `9 Burial Chamber`), answer that you are a Knight or will help | say: *"Then I am at your orders. Where is she?"* | expect: The journal opens **Release the Doomed Knights from their Torment** at state 1. Before this release the quest had no states at all | old_save: True
- `MO31` (qa.md:5930) step: Montaillou, accept the Inquisitor's witch task, find the weird woman, return to the Bishop | say: *"I have found the witch you seek..."* | expect: The reply appears, the quest completes and pays XP. **It was gated on an empty canned object belonging to another NPC; if it never appeared before this release, that is the bug this fixed** | old_save: True
- `GD1` (qa.md:5940) step: Gate District, Farshad, as a Knight of Saladin (male and female) | say: Talk to him after joining | expect: `3 Return Knight of Saladin Male` / `3 Retun Knight of Saladin Sister` -- the two "Welcome into the Order of Saladin" greetings. **Before this release his check pointed at a can that does not exist, so every player got the stranger's opening** | old_save: True
- `TO32` (qa.md:5949) step: Toulouse, kill the titans or hand over the mneme, then watch the camp empty | say: - | expect: Menoetius leaves with the rest. **Before this release his generator named him Rhea, so he stayed behind while one of the two Rheas vanished** | old_save: True
- `MO33` (qa.md:5952) step: **End Toulouse any of the three ways, then return to Montaillou** | say: Tell the mayor, Maury, and a gate knight | expect: `941 the titans have left`, `270 the road is quiet`, `110 the titans have left`. **Before this release the cross-map flag had no part to land on, so none of the village could be told** | old_save: True
- `OA1` (qa.md:6075) where: **Nightshade Root**, from the hangover-cure chain | steps: Hold it beside **Darkwood** in the inventory | pass: They are **different icons**. Before this release both wore Darkwood's. If Nightshade Root is blank, `Quest Items/Rare Herb` did not resolve | old_save: True
- `OA4` (qa.md:6078) where: A **Wielder Rod of Bone**, either version | steps: **Drop it on the ground** | pass: Its own sprite, not the generic wand. The inventory icon was already correct before this release, so the inventory tells you nothing here -- it has to be dropped | old_save: True
- `TS1` (qa.md:6093) where: Playtest kit, *The Templar shields* | steps: Take the **Spirit Templar Shield**, equip it | pass: Something appears on your character. Before this release it rendered **nothing**. It should be the wooden crusader-cross shield, matching its own inventory icon -- *not* the gold Lion Shield, which was the first fix and was wrong | old_save: True
- `HH39` (qa.md:6156) where: Kill the Khan for Torquemada, on an older save | steps: Finish the game | pass: The same slide, through the quest state | old_save: True
- `AT4` (qa.md:7559) where: Act 8, Goblin Champion, having killed the Khan before Persia | steps: Enter Desert Sprawl | pass: The Khan does not appear. Likewise Grumdjum, if he died earlier. A save that killed them before this release still shows them | new: True | old_save: True
- `LE13` (qa.md:7735) where: Barcelona Cathedral, walk down into the crypt | steps: Stand there a full 2:18 | pass: The monks fade in as the cathedral's ambience fades out, and the loop point is not jarring. **Note whether this save had already entered the crypt.** If an old save keeps the cathedral loop and a fresh one chants, the mix is frozen into the save and the release notes must say so | old_save: True
- `WM9` (qa.md:7764) where: **The regression.** Load a save from 0.88.2 or earlier that holds a magic melee weapon | steps: Look at it | pass: It still has its enchantment and its effect. The 29 original additions were deliberately kept and repointed rather than deleted, because saves reference them by path -- if an old magic weapon has lost its enchantment, that decision failed | old_save: True
- `HO4` (qa.md:6236) where: Same, on a save from before HO3 | steps: *"Then I will put you on your knees."* and fight it | pass: Only the Sergeant turns on you: no *"You struck one of the dead..."*, and the dead around you stay on your side. It starts at full health | new: True | old_save: True
- `LW4` (qa.md:6355) where: **Regression.** A visited Woodcutter Forest (a save from before) | steps: Fight a war leader | pass: Unchanged: the save keeps his old reach, as the issue notes | new: True | old_save: True
- `PD3` (qa.md:6442) where: Faust lured to the Daeva of Pain in Barcelona (`A Hell of An Offer` complete), no relic, a save from before Montaillou (`beforemontaillou`) | steps: Fight the shapeshifter through its clones | pass: When form 3 or 4 dies the clones stop, the bound true form comes up, and the Daeva of Pain arrives at the cave mouth (280,260), trades the three barbs and fights with you; the true form dies and stays dead | new: True | old_save: True
- `CW1` (qa.md:6864) where: Existing save, a companion in the party | steps: Open the companion's orders once, then save | pass: `savecheck.py save latest` shows `Fixt Companion Power Watch=1` | new: True | old_save: True
- `RM1` (qa.md:7053) where: La Calle Perdida, a **new game**, the Dark Wielder tasks done up to Montserrat | steps: Click Relican | pass: *"Greetings, dark brother. What do you seek?"* opens. Before this release the click did nothing | new: True | old_save: True
- `AX1` (qa.md:7078) where: Montserrat, any assassin of the invasion | steps: Kill one, and read the combat log | pass: **152 XP.** Before this release, nothing | new: True | old_save: True
- `PI5` (qa.md:7146) where: A save that already had the pie before this release, the Goblin Girl not following | steps: Click her | pass: *"How many innocents..."* once more. Its first reply is *"I have your pie already, remember?"*, and *"I pulverized him..."* is gone. That reply leads to the after-pie greeting, and the next click opens that greeting directly | new: True | old_save: True
- `RK5` (qa.md:7185) where: An existing save that already bought from him | steps: Reopen | pass: The new stock replaces the old on first open | new: True | old_save: True
- `ER4` (qa.md:7197) where: An existing save with Ernesto in the party | steps: Dismiss and re-invite him, let him die, finish | pass: ER2's slide, not ER1's | new: True | old_save: True
- `EC3` (qa.md:7251) where: An existing save with Ernesto already in the party | steps: Dismiss him, ask him back (*"Sure, come with me."*), level up | pass: As EC1 | new: True | old_save: True
- `CX4` (qa.md:7356) where: **A save from before this release**, with a companion along | steps: Level up | pass: CX3's line with the gains on the end. The watcher armed long ago is saved inline in the save, but the balloon it shows loads from data.dat, so the new text must appear anyway | new: True | old_save: True
- `FS2` (qa.md:7376) where: A save where Fernand is already following, from before this release | steps: Tell him to hold a spot, then *"Walk with me again, Fernand."* | pass: From then on he keeps pace as in FS1. Before rejoining he still lags, which is expected | new: True | old_save: True
