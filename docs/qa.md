# QA

Nothing ships without passing this. A build that is byte-correct on disk has proved only
that the files arrived, not that the game agrees with them -- so every release is a
**release candidate** until a human has played the gates below and signed off.

The order matters. Gates 0 and 1 are cheap and catch the failures that would otherwise
waste a whole play session; do not start Gate 2 until they are green.

The cases below are the authority. [`playtest-guide/`](playtest-guide/) is the same list arranged as a route to walk
in one sitting, and cites these IDs; its `build.py` refuses to build if it cites one
that no longer exists here, so renumbering a case cannot silently orphan the guide.

---

## Gate 0 - automated, before anyone plays

A0.1-A0.12 and A0.14-A0.19 are scripted in [`tools/validate.py`](../tools/validate.py); A0.13 is
[`tools/reachability.py`](../tools/reachability.py), which needs the vanilla archive to
tell our orphans from the shipped game's. Both must be re-run after *any* change to
`files/`:

```
python tools/validate.py
python tools/reachability.py
```

The engine-rule checks behind `validate.py` now live in LionheartModTools as `lhcheck.py`, so
any mod can run them. Its `docs/checks.md` says what each check catches and which defect it came
from, and the tests are in its `tests/test_lhcheck.py`. `tools/validate.py` is a thin wrapper:
it runs those checks over `files/`, adds Fixt's own (the `PROBE ` check, plus the Fixt settings
in `tools/_modtools.py`), and prints and exits exactly as before. `--skip ID` and `--only ID`
take the check IDs that `python <tools>/lhcheck.py --list` prints. `tools/check_series_flow.py`,
`tools/auto_open_risk.py`, `tools/savecheck.py` and `tools/test_savecheck.py` forward to the mod
tools the same way. All of them find the mod tools via `--tools`, `LIONHEART_TOOLS`, or
`../LionheartModTools`. The rows below keep their old wording.

`reachability.py` also has a survey mode - `--survey "Port District"`, `--survey ""` for
the whole game - which reports what the *developers* wrote and never connected. That is
a content-discovery tool rather than a gate, and it is how 0.6.0 was scoped.

It exits non-zero on any problem, so it can gate a build. `--tools` and `--vanilla`
override the two paths it needs. Binary payloads -- `.mdl16` icon art and friends --
are skipped by extension and only checked for being non-empty; every other extension
is parsed, so a new *text* type cannot slip through by being unlisted.

| # | Check | Passes when |
|---|---|---|
| A0.1 | Every `.DialogTree` has its `CDialogTree` wrapper and balanced braces | no parse failures |
| A0.2 | Every `Go to node ID` resolves to a real node (case-insensitively) | zero dangling targets |
| A0.3 | Every named `Requirement=` resolves to a real `.can`, ours or vanilla's | zero unresolved |
| A0.4 | Reply count equals `Go to node ID` count per file | equal in every file |
| A0.5 | Every embedded `Custom Action` / `Custom Requirement` parses | no parse failures |
| A0.6 | Non-dialogue resources round-trip byte-identically through `resource_format` | canonical formatting |
| A0.7 | Both edited `.zax` files parse as `CLayerSaveData` and round-trip byte-identically | identical |
| A0.7b | **Every map -> dialogue node reference matches BYTE-EXACTLY** -- unstripped, including trailing spaces | zero mismatches. A miss here is a hard crash on map entry, not a silent failure, and it is how the Goblin Warrens crash shipped |
| A0.8 | Every `Sound=`, `On the ground=`, icon and `Damage Type=` reference exists in the archive | zero unresolved |
| A0.9 | All files are latin-1 clean and pure CRLF | no mixed endings |
| A0.10 | `mod.json` file list exactly matches what is on disk | sets equal |
| A0.11 | After build: all payload files byte-identical in `data.dat` **and** the loose `data\` mirror | identical in both |
| A0.12 | `data.dat` passes `testzip()` and every entry is `compress_type == 0` | store-only |
| A0.13 | Every node this mod adds is reachable -- `python tools/reachability.py` | zero unreachable. Nodes already orphaned in the shipped tree are tolerated; a Fixt tree is usually a shipped tree with nodes spliced in, and should not inherit the blame for what it copied |
| A0.14 | No can-level quest-item drop is overridden by the generator that spawns it | zero overridden drops. `CSetDestroyedScriptActionAction` in a generator's `After Action` **replaces** the can's `Destroyed Script Action`, so a drop written only on the can is dead code -- this is how the Lava Troll Hide was unobtainable from 0.10.0 |
| A0.15 | Every `=CSomething` names a class the engine registers | zero unknown classes. Checked against the C-prefixed strings in `Lionheart.exe` plus every class vanilla's data uses. An invented class is a hard CTD -- *"Invalid class type"* -- and `CIsQuestStatusCompletedAction` in the Grand Inquisitor's tree shipped in **0.13.0 and survived 27 tagged releases** before a player walked into it |
| A0.16 | No exit this mod makes reachable leaves the player inside a non-interactive sequence | zero hangs. Scoped to trees where **every** exit vanilla could reach ends the sequence, and only to exits vanilla could not already enter, so inherited shapes stay quiet. **Blind spot: "exit" means reply-reachable**, so a node a map opens directly is invisible -- grep the maps before satisfying this by adding actions to a node |
| A0.17 | A field with an empty value is not followed by a brace block | zero orphan blocks. 0.60.5 shipped a Crossroads crash every other gate passed |
| A0.18 | No value is itself a `Key=Value` assignment, and no interaction specifier is installed on the entity that is dying | zero. Both shipped: 0.71.10's builder wrote `Else=<tab>Dialog Tree File=...`, and a specifier added inside a destroyed script can only run once the entity is dead |
| A0.19 | **No node that hands out an item is reachable with no gate crossed while other replies to it are gated** | zero repeatable grants. Found in play in 0.83.3: Brendan's Serpent's Bile had six gated doors and one open one, so it could be taken every conversation. The naive form of this check -- *are all incoming replies gated* -- reports four more trees and all four are false positives, because a gate at a branch entrance with ungated replies inside it is the correct and ordinary pattern. So it walks from the entry points following only ungated replies |

**A0.11 is the one that has bitten this project before.** The loose `data\` tree shadows
`data.dat`; a correct archive with a stale mirror is a mod that silently does nothing.

The validator must itself be negative-tested -- feed it a known-bad file and confirm it
fails. A checker that passes everything is worse than no checker.

---

- `python tools/check_weapon_pools.py` passes. Formatting checks cannot see reachability, and this walks every weapon base item's addition-group tree to assert the pool keeps vanilla's shape, that nothing is reachable twice, and that each addition naming a mesh names the right one for its base.

### When a release adds a reply: check the node's variants

Run `python tools/check_node_variants.py` and look for the node you attached it to.

**Why this is not covered by anything above.** 0.93.3 fixed a duelling lesson that no female
Knight of Saladin could ever reach. Farshad's greeting is chosen by gender and only the male
branch carried the reply that leads to the node the lesson hangs off. Every node resolved, every
requirement parsed, nothing pointed at a missing node, and Gate 0 was silent -- because the
defect was that **one of four entry points into a node could not reach it**. That is a
reachability question about a graph, and nothing was asking it.

The tool finds nodes a map's conditional picks between that share a leading number -- one
conversational beat told several ways, for a man or a woman, an Inquisitor or not -- and reports
where their replies can and cannot go. It is **a survey, not a gate**: it reports about 40 sets
game-wide and most are deliberate, such as an "Evil Goodbye" only the evil greeting reaches. It
earns its keep on one question: *can every variant of this greeting reach the thing I just
added?*

---

## Gate 1 - is it actually live?

Five minutes, and it invalidates the whole session if skipped.

| # | Check | How |
|---|---|---|
| L1.1 | A **new game**, not a save | see *Why a new game* below |
| L1.2 | Fixt is enabled and **last** in load order | `modmanager.py list <game-dir>` |
| L1.3 | The build is newer than the last source edit | re-run `install` then `build` |
| L1.4 | One cheap in-game tell fires | talk to Hrubjub; the `PE 7+` reply is visible on a PE 7+ character |

### Why a new game

Two independent blockers, both confirmed the hard way:

- **New map entities never appear on a save that already entered that level.** The entity
  list is captured into the save the first time the level is visited and restored from
  that snapshot forever after, never re-derived from the `.zax`. This hides Goblin Girl,
  the Goblin Guards and Hub'blub's second store.
- **New dialogue nodes do not retrofit** onto a conversation a character has already had.

Dialogue *text* edits to existing nodes *are* picked up on revisit, which is exactly what
makes this trap dangerous: it builds false confidence that revisiting is a valid test.

### Staging saves

Walk to the threshold of each area once and save there. Reuse those saves for every
iteration in that zone. Suggested set: outside Hrubjub's wall (Gate District), the
Crossroads, the goblin camp entrance, inside Goblin Warrens, the Lake.

---

## The test characters

Fixt 0.1.0's rule is **a check adds a route and never removes one**. One character cannot
prove that: a build that passes everything cannot show whether the vanilla path survived.
Two are the minimum.

| | **Character A - "the noticer"** | **Character B - "the bruiser"** |
|---|---|---|
| IN | 8+ (drives `Outwit 7+`) | 3 |
| CH | 8+ (drives `Schmooze 7+`) | 3 |
| PE | 8+ | 3 |
| ST | 5 | 9+ (drives `ST 8+`) |
| Speech | 55+ by the goblin camp | as low as the build allows |
| Barter | 60+ before Hub'blub | low |
| Tribal | 80+ before Rakeb | none |
| Proves | every new route is reachable | every vanilla route still works and no new route is wrongly offered |

`Outwit` and `Schmooze` are pass-through derived attributes over IN and CH, so those two
stats are what actually move them. Tribal 80 and Barter 60 need deliberate investment;
plan character A around them or the two checks that need them cannot be tested.

---

## Gate 2 - the feature checklist

*Marked against one playthrough in [qa-gate2-save-audit.md](qa-gate2-save-audit.md): 46 rows shown by the save, 11 unsure, the rest not reached; the 38 found stale were rewritten or restored on 2026-11-28.*


Each row: what to do, and what "pass" looks like. Run all of these on **character A**
unless the row says otherwise.

### Fix - the repaired dead ends

| # | Where | Steps | Pass |
|---|---|---|---|
| F1 | Hrubjub, node `20 ate a poet` | Ask what he is, compliment his poetry, then *"I've heard enough. Goodbye."* | Reaches `5 goodbye` ("you must earn your reprieve"), not a dead stop |
| F2 | -- | **Not testable.** `Goblin Sapper`'s `30 goblin name` has zero inbound links; the repair is correct but the node is unreachable | skip |
| F3 | -- | **Not testable.** `GoblinVillager`'s `500 wilderness banter` fires only as a balloon, and balloons have no reply list | skip |
| F4 | Guard Esteban, Crossroads, node `50 Monsters` | Ask about monsters, then "Goodbye." | Reaches `10 Goodbye` ("Be safe traveler.") |

### Extend - the way into the Horde

| # | Where | Steps | Pass |
|---|---|---|---|
| H1 | Hrubjub, first conversation | PE 7+ character approaches | Reply *"You are no scavenger..."* is **visible** |
| H2 | " | Choose it | Node `15 spotted the sap` plays; three replies offered |
| H3 | " | Choose *"I am no friend to these city guards"* | Reaches `100 bad karma`; karma drops 25 |
| H4 | " | Instead choose *"I will be reporting every stone of it"* | Reaches `40 combat threat` |
| H5 | " | Instead choose *"I will keep my observations to myself"* | Reaches `5 goodbye` |
| H6 | Hrubjub, after Speech 20 talk-down (`60 used speech`) | Choose *"You and I may have more in common..."* | Reaches `100 bad karma`; karma drops 25 |
| H7 | Hrubjub, vanilla route | Ask *"Did you kill this town guard?"* then admire his handiwork | Still works exactly as vanilla |
| H8 | Spy quest | Accept, scout the gate, return and report | Quest completes |
| H9 | " | On completion, read his line | Names the warrens beyond the western wood and tells you to use his name |
| H10 | " | Check character sheet and perk list after completion, sworn to no order | `Goblin Chum` title perk; Sneak +10, carry weight +10, Poison resistance +10 |
| H10b | " | Same, on a character already sworn to an order (Templar, Inquisition, Wielder or Saladin) | `Goblin Chum` title perk only: no goblin stat bonus, and the order's faction and rank are still on the sheet |

### Extend - the faction gates

| # | Where | Steps | Pass |
|---|---|---|---|
| G1 | Goblin camp entrance guard | Arrive **after** H8, before any Speech option | Reply *"Hrubjub of the Horde sent me..."* is visible |
| G2 | " | Choose it | Reaches `30 khan`; the camp does not turn hostile |
| G3 | " | Character B, no Horde rank | That reply is **absent** |
| G4 | " | Character A with CH 7+ | The `Schmooze` gate reply is visible and also reaches `30 khan` |
| G5 | " | Vanilla Speech 40 route | Still present and still works |
| G6 | Rakeb | Holding `Goblin Chum`, sworn to no order: bring the woodcutter's eyes and liver; hand them over (either the Barter 35 route or the plain one) | `Goblin Blooded` title perk; Sneak and Barter each +8, Poison and Disease resistance each +10 over Chum |
| G7 | " | Do the eyes quest as your **first** goblin service ever | You become **`Goblin Chum`**, not Blooded -- the cascade grants the next rank you lack, so no service is wasted |
| G7b | Any two further services, in any order | The vodyanoi then the Everlasting; on another save the Everlasting then the vodyanoi | Vodyanoi first: `Goblin Blooded`, then `Goblin Champion`. Everlasting first: `Goblin Champion` at once, and the vodyanoi then adds no title. Neither order goes past Champion |
| G7c | A fourth and fifth service after reaching rank 3 | Anything else pro-goblin | Nothing happens. No rank, no duplicate title perk |
| G7d | The Khan's *"I'm glad we see eye-to-eye, great Khan. Here is the weapon."* reply | Take it holding `Goblin Blooded` | Exactly **one** `Goblin Champion` perk is added, and *Slay the Bounty Hunter for the Khan* completes. That reply both completes the bounty quest and names you Champion, and once advanced twice |
| G8 | Goblin Khan | Hand over the Everlasting holding `Goblin Blooded`, sworn to no order, by any of the three paid routes (`170 Hard Bargaining`, `190 double-crossed`, `195 Charisma`) | `Goblin Champion` title perk and the Champion faction: the sheet now shows G10's totals. Sworn to an order, the title only |
| G9 | " | Earn `Goblin Champion` by three other services (spy, dryad, eyes), then hand over the Everlasting | Sneak, Barter, both resistances, Agility and carry weight are unchanged afterwards: the Champion faction is assigned again, not added on top. Judge by the stats; a second `Goblin Champion` line in the perk list is the vanilla gift |
| G10 | Character sheet with `Goblin Champion`, sworn to no order | Sum the three tiers | Sneak +30, Barter +14, Poison res +35, Disease res +10, Agility +1, carry weight +30 |
| G10b | A character sworn to an order, holding `Goblin Champion` | Character sheet, then the goblin patrol leader at the Crossroads | No goblin bonuses on the sheet and the order's rank unchanged; the patrol leader still offers *"I am listening."* at `10 recognised`. Before 0.99.37 a sworn Champion read as no standing at all |
| G11 | Character sheet after **each** rank | Check the perk list, not just the stats | A TITLE PERK appears at every rung: `Goblin Chum`, `Goblin Blooded`, `Goblin Champion` |

### 0.1.2 - the camp reacts to standing

| # | Where | Steps | Pass |
|---|---|---|---|
| T1 | A goblin villager in the Warrens | Talk to one at **rank 0** | The vanilla threat, and only the Speech way out |
| T2 | " | At **any rank** | *"Word travels, and your name has been in three mouths this week."* The spear comes down |
| T3 | " | At **rank 3** | The goblin kneels. *"Forgive it, Champion."* |
| T4 | Rakeb | Holding `Goblin Blooded` | *"I have done the clan's work with my own hands. Speak to me as clan."* -> `5 clan business`: *"Clan. Yes. The frogs have been saying so for a while..."* No tourist's price |
| T5 | " | At **rank 3** | He is not sure the clan should be glad -- *"a door left open, and doors are how weather gets in"* |
| T6 | The Khan, entering his cave | At **rank 3** | A different greeting: *"Not 'morsel'. Not today."* <span>If he still opens with the morsel line, the map-side rank gate failed</span> |
| T7 | " | At rank 3, when he demands entertainment | You can refuse: *"Ask the room whether the Khan's champion dances."* |
| T8 | " | At **rank 0-2** | Every vanilla greeting and the entertainment demand are unchanged |
| T9 | Goblin Girl, **first meeting**, with the River Dryad already dead | Talk to her | *"You're cute for a... whatever it is you are."* **Not** the snails line. Reported from play: she used to greet a stranger as an old friend |
| T10 | " | Same, with the **woodcutter** already dead | Still the first-meeting line. World state must never beat first contact |
| T11 | " | Talk again after that first meeting | *Now* the state greetings apply -- snails if the dryad is dead, the woodsman line if he is |
| T12 | The Khan, **first meeting at rank 3** earned without the Everlasting (spy + dryad + eyes) | Enter his cave | The **vanilla** greeting. He must not claim the Everlasting hangs on his wall |
| T13 | " | Then deliver the Everlasting and return | *Now* the Champion greeting |

### 0.1.4 - what playtesting found

Every case here exists because a play session found a defect that static checking could
not. All of these have now been seen working. They are kept because a regression in any of them
would be invisible to every static check the project has -- which is how each got here.

| # | Where | Do | Expect |
|---|---|---|---|
| F1 | Anywhere | Perform three goblin services | All three title perks held (`Goblin Chum`, `Goblin Blooded`, `Goblin Champion`), and the Crossroads patrol leader's `10 recognised` offers *"I am listening."* -> `20 the offer`. Every tier once granted `+1` and replaced the last, so the contract refused players who had earned it. **Confirmed in play** on the old rank system |
| F2 | " | Sworn to no order: compare the sheet after each title to the one before | Each tier is the running total of everything beneath it: Blooded keeps Chum's Sneak, Poison and carry weight; Champion keeps Blooded's Disease resistance and Barter |
| F3 | Goblin Warrens | Rakeb, at three points in his errands | Eyes job taken, not delivered -> *"we do not see the eyes"*. Fish killed, second job untaken -> *"I have a job for you"*. All done -> *"the items have served you well"*. All three were unreachable. *"we do not see the eyes"* **confirmed in play**; the other two rungs are not. Needs a character new to the map |
| F4 | " | Ask the girl for a pie twice; ask Rakeb for the fish job twice | Neither is given twice. Both were farmable |
| F5 | Crossroads | Kill Esteban, return to the patrol leader | He pays, the quest completes, his own quests fail. A corpse still *exists*, so the check had to ask whether he was *alive* |
| F6 | Anywhere | Read the rank titles you hold | Each describes standing, not a deed you may not have done |
| F7 | Goblin Warrens | Talk to the goblin girl twice | The second visit is not the first-meeting line |
| F8 | " | Click every reply on her first-meeting node | No blank option that does nothing. Six such replies were repaired |

### Extend - the checks

| # | Where | Steps | Pass |
|---|---|---|---|
| C1 | Trapped Conquistador (Lake) | Character A, CH 7+ | Herald reply visible; leads to `35 herald` then `40 Return Barcelona` |
| C2 | " | Character A, IN 7+, on any of the three argument nodes | Deduction reply visible; goes straight to `40 Return Barcelona` |
| C3 | " | Character B, ST 8+ | *"I am your next challenger..."* visible; goes to `40 Return Barcelona` |
| C4 | " | **Character B** | The vanilla "Where is your home?" route still works, and CH/IN replies are absent |
| C5 | " | From `40 Return Barcelona`, recruit him | He joins as a companion, XP awarded |
| C6 | Rakeb (Goblin Warrens) | Tribal 80+, at node `30 Explanation` | Reply about frogs/mirrors/entrails visible; reaches `35 fellow practitioner` |
| C7 | " | Character B | That reply absent; *"I don't speak Goblin"* still there |
| C8 | Goblin Khan | CH 7+, at `11 Earn Goodbye` | Charm reply visible; reaches `16 flattered khan`; XP awarded |
| C9 | " | Character B with Speech 25 | Vanilla flattery reply still works |
| C10 | Grumdjum, dryad branch | IN 7+, **Speech below 20** | The dryad reply is now visible (it was Speech-only before) |
| C11 | " | Speech 20+, IN below 7 | Still visible -- the Speech route was not removed |
| C12 | Grumdjum (Lake), `10 Smart Goblins` | IN 7+ | The Bonecrusher reply is visible; reaches `11 fellow pedant`, which returns cleanly to `20 The Offer` |
| C13 | Grumdjum, `81 Magic Node` | Thought 80+ | The reservoirs reply is visible; reaches `82 the residue theory` |
| C14 | Grumdjum, `91 Dryad Magic` | IN 7+ | The "you are afraid I will listen to her" reply is visible; reaches `92 why silence her` |
| C15 | " | From `92`, choose *"I will hear her out first"* | Conversation ends without accepting the kill contract; the dryad can still be talked to |
| C16 | Grumdjum, `110 Goblin Poetry` | CH 7+ | The craft-praise reply is visible; reaches `120 More pun-ishment` |
| C17 | " | After C16, talk to the Goblin Khan | The "I could tell you a Goblin poem" option is available -- the Schmooze route sets the same flag the vanilla routes do |
| C18 | Grumdjum | **Character B** | All four new replies absent; every vanilla route through his tree still works |
| C19 | Bludjund (Barcelona wall), `10 brain` | ST 8+ | The wrist reply is visible; reaches `30 used speech` and he backs off |
| C20 | Bludjund, `50 secret mission` | IN 7+ | The "what else are you not telling me" reply is visible; reaches `55 not telling`, which returns cleanly |
| C21 | Bludjund, after the spy quest (`1 start likes you`) | CH 7+ | The full couplet reply is visible; reaches `1 he likes poem`. The vanilla `IN 4` reply is still there too |
| C22 | Daughter's guard (Scar Ravine) | ST 8+ | The "Try." reply is visible on `21 Goblin cuts in`; reaches `71 backs down` (*"Take her. Take her! She is all bones anyway."*), the child is freed, XP awarded |
| C23 | " | Horde rank | The Khan's-favour reply is visible; same outcome, no Speech needed |
| C24 | " | Any character | *"What would you take for her?"* is visible and reaches `40 goblin offers trade` -- **unreachable in vanilla** |
| C25 | " | From `40`, Barter 55+ | The salt-pork offer is visible; reaches `72 the trade` (*"Salt pork keeps. Children do not."*) and the child is freed |
| C26 | " | From `40`, **Character B** | Only the fight and the walk-away replies; both still behave as vanilla |
| C27 | " | **Character B**, whole scene | The Speech 55 route and every combat route work exactly as vanilla |

### Restore - the cut characters

| # | Where | Steps | Pass |
|---|---|---|---|
| R1 | Goblin Warrens, near the Khan's court | Enter the map on a fresh save | **Goblin Girl is present and talkable** |
| R2 | " | Talk to her the first time | Node `1 First time PC enters village` plays |
| R3 | " | Talk again | Node `2 PC Enters the village again...` plays |
| R4 | " | *"give me some sugar"* -> insult her complexion | `7 sugar part 2` -> `90 Follow` |
| R5 | " | Rebuff her instead | `80 Rebuffed`, conversation ends cleanly |
| R6 | " | After killing the woodsman, choose *"why don't you find a nice goblin man"* | Node `250 Rejection` plays and **ends cleanly** (this node did not exist in vanilla) |
| R7 | Goblin Warrens, southern approach | Enter the map | **Two guards present**, conversation auto-advances through all four nodes to *"Shhh, did you hear something?"* |
| R8 | " | Attack the camp / trip the hostility relay | Both new NPCs turn hostile with everyone else |
| R9 | Goblin Girl, **after killing the River Dryad** | Talk to her | She greets you with `110 New Hero in town` (the snails), not the first-meeting line |
| R10 | " | Talk again | `120 Player returns again after killing dryad...` |
| R11 | Goblin Girl, **after killing the woodcutter** | Talk to her | `200 Returning after killing the woodsman` -- this is the gateway to the whole pie chain, and it was unreachable until the generator learned to pick a greeting by state |

### Restore - the poisoned pie

| # | Where | Steps | Pass |
|---|---|---|---|
| P1 | Goblin Girl, after bringing the woodsman's liver | Take the plain reply | Node `290 follow 3` plays; **pie appears in inventory** |
| P2 | " | Check the inventory entry | Named "Liver Pie", correct pie icon, description unchanged from vanilla |
| P3 | " | PE 7+ character | *"a sharp green smell"* reply visible; reaches `227 momma's seasoning` |
| P4 | " | IN 7+ character | The "measuring me for a pot" reply visible; reaches `227` |
| P5 | " | From `227`, accept | Still receive the pie, then `290 follow 3` |
| P6 | Inventory | Move the pie to a HotKey slot | It is accepted (vanilla could not be slotted at all) |
| P7 | " | Eat it at full health | Poison damage ticks over roughly a minute; not instantly lethal |
| P8 | " | Drop it | Ground pickup model appears and can be picked back up |

### 0.2 - the Goblin Girl follows, but only in the Warrens

Vanilla wrote three follow nodes for her and wired none of them. Restoring the behaviour
means restoring its boundary too: the point of this section is as much that she **stops**
as that she starts.

| # | Where | Steps | Pass |
|---|---|---|---|
| F1 | Goblin Warrens, at any follow node (`90`, `190`, `195`, `290`) | Take the accepting reply | She falls in behind you and keeps up across the cave |
| F2 | " | Take the declining reply instead | Conversation ends, she stays put, nothing else changes |
| F3 | " | Open the conversation and press Escape | Same as F2 -- decline is the default reply, so cancelling is never the committing path |
| F4 | Warrens main exit, **while she follows** | Click the exit | Node `295 goblin girl stays behind` opens instead of the map change |
| F5 | " | Take *"Not yet. There is more down here."* | **You do not leave the map.** She is still following |
| F6 | " | Take *"Wait here for me."* | She stays; you arrive at the Mongol Camp **alone** |
| F7 | Waterfall passage exit, while she follows | Same as F4-F6 | Node `296 goblin girl stays behind waterfall`; different line, same behaviour |
| F8 | Either exit, **not** following | Click the exit | Straight map change, no dialogue -- vanilla behaviour is untouched |
| F9 | Mongol Camp, after F6 | Walk around | **She is not with you.** This is the whole point; if she is here, the release lost its race with the relocate and Mongol Camp needs vanilla's remover entity |
| F10 | Warrens, kill her while she follows | Then click an exit | Straight map change, **no farewell from a corpse**. Her death script clears the marker, and the exit also checks `CIsAliveAction` |
| F11 | Warrens, leave and return while she followed | Talk to her | She is where you left her and still greets by quest state |

Confirmed in play: F1 and the main-exit farewell. **F2, F3, F5, F7, F9, F10 and F11 are
unobserved.** F9 and F10 are the two that matter -- they are the failure modes that turn a
bounded follower back into a full companion, or into a ghost saying goodbye.

### 0.2 - Esteban and the bandit you killed before he asked

Kill the Crossroads bandit before Esteban raises it, tell him so, and he verifies your
claim. The relay that brings him back opened `113 Thief success` -- *"Good work! Here is
your justly deserved reward"* -- congratulating you on an assignment he never made. The
node written for this path, `114 pre assigned thief success`, was reached by nothing.

The path is exclusive: `60 Thieves` sits behind `Esteban will not reassign thief quest`, so
the relay can only fire for a player he never asked.

| # | Where | Steps | Pass |
|---|---|---|---|
| E1 | Crossroads | Kill El Bandito Rie **before** taking any Esteban quest, then talk to him and ask about thieves | The reply *"I've already taken care of those thieves"* is offered |
| E2 | " | Take it | He verifies, screen fades, and he returns with *"**Really? Most excellent.** Here is your reward"* -- **not** *"Good work!"* |
| E3 | " | Check money and log | 150 gold and the XP from the verify step, `Find the Crossroads Bandit` completed. Unchanged from before this fix -- the payout was never the broken part |
| E4 | " | If the wasps are also dead, take *"I have also slain the wasps"* | Wasp quest completes, 100 gold, **and he now answers** with `103 wasps killed` -- *"Muy excelente!"* Before, the conversation ended silently |
| E5 | " | Take *"I should be on my way"*, or press Escape | `10 Goodbye`. This reply did not exist on the node before; its default used to push you on to `35 dangers 2` |
| E6 | Crossroads, the **assigned** route | Take the thief quest from Esteban normally, then complete it | Still reaches `113 Thief success` and *"Good work!"* -- 113 is reached from six other places and must be untouched |

E6 is the regression that matters. E3 and E4 guard against double-payment: the wasp
completion lives on the reply, and `103 wasps killed` pays nothing itself, so the
retarget cannot pay twice.

### 0.5 - buying Tomas out

The lost boy is in the Troll Pit and the rescue already worked peacefully in vanilla --
nothing about Tomas is gated on killing trolls. The fighting was only ever about *reaching*
him. This makes that reachable without a fight, by settling what he owes.

One invented fact, and only one: he was caught stealing Red Ore. It explains the capture
without making the trolls monsters, it explains why the Eduardo trade broke, and it turns
Tomas's own shipped line into a caught thief's account rather than testimony.

| # | Where | Steps | Pass |
|---|---|---|---|
| B1 | Troll Pit, **on** the Tomas quest | Talk to the alpha | A new reply: *"I am looking for a human child. Small, and not from down here."*, leading to `96 the boy` |
| B2 | " | Not on the quest | That reply is **absent** |
| B3 | " | Ask his price | Two hundred gold -- *"Not for him. For the times we did not catch him."* (reworded 0.99.24) |
| B4 | " | Pay it (needs 200) | 200 taken, the pit stands down, XP |
| B5 | " | **Barter 40+**, with 100 gold | 100 taken instead. The reply is absent below Barter 40 or under 100 gold |
| B6 | " | **Speech 45+** | He concedes for nothing -- *"A child. Yes. Sent by men who are not"* |
| B7 | " | Refuse and threaten him | Combat, and the peace switches **off** |
| B8 | After settling any way | Walk the pit and find Tomas | No fighting needed. He leaves under his own power, as vanilla |
| B9 | " | Tell Tomas you did **not** kill the trolls | *"That's too bad. I was looking forward to getting revenge."* Vanilla's own line, and the sting the peaceful route earns |
| B10 | " | Talk to the alpha again | The offer is gone -- it is gated on the debt being unsettled |
| B11 | " | Check gold after B4/B5 | Taken exactly once. Reloading and re-settling must not charge twice |

B9 is the point of the whole thing: you buy the boy out, and he resents you for it. That is
in the shipped text -- nothing was added to Tomas.

**B12-B16: the parley, and the deadlock it fixes.** Found in play. The negotiation above
lives on `95 the chief`; the chief is talkable *only* while `Troll Peace Keeper` runs
(his generator carries no interaction specifier of its own); and the peacekeeper was
started by exactly two things -- node `30 troll trade`, which requires the wererats to be
dead already, and nodes `97`/`98`, which **are** the chief's negotiation. The only road to
peace ran through the chief and the only road to the chief ran through peace. A player who
had not exterminated the wererats could not reach any of it. The negotiation was built and
the door was never cut.

The Warning Troll grants the parley, because he is the one vanilla already put at the
entrance to decide whether you go further. It buys safe passage, not the boy.

| # | Where | Steps | Pass |
|---|---|---|---|
| B12 | Sewers entrance, **on** the Tomas quest | Talk to the Warning Troll | *"A boy came down here from the city and did not come back up. Small, human. Have your people seen him?"* on **both** `01 Greeting` and `20 no trust` |
| B13 | " | Not on the quest, or debt already settled | Both are absent |
| B14 | " | Take the parley | He points you deep, past the water. Peace comes on. `make troll mad` is switched off, so he does not re-aggro as you walk away |
| B15 | " | Walk to the chief and negotiate | B1-B11 all reachable now |
| B16 | " | Open with *"I come in peace, Eduardo said..."* | `20 no trust` is no longer a fight-or-leave dead end -- parley and the wererat route are both there |

B14's `make troll mad` clause is the specific thing to watch. That trigger is what caused
the earlier *"if I walk by the greeting troll he turns hostile"* report, and node
`30 troll trade` switches it off. The parley now does the same; if the gatekeeper turns on
you after granting passage, that is the cause.

Reply **order** on `01 Greeting` changed as a side effect: the menu now reads talk, leave,
wererats, parley, fight, where vanilla read talk, fight, leave. Which reply carries
`Is Default Reply=1` is unchanged -- vanilla marks the *combat* reply as the default on
that node, and that has been left alone rather than quietly rewritten.

B5 and B6 are the gate checks. If either reply shows up for a character who does not have
the skill, a gate has failed open.

### 0.5 - the Red Ore trade

Vanilla writes four ways to get Eduardo his Red Ore -- buy it, steal it, fight for it, or
just go -- and every one of them ends on the same line: set `3KL9W1JQ`, walk to the pit.
Node `75 Red Iron Barter or Speech` has Eduardo say *"if you can do so peaceably, then that
would be the best for all"*, and the game then provides no peaceable path at all, because
until 0.5 nothing could stop the trolls attacking.

This keeps that promise. The chief's grievance was already written -- *"Your city has eaten
this rock for years and paid us in nothing"* -- and `98 talked down` ends on *"tell the men
who sent him that we counted every time."* The player carries that word.

Cross-map state is a **quest**, not a marker: `CCheckExistenceAction` only sees the loaded
map, and Eduardo is in Barcelona while the chief is in the Sewers. The one marker is *"the
chief has already given his terms"*, read only in the pit, and its whole job is to stop the
offer reappearing and dragging the quest backwards.

| # | Where | Steps | Pass |
|---|---|---|---|
| O1 | Troll Pit, peace **not** made | Talk to the chief | The ore reply is **absent** -- it is gated on the peace being live |
| O2 | " | Make peace (either route), talk to the chief | *"Is there anything your people need from the city? I can carry word."* -> `100 the ore`, where the chief names the ore and *"the smith, Eduardo"* himself |
| O3 | " | Hear him out | Node 100, then his four terms: dig and stack, one man in daylight, paid in **iron not coin**, the same face each time |
| O4 | " | Accept | Quest **The Red Ore Trade** appears at state 1 |
| O5 | " | Talk to the chief again | The offer is **gone**. If it reappears the marker gate failed and the quest can be walked backwards |
| O6 | Gate District, Eduardo | Open the conversation, any greeting | The reply *"Their chief sends you terms"* is on **every** opening, not buried in a topic |
| O7 | " | As a Demokin / Sylvant / Feralkin / wizard / after insulting him | Still present -- all eight openings carry it |
| O8 | " | Give the terms | `790 the troll terms`: he sets down the tongs. Then `791 terms weighed`: *"Years I have sent boys down there in the dark and told myself it was their business to come back."* |
| O9 | " | Agree | `792 agreed`: he names no runner (*"I will find somebody who can be relied upon"*), and *"I will tell them."* moves the quest to state 2. With Tomas found, *"Send Tomas..."* is offered too, and `793 send the boy` names him and sets the same state |
| O10 | " | **Barter 35+** | The second acceptance reply is present; absent below it |
| O11 | Troll Pit | Return to the chief at state 2 | *"The smith has agreed. He will deal with you directly, and no more runners in the dark."* -> `102 word carried`: he nods at a chest across the pit, *"Take one, with your own hands."* Its reply completes the quest and pays **1509 XP** |
| O12 | " | Walk to the red ore chest and take what drops | One **Red Ore** by the chest, with the ore drop sound; it goes into inventory and the trolls do not move. Clicking the chest again drops no second ore |
| O13 | " | Talk to him again | Nothing repeats. No second ore, no second grant |
| O14 | " | Check Davinci's quest | The ore behaves exactly as looted ore does -- this adds an item, it does not touch `3KL9W1JQ` |
| O15 | Any | Never talk to the trolls at all | All four vanilla routes unchanged. Eduardo's node count is vanilla + 3 |

O9 is the payoff and the reason the quest is worth writing: the runner Eduardo names is the
boy you just bought out of that same pit, paid properly this time. It closes the debt quest
without a line of new Tomas dialogue.

O14 is the risk case. The chief's ore must not activate a Davinci state -- a player who
never took that quest would have it moved for them. It gives the item and nothing else.

**XP, and why the numbers moved.** A lava troll is worth **1509**, and the pit holds far
more of them than any quest can offset -- the peaceful route is XP-negative by construction
and always will be. But it should not be *punitive*. The Tomas debt was paying **200** for
talking a chief out of a hostage, less than a seventh of what stabbing one troll pays. That
is not a choice offered to the player, it is a tax on taking it. So:

| Grant | Was | Now | Precedent |
|---|---|---|---|
| Tomas debt settled | 200 | **1003** | vanilla grants 1003 exactly 36 times |
| The Red Ore trade | - | **1509** | one lava troll; vanilla grants 1509 exactly 36 times |

Both are native vanilla figures rather than numbers invented for the mod, and both sit well
under the 4004 ceiling. Two more allied quests at this scale are specced in `plan.md` (the
chief's spirit, and speaking for the trolls to Enrique).

### 0.5 - the missing blank line: 47 broken replies across three releases

Found in play: the Eduardo ore conversation completed on the Barter path, the quest did not
advance, and returning to the chief did nothing.

**A blank line before every reply is structural.** Vanilla holds this without a single
exception -- 10915 replies, 0 violations. Without it the reply is swallowed into the one
before it: it never appears as its own choice and its `Custom Action=` never runs. Node
`792 agreed` had two replies separated by nothing, so the `CActivateQuestStateAction` that
advances The Red Ore Trade was never reached.

The cause is systemic, not local. Every helper this project used to reorder or append
replies rebuilt the node with `CR.join(r.rstrip(CR) for r in reps)`, which strips the
separator and never restores it. That helper has been copied forward since 0.2.0:

| File | Sites | Shipped in |
|---|---|---|
| Herbalist Dialogue | 21 | 0.4.0 -- Quinn's reagents, unplayed |
| Warning Troll | 16 | 0.5 |
| GoblinKhan | 5 | 0.2.0 |
| Jafar | 2 | 0.3.0 -- the scimitar |
| Blacksmith | 1 | 0.5 |
| saladinknightcan | 1 | 0.3.0 |
| Guard Esteban | 1 | 0.2.0 |

Plus one in the playtest kit's own `Merchant Lope` menu hook, which means the test kit has
been partly broken as a testing instrument.

**Jafar's `3 Return Dialogue` is on that list**, and that is the node the Sacred Scimitar
hand-in was spliced into after being reported unreachable *twice*. The splice was correct
both times. It may well have been landing in a malformed node the whole way.

| # | Where | Steps | Pass |
|---|---|---|---|
| BL1 | Eduardo, ore terms | Agree on the **plain** path | Quest reaches state 2. Chief's return reply appears |
| BL2 | " | Agree on the **Barter 35** path | Same -- this is the reported failure |
| BL3 | Amir, with the Sacred Scimitar | Open the conversation | The hand-in reply is reachable from the greeting |
| BL4 | Quinn | Each of the three reagent turn-ins | All 21 repaired sites are in this tree; every turn-in reply must be selectable |
| BL5 | Goblin Khan / Esteban | Re-walk 0.2.0's branches | 6 repaired sites |
| BL6 | Any | `python tools/validate.py` | Gate 0 now fails on a missing separator and names the node |

BL6 is the real remedy. Gate 0 never checked this and so never saw any of it; it does now,
and the check was verified by deliberately breaking a node and confirming the gate caught it.
BL3-BL5 are regression passes over content that was signed off while quietly damaged.

### 0.5 - continuity audit of the whole troll faction

Every Fixt-authored node across the three trees was walked with the check in the modding
skill: enumerate every arrival, ask what the player has actually been *told* on each, and
compare that against what their reply claims. Six things came out. Gate 0 passed all of them
before and after -- a reference checker cannot see that a sentence is false.

| # | Where | Steps | Pass |
|---|---|---|---|
| AU1 | Warning Troll, `20 no trust` | Character who has done **nothing** about the wererats | The *"wererats are finished"* reply is **absent**. Before this it was ungated -- see below |
| AU2 | " | Wererats resolved by any of the three routes, **not** on Quinn's hide errand | *"The wererats are finished. The beggars' guild is done."* appears, exactly as on `01 Greeting`, and reaches `30 troll trade`; no hide is given |
| AU3 | Troll chief, ore offer | Never took Eduardo's or DaVinci's Red Ore quest | *"Is there anything your people need from the city?"* -- the player claims nothing. The **chief** names the ore and names Eduardo |
| AU4 | " | Then hear the terms | *"The smith sends one man"* now has an antecedent |
| AU5 | " | Rite offer | *"There is a dead troll out on the rock bigger than any I have seen standing. Who was he?"* is an observation, and `110 the field of them` answers it: *"You saw. Good."* |
| AU6 | " | Speak-for-us offer, **never having met Enrique** | The player asks who sent the bodies; the chief answers *"Enrique Garcia. The beggars' man."* (reworded 0.99.24) That is also how the player learns where to go |
| AU7 | Eduardo, node 792 | Never took Marisol's quest | He does **not** name Tomas |
| AU8 | " | Tomas rescued | A gated player reply offers him, and node 793 is Eduardo realising who he had been sending down there |

**AU1 was an exploit, not a wording slip.** When the wererat reply was spliced into
`20 no trust` last turn the text was copied and its requirement was not. The copy on
`01 Greeting` carries a real gate -- `CAND(CAND(on Quinn's hide quest, do not already hold a
hide), COR(wererat cure done, COR(Beggar Master killed, Beggars destroyed)))`. Ungated, any
character at any time could claim the wererats were dead and collect **peace and a free Lava
Troll Hide**. Both copies now carry the identical gate, and the build asserts they match.

AU3-AU6 are all the same shape as the three continuity bugs already on record: a **player's
own line** asserting something they only learn on one route in. The repair in every case was
to let the NPC supply the fact instead, which reads better as well -- an NPC answering a
question beats an NPC agreeing with an accusation.

CAND nests (210 vanilla uses) and COR exists (121), so multi-condition gates were available
the whole time.

### 0.5 - the chief's errands are tiered, not offered all at once

Found in play: peace lands and a troll who has never met you offers a trade negotiation, a
burial rite and political representation in the same breath. That is a quest dispenser,
which is the one thing a faction is not supposed to read as.

Each errand now needs the one before it:

| Tier | Errand | Available once | Why there |
|---|---|---|---|
| 1 | **The Red Ore Trade** | peace, however you got it | Business, not trust. He has been robbed for years and would say so to anyone who could carry it upstairs |
| 2 | **The Chief Before** | the ore trade is complete | He has watched you carry his word honestly and come back -- which is the whole of what the rite asks for. Handing a stranger his predecessor's body is not |
| 3 | **Speak for the Trolls** | the rite is complete | Being their voice in the city is the deepest of the three, and node 132 lands hardest once you have buried the chief that day made |

This is a **deliberate departure from `plan.md`**, which wanted the errands parallel so that
"none of them is a toll on the one before". In play that reads as a dispenser. Play wins.

The tier gates drop the peace operand on purpose: the chief cannot be spoken to at all
unless the peacekeeper is running, so a completed ore trade already implies peace.

| # | Where | Steps | Pass |
|---|---|---|---|
| TR1 | Troll chief, first conversation | Peace just made, nothing done | **Exactly one** errand offered -- the ore trade. Plus the Tomas reply if you are on that quest, the flavor replies, and the goodbye |
| TR2 | " | Take the ore trade, return before finishing | No new offers. The ore offer itself is gone |
| TR3 | " | Finish the ore trade | The rite appears. Speak-for-us does **not** |
| TR4 | " | Finish the rite | Speak-for-us appears |
| TR5 | " | Finish all three | No offers left. Only flavor and the goodbye |
| TR6 | " | Reach peace via the **wererat** route, never taking the Tomas quest | The ore trade is still offered -- tier 1 keys on peace, not on Tomas |

TR6 also covers a continuity fix of the same class as the Eduardo/scimitar error. The ore
offer used to open *"You said my city has eaten this rock for years and paid you nothing"*,
quoting node 96 -- the **Tomas** negotiation. A player who reached peace by exterminating
the wererats never heard that line. It now stands on its own either way.

### 0.5 - the chief before

`05 Troll Pit` holds **thirteen corpses in one tight cluster**, x 4265-4939, y 2500-3089:
four dead lava trolls, one dead `Lava Troll Boss`, and the eight who killed him -- two
wererats, two guard dogs, two thieves, a thug and a prisoner. The living chief stands at
(5185, 2640), a couple of hundred units off the lip of that field. The map author staged a
battlefield, put the new chief on the edge of it, and wrote not one line about any of it.

This is also a **correction to `plan.md`**, which proposed a spirit quest on the grounds
that the pit holds "30 Spirit generators" and the trolls' dead are unquiet. Those
generators create `Inventory/Enemy Drop Items Cans/Spirit Energy/Spirit 5 Huge Entity` --
they are mana pickups, not ghosts. The corpses are the real content, and they are better.

The invented fact is one line of custom: a chief must be counted by someone who was not
there. It is what makes the errand impossible for the trolls and possible for the player,
and it is why the bodies have lain untouched rather than the trolls simply not caring.

| # | Where | Steps | Pass |
|---|---|---|---|
| CB1 | Troll Pit, peace made, The Red Ore Trade done | Talk to the chief | *"There is a dead troll out on the rock bigger than any I have seen standing. Who was he?"* -> `110 the field of them` |
| CB2 | " | Peace **not** made | That reply is absent |
| CB3 | " | Hear him out | Node 111: a chief is counted by one who was not there. Quest **The Chief Before** at state 1 |
| CB4 | " | Talk to him again | The offer is gone -- marker-gated, cannot run backwards |
| CB5 | Troll Pit, far east end | Walk to (4736, 3014) | The old chief's body. **It can be clicked and it talks** |
| CB6 | " | Read node 120 | It names what is lying around him, and does not arrange them |
| CB7 | " | **Not** on the quest | Node 120 still opens; the rite reply is absent, the look-and-leave reply is not |
| CB8 | " | Stand the rite | Node 121. Quest to state 2 |
| CB9 | Back at the chief | Tell him | Node 112 -- the trolls move east *en masse*. **1509 XP**, quest state 3 |
| CB10 | " | Talk again | Nothing repeats |

**CB11-CB14: the rite has to change the field.** Node 112 says a great many trolls begin
moving east and that they will fetch their dead now, and originally nothing changed -- the
line was something the player could walk back and disprove. Vanilla's idiom for a change the
player should not watch happen (`Blacksmith map.zax`) is `CFadeScreenDownAction{Time Until
Auto Fade Up=2}` with a `CDelayAction` making the change inside the dark; the fade restores
itself, which is why `CFadeScreenUpAction` has exactly one use in the whole game.

| # | Where | Steps | Pass |
|---|---|---|---|
| CB11 | Troll chief | Turn in the rite | The screen fades down and comes back by itself |
| CB12 | The field | Walk back in | **The five troll bodies are gone.** The eight raiders are still lying there |
| CB13 | " | Read what fires now | Node 125, not 120 -- it describes the drag marks and what was left. Node 120 must **not** fire, it describes a body that no longer exists |
| CB14 | " | Before the rite | Node 120 still fires normally |

CB12 is the point. Only the trolls' own dead are taken, which is what node 112 actually says
-- "we will go and fetch them now, all of them" means all of *theirs*. The thieves, the dogs
and the two Barcelona men stay on the rock, which is a better image than clearing the field.

**CB15-CB19: desecrating the body.** `Absorb Spirit` (Tribal, offensive) is cast on a
corpse: it heals the caster -- much more with the Demokin `Vampiric Fury` trait -- fades the
body out, deletes it, and sends `Message=After Death Spell` to it. `Corpse Bomb` and
`Raise Enemy` send the same message, so one handler catches all three.

Listening for it is vanilla's own idiom (5 uses); `Gate House Near Thieves` has a corpse that
deactivates its walk-in poly when consumed. This goes further on the maintainer's call: the
peace ends and the tribe turns on you. They could not go to him themselves, they asked you
precisely because you owed him nothing, and you ate him.

| # | Where | Steps | Pass |
|---|---|---|---|
| CB15 | The field | Cast **Absorb Spirit** on the old chief | You are healed and the body is consumed -- vanilla behaviour, unchanged |
| CB16 | " | Immediately after | **The chief speaks** -- node 127 -- and then peace ends and Lava Troll, Troll Chief and the gatekeeper all turn hostile |
| CB16b | " | **Without ever being given the errand** | Same reaction -- he still arrives, they still turn. But the line is node **128**, not 127 |
| CB16c | " | With the errand given | Node **127** -- the only case where "I asked you because you owed him nothing" is a sentence he can say |
| CB16d | " | Having fought your way east through a hostile pit | Node 128 still reads correctly. It says nothing about alliance or permission |
| CB17 | " | Check the journal | **The Chief Before** is failed. No-op if it was never taken |
| CB18 | " | Walk back into the field | Node **126**, not 120 -- a shape in the dust, and the eight raiders left. Node 120 must not fire |
| CB19 | " | Do it having never taken the rite | Same reaction. Peace still ends; the errand is simply never offered |

**How it is staged.** The corpse's message handler does nothing but trigger a `CRelayAI`,
`Troll desecration relay`, which owns the whole scene in thirteen actions: begin a
non-interactive sequence, swap the field trigger, delete the chief from his post, force-
generate him and four Lava Troll Supers **north of the player** at (4790, 2690) and
(4790, 2670), end the sequence at 4s, open his line at 4s, switch off the peacekeeper, turn
everyone at 10s, and fail the rite.

The arrivals are pacified at their generators -- `CRemoveCategoryAction` off Enemy, then
`CSetTargetTypeAction` -- so they cannot swing while he is talking, and each carries a
`GetCloseThenTalk` specifier because `CGoToCombatAction` works by *converting* an existing
specifier and silently does nothing without one.

**The hostility is on the relay's timer, not on the reply, and that is deliberate.** A reply's
`Custom Action` does not execute when the conversation was opened by a script rather than by
an interaction specifier -- proven twice with a 500 XP probe placed first in the array, under
both `Speaker=Troll Chief` and `Speaker=$trigger`. Anything that must happen when this line
closes has to be timed instead. The reply keeps `Icon=Fight Icon` as the player's only warning.

There is no walk and no camera. Both were built and removed: `CAssignMoveRelativeAction` is a
dragon knockback rather than a walk, `CGoToAI` skated them and left them on the wrong side, and
the `CAIAttractCamera` chain never tracked. Node 127's text was always written for an arrival
nobody witnesses -- "You do not see him come. He is simply there" -- so spawning them in place
is what the prose already describes.

CB16 is the whole reason node 127 exists. Without it the sequence read as: cast a spell, the entire pit goes red, no reason given -- node 126 was the only explanation and it needs the player to walk back into the field, which mid-fight they will not.

**CB18 is the prose check** and the reason this was built at all: without it the player walks
into an empty patch of rock and is told about a troll bigger than any they have seen standing.

**Known and accepted:** `Corpse Bomb` has a radius, so a Tribal caster fighting near the
field can destroy the body without intending to, losing the errand *and* the alliance. That
is a deliberate call, not an oversight -- but it is the most likely way a player meets this
without understanding why.

**CB5 is the risk case and the reason this needs a playtest.** The specifier is hung on the
corpse generator's `AIs to Add`, which is the documented way every generated NPC in the game
gets its dialogue -- but it has never been done on a *corpse* here, and a dead body already
carries a loot interaction. If the body cannot be clicked, the fix is known and proven: move
the specifier onto the `Troll Peace Keeper`'s two-second tick, which already does
remove-then-add on named entities and was verified in play for the trolls themselves.

### 0.5 - speaking for the trolls

Enrique pays the player to exterminate the trolls (`141 Lava Trolls 2`, quest `Destroy the
Lava Trolls`). **Vanilla offers no way to decline** -- both replies on that node either
accept the contract or report it already done. Trolls cannot walk into his hall to argue.
The player can.

`CSetQuestSatusToFailedIfActiveAction` retires the contract: 239 vanilla uses, and a no-op
for a player who never took it.

| # | Where | Steps | Pass |
|---|---|---|---|
| SF1 | Troll Pit, The Chief Before done | Talk to the chief | *"...thieves, and dogs off a beggar's leash. Who sent them?"* -> `130 the man above`: *"Enrique Garcia. The beggars' man."* |
| SF2 | " | Hear him out | He gives you the exact words. Quest **Speak for the Trolls** at state 1 |
| SF3 | Hall of Beggars, Enrique | Open the conversation, either greeting | The reply is on **both** openings, not buried in a topic |
| SF4 | " | Deliver it | Node 701 -- he gets faster and less comfortable |
| SF5 | " | **Speech 50+** | *"You are paying to create the problem you are paying to solve"* |
| SF6 | " | **Barter 45+** | The ledger argument. Both absent below the thresholds |
| SF7 | " | With **The Red Ore Trade** complete | A third door, no skill needed -- the trade is worth more than the trolls are dead. **PASSED**, once the gate was made `completed OR current(final)` |
| SF8 | " | Without it | That third reply is absent |
| SF9 | " | Any of the three | Contract withdrawn. `Destroy the Lava Trolls` shows **failed** if it was active, untouched if not |
| SF10 | " | Say nothing (node 703) | He keeps the offer open. Nothing is lost |
| SF11 | " | Back at the chief | Node 132 -- he sits down. **1509 XP**, quest state 3 |
| SF12 | Hall of Beggars | On `141 Lava Trolls 2`, decline | **New in Fixt**: *"No. I will not hunt them for you."* Node 704 keeps a way back to the contract |
| SF13 | " | Take the contract, kill the trolls anyway | Vanilla's route is entirely unchanged |

SF9 is the gate that matters. If the contract shows failed for a player who never accepted
it, `FailedIfActive` is not behaving as its 239 vanilla uses suggest.

SF12 repairs a real vanilla defect, and repairs it without cost: node 704 offers the contract
back, so declining can never strand the beggar chain.

### 0.5 - variance: stat, race and faction checks

Flavor only. Nothing in this block moves a quest, takes an item, grants XP or changes a
reward -- the build test asserts the absence of every one of those actions inside these
nodes. Each reply returns to the node it came from, so none of them can strand a player
mid-negotiation, and none is Trigger Only Once, so all can be re-read.

Every gate is a stock requirement can referenced by bare basename, and every one is proven
in vanilla *dialogue* rather than merely present on disk: `PE 7+` (6 uses), `IN 6+` (6),
`IN below 4` (3), `ST 8+` (5), `CH lessthan 6` (7), `Templar IS` (45), `Inquisitor IS`
(106), `Tainted race - feralkin or sylvant`.

| # | Where | Gate | Pass |
|---|---|---|---|
| VR1 | The corpse field, node 120 | `PE 7+` | The four trolls are in a line, all facing his way -- they were still coming when it ended. A bow with no arrow nocked. The dogs are the only ones who ran |
| VR2 | " | `IN 6+` | Wererats *and* thieves in one party -- two ends of a war that has run for years. Somebody bought both halves for the same night and told neither |
| VR3 | " | `IN below 4` | *"<Count them.>"* -> `124 a lot of them`: *"Thirteen. The big one fell too. Whatever came, it was worse than him."* Short and flat, not comic |
| VR4 | " | PE 6 or less / IN 4-5 | VR1 and VR2 absent. The plain description is all you get |
| VR5 | " | After any of VR1-VR3 | Returns to node 120. The rite is still available |
| VR6 | Troll chief, node 95 | `ST 8+` | He looks away first, and makes it a courtesy. *"Big is common down here"* |
| VR7 | " | Feralkin or Sylvant | He sees it. They have a word for you up there and it is the same word the trolls get |
| VR8 | " | Human / Demokin, ST 7 or less | Both absent |
| VR9 | Enrique, node 701 | `Templar IS` | *"I am being lectured about mercy toward monsters. By a Templar."* And: you are the first one who asked them first |
| VR10 | " | `Inquisitor IS` | He checks the chair for a trap. *"I am extremely listening."* |
| VR11 | " | `CH lessthan 6` | The blunt version lands *better* -- he was braced for cleverness and got a fact |
| VR12 | " | Any of VR9-VR11 | Returns to node 701. Speech / Barter / ore-trade routes all still reachable |

VR3 and VR11 are the **Character B** cases -- the low-INT, low-CHA, high-STR build that has
never had a release walked with it. They are deliberately written short and flat rather
than played for laughs: the joke wears out in ten minutes and the character still has to be
playable for forty hours.

VR7 is the one worth reading in place. A Feralkin or Sylvant player and a lava troll are
both things Barcelona rings a bell about, and the chief is the only character in the game
who says so.

### 0.5 - the thieves' final job, and the first new map

**This is the first map Fixt has added**, though not the first this project has built:
`test-pocket` in the tools repo is a from-scratch map with hand-laid wall runs, a door,
NPCs and a quest, and it works. So "will the engine mount a map that did not ship" is
already answered -- yes, and with no registration anywhere.

`test-pocket` also settles something this build got wrong. It ships **no cache files at
all** -- no `.way` waypoint graph, no `.frm16` automaps -- and still plays, so the engine
generates them when they are missing (`Calculating Way Point Map` in the exe, gated by
`Levels/WayPointVersion.txt`). This map was instead built as a byte-identical geometry
clone of `Port House Near Warehouse` specifically so the donor's caches would stay valid,
and no prop was moved or added for the same reason. **That constraint was unnecessary.**
It is why the room is a visual twin of a Port District house, and that can be undone by
dropping the three cache files and letting the engine build them.

Nothing about the constraint makes the current build *wrong* -- the geometry really is
identical, so the cloned caches really are correct for it -- but the room did not have to
look like that.

The entrance took three attempts, and the two failures are worth recording because
both looked fine in the files.

First try: an unnamed door in the Temple District with a `CDoorAI` and an empty
`After Opened` -- it opened, closed, and did nothing, which read as an unused
entrance. It is neither. It sits at 48% across and 49% down the House Of Ilk's
1464x877 sprite -- the building's visual middle -- and since depth is `y`, the
building draws over it and swallows clicks on it. Across every Barcelona map it is
the **only** door that draws behind its own building. It is also fenced off. Both
are why it shipped dead.

Second try assumed walkable ground meant reachable ground. The `.way` waypoint
positions decode reliably, but connectivity lives in the edge lists, which do not.
"There is floor here" is not "the player can get here".

What shipped: the walled yard at the far end of the district. Its gate at
(3365.25, 2504) becomes passable -- `FenceDoor2` / `Cur Sequence=Open` /
`Collideable=0`, matching the open gate already in this map at (800, 2519), because
all 45 lettered `FenceDoor A..H` in the game are solid scenery with no open frame.
The entrance itself is the arch **painted into** `house2 c`; the house carries no
door entity, so it is a walk-into `GetCloseThen Enter Area` poly over the arch at
(3454, 2491). That position came from decoding the sprite: the arch is at pixel
(118,400), hotspot (199,181), anchor (3535.08, 2272.25). Crucially **y 2491 is
greater than the house's 2272**, so it draws in front of the building -- the test
the first attempt failed.

The quest itself shipped with the game and was never reachable: node `130 Final Job`
is the only thing that activates `Thieve in Temple District`, and nothing reached
node 130. That quest's second state, and the requirement `.can` written to gate its
turn-in, were both unused -- the same fingerprint as the Juanita fee bug.

| # | Where | Steps | Pass |
|---|---|---|---|
| SR1 | Temple District, the walled yard | Walk through the iron gate at the far end of the district and into the arched doorway of the house inside | You load into a room. **A crash, a hang or a black screen here is the whole test failing** |
| SR2 | Inside | Look around | A furnished Barcelona interior, walls and floor drawn normally, no missing geometry or holes |
| SR3 | " | Walk to each corner, and around the table and shelves | Pathing works and the character routes around furniture. Getting stuck, walking through a prop, or refusing to move is a **navmesh mismatch** -- report it |
| SR4 | " | Open the map / minimap | The automap draws. A blank or garbage automap is a `.frm16` problem, not a quest problem |
| SR5 | " | Leave by the exit at the edge of the room | You land back inside the yard, on walkable ground, near the doorway you came in by -- not outside the fence |
| SR6 | " | Walk into the doorway again | You go back in. It is not a one-shot |

Only once SR1-SR6 are green does the quest matter.

| # | Where | Steps | Pass |
|---|---|---|---|
| SR7 | Juanita, after handing over the Port District dues | Take the reward | She still gives the **Bracers of Stealthy Cunning** and the **Thief Friend** perk, and prints "You have become a friend of the thieves." The rewards come *before* the new job and cannot be missed |
| SR8 | " | Continue | She offers the final job: *"Now, for the final task. In the Temple District there is a prime location"* |
| SR9 | " | Choose *"Another time. I have business elsewhere."* | Goes straight to the seduction, exactly as it did before this change. **This is the regression case** -- declining must lose nothing |
| SR10 | " | Choose *"Consider it done. Where am I going?"* | She names a walled yard with an iron gate at the far end of the district, says the gate stands open, mentions a guard, and warns that what she wants will not be sitting out on a table |
| SR11 | Journal | After SR10 | A quest **Steal from A Noble of the Temple District** with the entry *"Find location in Temple district to thieve"* |
| SR12 | The store room | Look at the floor **just south of the bookshelf** | A glint at (568,509). Click it: **250 coin**, **50 XP**, and the journal advances to *"Tell Juanita about Temple District success"* |
| SR12b | " | Check it does not fight the exit | It sits 138 units clear of the exit area. It previously sat at (486,681), inside that area, so clicking it competed with leaving the room -- found in play |
| SR13 | " | Do SR12 on **any** build, however low PE and Find Traps | It is there and it is clickable. Finding the cache is not skill-gated at all; skill only decides whether the guard is waiting outside (SR26/SR27) |
| SR13b | " | Enter the room with **no quest at all**, any skill | **There is no secret in the room.** The cache is `Active=0` until the spawn point sees the quest state. A passer-by finds the bookshelf potion and has no reason to think anything of the place |
| SR14 | " | The bookshelf, on any character | Gives a random potion, exactly as it does in `Port House Near Warehouse`. It is byte-identical to vanilla and carries no quest wiring |

| SR15 | Juanita | Return after SR12 | A new reply: *"The house by the flags is lighter than it was. This was in it."* |
| SR16 | " | Take it | Quest completes, **500 XP** (the same as her other jobs), and the conversation moves to the seduction |
| SR17 | " | Talk to her again | The turn-in reply is gone. No double completion, no double XP |

Regressions, because `Temple District.zax` was edited and it is a 2.2MB hub:

| # | Where | Steps | Pass |
|---|---|---|---|
| SR18 | Temple District | Enter the district at all | Loads normally. Two entities were added to a map with 1028 |
| SR19 | " | Machiavelli's door, and the **unnamed door at (1034,499)** the first attempt used | Machiavelli's still opens into the House of Ilk map. The other is inert and unnamed again, exactly as vanilla ships it |
| SR20 | " | The Cathedral, Shylocke, the Inquisition doors, the sewer entrance | All still work |
| SR21 | " | The **other** Temple District robbery -- Juanita's node 124 job with her key | Unaffected. It is a different house and a different quest |
| SR22 | Juanita | The henchman shakedown: refuse to pay the 150, meet the thug in the Port District, pay him, return | Node 230 still opens and still leads to the seduction |
| SR23 | Temple District, the yard gate | Walk up to the iron gate at (3365, 2504) | It is passable. The swapped `FenceDoor2` sprite is 3x wider than the piece it replaced, so also check it sits in the fence run rather than overhanging it |
| SR24 | " | Walk from the gate to the house doorway | A continuous walkable route, without going round the outside. The waypoints show a band at y 2483-2540 and nothing between 2363 and 2483, which should be the house itself |
| SR25 | " | Rob the house cleanly, then walk the district | **No** guards appear anywhere. There are **27** entities named `Temple Guard Reserves` and name-targeted actions broadcast, so a mistake here spawns guards across the whole district, not just at the yard. The new post is uniquely named to avoid that |

**Known, and now avoidable:** the store room is a visual twin of `Port House Near
Warehouse`, because its geometry is that map's. The shipped game reuses these shells
across maps -- `Temple Home near Ilk` and `Port House Near Merchant` are both
House1/Rotation E -- but it always varies the furniture, and this room does not. That was
done to keep the cloned navmesh valid, which `test-pocket` shows was never required. The
fix is to delete the three cache files and rearrange the props; the engine will build a
navmesh to match. Not done yet, and not a blocker for testing.

**Also accepted:** the entrance is a walk-into trigger, not a click. The house has no
door entity -- the arch is painted into the wall -- and `CFreeRangePoly` hover has never
worked in a hand-built map, so the shipped relocate-fallback idiom is what this uses.
If the trigger fires while merely walking past, the polygon is too far out; if walking
into the arch does nothing, it is too far into the wall.

### 0.5 - getting caught, and what Juanita makes of it

Skill decides the *cost*, not whether the job is possible. Vanilla's own equivalent
robbery has no gate at all -- the entity called `hidden poly reveaked if perception
check passed` is `Active=1` with zero activations anywhere, so the name is aspirational
and anyone who walks near it triggers it. Rather than copy that, or hard-wall the quest
behind a stat a player cannot see, the skill buys you a quiet exit:

| | |
|---|---|
| **PE 5+ or Find Traps 35+** | nobody notices |
| **neither** | a guard is waiting when you step out |

The consequence is assembled from shipped parts. The transport is a copy of
`Eduardo Sends you to jail`, which fades, disables controls and relocates the party to
`Inquisition Chambers2 @ Jail Start`; **Sanchez is already there** with an 18-node tree
covering the fine, `Speech 35` and `Speech 50` negotiation, a Templar route and a
repeat-visit greeting. **Nothing in that flow strips inventory** -- verified across
`Jail Start` and Sanchez both -- so the treasure survives a sentence and the quest stays
completable. That was the one thing that could have sunk this design.

| # | Where | Steps | Pass |
|---|---|---|---|
| SR26 | The store room | Take the cache with **PE 5+ or Find Traps 35+** | You leave unchallenged. No guard, no dialogue. This is a separate, scripted check from the one that reveals the cache -- finding it is the engine's job, being *seen* is this one |
| SR27 | " | Take it with **PE 4 or lower and Find Traps under 35** | Step outside and a guard is there: *"You came out of a house that is not yours, carrying something that is not yours, and you did not even have the sense to do it quietly."* |
| SR27b | " | Rob the house **before** Juanita ever mentions it, then take the job and go back | The cache is there when you return. It was never present to be consumed early -- this was a genuine soft-lock until the cache was gated on the quest |
| SR28 | " | Same, but check the timing | He appears at the doorway you came out of, not somewhere across the yard, and the conversation opens by itself |
| SR29 | The guard | *"You will not take me anywhere."* | He turns hostile and fights. Killing him leaves you free, and you keep the cache |
| SR30 | " | *"I will come quietly."* | Screen fades, controls lock, and you wake in the Inquisition prison with Sanchez talking at you |
| SR31 | The cell | Check your inventory | **You still have what you stole.** If it is gone, stop -- the quest can no longer be completed |
| SR32 | " | Get out via any of Sanchez's routes -- pay the fine, `Speech 35`, `Speech 50`, or Templar | All work as they always did. Nothing here is new |
| SR33 | Juanita, after being jailed | Hand in the job | She is disgusted -- *"you sat in Sanchez's prison with my name in your mouth and my errand in your pocket"* -- and demands **300** |
| SR34 | " | Pay the 300 | You stay a member. The debt does not come up again |
| SR35 | " | Say you do not have it, leave, come back | The debt is still there as a reply on her hub. It does not quietly vanish |
| SR36 | " | With the debt unpaid or paid, try for the seduction | **She refuses either way.** Being jailed on her errand ends that possibility permanently -- the fee buys membership, not forgiveness |
| SR37 | Juanita, after fighting the guard off | Hand in the job | She takes you to bed as normal, but first: *"a dead guard at a rich man's gate is a thing people ask questions about. Next time you go quiet or you do not go."* |
| SR38 | Juanita, clean job | Hand in the job | Neither speech appears. Straight to the seduction, exactly as before this branch existed |

**Three failed attempts at one object, all invisible to every automated check.**
The advance first sat on the donor's hidden perception polygon, which shares a
footprint with a solid bookshelf, so the shelf took the click. Then the spawn point
turned out to be a `CSeriesAction`, which the engine describes as *"execute a
different action each time this action is executed"* -- one item per firing, so the
quest gate appended as item three never ran once. Then the replacement used
`CAISecretReveal`, whose search behaviour, radius and timing live entirely in the exe
(`CAISearchForTrapsAndSecrets` and `Secret Search Radius` appear nowhere in the game
data), and it still did not show.

It is now the same kind of object as the bookshelf -- visible, `Active=0` until the
spawn point sees the quest state, plain `GetCloseThenTrigger` -- because that is the
one thing in this room that has worked every single time. Every one of those three
builds parsed, round-tripped byte-identically, passed all 91 Gate 0 checks and
deployed correctly. They were all semantic, and only the running game showed them.

One correction that survives from that: `Skills/Thieving/Find Traps Secret Doors` is
**not** unused, as an earlier note here claimed. No script reads it via
`CVariableSkill`, but the engine consumes it through 443 `CAISecretReveal` instances,
and its own property text calls it *"the percentage chance you will find a trap within
X seconds"* -- a rate, not a threshold. It is still used here, but only for the
scripted were-you-seen check.

**The regression case that matters most:**

| # | Where | Steps | Pass |
|---|---|---|---|
| SR39 | Anywhere | Get jailed for something **unrelated** -- provoke Eduardo, the Church, Inquisition Foyer1, the Knights Templar or the Crossroads -- then go and see Juanita | **She does not care at all.** No disgust, no fee, seduction still available |
| SR40 | Juanita, after the seduction | Sleep with her on **CH 9 or better** | An on-screen line: *"You wake refreshed, and alone. Juanita has gone about her business."* Without it she simply vanishes and nothing explains it -- found in play |
| SR41 | " | Sleep with her on **CH under 9** | *"You wake refreshed, and alone. Your purse feels lighter than it did."* **She robs you**, scaled to what you carry -- up to 500 gold |
| SR42 | " | Count your gold before and after SR41 | The loss matches one of vanilla's brackets: 500 / 400 / 300 / 200 / 100 / 50 / 25, or nothing under 25 |

**SR40-SR42 are a vanilla defect, not one of ours.** Both seduction relays are
byte-identical to the shipped ones and the tree they open, `Juanita Seduction`, ships
with correct node names and real text in all nine nodes. But every node in it has **no
replies at all**, so it is a narration box that opens and closes by itself three
seconds after the relay fires, with no speaker and no portrait -- and in play it does
not register. The low-charisma path quietly takes up to 500 gold and tells you only
through that box. Fixt leaves the vanilla dialogue alone and adds a
`CPrintCombatTextAction` beside it, the same mechanism node 139 uses for "You have
become a friend of the thieves", which does show.

SR39 is guarding against a specific mistake. Vanilla sets a marker called
`been in jail before`, and keying Juanita off it would have made her hostile over a
Templar scuffle in another district. It is set and read **only inside**
`Inquisition Chambers2.zax`, purely to choose Sanchez's greeting, and **six** shipped
routes lead to that cell. Juanita reads two new markers instead, set only by this
arrest, and the build asserts that none of those six routes touches them.
### 0.5 - peace with the lava trolls

Settle the wererats -- cure them or destroy the Beggars, the trolls do not care which -- and
the Warning Troll will trade. That branch now also stands the pit down.

Four things were established in play before any of this shipped: a name-based action reaches
**every** entity sharing that name; it only reaches what has **already spawned**; the pit's
generators spawn lazily as you approach, so peace has to be maintained rather than declared;
and stripping an interaction specifier must be paired with adding one back or the trolls
become completely uninteractable.

| # | Where | Steps | Pass |
|---|---|---|---|
| T1 | Troll Pit, wererats **not** settled | Walk in | Vanilla: the Warning Troll confronts you, the pit is hostile |
| T2 | " | Take a Fight-icon reply | Combat, exactly as vanilla |
| T3 | Troll Pit, wererats **settled** | Talk to the Warning Troll, take *"The wererats are finished. The beggars' guild is done."* | `30 troll trade`: *"You go to chief. My people not touch you."* **No hide** is given, and the pit stands down |
| T4 | " | Walk the **whole** pit, southern path included | Trolls spawning ahead of you settle within a second or two. None of them attacks |
| T5 | " | Click an ordinary troll | It **grumbles** -- one of three lines. It does not attack, and it is not inert |
| T6 | " | Click the **alpha** (taller, different model) | A conversation, not a grumble |
| T7 | " | Force-attack a troll | It works. Peace is refusable |
| T8 | " | After breaking it, walk on | Newly spawned trolls stay hostile -- the keeper is off |
| T9 | " | Look for the dead boss corpse | Still lying there, untouched by any of this |

T4 is the case the whole mechanism exists for, and the one that failed first time: a
one-shot pacify only calms what has already spawned. T5 is the regression on my own fix --
removing the attack cursor originally removed *all* interaction.

### 0.5 - the Helpful Wererat

A finished character the game never placed: `Helpful wererat.can` and
`wereratwarriorcan.DialogTree` both exist, both are complete, and **neither is referenced by
any file in the archive**. Same shape as the Goblin Girl in 0.1.0.

| # | Where | Steps | Pass |
|---|---|---|---|
| W1 | Sewers, Hall of Beggars, near Enrique Garcia | Enter the map on a fresh character | A wererat stands apart from the swarm and **does not attack** |
| W2 | " | Talk to him | *"Since you are a friend of beasts, I'll give you some advice. Never trust a thief and beware of the lava trolls."* |
| W3 | " | Ask where the thieves are | The eastern corridors, and a warning about traps |
| W4 | " | Ask where the lava trolls are | The lower levels, and advice to avoid them |
| W5 | " | Leave and return | He is still there and still talks |
| W6 | " | Attack him | He fights back like any wererat. Nothing else in the map changes |

W1 is the one to watch. He is `Team Number=Nutral` with `GetCloseThenTalk` on his own
template, so he should be approachable by construction -- but he stands in a hall full of
hostile Afflicted, and if the swarm's AI drags him into the fight before you can speak, the
placement needs moving rather than the character changing.

### 0.4 - Quinn's reagents

Three errands, in order, each unlocking a healing tier above vanilla's Extra Healing. Quinn
is in the Gate District; the offers sit under *"I have other questions"*.

| # | Where | Steps | Pass |
|---|---|---|---|
| Q1 | Quinn | Ask what you can help with | He asks for **three wolf pelts** |
| Q2 | Wilderness | Kill wolves **without** the Wolf Trapper perk, return | The plain pelts are accepted -- this is the vanilla-perk path and it worked before this release too |
| Q3 | " | Same **with** the Trapper perk | The quality pelts are accepted too. **This is the case that was broken**: a Trapper gets `Wolf Pelt Perk Quality` and the turn-in only took the plain pelt, so the perk locked you out of the errand |
| Q3b | " | Mix them -- some plain, some quality | Any three count, in any combination |
| Q4 | Quinn, after Q2/Q3 | Ask again | He asks for **five wasp stingers**. The pelt errand is gone |
| Q5 | " | Try to turn in with four | He counts, pushes them back, and says to bring all five. **No stingers are taken** -- 0.8.2; before it, four were consumed and the success speech played |
| Q6 | Ravine Cave West / Scar Ravine | Kill **Cursed or Tainted** wasps | Stingers drop. Plain wasps give none -- 6 of the 9 cans carry it |
| Q7 | Quinn | Turn in five | Accepted; the errand advances |
| Q8 | " | Ask again | He asks for a **lava troll hide**, and mentions the trolls are not animals |
| Q9 | Sewers, Troll Pit | Kill a **Lava Troll Boss** | It drops the hide. Ordinary trolls do not |
| Q10 | " | **Or**: on the hide errand, settle the wererats first (cure them, or destroy the Beggars either way), then talk to the Warning Troll and go on to the chief | The Warning Troll sends you to the chief and gives nothing. The chief offers *"The herbalist in the city needs the hide of a lava troll. I am asking you for one."* -> `134 the hide owed`; **Lava Troll Hide** in inventory. The pit does not turn hostile |
| Q11 | " | Same errand, wererats unresolved, peace made through the Tomas parley (B12) | At the chief, *"I am asking you for one"* is absent. Killing a Boss (Q9) is the only hide until Speak for the Trolls is done |
| Q11b | " | Same, after Speak for the Trolls completes | *"The herbalist in the city needs the hide of a lava troll. I would rather not take one from a living one."* -> `133 the hide`; a hide given. Absent with a hide in hand |
| Q12 | Quinn, fresh shop, after each turn-in | *"Can I see what you have for sale?"* | One shop window: **Great** after one, **Great + Superior** after two, **all three** after three. No *"What have you set aside for me?"* reply |
| Q13 | " | Buy and drink each | Great heals more than Extra Healing; Superior more than Great; Supreme most |

Q10 and Q11 are the pair that matters: the peaceful route must appear only once the
wererats are settled, and it must work whether you cured them or exterminated them -- the
troll's grievance is pragmatic, not moral.

Q3 is the regression check on the bug this release fixes -- not Q2. The wolf cans branch
on `Wolf Trapper Perk Checker`: without the perk you get one plain `Wolf Pelt` through a
canned list, with it you get two `Wolf Pelt Perk Quality`. So the errand always worked
for ordinary characters and only ever failed for trappers, who were handed pelts their
own quest would not take.

### 0.3 - the Knights of Saladin award the rank, not just the title

The Dream Djinni trials hand out `Dervish of the Crescent` -- whose own text says *"You have
become a Favored One of the Knights of Saladin"* -- or `Scholar of the Crescent`. Both are
perks, and perks confer only skills. `Dream Djinni Map.zax` performed **zero** faction
assignments, and the only place in the shipped game that assigned a Saladin faction was a
test map. So `Saladin IS` (Saladin Rank > 0) was never true and **20 replies across four
acts could never appear.**

Reaching it: complete the Dream Djinni trials in Barcelona, by combat (Dervish) or by wits
(Scholar).

| # | Where | Steps | Pass |
|---|---|---|---|
| S1 | Dream Djinni, Barcelona | Win the trials by **combat** | `Dervish of the Crescent` awarded **and** the character sheet shows the Aswaran modifiers: +10 One-Handed, +10 Two-Handed, +1 EN, +20 carry |
| S2 | " | Win by **wits** instead | `Scholar of the Crescent` awarded, same Aswaran modifiers |
| S3 | " | Re-trigger the trial reward if possible | Rank does **not** climb past 1. Faction tiers replace rather than stack, and only Aswaran is ever assigned |
| S4 | **Quinn the Herbalist**, Gate District | Talk to him as a Saladin | **6 replies** appear that were previously unreachable -- more than any other NPC in the game |
| S5 | Temple Entrance Guard, Gate District | Talk as a Saladin | 1 new reply |
| S6 | Brother Michel, Montaillou | " | 3 new replies |
| S7 | Joan of Arc, the Crypt | " | 3 new replies, including claiming the Bleeding Lance for the Order |
| S8 | Sir Roger, English Shrine | " | 7 new replies -- the largest single block |
| S9 | Any of the above, **not** a Saladin | " | All of those replies are **absent**. This is the gate-failing-open check |

S4 is the cheapest real test -- Quinn is metres from the Dream Djinni and carries six of the
twenty. S9 is the one that matters most.

**Not a bug:** the Aswaran description text says "+1 Endurance, carry weight increases by 10,
and both melee skills gain 4 points" while the record actually grants +10/+10/+1/+20. That
mismatch is vanilla's, in a description nobody could previously read because the faction was
never assigned. Left alone.

### 0.3 - the Sacred Scimitar, and Farshad

| # | Where | Steps | Pass |
|---|---|---|---|
| S10 | Amir, Gate District, at `202 make a scimitar` | Reach the second task **without** having taken the Shard | **Two** replies: *"What is it?"* (the Shard) as before, and *"You were weighing something just then. Was there more than one task in your mind?"*, which reaches `210 give scimitar quest` where **Amir** names Eduardo |
| S11 | " | Take the scimitar arm | The `Forge a Sacred Scimitar` quest starts -- **from Amir**, not from the dead trigger in the smithy |
| S12 | " | Take the Shard arm instead, then return | The scimitar reply is **gone**. One arm or the other, never both |
| S13 | Eduardo, then Amir | Forge the blade, return to Amir | *"I have forged the Sacred Scimitar"* now reaches `210 have scimitar` instead of dead-ending. He hands it **back** -- the Shard is surrendered, the scimitar is kept |
| S14 | " | Continue | Both arms converge on `120 donate gem` and the trials |
| S15 | Eduardo, **retrieved his father's sword** | Take the scimitar | The **Sacred** Scimitar: +5 critical, +10 piercing resistance. Karma or 150 gold as vanilla, depending on whether you took payment |
| S16 | Eduardo, **talked or bartered past the test** | Take the scimitar | The **Crescent** Scimitar -- same art, no bonuses. The quest still completes and Amir still accepts it |
| S17 | Farshad, Gate District | Talk to him at all | **A conversation opens.** Before this he gave a one-line balloon and nothing else |
| S18 | " | As a male Saladin | *"Word of your deeds have come before you, brother. Welcome into the Order of Saladin."* |
| S19 | " | As a female Saladin | The sister variant of that greeting |
| S20 | " | Not a Saladin | `1 Conversation Start`, the ordinary entry -- unchanged |
| S21 | " | Carrying either scimitar, ask about the duel | He offers a lesson; accept for **+5 One-Handed Melee** after a fade |
| S22 | " | Ask again | The offer is **gone**. Once only |
| S23 | " | Carrying no scimitar, scimitar quest never done | The offer never appears |
| S24 | Dream Djinni, **carrying a scimitar you forged** | Win the combat trial | He does **not** hand you a second one. He enchants the one you have -- it gains **Flame**, fire damage |
| S25 | " | Took the **Shard** arm instead, so no forged blade | Vanilla: he hands you a Sacred Scimitar as always |
| S26 | Farshad, **after** the Djinni enchanted your blade | Ask about the duel | The lesson is **still offered**. The gate accepts the quest being completed as well as the item being carried, because re-granting the blade with an addition may not satisfy an item check |
| S27 | " | Compare the two blades | Sacred+Flame must still beat Crescent+Flame -- the Crescent never gains the base +5 critical or +10 piercing |

S16 is the one to argue about, not to bug-report: it is the release's only deliberate
balance change. S22 is the farming check.

### 0.2 - Grumdjum after the dryad

One field. The post-dryad Grumdjum's talk interaction opened `160 After Dryad death bubble`
-- a bark -- instead of `8 Return Dialogue Dryad Dead`. The bubble is still there; it is
node 8's exit reply, which is how we know 8 was meant to be the entry.

Reaching it: take the dryad quest from Grumdjum at the Lake, kill the River Dryad, return
and hand it in. He walks to her crystal and respawns there as a second entity.

| # | Where | Steps | Pass |
|---|---|---|---|
| G1 | Lake, after handing in the dryad kill | Find Grumdjum at the dryad's crystal and talk to him | *"It is always a pleasure to see you, my dryad slayer..."* and **three replies**. Before this fix he said one line about her brain and the conversation ended |
| G2 | " | Ask *"What is New Khara'Khorum?"* | `100 Goblin City` -- he says to seek it **through the waterfall to the east**. That is a real direction: the Warrens' second exit is `From Waterfall Passage` |
| G3 | " | Ask about poetry (needs `Player has heard Grumjun poetry` > 0, so hear a poem from him first) | `200 new poem`, then any of three reactions -> `200 new poem response` |
| G4 | " | Take the third reply, or press Escape | `160 After Dryad death bubble` -- the brain line, now working as the sign-off it reads as |
| G5 | " | Re-open the conversation | Repeats cleanly; no farming, since nothing here grants anything |
| G6 | Lake, **before** handing in the dryad kill | Talk to Grumdjum | Unchanged from vanilla -- the rotating `3` / `5` / `6` / `7` greetings, and the hand-in reply still pays the Ring of Fiery Death and advances rank |

G6 is the regression that matters: this edit sits next to the quest hand-in, which is
shipped and tested content.

**Not done, and reclassified as back-half work:** Grumdjum's `300 ...` companion arc (ten
nodes -- join, dismissal, rejoin, injury barks, combat quips, all in rhyme). His join line
is about Alamut, the Khan's `500 Start in Persia` is the matching cut goblin companion for
the same act, and neither has a companion generator on any map. One cut Act 8 feature, not
Wilderness work.

### 0.2 - the Khan's war campaign

Four orphaned vanilla nodes restored. `365` names Guard Esteban as step one of an invasion
of Nueva Barcelona, which is the motive the Esteban contract has never had.

Requires **Goblin Champion** (rank 3 -- the rank the Khan himself grants at `195 Charisma`
for bargaining well over the Everlasting), so this is late in his arc by design.

| # | Where | Steps | Pass |
|---|---|---|---|
| K1 | Goblin Khan, as **Champion** | Talk to him | New reply *"I would serve the Horde again. What does the war need?"* is offered |
| K2 | " | Take it | `350 next task` -- *"I have need of a strategist"* |
| K3 | " | Continue twice | `360 attack barcelona`, then `365 barcelona walls`, which names Esteban and the gate guards |
| K4 | " | Accept | Conversation ends peacefully. Nothing else changes -- the briefing grants no quest and no reward |
| K5 | " | At `350` or `360`, take the **Exit Icon** reply, or press Escape | Conversation ends, camp stays calm. **The default reply is never the fight** |
| K6 | " | Take a **Fight Icon** reply at any of the three | `400 Where are you going?` -- *"I did not say you could leave!"* -- and the Khan turns hostile |
| K7 | " | **Below Champion** (Chum or Blooded) | The entry reply is **absent**; his conversation is unchanged from 0.1.4 |
| K8 | Khan, **after already killing Esteban** | Reach `365` | A fourth reply appears: *"Esteban is already dead. I cut him down before you asked."* -> `370`, the Khan's reaction |
| K9 | " | Same, with Esteban **alive** | That reply is **absent** |
| K10 | Khan, **after killing Esteban**, on the greeting itself | Talk to him | A **second** Champion reply is offered: *"the gatekeeper Esteban is dead. I want you to hear it from me."* -> straight to `370`, without re-walking the briefing |
| K11 | " | With Esteban **alive** | That reply is absent; only the briefing entry shows |
| K12 | " | After reporting, talk again | The briefing entry is still there and still works. Re-hearing his plan is intended; nothing is granted, so there is nothing to farm |

K7 and K9 are the pair worth checking hardest -- either one failing open means a gate did
not resolve, which is this project's top recurring failure mode.

**Not a bug, do not report:** the horde never does attack Barcelona. Act 6 has essentially
no goblins in it. The briefing restores the Khan's stated plan, not a promise the game
keeps.

**Also deliberately not done**, so it is not proposed again. A quest object for the
campaign would put a rival Esteban entry in the log beside Fixt's own `Kill Guard Esteban
for the Goblin Patrol`. And wiring the second half of the order is buildable -- Barcelona's
Gate District really does hold nine `Gate Guard` entities and a `Barcelona Portcullis` --
but it would resolve to nothing, and a tracked objective that visibly fails to pay is worse
than a stated plan that never happens.

### 0.2 - the goblin jailor, and rank as an argument

The Darsh escort scene is **vanilla and works** -- it was surveyed as possible cut content
and it is not. Cases J1-J3 exist to confirm that reading is right, because the whole scene
has never been walked deliberately. J4 is the only Fixt change here.

Reaching it: free Darsh in the Mongol Camp jail, let him follow you, then walk him toward
the camp exit. The jailor challenges you about a second after Darsh crosses the line.

| # | Where | Steps | Pass |
|---|---|---|---|
| J1 | Mongol Camp, escorting Darsh | Walk Darsh toward the exit | The **Goblin Jailor** stops you: *"And just where do you think you are taking that prisoner?"* |
| J2 | " | Speech 25+, take *"The Khan has requested to eat this morsel"* | `400 jailor okays release`; **camp stays calm** and you leave with Darsh |
| J3 | " | Take either other reply, or press Escape | Camp turns hostile. This is vanilla's design, not a bug -- the bluff has no check behind it and the default reply is the bluff |
| J4 | " | **Goblin Blooded or Champion**, any Speech | New reply *"I am of the Horde, and this morsel is spoken for"* is offered **above** the Speech option, and reaches the same release |
| J5 | " | Goblin Chum (rank 1) only | The rank reply is **absent** -- the gate is `Goblin Rank > 1`, not merely "in the Horde" |
| J6 | " | Kill the jailor first, then escort Darsh out | No challenge at all; the trigger checks `CIsAliveAction` before firing |

J4 and J5 are the pair that matters: J5 failing open would mean the requirement did not
resolve, which is this project's top recurring failure mode.

### 0.1.1 - the Crossroads patrol

| # | Where | Steps | Pass |
|---|---|---|---|
| X1 | Crossroads | Ask Esteban about the dangers -- but **do not accept his goblin quest** -- then walk to the patrol | The goblins **do not attack**. They patrol and can be approached |
| X1b | " | Talk to the Patrol Leader | A conversation opens. **In vanilla and in the first 0.1.1 build the only interaction was an attack**; his `GetCloseThenTriggerAndFight` specifier was shadowing the conversation |
| X1c | " | Now accept Esteban's goblin quest | The patrol turns hostile -- vanilla's `goblin confrontation` relay. **This is the choice, not a bug**: you agreed to clear them out |
| X1d | " | Mouse over any goblin in the patrol before anything turns hostile | A **speech** cursor, not a sword. Clicking gets a line of banter |
| X2 | " | Attack one anyway | The full vanilla fight starts -- Patrol Leader, Scout **and** the corner goblins all turn. If any stands inert, `goblins attack` did not re-arm it |
| X3 | Goblin Patrol Leader | Talk to him with **no** Horde rank | The purge line, a `Speech 40` route, a fight and a walk-away. **No contract offered** |
| X4 | " | Talk carrying **rank 1 only**, before ever meeting the Khan | He recognises you but offers **no contract** -- he sends you to the Khan first |
| X4b | " | Meet the Khan, come back still at rank 1 | *"You are still only a chum."* He tells you to do the shaman's work. Still no contract |
| X4c | " | Come back at **rank 2** (after Rakeb's eyes quest) | Now the contract is offered. With IN 7+ you can also work out why he needs a *human* hand |
| X5 | " | With IN 7+ | The "you need a human hand" reply is visible and leads to the same offer |
| X6 | " | Accept the contract | Quest appears; karma drops 50. **Esteban is unaffected** -- he was not there and cannot know |
| X7 | Guard Esteban | Talk to him after accepting | He behaves **exactly as before**. Still offers his quests, still takes turn-ins |
| X8 | " | **With the contract accepted**, attack him | A real fight starts. **You are not sent to prison.** In vanilla any player damage triggers `Esteban Sends you to jail`. He is 200 HP / 200 AC / melee 90 and **spell-immune** -- roughly Goblin Khan tier, weapons only |
| X8a | " | As a caster, cast near him after accepting | Also no jail -- the 400-radius spellcast ward is removed too |
| X8c | " | Kill him | His two quests fail, the Templar step fails and rewinds to `F5BCFW6V`, karma drops 75, `Esteban Dead` is set |
| X8d | " | **Without** the contract, attack him | **Still jailed.** The wards are lifted only by taking the contract; vanilla behaviour is untouched for everyone else |
| X8e | " | Accept the contract, **leave the Crossroads and come back**, then attack | Still no jail. Every map entry re-clones a warded Esteban from the generator, so the fix has to survive that -- it disables the reset itself |
| X8b | " | If you find another way to kill him without the contract | Same consequences. Killing a Templar man-at-arms costs the same whoever asked |
| X9 | Goblin Patrol Leader | Return after killing Esteban | He pays 450 gold, completes the quest, karma drops another 75 |
| X10 | " | Talk again after payment | The `50 after` line, and **no second payment** |
| X11 | `LordJavier`, Temple District | Attempt the initiation after killing Esteban for the goblin contract | No initiation reply on any greeting, only *"Sir Esteban is dead."*, which opens `1 Fixt refuses Esteban's killer` (*"Spare me your words. The goblins at the crossroads boast..."*). *"Then I will go."* fails every open initiation quest, and the reply does not return |
| X11b | " | Do all Esteban's tasks, reach `AIFBMSWX`, **then** kill him for the contract | The same refusal as X11, however far the initiation had got. Quests already completed stay completed and their rewards are kept; only the open ones fail |
| X12 | " | **Character B**, never took the contract | The whole Templar initiation still works exactly as vanilla |

### Extend - Hub'blub's two prices

| # | Where | Steps | Pass |
|---|---|---|---|
| V1 | Goblin Vendor Interior | Character B | Only the vanilla *"I would like to see what you have for sale"* is offered; store opens normally |
| V2 | " | Character A with Horde rank | Chum-price reply visible; `25 chum vendor` plays; store opens |
| V3 | " | Character A with Barter 60+, no rank | Barter reply visible; same store opens |
| V4 | " | Compare a specific item's price between V1 and V2 | **Noticeably cheaper** in the chum store |

---

### 0.9.0 - the Temple District

Eight items across three acts. **Two land in `3 Montaillou`, which no release has touched
before**, so Gate 1 for this release needs a character who has not entered Act 3 -- not merely
one who has not entered the affected level.

Reaching it: the Inquisition cases want a character who joins the Inquisition and kills the
Goblin Khan for Torquemada. The Machiavelli cases want his Barcelona bodyguard job played to a
conclusion. The Auric and Javier cases want a Templar initiate route.

| # | Where | Steps | Pass |
|---|---|---|---|
| TD1 | Torquemada, Inquisition Chambers | Join the Inquisition, take the Khan task, kill him, report | You reach **`407 killed khan`** -- *"I have known, child... Are you ready for another task?"* -- and are paid 150 gold |
| TD2 | " | Same, as a **non**-Inquisitor | You still reach `408` -> `409`, *"I feel there is now hope for your soul"*, and are paid 150 gold. **Unchanged from vanilla** |
| TD3 | " | Report as an Inquisitor and read the reply list | Exactly **one** Khan report reply is offered, not two |
| TD4 | Na Roqua, Montaillou witch hovel | Promise no harm will come to the Cathars, leave the hut, return | She greets you with **`100 Favorable Return`** -- *"Welcome spiritbearer and Cathar friend"*. **PASSED** |
| TD5 | " | Same, as an Inquisitor using *"I am willing to spare the Cathars"* | Same greeting. An Inquisitor who spares them counts as a friend. **PASSED** (the reporting character is an Inquisitor) |
| TD6 | " | Refuse or never make the promise | You get `03 Return Dialogue if Heard 50` as before. **Unchanged from vanilla** |
| TD7 | " | On the favourable greeting, ask about the shapeshifting Daeva your spirit named | She admits *"we once hunted together"* and describes the periapt in her cave. **PASSED**. The ask needs `met the demon` and vanishes once the cave is open |
| TD8 | " | Take that branch to its end | The **cave opens** -- she says *"Step through the fire"* -- exactly as the other phrasing of the question already does. **PASSED** -- the relay fires |
| TD9 | Witch cave | Walk through the fire, open the chest | You get the **Ring of the Prophet**, and it kills the shapeshifting Daeva permanently. **PASSED** as far as the Ring; the permanent kill is vanilla and untested here |
| TD10 | Montaillou inn | Save Machiavelli in Barcelona, then enter the inn | He is **at the bar**, greets you with `300`, and the speech runs through to *"Beware the Old Man from the east"*. **500 gold** is paid |
| TD11 | " | Refuse his partnership in Barcelona (`215 reject offer`), then enter the inn | He is at the bar on the customer side. He gloats -- *"you forced me to seek aid from those that seek to do us harm"* -- then **walks out the door**, and **two assassins** come in behind him and attack at once. They wear the game's assassin model, not the snake-women, and hit harder than Montaillou's guards. **PASSED** on the reporting save |
| TD11b | " | During that fight, cast spirit magic within sight of the Inquisition agent at the far table | He shouts *"Heretic!"* (or one of its variants) and **turns hostile**. **This is expected, not a bug**: the agent runs the shipped `Detect Spellcast` reaction that 107 Inquisitors and guards across the game share, and no vanilla spell-detect exempts an Inquisition member. Fight with steel and he stays a bystander |
| TD12 | " | Let him die, or kill him yourself, then enter the inn | He is **absent**. No ghost, no error |
| TD13 | " | Never take his bodyguard job at all | He is absent |
| TD14 | Sir Auric | Complete his first task as a **tainted** character | You get **`100 join tainted`** -- *"I didn't think someone like you could have completed the task"* -- and the sponsorship is granted |
| TD15 | " | Same as a **human** | You get `100 join`, the vanilla wording. Only one of the two is ever offered |
| TD16 | Lord Javier | Ask to become an initiate with **no** sponsorship and no second chance | **`190 need sponsor`** -- *"you'll need a sponsor. Perhaps Sir Auric will do it"* -- and the reply sets the *Seek out Sir Auric* quest |
| TD17 | " | Same **with** Auric's sponsorship | The old route to `100 auric initiate` still fires, and the no-sponsor reply is absent |
| TD18 | " | On his Montserrat directions, ask about the Sacred Lance | The lore node plays and its reply still leads to *Leave for Montserrat* |
| TD19 | Cervantes, Temple District | Talk to him, walk away, talk again | The **second** conversation opens `3 Return Dialogue` -- *"It was just here! Perhaps you saw it this time?"* -- with its four replies |

TD4, TD5, TD7, TD8 and TD9 have passed on the reporting save -- the whole Cathar-friend chain through to the Ring. TD11 has now been played through to working -- see the commit history for the six passes it took, each a vanilla idiom replacing an assumption. TD8 still carries risk. TD8 is a relay this release added to a node that
shipped without one, and if it fails the player gets advice about a cave whose door never opens.
TD11 is a **scripted fight in a map this project has never edited** -- new generators, new
positions, and enemies that must aggro on spawn. `Monster Cans/Assassin Machiavelli` is copied
from House of Ilk's working generator, including its empty `After Action`, but that is an
inference from one working case and only play can confirm it.

TD12 and TD13 are the negative cases for TD10/TD11 and matter as much: an arrival trigger that
fires unconditionally would put a dead man in the inn.

**Not in this release, deliberately** -- do not test for them:

- `Purify the Shadow Dryad` cannot be completed and is not wired. Na Roqua cannot be killed:
  AC 1000, HP 10000, full damage resistances, and a `Gotocombat` handler that banishes the
  player. Being banished is vanilla, and the live Fournier questline has dialogue for it.
- `401 already dead` and `402 tasks 3`'s pre-emptive Khan report stay orphaned, because the only
  thing they lead to is that chain.
- `105 join feralkin` is left alone: it carries no reply records, so a Feralkin gets the tainted
  variant.
- `ShylockeChests / 600 gold chest opened 2` is a superseded draft -- `... 3` already contains
  the whole verse.

### 0.9.1 - the areas around Barcelona

Two items. The gate wants a character who has not entered the Mongol Camp; the clover works
on any save but wants a character with Luck 3 or less who has not yet taken Brendan's drink.

| # | Where | Steps | Pass |
|---|---|---|---|
| AB1 | Mongol Camp gate | Enter the camp for the first time; take any of the four peaceful routes past the guard (Grumdjum's friend, Horde messenger, Schmooze, Speech) | The challenge plays once as before. Leave the camp and come back through the gate: **`3 Return Dialogue`** -- *"Greetings goblin friend. What do you want?"* -- with the audience ask (Speech 40), the Darsh ask only while the Darsh quest is current, and *"Nothing today. I will be on my way."* |
| AB2 | Mongol Camp gate | On the return greeting, pick *"I have come to rid this forest of your existence, monster."* | The camp turns hostile, exactly as the same line does on the first meeting |
| AB3 | Mongol Camp gate, negative | Enter, get challenged, and leave without being welcomed or fighting (e.g. *"I come in peace"* goes hostile, so this needs the Darsh route or a quick exit); come back | Silence at the gate, as vanilla. No second challenge |
| AB4 | Mongol Camp gate, negative | Make the camp hostile by any route, then cross the gate again | Nothing fires |
| AB5 | Port District tavern, Brendan (Luck <= 3) | Take his drink | After *"Take a healthy tug from the Serpent's Bile..."* he notices your luck (`200 low luck`, or the `lass` twin for a woman), and you receive **Sullivan's Clover**; then *"Grand. Now, what can I do fer ye?"*. The clover equips at the neck and shows +1 Luck |
| AB6 | Port District tavern, Brendan (Luck >= 4) | Take his drink | Straight to *"Grand. Now, what can I do fer ye?"*; no clover |
| AB7 | Brendan, negative | Talk to him again after the clover | The drink is not offered again (vanilla `took irish drink`), so no second clover. **This was false from 0.9.1 until 0.83.3** -- six of the seven replies reaching `200 drink` carried the gate and the one on `200 irish` did not, so *"That accent is odd"* re-opened it every conversation. 0.9.1 is recorded as entirely unplayed, so the row was never run rather than wrongly passed. **Take the drink, then try all four ways back to it** |

### 0.10.0 - Montserrat

**Needs a character who has never entered Montserrat**; Tier 0 (MS1) and the Javier and
Michel replies are dialogue and work on any save. Play order: Grove -> Level 1 -> Level 2 ->
Barcelona (Javier) -> Montaillou (Michel). Positions were chosen from the maps' own body
clusters without a walk mesh, so the first pass is as much about *where things landed* as
whether they work; note any body, polygon or prop that is off the floor or in a wall.

| # | Where | Steps | Pass |
|---|---|---|---|
| MS1 | Montgomerie | Reach `45 prophecy 2` | *"How long ago did they come?"* plays the voiced `60 not long`, then Michel |
| MS2 | Grove gate fight (2730,705) | Click the knight | `<...shield still on his arm...>`; Read -> three entries -> Take. Second click: `2 taken`, Read it again offered, Take not |
| MS3 | Grove | Walk the ruins | Packs are mixed: snakebreed, a human assassin in most packs of three, a Summoner in packs of four. One assassin near (2650,1150) calls *"The Scion! To me!"* on his first wound and two packs arrive |
| MS4 | Grove, negative | Kill the sentry in one blow | No call, no reinforcements |
| MS5 | Grove hovers | Click the campfire (near 4400,3400), the dead snakebreed at the gate | Balloons; the campfire's second line at PE 7+ |
| MS6 | Level 1, y=1700 | Cross the hall southward | `<Behind you...>` and three assassins fade in north of you. With Sneak 40+: nothing |
| MS7 | Level 1 (2000,1900) | Click the man in black among the dead | Laughs; who (Speech 40 / *"Ask the snakes"*), where, why; Demokin and Saladin lines if applicable; Finish him -> pain sound, corpse, polygon gone, +100 XP; questions +150 XP once |
| MS8 | Level 1, before the inner door (y~2800) | Cross it | Poison and the needle line; at Find Traps 35+ the tripwire line and no damage |
| MS9 | Level 1 (2450,2450) | Approach | One assassin breaks and runs for the inner door and vanishes there |
| MS10 | Level 1 hovers | Barricade at the entrance, jailor body (2312,2450), a candle stand (2479,1263), the druid gate | Balloons; jailor and candles have PE 7+ lines; the gate reads four ways (Wielder / Sylvant / IN 6 or Educated / plain) |
| MS11 | Level 2, west chest (1143,365) | Open it | Two assassins fade in a second later; at Lockpick/Disarm 35+ the needle line and no assassins |
| MS12 | Level 2, sanctum threshold (x~3500) | Cross | Sahar spawns and speaks; nothing else in the sanctum attacks during the talk; Outwit 7 offers the courier line. Enough talk / closing the window -> she and two Venom and a Summoner fight, and the sanctum's own snakebreed rejoin (courier: she fights alone) |
| MS13 | Sahar at 60% and 25% | Fight her | *"To me!"* and two assassins at the threshold (three if MS9's runner got through); at 25% the heal effect and *"The Master is not done with me"* |
| MS14 | After Sahar | Kill everything near Montgomerie | He speaks (vanilla gate). Templar: *"I am of the Temple, brother"*; journal: `21 the captain` |
| MS15 | Level 2 hovers | Altar (3900,2200), the dead at (3975,2365), the Inquisitor at (2685,1020) | The reliquary line; the missing-monks line; Inquisitor IS sees the sealed order |
| MS16 | Whoever sent you: Amir, Raphael, Cedric, or Javier (cathedral) | Report Montserrat carrying the journal | *"Sir Tomas de Vilanova led the Templars..."* -> the patron's own node, book taken, +500 XP, *Sir Tomas's Journal* closes, back to the report node for the vanilla reply |
| MS17 | Michel, Montaillou | After questioning the assassin | *"I know who attacked Montserrat..."* replaces the vanilla question; `141 out of the east` |
| MS18 | Negative | Sahar's tree cancelled with Escape | The fight starts anyway |
| MS19 | Port District, Fernand and Juan | Take Fernand's job; go to Juan | Fernand hands over *Fernand's Draught* (not a plain potion); Juan shows the interaction cursor, and Absorb Spirit cannot target him from any range; the draught saves him: he stands, walks to Fernand, and six balloons play -- three vanilla, three of Fernand chiding him -- before he walks to the ship. Leave him instead: *fading* at 20 seconds, the too-late line and the failed state at 45. The Mute Sailor's reward is a plain potion again. **PASSED** on a fresh Port District |
| MS20 | Scar Ravine, the goblin holding the girl | ST 8+: *Try.* / Barter 55: the salt-pork offer | The goblin backs down (`71`) or takes the trade (`72`) in his own words; neither mentions the Khan. The Horde and Speech routes still get *"Y-you know the Khan?"* |
| MS21 | Any vodyanoi spawned after install, with the Anatomist perk | Hit one | A second damage entry per landed hit, 4-10 Piercing, in the combat log and on screen. **PASSED** from the save's log |
| MS22 | Amir, as a Favored One | *"What troubles the Order, Amir?"* -> *"Of course, I will accompany you"* | The cathedral summit plays for Saladin: Javier's opening, Amir's two lines, the exchange, the directions, *"May the Prophet guide you"*, fade, and back to the Gate District with Montserrat on the map. Amir never hostile. **PASSED**, on a save that had not entered the cathedral |
| MS23 | Troll chief, after *Speak for the Trolls* completes, Quinn's hide errand open, no hide held | Talk to him | *"The herbalist in the city needs the hide of a lava troll..."* -> he gives one from his dead. Absent with a hide in hand or the errand turned in |
| MS24 | Enrique, after the contract is withdrawn | Either greeting | *"You said there was one thing more you needed, before the trolls came between us."* -> his confession -> the cure quest, exactly as the kill route gives it. Absent once the cure quest has ever been given |
| MS25 | Quinn, fresh shop | Complete an errand, then *"Can I see what you have for sale?"* | One shop window with the earned tiers in it (Great Healing after pelts; Superior after stingers; Supreme after the hide); no reserve reply anywhere. On a save that entered the shop before 0.10.0: the plain shop, and *"What have you set aside for me?"* on the greeting |
| MS26 | Quinn, any greeting | *"Is there anything around here I could help you with?"* | `805 errands`: the next open errand offered; the reply gone once the troll errand has been given |
| MS27 | Thieves' stash chest (Main Entrance top-left, or Congregation SA1), Sneak below 25/30 | Open it | Loot drops, then *"Oi! Hands off the guild's take!"* over a thief, then the guild turns; the line is in the log |
| MS28 | Same chest, Sneak at or above the threshold | Open it | Loot drops and *"<Nobody is looking your way...>"* over the chest; nobody turns |
| MS29 | Same chest, Sneak below the threshold, every `Sewer Thief` on the map dead | Open it | Loot drops, no bark, nobody turns (Juanita and the dogs stay as they were) |
| MS30 | Inquisition Chambers jailor, as an Inquisitor | *"I am eagerly awaiting training on the Rites of Confession"*, take the keys, talk to any cell prisoner, return | *"I have spoken with the possessed..."* offered; the lesson pays 250/100/25/5 XP by Speech, the belt at the top; not offered again |
| MS31 | Same jailor, as a Templar or with Speech 30, not an Inquisitor | *"I'm here on important business from the Knights Templar"* | Keys given; the reply is gone on the next greeting, and *"How do you get inside these cells?"* is not offered |
| MS32 | Montserrat Level 1 needle trap, Find Traps below 35, fresh map | Walk the strip before the inner door | Poison, the generic trap message, and *"<Something gives under your foot...>"* over the character |
| MS33 | Knights Templar armory, fresh map | Attack Auric, wake in the cell, walk back to the armory | About a second after entering, *"Save your belligerence..."* (voiced) over Auric, logged; not again on the next entry; he talks normally after |
| MS34 | Javier, after Esteban has died with the Esteban step given and not done, killed by the patrol with no goblin contract and no Enemy of the Knights Templar title | Any greeting | *"Sir Esteban is dead."* -> `400 Esteban Slain` (*"This news weighs heavy on my heart..."*) -> the Auric step given; the reply gone once Seek out Sir Auric exists. With the contract or the title, X11 applies instead |
| MS35 | Cathedral, fresh map | Attack Javier, wake in the cell, walk back in | About a second after entering, *"If you blaspheme this cathedral again..."* over Javier once; an extra guard beside him on this and every later visit |
| PM1 | Grove, fresh Montserrat, walk to the gate | Enter the gate area | The sentry appears passive and *"Far enough..."* opens on him; no pack attacks during the talk |
| PM2 | PM1, *"I am not. <Draw.>"* or Escape | - | He draws, *"The Scion! To me!"*, both reinforcement packs come (Tier 4 unchanged) |
| PM3 | PM1, *"Take me to your captain"* -> *"Take it"*, carrying a named weapon and a rolled magic one | - | Every weapon and all ammunition gone from the inventory; fade; wake in the den at the back |
| PM4 | After PM3, get out and return to the gate | Look at the ground by the sentry | The named weapon itself, a plain base for each rolled one, and two good weapons; the garrison passive, *"Keep walking, Scion"* on a click |
| PM5 | PM1 with Outwit 6 | The armed reply | Delivered with everything kept |
| PM6 | PM1 as Demokin or Sylvant | *"Look at me..."* | Delivered unsearched |
| PM7 | In the cell | Click the door | Locked; with Lockpick 35 it opens; the guard room, the stair, Level 1's south-west room |
| PM8 | In the cell, ST 8 | Click the floor by the door's pins | *"The lower pin shears..."*, the door opens, the handler attacks; with ST below 8, *"Old iron, old stone"* |
| PM9 | In the cell, Speech 40 or CH 7 | Talk to the handler through the bars | *"...Fine. Ahead of me, and slow"*, the door opens, *"Up the stair"* over him; the monks and the old man questions answer |
| PM10 | In the cell | Talk to Brother Pau through the bars, ask how to get out | `20 drain`: it *"comes up in the passage by the stair, behind where that one sits"*. Click the straw: *"...an iron grate over darkness... The grate lifts."*, a fade, and you come up in the stair passage with the handler's back to you (`27 drain out`). Pau's door stays locked |
| PM10b | In the cell, PE 7, without talking to him | Click the straw | The same as PM10, unaided: up in the stair passage behind the handler. Below PE 7 and untold, only *"<Straw, old and flat, over a floor that is older.>"* and nothing happens |
| PM11 | In the cell, do nothing for five minutes | - | The door opens and *"The captain will see you now"* plays |
| PM12 | Level 1, never delivered | Walk down the stair in the south-west room | The undercroft: two cells, doors closed and unlocked, no handler, no monk; the stair hover reads |
| PM13 | Any of PM7-PM11, then walk back down | - | The pen state persists; no second setup; no timer restart |
| PM14 | The Animal Den | Enter | Vanilla: three bears, no door |
| TP1 | Troll Pit, at peace, the Red Ore Trade carried to the chief | *"I will see he keeps to it. <Go and take it.>"* | The chest across the pit opens with the ore sound; one Red Ore on it; the trolls do not move |
| TP2 | Troll Pit, at peace, chief alive, ore not yet paid | Open the ore chest, then open it again | First open: the chest stays shut and *"Not yours. You pay first."* shows over the chief. Second: the chief, where he stands, speaks `93 theft` (*"That is ours. I told you."*); its reply turns every troll hostile and fails The Chief Before if active. The chief never vanishes |
| TP3 | Troll Pit, fought in, no peace | Open the ore chest | Plain: animation, one ore, no reaction |
| PM15 | Delivered, arrive at Sahar (escort or walk) | - | *"You walked in. Good. It saves rope"*; the offer reply present; a fighter who walked in gets *"You are late"* as before |
| PM16 | PM15, *"Then send me north..."*, win her over from `51 she refuses` (any of PQ3 to PQ6, e.g. Barter 50, then *"Agreed. A word for a road."*), then *"<Take the ring.>"* | - | Sahar's Ring in inventory; nothing in the sanctum attacks; the Montaillou quest in the journal; walk out by the doors through a passive garrison |
| PM17 | PM16, Montaillou, Brother Michel, Advice | *"...Their captain sent me north with this"* | *"A snake eating its tail..."*; the reply absent without the ring |
| PM18 | Kill Sahar by any route | - | *"...every one of them, everywhere, turning for the door"*; every pack on Level 2 runs for the Grove exit; on Level 1 and the Grove the same; nothing new spawns hostile |
| PM19 | Delivered, quiet escape (lock + Sneak, or drain), walk Level 1 | - | Packs passive with the Keep-walking click |
| PM20 | Delivered, loud escape (pins, or caught) | Walk Level 1 | Packs that spawn after are hostile |
| PM21 | Holding the ring, Montaillou inn, saved Machiavelli | After his supplies line, *"You have seen this before"* | `301`/`302`; the reply absent without the ring |
| PM22 | Holding the ring, Montaillou inn, refused Machiavelli | *"Before your friends come in"* | `232`; he walks out alone, no assassins; without the ring the 0.9.0 ambush as before |
| PM23 | Holding the ring, Crypt Burial Chamber assassin | *"Your captain at Montserrat sent me north under this"* | `21 her mark`, then the vanilla vanish-and-fight exactly as `20 threat`; the reply absent without the ring |
| PM24 | Grove, the second cave (wasp nest), fresh | Enter; the hover at the mouth; go to the deep west chamber | The cave loads; *"The floor of the cave is paper..."* a second after arriving; a cursed wasp twice the size, named Wasp Queen, 200 HP; two stingers on death. **Signed off as passing in 0.11.0 while she dropped one** -- her can said `Number of items to generate=1` from the day she was built. The row named the right number; nobody counted them. **Count the stingers.** Fixed in 0.83.2 |
| CP1 | Trapped Ether Plane, the Enchanter, `50 Escape` | *"The crystal you fashioned. It only needs enough energy..."* -> the continue replies at 55 and 57 | `59 Winner`; he stands down and *"I am still watching you"* on a click; the undead stay hostile; the lie route and `53 Whoops` unchanged |
| CP2 | La Calle Perdida, fresh, a Wielder who killed Relican | Talk to any generic wizard | *"Welcome, fellow Wielder. We have heard much of your victory over Relican"*; `60 Membership` has no fight reply |
| CP3 | La Calle Perdida, fresh, a Wielder who has not, and a non-Wielder | Talk to a wizard | The greetings as before |
| CP4 | La Calle Perdida, fresh | Attack Cedric, the random map, walk back in | *"You have strained what little welcome you had..."* (voiced) once over him; not on a first entry |
| CP5 | After Relican's takeover | Attack Relican, the random map, walk back in | *"I trust you have come to your senses?"* once over him |
| CP6 | Dark Wielder, Relican's `30 power` | *"Power is what you took from the Wielders..."* -> *"With the ones you drove out of here..."* | `80 war`; Relican, the Undead Guard and Brambles the Man attack; Relican takes damage and spells; no random-map relocate |
| CP7 | CP6, kill Relican | - | *"<He goes down the way he stood...>"*; XP; the four Dark Wielder quests failed in the journal; a generic wizard then greets you as the one who killed Relican |
| CP8 | Wielder, Cedric's secondary greeting | *"Is there anything else the Wielders need?"* | `140`; accept -> the crystal quest in the journal; the reply gone after; a non-Wielder never sees it |
| CP9 | Fresh Lake map, quest active | Click the node three times, kill the waves | The journal advances to *"The crystal draws the dead..."* when the third wave strips the click |
| CP10 | CP9, Cedric | *"I went to the crystal by the lake. It raises the dead."* | `141`; quest complete; 400 XP; Cedric's Ward in inventory (no slot, sellable) |
| CP11 | Fresh Plains / Coast / Lake / Grove, walk near the red node | - | *"<A crystal the colour of old blood...>"*; the PE 7+ and Wielder variants; after the third wave the spent line |
| CP12 | Inquisitor, turn the Calle over | Watch the wipeout | Wielders that appear during it die on generation as the shipped relay intends |
| CP13 | Brambles, pour the potion, the man | - | After his thanks, one of three random barks over him 1.5 s later |
| CP14 | Fresh Port District, recruit Fernand, fight beside him | - | He closes to arm's length before swinging; no hits from across the room |
| CP15 | Fresh Inquisition Pit3 (Galileo's cell) | Attack Galileo, the random map, walk back in | *"Beware braggart, I have less tolerance now for your idiocy"* (voiced) once over him; not on a first entry |
| CR7 | Crypt `7 Doomed Plateau`: talk to Jehanne, reach `50 Counsel` then `100 spoke to counsel`, and convince her (*"Jehanne, I speak for the Council..."*) | Walk away, leave the map or let the conversation end, then talk to her again | *"You have returned"* -- the civil greeting, with *"Do you know where the efreet is?"* among the replies. **Before this release every return was *"I warn you, monster"* even after convincing her**, because the checker was set nowhere |
| CR8 | CR7, then say goodbye from the civil greeting | *"No, I will return when I do. Goodbye."* | `5 Goodbye Joan Likes You`: *"Dieu est avec vous."* Unreachable before this release |
| CR9 | Do **not** convince her; return and talk again | - | Still *"I warn you, monster, leave this crypt with haste"*. The warm greeting must not open for a player who never spoke for the Council |
| CR10 | **A save that has never entered `2 Retreat of Souls`.** Walk in from the Retreat of Souls Entry and head south-east towards the first zombies | - | A Templar knight is standing at (3060, 2140), in the open ground the zombies spawn into. **Check he is on floor and reachable, and that the horde attacks him** |
| CR11 | CR10, talk to him | *"I'm not here to steal the relic, I'm here to protect it."* | `10 relic`: *"Are you a Knight? Have you been sent to reinforce us?"* -- then the Templar answer, the lie, or the honest refusal, and the quest opens (CR1) |
| CR12 | CR10, attack him instead | - | He goes to combat and says *"You will be destroyed!"* (`20 monster`). **Before this release the clone's damaged script fired a relay that does not exist on this map, so he would have died without fighting** |
| CR13 | Doomed Plateau, talk to the knight by the entrance repeatedly | - | The barks vary across the nine written lines rather than repeating *"Evil things lurk in the darkness"* every time |
| CR14 | **A save that has never entered `1 Crypt Entrance`.** Walk to the sealed shrine door; a stairwell now stands beside it | Step onto the stair | You arrive in **The Garrison's Camp**. **Check the stair is visible, reachable, and not inside the door's own polygon** |
| CR15 | In the camp, walk back into the transition polygon | - | You return to `1 Crypt Entrance` at the stair, not at `Start Here` and not into a wall |
| CR16 | In the camp, look around | - | No zombies, terrors or festering undead spawn: the four horde spawners inherited from `3 Misc Crypt 1` are stood down. Three Templar knights are standing there |
| CR17 | Talk to the camp sentry | *"I'm not here to steal the relic, I'm here to protect it."* | `10 relic` -> *"Are you a Knight? Have you been sent to reinforce us?"* -> the quest opens (CR1), now reachable **before** the Doomed Plateau |
| CR18 | Talk to the knight at the fire, and to the one on the wall | Each branch in turn | `1 the fire` through `12 Jehanne`, and `1 the wall` through `41 what we are`. He sends you to Jehanne on the plateau and tells you to speak to her Council first |
| CR19 | CR18 after taking the quest from the Spirit Council (state `CRY2CURS`) | *"I am here to end it."* / *"I may be him."* | `30 end it` and `42 the order` -- both absent without the quest state |
| CR20 | CR18 after speaking to the Spirit Council at all | *"Your commander says the Council has not spoken to her in a long while."* | `20 the council`; absent to a player who has not been to the Council |
| CR21 | Attack any of the three camp knights | - | He goes to combat and gives the garrison's *"You will be destroyed!"*, as the forward knight does |
| CR22 | Crypt, any trap, with `Lockpick Disarm Traps` **40 or better** | Click the trap | It disarms as before: the sound, *"Disarmed Trap"*, 75 XP, and the trap's polygon goes dead |
| CR23 | The same trap with the skill **under 40** | Click the trap | *"The mechanism is beyond you"*, and the trap is still armed -- walking over it still triggers it |
| CR24 | CR23, then raise the skill to 40+ and click the same trap again | - | It disarms. **`Trigger Only Once` was 1 in vanilla, so without this release's change to 0 the failed attempt would have locked the trap forever** |
| CR25 | A trap in any act **outside** the Crypt (the Sewers, Alamut, the Shrine) with no skill at all | Click it | It still disarms for free: the 241 shared-can uses elsewhere in the game are untouched |
| CR26 | Crypt, the Efreeti, with any Thought magic skill at 80+ | *"<Read the wish itself.>... Grant mine straight."* | `211 true wish` -- the same node IN 6 + Speech 95 reaches. Below 80 the reply is absent, and the social route still works |
| CR27 | Montaillou, Brother Michel, ask how the complex was sealed, with Divine **or** Tribal magic at 80+ | *"A seal like that is not a wall, it is a promise..."* | `161 how a seal is broken`; he admits the order used borrowed desert magic. Absent below 80 in both schools; present from either of his two seal nodes |
| CR28 | Crypt, find the broken coffins on `2 Retreat of Souls`, `7 Doomed Plateau`, `8 Ante Chamber`, `9 Burial Chamber` **without** Necrosage or the Necromancer title | Click each | Bones and dust -- one plain line each. **Check each marker is visible and clickable where it stands** |
| CR29 | CR28 carrying **Necrosage** | Click each | The four readings: died twice, killed nine times, opened from the inside, and the untouched original tenants |
| CR30 | CR28 carrying the **Necromancer** title instead | Click each | The same four readings: the check is Necrosage OR Necromancer |
| CR31 | Crypt, Jehanne, as a **Templar**: claim the Lance for the order, then press her | *"look at the shield properly, commander"* | `43 the successor` -> `44 what we became`. She stops, will not call you a liar again, and still refuses the Lance |
| CR32 | As an **Inquisitor** | *"I hold the Church's writ over the unquiet dead"* | `45 jurisdiction`: Rouen, and then the practical point. `46 the same enemy` from the conciliatory reply |
| CR33 | As a **Knight of Saladin** | *"A Saracen of my order stood where I am standing"* | `47 the lamp` -> `48 undo it`. Then the Spirit Council's `31 the Saracen was yours` from its wish account |
| CR34 | As a **Wielder without** the Necromancer title | *"It was not a curse. It was a contract, badly worded."* | `49 the binder`. The Dark Wielder reply must **not** be offered |
| CR35 | As a **Wielder carrying** the Necromancer title | *"Your Council is right about me."* | `50 she was right` -> `51 not your knights`. The plain Wielder reply must **not** be offered: the two are mutually exclusive |
| CR36 | As a member of the **Goblin Horde**, or carrying Goblin Champion | *"I ride with the Horde of the Khan"* | `52 the khan` -> `53 nothing to weigh`; offered from her first meeting, her hostile return and `10 jehanne` |
| CR37 | Carrying the Bleeding Lance, talk to Jehanne from her **civil** greeting (needs CR7) | *"I have recovered the Bleeding Lance."* | `200 have lance` -> `201 what now`. **Vanilla pointed at a node that does not exist; before this release the reply led nowhere** |
| CR38 | **A save that has never entered the Misc Crypts.** Walk into each of the four | - | Each map now says what it is, once, as you enter: the rear passage, the stone door, the last coffin's walls, the three crypts. **Check each voice fires where the polygon is and not through a wall** |
| CR39 | `3 Misc Crypt 1`: throw the lever by the wooden door | - | *"The bar drops into its brackets"*; the door closes visibly (it starts Open); tide +1 |
| CR40 | `4 Misc Crypt 2`: pass the stone door, then throw the lever behind it | - | *"The counterweight drops and the stone seats itself"*; `Door1` closes; tide +1. **Check the door can still be reopened normally so nobody is sealed in** |
| CR41 | `5 Misc Crypt 3`: throw the lever by the last coffin | - | All thirteen protect walls open at once; tide -1 |
| CR42 | `6 Misc Crypt 4`: throw vanilla's crypt-opening switch | - | The three crypts open and spawn as they always did, plus *"whatever the garrison was keeping in here is loose"*; tide -1 |
| CR43 | With tide **positive**, ask the knight at the fire how the line stands | *"How does the line stand today?"* | `60 the line has moved`. With tide negative, `61 the line has slipped`; at zero, `62 the line is where it was`. Exactly one of the three replies should ever be offered |
| CR44 | Free the knights (CR4) with tide **positive** | - | *"freed in good order"* -- they go out from the corridors you shut first |
| CR45 | CR44 with tide **negative** | - | *"freed into a ruin"* |
| CR46 | CR44 having touched no lever at all | - | *"freed from a stalemate"* -- the siege stops having two sides. **This is the vanilla-equivalent path: confirm a player who ignores tier 8 entirely still completes the quest normally** |
| CR47 | Recruit Jehanne on the Doomed Plateau | - | She says *"Let us cleanse this place of evil."* over her own head as she joins -- **the first time this line has ever played** |
| CR48 | Talk to her as a companion, answer *"No, wait here for my return"* | - | `600 Companion Wait`: *"If that is your order, I will wait and guard here until you return."* Then the reply *"Hold this ground until I return."* closes the conversation. **Check it closes cleanly rather than hanging** |
| CR49 | Take her into the Burial Chamber and **attack a garrison templar** | - | She turns on the player (`601 Joan Leaves party and Attacks Player`). **This has never fired in vanilla; it is the one thing in tier 9 most worth watching** |
| CR50 | CR49 without her -- enter the Burial Chamber alone and attack a templar | - | Nothing of hers fires, no error. The check now asks whether she is alive on the map, so an absent companion must read as absent |
| CR51 | Take the Bleeding Lance with her beside you, then walk away from the plinth | - | *"the relic is *safe* at last. I may finally...rest..."* Fires **once**: walk back in and out again and it must not repeat |
| CR52 | CR51 without her, and CR51 without picking up the Lance | - | Silence in both cases |
| CR53 | Ask the Spirit Council *"Who do you think I am?"* as each spirit | - | Ancestral -> `11 we see your dead`; Beastial -> `12 we see the beast`; Demonic -> `13 we see the pit`. **Exactly one of the three should ever be offered** |
| CR54 | CR53, then *"Then tell me the rest of it."* | - | Lands on `20 The Wish Explained` and the vanilla story runs normally from there |
| CR55 | Reach `40 Pious Child` with karma **1200+** | *"You are asking a great deal of a stranger."* | `41 we know what you are`. With karma **800 or less**, `42 we asked anyway`. Between the two, neither reply is offered and the node is exactly as vanilla left it |
| CR56 | CR55 -> *"I will see what I can do."* | - | Quest state `CRY2CURS` activates, same as vanilla's own reply on that node |
| CR57 | Ask Jehanne *"Tell me about yourself"* as a **female** Scion | *"They burned you for wearing a man's armour..."* | `54 the same armour`. As a **male** Scion, *"What was the charge, in the end?"* -> `55 the charge`. Never both |
| CR58 | From `54`/`55`, take each of the three routes out | - | `100 spoke to counsel` (only when the Council has been spoken to), `50 Counsel`, `5 Goodbye` |
| NO1 | **A save that has never entered act 5.** Walk in from the wilderness | - | Huko, General to the Hujark, and his guard are standing up the path. **Check first that he is on the floor and can walk to you** -- this spawn point has never run in the shipped game |
| NO2 | Stand still after arriving | - | Within a second or two he crosses the ground towards you and opens *"Where do you stand, stranger? Have you come to harm the Prophet, or help us save him from the Druids?"* He must **talk, not attack** |
| NO3 | Walk away before he reaches you, then click him | - | Same conversation, `1 Conversation Start`. His talk specifier had no action at all in vanilla |
| NO4 | Close the conversation without choosing, then click him again | - | `3 Return Dialogue`: *"You return? Have you changed your stance?"* -- **never reachable in the shipped game** |
| NO5 | Answer *"I have come to help the Prophet"* | - | *"Good to hear, friend."* The quest **Protect Nostradamus from the invading English forces** enters the journal, and Huko and his guard walk off, fade and vanish. Neither quest could be entered at all before this release |
| NO6 | Instead answer *"If getting to the Prophet means killing you, then you're my enemy"* | - | The quest **Defeat the Hujark defenders and capture Nostradamus** enters the journal, he says *"Then I will kill you with my own hands!"*, and the fight starts |
| NO7 | As an **Inquisitor**, reach any of his nodes | *"In the name of the Inquisition, your cult dies here."* | Replaces the ordinary fight reply -- the two are gated `Inquisitor IS` / `Inquisitor NOT` and never both |
| NO8 | Attack Huko or his guard without talking at all | - | The damaged-script fires: the English quest enters the journal and both turn on you |
| NO9 | After NO5 or NO6, reach `05 Nostrodomus Demesne` | - | The active quest completes on arrival. **In vanilla this completion fired against a quest that had never been activated** |
| NO10 | Leave the act to the wilderness and come back | - | Exactly one Huko. `Already Generated=0` must not produce a second |
| NO11 | Stand near Huko for half a minute before talking | - | He barks the Hujark lines every five seconds or so (`HujarkWarriorCanned`, eight nodes). Confirm they position over **his** head |
| NO12 | **A save that has never entered act 5.** Fight the Hujark on the Heart Entrance and wound a **helmeted** swordsman past half health | - | A snake erupts from the floor within about 75 units of him and joins the fight. **This is the whole of tier 2: if no snake ever appears, the clone is not resolving `$Trigger` and the act simply fights as it always did** |
| NO13 | NO12 on `02 Clan of the Hand A`, `03 Tourniquet of Pain`, `04 Clan of the Skull B` and `07 Cave 2` | - | The same. 03 has the most summoners of any map (13 generators) |
| NO14 | Wound an **unhelmeted** swordsman, a shaman, or a snakebreed past half health | - | Nothing. Only shield-helmet swordsmen summon |
| NO15 | Wound **Huko's guard** past half health during the opening conversation | - | Nothing -- he is a named character and was deliberately excluded. A snake appearing mid-conversation would be the bug |
| NO16 | Kill a helmeted swordsman in one blow from full health | - | No snake: the trigger is a crossing below 50%, not a death |
| NO17 | Let the same swordsman summon, then check he does not summon again | - | One snake per swordsman per crossing |
| NO18 | Watch the party level a snake is summoned at | - | `Snakebreed Venom` for a weak party, `Venom Tough` for a stronger one -- the source generator's four `Max Party Mojo` groups should still scale |
| NO19 | **Balance read.** Cross a whole map fighting normally and count the snakes | - | If the act feels longer rather than more varied, the fix is one number (`Constant Value=50`) or one checker per map. Record which map felt worst |
| NO20 | **Carrying Sahar's ring**, enter act 5 and wound a helmeted swordsman past half health | - | No snake. Instead, once per map: *"The Hujark strikes the floor with the flat of his blade and calls... Nothing comes up out of it."* |
| NO21 | NO20, then wound a second and third helmeted swordsman on the same map | - | No snake and **no repeat of the line** -- `the mark has been read` holds it after the first |
| NO22 | NO20, then cross into `02 Clan of the Hand A` and wound a helmeted swordsman | - | The line plays once there too. The mark is set on all five summoning maps from the Heart Entrance, through `COtherMapAction` |
| NO23 | Enter act 5 **without** the ring | - | Snakes as in NO12. This is the path that must stay unchanged |
| NO24 | Sell or drop the ring before entering act 5, then enter | - | Snakes. The check is made on arrival at the Heart Entrance, so what matters is what you are carrying when you walk in |
| NO25 | Enter act 5 with the ring, having **killed** Sahar rather than taken her word | - | Not reachable: the ring is only given at `50 her word`. Worth confirming there is no other source |
| NO26 | **A save that has never entered act 5.** Stand near the English ogres on the Heart Entrance for a minute | - | They bark every five seconds or so, eight lines shuffled: *"Engage the savages!"*, *"Press on for England, men!"*, *"For the Queen!"* and so on. **None of these has ever played -- their speaker did not exist and the relay was fired by nothing** |
| NO27 | Watch where the English barks appear | - | Over one particular ogre (`English loser`, from the `Big Fight` at 2096,1418), not over the player and not over a Hujark |
| NO28 | Side with Huko (NO5), then fight through to `05 Nostrodomus Demesne` | - | After the arrival cutscene the assassin attacks **alone**. The Hujark Shaman says *"The Seer has been expecting you. You may enter now."*, the guard follows with *"Thank you! Now quickly come with me."* |
| NO29 | NO28, then stand around for twelve seconds without entering | - | The shaman adds *"Do not keep the Seer waiting."* |
| NO30 | Reach the Demesne having sided with the **English** (NO6/NO8) | - | Vanilla behaviour exactly: assassin, then the shaman 1.5s later, then the guard, all hostile |
| NO31 | Reach the Demesne having **never met Huko** | - | Same as NO30. The checker is off unless the Hujark flag fired |
| NO32 | NO28, then check the journal | - | Only *Protect Nostradamus from the invading English forces* should be active -- confirm siding with the Hujark has not also activated the English quest |
| NO33 | **A save that has never entered act 5.** Refuse Huko or kill him, then cross the whole act | - | **Vanilla, exactly**: Hujark everywhere, no English soldiers anywhere. This is the row that proves the swap is opt-in |
| NO34 | Side with Huko (NO5), then fight through `01`, `02`, `03`, `04` and the caves | - | **English soldiers and bowmen** (`Nos Soldier1/2/3`, `Nos Soldier2 Bow`) instead of Hujark swordsmen. 99 generator parts across nine maps; `02` has the most (34) |
| NO35 | NO34: watch what the Hujark do when you walk past them | - | They ignore you and fight the English. Their targets are set to `Scripted Custom 2` at spawn when the flag is set. **A Hujark still swinging at an allied player is the bug to report** |
| NO36 | NO34: count enemies against NO33 on the same map | - | Roughly the same. If the Hujark path feels heavier, the pacify branch is not firing; if much lighter, the English parts are not activating |
| NO37 | NO34 on `06 Cave 1` | - | Unchanged -- that map fields no Hujark, only the apprentice set-piece and fauna |
| NO38 | NO34 anywhere: wound an English soldier past half health | - | **No snake.** Tier 2's trigger is stripped from every English twin |
| NO39 | NO34: check the cave fauna | - | Snakebreed, spirits and vodyanoi attack you on both paths. They were deliberately left alone |
| NO40 | NO34 then reload a save from before the choice and side with the English instead | - | The English parts stay off. The checker is per-map and set only by the Hujark relay |
| NO41 | **A save that has never entered act 5.** Reach Nostradamus and hit him once | - | He opens `30 Combat` -- *"Fool, you cannot fight your fate"* -- then taunts with `1001 Goto combat`, and four seconds later starts casting lightning at you from across the room. **In the shipped game he stood there and took it** |
| NO42 | NO41, then hit him again several times | - | No repeat of the opening conversation. The `the seer has laughed once` checker holds it |
| NO43 | NO41, then kill him | - | *"I have already transcended this mortal coil... Your failure has been foreseen."* and then the portal opens as it always did |
| NO44 | Talk to him without ever attacking | - | No combat, no taunt. The whole thread hangs off the first blow |
| NO45 | Ask him **"The Hujark call you their Prophet. What are you to them?"** | - | `10 Nostradamus`: *"To the Hujark, I am a prophet... But I was not always like this."* Offered from both `5 questions` and `3 Return Dialog`, and **never reachable before** |
| NO46 | Ask *"What are you?"* as well | - | Still `35 Prophet` -> `35 prophet 2` -> `45 element of prophecy`, unchanged |
| NO47 | From `70 dangers`, take *"Tell me about the Betrayer."* and *"Tell me about the serpent."* | - | `70 Betrayer` and `100 Dragon Prophecy`. These were spelled in lowercase in vanilla; if they worked before they still work, and if they did not they do now |
| NO48 | NO41 while **sided with the Hujark** (NO28) | - | The shaman and guard stood aside at the door, and the seer still defends himself. Confirm attacking him does not un-pacify the Hujark |
| NO49 | **A save that has never entered act 5**, with a **low** Find Traps / Lockpick skill. Cross any map | - | Traps fire: a fire circle, an electrical burst or an ice ring, then damage scaled by Mojo. **Act 5 has never had a trap of any kind** |
| NO50 | The same ground with **Lockpick Disarm Traps at 50 or better** | - | The trap is spotted before it fires, and can be disarmed for 250 XP. Below 50 on the disarm attempt: *"The mechanism is beyond you"* |
| NO51 | Walk back over a trap that has already fired | - | Nothing. `Trigger Only Once=1` |
| NO52 | Count traps per map against the table in the notes | - | 43 across ten maps, heaviest on `02` (6). If a trap seems to be inside rock or unreachable, report the map and rough position -- they are placed on monster spawn points, which should all be walkable |
| NO53 | Compare trap damage against a Mojo-30 and a Mojo-15 character | - | 30-45 versus 15-25. The first cut of this tier shipped the Crypt's weaker numbers by mistake; these should be the higher ones |
| NO54 | Enter `07 Cave 2` from either direction | - | *"The passage narrows and keeps narrowing..."* -- **once**, then never again on that save |
| NO55 | Reach the far end of `07 Cave 2` where the loot is | - | *"The crack ends. Whatever the Hujark wanted out of this cave they stopped wanting some time ago..."* |
| NO56 | Enter `09 Cave 4`, then find the `Hidden Treasure` | - | *"A store cave, or it was..."* on arrival, and at the cache *"Somebody hid this and did not come back for it."* |
| NO57 | Re-enter either cave a second time | - | No repeat of the arrival line |
| NO58 | Reach `45 element of prophecy` with each of the three spirits | - | Ancestral -> `46 the crowded joining`; Beastial -> `47 the unspeaking joining`; Demonic -> `48 the burning joining`. **Exactly one of the three should ever be offered**, and act 5 has never had a spirit check |
| NO59 | NO58, then take each route out | - | `60 visions`, `5 questions`, and goodbye. No dead ends |
| NO60 | Ask Huko *"Who are the Hujark?"* as a **Feralkin**, **Sylvant** or **Demokin** | - | `41 driven out as we were` -- he looks at you properly for the first time |
| NO61 | The same as a **Human** | - | `42 you wear a face they accept`. Never both, and never neither |
| NO62 | Reach `10 explanation` with karma **1300+** | *"Then let me say where I stand, and judge it as you like."* | `43 you ask to be believed`. At **700 or below**, `44 you ask to be believed anyway`. Between them, neither reply is offered and the node is exactly as vanilla left it |
| NO63 | From each of Huko's four new nodes, take *"I have come to help the Prophet."* | - | `50 help prophet`, and the Hujark quest activates as in NO5 |
| NO64 | From each of them, take the fight reply | - | The English quest activates and the fight starts, as in NO6. As an **Inquisitor** the reply is the Inquisition's version instead -- never both |
| NO65 | **A save that has never entered act 5.** On `06 Cave 1`, let the Frightened Apprentice flee, then go to `02 Clan of the Hand A` | - | He is there, as he always was. That path is unchanged |
| NO66 | NO65 but **kill him on Cave 1**, then go to `02 Clan of the Hand A` | - | He is **not** there. In the shipped game he was waiting on the next map having just died in front of you |
| NO67 | Wound a **shaman** past half health on `08 Cave 3`, `09 Cave 4` or `10 Cave 5` | - | A snake erupts beside it. Those three maps carried the checker and the clone source and had nothing to trigger them |
| NO68 | NO67 while carrying **Sahar's ring** | - | No snake, and the *"nothing comes up out of it"* line once per map. Shamans are gated exactly as the swordsmen are |
| NO69 | Wound a **Snakebreed Summoner** to a quarter health on `02 Clan of the Hand A` or `04 Clan of the Skull B` | - | It calls in something much worse than a snake -- a Mongol archer or an ogre for a weak party, up to a **Rock Titan** for a strong one |
| NO70 | NO69 while carrying **Sahar's ring** | - | It still summons. The ring stops serpents, not rock titans. **If the ring silences the summoners too, the gate has been put in the wrong place** |
| NO71 | Kill a summoner outright from above a quarter health | - | Nothing. The trigger is a crossing below 25% |
| NO72 | **A save that has never entered act 5.** Side with Huko, then enter `02`, `03`, `04`, `08`, `09` and `10` in turn | - | A Hujark soldier is standing with you on each, and about a second and a half after you land he calls the stage of the advance -- *"Thank you for your help!"*, then *"You must get to the Seer before the Druids do!"*, and so on to *"Protect the Seer!"*. **Twelve of these lines have never played** |
| NO73 | NO72: watch what the escort does | - | He fights the English and **never the player**. An escort swinging at you is the bug to report |
| NO74 | Side with the English instead, then cross the same six maps | - | An English soldier escorts you and calls the English series -- *"We must bring the savages to their knees!"* through *"Hurry! We have almost broken through."* |
| NO75 | Never commit to either side, then cross those maps | - | Neither escort appears and no line plays. Both ship inactive |
| NO76 | Re-enter any of the six maps after hearing its line | - | No repeat. `the advance has been called` holds it per map |
| NO77 | NO72 and NO74: confirm you only ever hear one side's line on a map | - | The Hujark line if you sided with Huko, the English line if you sided against him, never both |
| NO78 | **A save that has never entered act 5**, with Speech **below 75**. Talk to Huko | - | Only the two vanilla doors. The third reply must not be offered |
| NO79 | The same with Speech **75 or better** | *"I am not here for your Prophet and not here for the Druids."* | `46 safe conduct`. Offered from `1 Conversation Start`, `3 Return Dialogue` and `10 explanation` |
| NO80 | Take it, then cross `01`, `02`, `03`, `04` and the caves | - | **The Hujark ignore you and the English hunt you.** No escort, no commentary line, and **nothing in the journal** -- neither quest activates |
| NO81 | NO80 on `03 Tourniquet of Pain` specifically | - | The map is **full of English**. It has no cave fauna at all, so if the English are not coming on, this is the map that will be empty and the whole design has failed |
| NO82 | NO80, then reach the Demesne | - | The shaman stands aside and says the Seer has been expecting you, exactly as for an ally. Huko's word covers his own men all the way to the door |
| NO83 | NO80, then ask Nostradamus *"I took no side to get in here. Does that show, in your visions?"* | - | `49 the one who owed nobody`. Offered only while the safe conduct holds |
| NO84 | NO80, then **strike any Hujark** | - | He fights back, and from then on every Hujark that spawns is hostile again -- on this map **and the next one**. The reply NO83 unlocks should also stop being offered |
| NO85 | Side with Huko normally (NO5), then strike one of his men | - | The same revocation. Siding with him and then cutting his men down has to cost the alliance |
| NO86 | Side with the English (NO6), then cross the act | - | Unchanged from tier 3b: Hujark hostile, no English, an English escort, the capture quest |
| NO87 | **A save that has never entered act 5**, carrying the **Child Killer** title. Let Huko approach, or click him | - | `47 not from you` -- he has the sword up before a word is said. He must **never** open `1 Conversation Start` for this character, from either hook |
| NO88 | NO87: look for any way to offer him help, from every node you can reach including `30 Prophet` | - | There is none. All fifteen replies that reach `50 help prophet` are closed to the title. **The first cut of this tier leaked through `30 Prophet`** |
| NO89 | NO87 with Speech 75+ | - | The safe conduct is still offered and still works -- he wants you gone, and that is a deal he will take |
| NO90 | NO87 without Speech | - | Ask about the Prophet, or fight. Those are the only doors left |
| NO91 | Without the title, talk to Huko | - | `1 Conversation Start`, exactly as before. Nothing about the ordinary path changes |
| NO92 | Ask Huko *"Who are the Hujark?"* with **Tribal magic at 80+** | - | `48 your magic is ours` -- he looks at your hands rather than your face |
| NO93 | Ask the seer his questions with **Divine 80+**, then **Thought 80+** | - | `51 the church would burn you` and `52 what you are becoming`. Each offered only to its own specialist |
| NO94 | The same carrying the **Necromancer** title | - | `53 the same trade`: *"The difference is not skill and it is certainly not mercy. It is that I asked."* |
| NO95 | Ask him about his visions carrying **Stargazer** | - | `54 the stars you read`. This perk is read in exactly one other place in the game |
| NO96 | Reach the seer with none of those four | - | None of the four replies is offered and his conversation is exactly as vanilla left it |
## 0.87.0 - wands, and how you are supposed to use them

A player reported wands working inconsistently: one "missed on use", and neither his old nor his new
stack of Wand Charges depleted. Both symptoms were one event. Fixt had moved these wands from
striking to casting without saying so, he struck as vanilla had taught him, the swing missed, and a
miss spends nothing. Everything below follows from pulling that thread.

**`WN1` and `WN6` are the rows that prove the release.** `WN1` is the reported symptom. `WN6` is the
cast half of Poisonous Touch, which has never worked in the game's history, so there is no
before-state to compare against and nothing but play will show whether the numbers are sane.

| # | Step | Say | Expect |
|---|---|---|---|
| WN1 | **The report.** Take Lesser Healing and some Wand Charges, equip the wand, and **strike** something with it | - | Nothing happens, and that is now correct: it is a cast-only wand. The inventory tooltip says so, in as many words. Before this, nothing happened and nothing told you why |
| WN2 | Cast Lesser Healing from the spell list with charges in hand | - | You and a nearby ally heal, the combat log says **The wand discharges.**, and exactly one Wand Charge leaves your pack |
| WN3 | Cast it with **no** charges | - | **The wand has no charges left**, and nothing is spent. The silent failure is gone |
| WN4 | **The counting row.** Note how many Wand Charges you hold, then cast until the message changes | - | The number of successful casts equals the number of charges you held. If you get fewer, something consumes without delivering; if more, something delivers without consuming |
| WN5 | Equip **Rigor Mortis** and strike a creature | - | It freezes, **The wand discharges.**, one charge gone. Now deliberately **miss**: nothing happens and **no charge is spent** |
| WN6 | **The new half.** Equip **Poisonous Touch** and *cast* it, then attack with any weapon | - | Your attacks carry poison for the duration, and a poison icon sits on the status bar while it runs. This cast did nothing at all before: its spell was 60 lines with no effect in it, parented to `Skills/Thieving/Barter` |
| WN7 | Strike a creature with Poisonous Touch instead | - | The creature is poisoned directly, one charge spent. **Before this the strike was free and unlimited** -- no charge check of any kind, so it was an infinite poison weapon |
| WN8 | **Negative.** Strike with Poisonous Touch at zero charges | - | **The wand has no charges left**, and no poison is applied. This is the exploit the release closes |
| WN9 | Read **Lockpicking**'s description, then use it on a locked chest | - | It says the lock still has to be picked and the wand only makes you better at it. It raises Lockpick for a duration; it does not open anything. Its old text claimed it "will open most non-magical locks", which it never did |
| WN10 | Try to **strike** a locked chest or door with any wand | - | You cannot. Every one of the 198 locked level parts in the game carries `Has Hit Points=0`, so a lock is not an attack target. This is why Lockpicking and Revelation are cast-only |
| WN11 | Read **The Swarm**'s description, then look for the spell it names | - | It names **Insect Plague**, which is what the wand casts and what the spell calls itself. It used to name "Swarm", and no skill by that name exists anywhere |
| WN12 | **Negative.** Use Fireballs, Lightning Bolts, Spikes, Fire Circles, Poison Rings, Slowing, Fire and Ice, The Mage | - | All unchanged, and **your Wand Charge stack does not move** -- these nine carry their own charges, which is a separate system this release does not touch |
| WN13 | **Negative, for an existing save.** Load a save made before 0.87.0 that holds Wand Charges | - | Charges picked up under an older build sit in their own stack and never merge with new ones, because the per-instance count is serialised. Cosmetic, still unfixed, and the thing that made the reporter doubt his save rather than the wands |

### What this does not claim

The nine engine-charge wands were not verified. `Charges Remaining` appears 30 times in the game
and **only ever as stored state** -- no expression class can read a charge count -- so whether those
nine spend their charges correctly cannot be established from the files at all. The playtest kit now
hands over all eighteen wands and a stack of charges, which is the only way to find out.

**Corrected by 0.87.1.** There are **twelve**, not nine, and they are not merely unverified: an
audit of all eighteen found each of the twelve carrying three independent faults, any one of which
is fatal. `WN12` asks the tester to confirm those wands are "all unchanged", which they are, but it
reads as though unchanged meant working. It does not.

## 0.88.2 - the rows and the icons

A review of the finished wands found that eight of the fifteen wand spells had no icon, and that one
branch held six spells where nothing in the game holds more than five. Both are invisible from play
until you open the skill window, and neither shows up in any file check, because a skill with a
broken `Image=` loads and casts perfectly.

**`WI1` proves the release.** A missing icon and a working spell are indistinguishable everywhere
except on screen.

| # | Step | Say | Expect |
|---|---|---|---|
| WI1 | **The release.** Hold each wand in turn and open the skill window | - | **Every wand spell has an icon.** Eight had none: Lightning Bolt, Spike, Fire Circle, Poison Ring, Insect Plague, Ice Storm, Slow and Fear. Their `Image=` had been repointed into `Fake Wand Spells`, where no art exists |
| WI2 | Look at the three headers under **Wand Magic** | - | Three *different* icons: Fortitude for Charged Spells, Fire for Charged Elements, Wounding for Charged Afflictions. All three were the wand icon before, so the window showed three identical headers |
| WI3 | Count the spells under each of the three branches | - | **Five each**, no more. No vanilla branch holds more than five and only differentials 0/24/49/74/89/109 exist; Charged Spells held six, the sixth off the ladder at 134 |
| WI4 | Find **Poisonous Touch** in the skill window | - | Under **Charged Afflictions**, bottom row, not under Charged Spells. It moved to a free row; its pin moved with it, 164 to 139, so it still rests uncastable and still lifts to +30 with the wand in hand |
| WI5 | **Negative.** Cast Poisonous Touch after the move, with and without a charge | - | Unchanged from 0.88.1: 6 poison a tick for 20 seconds with a charge, **The wand has no charges left** without one. Only its row and its pin changed |

## 0.88.1 - all eighteen wands on one system

The twelve wands 0.87.1 documented as broken are converted. Every wand now spends charge crystals and
nothing else. Each carried three independent fatal faults: a plugin whose count cannot persist, a
placement outside the addition group that would have initialised it, and a pin read through an
expression class that returns nothing.

**`WE1`, `WE11` and `WE14` prove the release.** `WE1` is any of the twelve casting at all, which none of them
has ever done. `WE11` is the ungated freeze on Rigor Mortis, which both earlier audit passes called
clean.

| # | Step | Say | Expect |
|---|---|---|---|
| WE1 | **The release.** Take **Fireball Minor** and charges, equip it, and cast | - | A fireball, **The wand discharges.**, one charge gone. This wand has never cast anything: its plugin was disabled before the first cast and its pin read nothing |
| WE2 | Cast **Fireball Major** and compare the damage with Minor | - | Major hits harder. Minor casts at skill level 5 and Major at 25, which is what vanilla's `skilllevel` always meant, and the pin now sets it |
| WE3 | **Negative.** Cast any of the twelve with no charges | - | **The wand has no charges left**, nothing happens, nothing spent |
| WE4 | Look in the skill window with a converted wand held | - | Three branches under **Wand Magic**: Charged Spells, Charged Elements, Charged Afflictions. The spell your wand grants is in one of them and nothing else is |
| WE5 | **The unequip row.** Cast a wand spell, then swap to a different wand | - | The spell leaves your list. Each rests below zero and only its own wand's pin lifts it |
| WE6 | Cast **Slowing**, **Poison Rings**, **Fire Circles**, **Spikes** (both), **Lightning Bolts** (both) | - | All cast, all spend exactly one charge, all print on success |
| WE7 | **Fire and Ice.** Equip it and look at your spell list | - | **Two** wand spells, Fireball and Ice Storm, both castable, each spending a charge. It carried two plugins and nearly lost one in conversion |
| WE8 | **The Mage.** Equip it and check your magic skills | - | Lightning Bolt and Fear are both castable as wand spells, and **every base magic skill you possess reads 4 higher**. That bonus has never applied: its pin read an expression class that returns nothing |
| WE9 | Check Fire and Ice's and The Mage's resistances on the character screen | - | Fire and Cold +15 for Fire and Ice; Fire, Cold and Electrical +10 for The Mage. These never applied either, for the same reason |
| WE10 | **The Swarm.** Cast it, and check your piercing resistance | - | Insect Plague at skill level 30, one charge, and the ranged damage resistance applies. Its range is preserved as a range, not flattened to one number |
| WE11 | **The regression row.** Equip **Rigor Mortis** with exactly **one** charge. Cast it, spend the charge, then cast again | - | The second cast does nothing but say the wand is empty. **Before this it still froze**, because its launcher carried a second copy of the freeze with no charge check. On the first cast the freeze should also apply **once**, not twice |
| WE12 | **Negative.** Cast a real Fireball or Lightning Bolt you have actually learned | - | Unchanged. The copies are separate skills; your own spells read your own skill and cost mana as before |
| WE13 | **Negative.** Check that no wand costs mana | - | None does. A wand supplies its own power, so `ManaUse` is cleared on every copy |
| WE14 | **The area row.** Cast **Fire Circles**, **Fireballs**, **Poison Rings**, **The Swarm** or **Fire and Ice**'s Ice Storm into a *group* of enemies | - | **Everything standing in the circle takes damage**, not just one target and not nothing. These five are aimed at the ground, so their damage had to move inside an area manager; placed at the top of the payload it reached no creature at all and the wand would have spent a charge, said **The wand discharges.** and done nothing |
| WE15 | Cast one of those five at bare ground with nobody near it | - | A charge is spent and the message prints, and nothing takes damage. That is correct, and it is also what a broken area spell looks like, so judge this one by `WE14` rather than by this row |

### Two checks this audit got wrong, recorded so they are not trusted again

The audit is in the release notes; both of its first-run errors were in the checks, not the files, and
both would have hidden real defects rather than invented false ones.

**`ManaUse=.+` matched an empty value.** In Python `.` matches `\r`, so `ManaUse=` followed by a line
break satisfied `.+` and all fifteen spells were reported as still costing mana. A check that fires on
everything is indistinguishable from a check that fires on nothing.

**"reads a real player skill" flagged `Image=`.** A wand spell's HUD icon points at the real spell's
art on purpose, `Skill to modify=` is the entire point of Lockpicking and Revelation, and Fear's
recast block names Charm because vanilla makes the two mutually exclusive. Only an *expression* read
is a defect. Flagging all four buried the one that mattered under noise.

## 0.87.1 - the wand that is not a weapon

Reported in play, two symptoms with the Poisonous Touch wand equipped: **could not attack at all**,
and the cast worked but applied no visible poison. Both are one fact. `Inventory Items/Wand` sits in
the Weapon slot but carries no `CPlugInBehaviorAttack` and no `CPlugInBehaviorDamage`, so a wand
defines no attack and nothing can strike with one. 0.87.0's strike path was therefore dead code, and
0.87.0's own strike-or-cast table is wrong.

**`WP1` is the row that proves the release**, because Poisonous Touch's cast has still never
delivered anything in play: 0.87.0 shipped it behind a permanently false gate, 0.87.0's fix for that
rested the spell at castable, and the effect it then ran fed an attribute nothing in the game grants.
Three releases of this one wand have been written and none has been seen to work.

| # | Step | Say | Expect |
|---|---|---|---|
| WP1 | **The release.** Take Poisonous Touch and charges, equip it, and cast at an enemy | - | The enemy is poisoned, the effect plays **on it** rather than on you, **The wand discharges.**, one charge gone. 6 poison every 5 seconds for 20 seconds, 24 in all |
| WP2 | Count the ticks | - | Four of them, five seconds apart, 6 damage each. If the number is 0 the effect is reading an expression off the wrong object again, which is the defect this release found in its own predecessor |
| WP3 | Read Poisonous Touch's description against what WP2 showed | - | It promises exactly 6 points every 5 seconds for 20 seconds. The numbers are constants on both the skill and the addition precisely so the text and the effect cannot disagree |
| WP4 | **Negative.** Cast it with no charges | - | **The wand has no charges left**, nothing poisoned, nothing spent |
| WP5 | **Negative.** Try to attack with any wand equipped | - | You cannot, and that is vanilla. A wand has no attack behaviour. No wand description promises a strike any more; two did before |
| WP6 | **The unequip row.** Equip Poisonous Touch, select its spell, cast, then swap to another wand and try again | - | The spell is gone from your list. It rests at -134 and only the wand's pin lifts it. This is the bug reported against 0.87.0 |
| WP7 | Equip **Rigor Mortis** and cast it | - | Unchanged and still working: freeze, slow, one charge. Its dead strike behaviour was removed, so striking with it does nothing -- which is what it always did |
| WP8 | **The cosmetic one.** Look at Poisonous Touch's baseline on the skill screen | - | It may read **450**. That is the stored value, not the derived one, and the cast evaluates `parent - differential`. Any character created before 0.74.0 reads 450 for five wand spells and casts none of them. Nothing a mod ships can change a value a character file has baked |
| WP9 | **Negative.** Cast Lesser Healing, Greater Healing, Lockpicking, Revelation | - | All four unchanged. Only their differentials were touched, and then put back |

### What this does not claim

**Twelve wands still do not work, and this release does not fix them.** The audit is in
`docs/releases.md`; the short form is that each of the twelve carries a dead plugin, sits outside the
addition group that would initialise it, and pins a real player skill through an expression class
that returns nothing. A player who finds a Wand of Fireball gets an item that casts nothing and
buffs nothing. The one exception is **Spikes Major**, whose pin is a plain constant and does raise
your real Spike skill by 25.

## 0.86.1 - the cloak that was a book

Reported in play: a cloak on the ground appears as a book. It is a vanilla asset defect, not a Fixt
one. `Cloak_PU.mdl16` is 99.72% byte-identical to `Book_PU.mdl16` -- the only differences are a
length byte and the name string `Book` to `Cloak` -- so the cloak's ground sprite has been the
book's 18x14 open-book art, pixel for pixel, since 2003. It is the only accidental clone among all
143 pickup sprites.

**`SG4` is the row that proves the release**, because it is the one that failed first time round and
no amount of looking at the sprite would have caught it.

| # | Step | Say | Expect |
|---|---|---|---|
| SG1 | Get any cloak and drop it on the floor | - | A dark crumpled garment, **not an open book**. Plain and enchanted cloaks all resolve to `Cloak_PU`, so every one of the seven enchantments shows it |
| SG2 | Drop a cloak and a **chain mail** on the same patch of floor | - | They read as the same kind of object at the same scale: 40x31, 562 opaque pixels, luminance 55 against 58, warmth 25 against 25. The cloak borrows that sprite's envelope, so if one looks out of place beside the other the fit is wrong |
| SG3 | Look at the drop point | - | The cloak sits on the ground, neither floating nor sunk. Hotspot (24, 17), taken from `ChainMail_PU` at the same dimensions |
| SG4 | **The row that matters.** Hover the dropped cloak, then pick it up | - | The **green pickup cursor**, and it goes back in the pack. The first build of this sprite rendered correctly and could not be picked up -- a spinning cursor -- because a from-scratch icon declares buffers 4/5 empty and **no shipped pickup is single-plane**. The hit test at `0x0055f2a0` needs them. Rendering is not the test; interacting is |
| SG5 | Open the inventory with a cloak in it | - | Unchanged. Only the ground sprite was touched; the inventory images (`Cloak`, `Cloak Decorated`, `CloakExtra`, `Cloak DecoratedGreen`, `Cloak Special`) are all vanilla and all still resolve |
| SG6 | **Negative.** Drop a book, and any armour: chain mail, hauberk, plate, full plate, leather, hard leather | - | Every one unchanged. The fix is one file. `Book_PU` in particular must still be a book -- it was the donor the broken cloak was cloned from, and it is used by 14 items including every history book and Shakespeare's works |
| SG7 | **Negative.** Equip a cloak | - | Still the shield slot, as 0.83.0 set it, and still stacking with body armour. Nothing about the item was edited, only its art |

### What this does not claim

The silhouette is `ChainMail_PU`'s outline, not a cloak's. That is deliberate and it is the price of
keeping three planes: the only route to a bespoke outline is authoring the alpha-plane grammar from
scratch. All 143 pickups were ranked for cloak-likeness first, and chain mail is the only
garment-mass sprite that is a single connected crumpled heap at the right size -- the pelts have
legs and tails, the hides fragment, the shields read as flat discs at solidity 0.97 and above, and
the plate armours break into 2 and 4 detached pieces.

## 0.86.0 - the scroll line

Scrolls are rarer than potions and were meant to be better than the standard ones. Two of them were
not: the Scroll of Healing lost to the Extra Healing potion outright and the Scroll of Mass Healing
was a byte-level tie with its own potion twin, at five and two-and-a-half times the price. Both are
retuned, and two new scrolls take the top of the line on the axis nothing in the game occupied:
healing over time.

**`SD4`, `SD5` and `SD12` are the rows that prove the release.** `SD4` is the comparison that makes
the repair visible at all; `SD5` catches a tick chain that fires once instead of four times, which
every other Mending row would still pass; `SD12` is the negative that catches a scroll leaking onto
a potion shelf.

| # | Step | Say | Expect |
|---|---|---|---|
| SD1 | Buy or find a **Scroll of Healing**. Take damage to roughly half health and read it | - | **24-28 points plus 10% of your maximum health**, in one jump. At 100 max HP that is about 36 |
| SD2 | Read a Scroll of Healing at **full** health | - | Nothing is consumed into nothing: the absolute-maximum message, same as a potion. The cap is `1.5 x maxHP - current`, so a full-health read has no headroom |
| SD3 | Check its price and its drop grade in a shop | - | **50 gold**, and it now appears in scroll loot at all. It was graded `1 Common` and absent from every generator, so that grade had never been exercised |
| SD4 | **The row that proves the repair.** On one character, read a Scroll of Healing and drink an **Extra Healing potion** at the same max HP, noting both numbers | - | The scroll heals **more** (24-28 + 10% against 18-22 + 10%). Before this it healed *less* (12-14 + 5%) while costing 50 against the potion's 22. If the scroll still heals less, the retune did not take and every other row here still passes |
| SD5 | **The row that proves the chain.** Read a **Scroll of Mending** at low health and watch the health bar for twenty seconds | - | **Four separate jumps** of 9-11 plus 3% of max HP, five seconds apart, starting immediately. Total about 40 + 12%. **One jump means the delay chain broke** and only the first tick fired, which SD6 and SD7 would not catch |
| SD6 | Read a Scroll of Mending, then **keep fighting** through the twenty seconds | - | The ticks keep arriving while you swing. This is the case the item exists for, and the one an instant potion cannot cover |
| SD7 | Read a Scroll of Mending at **full** health, then take a hit after ten seconds | - | The early ticks heal nothing and are **not wasted**: the cap is re-checked per tick, so the ticks after the hit still heal. No absolute-maximum message, by design -- four of them would be spam |
| SD8 | **Die** during a Mending chain, or read it and then let a companion die mid-chain | - | No crash and no healing of a corpse. Each tick is wrapped in `CIsAliveAction`, the guard `Wound Constrictor` uses |
| SD9 | **The risk row.** Read a Scroll of Mending, then **change map** before the twenty seconds are up | - | Unknown and untested: nothing in the game runs a delay chain from an item across a transition. Losing the remaining ticks is acceptable; a crash or a stuck effect is not. `Wound Constrictor` proves a delayed heal works from an item, not that it survives a map change |
| SD10 | With a companion beside you, read a **Scroll of Mass Healing** | - | **Both** of you heal 16-20 plus 8% of max HP. Radius 200, categories `Player,Player Friend`. It used to heal the identical amount to its own potion at 75 against 30 |
| SD11 | With a companion beside you, read a **Scroll of Renewal** | - | Both of you heal **four times**, five seconds apart, 7-9 plus 2.5% each. An ally who walks into range after the first pulse is picked up by a later one, because each pulse re-reads who is nearby |
| SD12 | **Negative, and the one that matters most.** Open the **herbalist's** shop at every stock tier and look for any scroll | - | **There is none.** The herbalist sells potions, including Fixt's Great, Superior and Supreme Healing. If a scroll appears there, the picker edit leaked into the potion pool and the whole "magic vendors only" split is gone |
| SD13 | Open **Weng Choi's** shop, the **Weird woman** in Hamlet Burned or the Witch Interior, or the **Rogue Inquisitor** on the Plains, and restock a few times | - | Healing scrolls turn up. They stock the scroll pool, where Healing is now 22.1% of rolls. Before this the pool's most frequent entry was a Very Rare ward, so scrolls effectively never appeared |
| SD14 | **Negative.** Buy or find each of the five ward scrolls -- Acid, Cold, Electrical, Fire Protection, Strength | - | Unchanged in every respect: 40 resistance, their own durations, Very Rare and Unique, prices 125 and 350. Only the healing entries were touched |
| SD15 | Play a **Demokin with Vampiric Fury** and read each of the four scrolls | - | Every heal is **halved** -- 12-14 + 5% for Healing, 8-10 + 4% for Mass Healing, 4-6 + 1.5% per Mending tick, 4-5 + 1.25% per Renewal pulse. Every healing item in the game carries this branch and all four mirror it |
| SD16 | Compare a **Scroll of Mending** (110) against a **Superior Healing potion** (150) at around 100 max HP | - | Mending totals a little more, about 52 against 48, and takes twenty seconds to deliver it. That is the whole trade the scroll line is built on, and the reason the total is allowed to exceed an instant potion: no tick overheals |

## 0.85.2 - what the fence pays, and what you can push him to

Skulker paid 400 gold and 600 experience for the strongbox whether you talked the door man aside,
bribed him, slipped past him unseen, or left him on the floor -- six routes Fixt built and he
reacted to none of them. He now makes an offer that depends on the manner, and the offer can be
pushed once.

    400  the door man is dead
    450  dead, and you leaned on Skulker          ST 8+
    500  he was spared
    700  spared, and you talked the premium up    Barter 40+

Node `61 be quiet about it` already says *"Quiet is worth more than fast"*, so the premium is the
promise he made, not a new one. The push is a reply to his offer rather than a kind of hand-over,
which also makes it reachable exactly once: the hand-over completes the quest, and the gate reads
quest *state*, which completion closes.

`VJ3` and `VJ6` are the rows that matter, because they are the negative ones -- a broken manner flag
pays *everybody* the same, which is precisely the defect this release repairs, and it would read as
a pass on every other row.

| # | Step | Say | Expect |
|---|---|---|---|
| VJ1 | Take the job, kill the door man, take the box, hand it over with **Strength under 8** | *"I have your strongbox."* | Node `62`, **400 gold**, 600 xp, and then **no further reply but the exit**. The threat must not be offered |
| VJ2 | The same with **Strength 8 or more** | then *"Nobody in the sewers would miss a skulker. Pay more, or join the muck."* | Node `65`: *"&lt;He does not reach for his knife, and takes a moment to decide that.&gt;"* and **50 more**, for 450. He pays the 400 first, so watch the counter move twice |
| VJ3 | **Negative.** VJ2, then leave and talk to him again | - | The hand-over reply is **gone** and so is the threat. If either is still offered, the quest can be farmed and the release must be held |
| VJ4 | Talk the door man aside (Thief Friend or Speech 40), bribe him the hundred, **or** slip past on Sneak 35. Take the box, hand it over with **Barter under 40** | *"I have your strongbox."* | Node `63`: *"&lt;He weighs the box, then adds a second handful.&gt; Door man saw nobody."* and **500 gold**. All three quiet routes must read the same |
| VJ5 | The same with **Barter 40 or more** | then *"The door man saw nobody. That is worth more than this."* | Node `64`: *"&lt;He counts it out twice, and does not look happy about the second time.&gt;"* and **200 more**, for 700 |
| VJ6 | **Negative, and the row the whole feature turns on.** Walk VJ1 and VJ4 on the same character in two saves and compare the totals | - | **400 against 500.** If both pay 400 the manner flag is never written; if both pay 500 it is written on the hostile route too. Either way every other row above still passes, which is why this comparison is the test |
| VJ7 | **Negative.** Kill the door man, then hand the box over on a character with **Barter 40+** | - | No haggle reply. The premium is for discretion; with a body on the floor he is not in a haggling mood, and the Barter push lives only on node `63` |
| VJ8 | Rob the vault **without ever taking the job**, then ask Skulker about the door | - | Unchanged and impossible as before: the strongbox part is `Active=0` until he sets the quest, so there is nothing to take. This row exists because it was asked and answered, not because anything changed |
| VJ9 | Click the strongbox in the vault room | - | The log says **You have the thieves' strongbox. It is too big for your pack, so you carry it under one arm.** emphasized, and the journal updates. The box is a map entity with no item file at all, so before this the only feedback was the chest vanishing with a trap-disarm sound. The line prints **before** `Taken Hidden Treasure`, which deletes the interaction's own host |
| FB3 | *(re-walk, 0.85.1's fix)* Set a companion to **Only fight back**, then let something hit **them** rather than you | - | They swing back at what hit them. The forced target decays on their next pick, several times a second, so a burst then a pause is a pass; standing still and taking it is not |

## 0.85.1 - the archer that walked closer

A tuning release whose own write-up concludes the effect is marginal. `AQ3` is the row that matters,
because it is the negative one.

| # | Step | Say | Expect |
|---|---|---|---|
| AQ1 | Fight the Thug archers in the Port District, or the Bow thugs in the Slave Pits | - | They open fire **before** you are on them. Their radius went 550 to 850 against a standoff of 350, so they no longer acquire you and then walk 200 units closer before shooting |
| AQ2 | Fight the zombies in the Dream Djinni Map | - | Same, and for the same reason: they count as ranged because they **throw chunks**, `Minimum Attack Distance=350` |
| AQ3 | **Negative, and the point of the row.** Fight the Terrors in Inquisition Pit3, the Lava Troll, or the Slave Pits melee | - | A little more room before they commit, and **no more than that**. Confirmed in play: *"it doesn't feel vastly different, that's probably ok"*. If it reads as a difficulty drop, that is the risk this release carries and the reason to revert it |
| AQ4 | **Negative, the sweep that was reverted.** Commit a crime in the Gate, Port or Temple District; talk to Cedric; enter Shylocke's shop | - | The guards react as before and every conversation opens as before. The first sweep caught the **Guard Reserves**, which are the crime system, plus `Cedric Talks to Player`, `check if player attack overrided` and `Start Here`, which are dialogue triggers. None of them is touched |

## 0.85.0 - the order menu, filled in

Vanilla's companion order menu is 43 lines with two replies, `Release Companion` and `Nothing`: a
frame for orders that was never filled in. This fills in the **one axis this engine can express**,
and the release notes are explicit that the other two cannot be built at all.

`FB2` is the row that proves it and `FB4` is the one that nearly shipped broken.

| # | Step | Say | Expect |
|---|---|---|---|
| FB1 | Talk to a companion | Let's talk about how you fight. | A second screen, *"How should they handle a fight?"*, offering **Only fight back**, **Fight as you see fit** and **Never mind** |
| FB2 | **The row that proves the release.** Set *Only fight back*, then attack something yourself and leave them out of it | Only fight back. | They **do not join in**. Confirmed in play: *"fang didn't participate in the wolves i was fighting"* |
| FB3 | With that set, let something attack **them** | - | They fight back, and go for whoever struck them. Confirmed in play: *"but fought back when attacked by another"*. Blanking `Valid Targets` alone would not do this -- pacification stops a companion seeing any target and only `Target shooter if hit` gets round it, so a melee attacker would be ignored entirely |
| FB4 | **The defect FB3 hid.** After they have fought back, wait, then attack something else yourself and leave them out of it | - | They stand down again and stay out of it. The first cut took their filter back and **never gave it up** -- the save showed `Valid Targets=Enemy` with the stance still reading 2, so the menu promised *"Do not start anything"* and after one blow they started things for the rest of the game. They now stand down 8 seconds after the last blow |
| FB5 | Set *Only fight back*, then change your mind mid-fight | Fight as you see fit. | They resume picking their own targets at once. The stand-down re-checks the stance before firing, so a late timer cannot un-do an order you have just given |
| FB6 | Set a stance on one companion while travelling with two | - | Only that one changes. The stance is held **on the companion**, one variable per instance, not fifteen player-scoped flags |
| FB7 | Set *Only fight back*, save, reload | - | It survives. Read it from the save as `Game Scripting Variables/Fixt Companion Stance=2` |
| FB8 | **Regression.** Release a companion, and ask one how they are holding up | Release Companion | 0.84.0's replies are untouched: the report still prints four lines and releasing still prints *"A companion has left your party"* |
| FB9 | **Negative.** Check the attributes window | - | `Fixt Companion Stance` does not appear. `Display In Attributes Window=0`, cloned from `Fixt Companion Fang` |
| FB10 | Recruit each of the fourteen companions in turn and set a stance | - | All fourteen obey. Six of them have cans that are **not** named after them -- Bishop Diego is `Diego`, Goblin Girl is `Mongol Vendor Village`, Darsh is `Inquisitor Darsch`, the Golem is `Wargolem Deactivated`, Grace is `Grace OMalley`, Cortes is `Cortez` -- and matching on scripting names alone missed every one |
| FB11 | **Negative, the shared cans.** Fight a Mongol vendor-village goblin or a deactivated war golem that is **not** your companion | - | They behave exactly as before. Two companion cans are shared with non-companions, and the hook does nothing unless `Fixt Companion Stance` is 2, which a non-companion never has |
| FB12 | **Negative, the one that could break the game.** Fight Cervantes or Cortes as enemies, and watch for whatever their own damaged action does | - | It still fires. Four of the fifteen cans already had something in that slot and were **wrapped**, not overwritten -- their `CRandomAction` and `CMultipleActionsAction` survive beside the new call |
| FB13 | **The documented limit.** On a save where a companion was recruited **before** installing, set *Only fight back* and let something attack them | Only fight back. | They hold their fire as told but **do not answer the attacker**. The hook lives in their can and a can edit reaches only creatures spawned after install. Release and re-recruit them, or set *fight as you see fit* |
| FB14 | FB13, then release and re-recruit them and repeat | - | `FB3` now passes for them |
| FB15 | **The filter repair.** In Clan of the Hand A, Cave 3, the Slave Pits, Hamlet Exterior, Clan of the Skull B, Hamlet Burned, the Troll Pit, Inquisition Chambers2 or the Port District, stand a companion nearer an enemy than yourself | - | That enemy can now attack the companion. **35 pickers** that allowed `Player` alone were widened to `Player,Player Friend`, which is what 547 other pickers in the game already allow |
| FB16 | **Negative, the bosses.** Fight the Snakebreed Boss, the Assassin Master in the Slave Pits or the Burial Chamber, the Bird Man King, the Juanita shakedown Thug Boss or Aka Manah | - | They still focus **you**. Nine boss pickers were left `Player`-only deliberately. Also unchanged: the chickens, the tortured prisoners, the Surrey merchant, the cloned guards, Joan of Arc, the Knight of Saladin, and the **Lost Knight**, who is a recruitable companion |

### Measured, built, and cut

Two of the three axes Fallout offered cannot be built here, and one was built game-wide and removed.

**Distance cannot be built.** `Minimum Attack Distance` is real -- 100 on 1,046 sites, 350 and 400 on
68, and the value *"Do not move while attacking"* on 347 -- but every companion's weapon has
**range 35**. Telling a melee companion to keep its distance makes it stand off and never swing.
Position orders already exist in the game as a hotkey and an icon, so nothing is lost.

**Weapon preference cannot be built.** Every companion has exactly one attack: range 35, melee,
damage from a `CRandom`, no skill attached, `Weapon Mode=Primary Weapon` with no secondary
populated, and no skill preset above zero on any of the twelve whose cans resolve. There is nothing
to prefer.

**A "charge into battle" stance was built game-wide and cut.** It installed a three-line hook on
**410 enemy cans** feeding a per-enemy threat counter, and every mechanism in it was proven by probe
first: enemies hold per-instance derived attributes, `$Instigator` is the attacker and `$Trigger`
the struck creature inside a damage hook, both survive into a canned object called from that hook,
`CSetTargetAction` retargets a live creature and overrides `Valid Targets`, and companion damage
still satisfies `CWasDamagedByPlayerAction` so no experience or loot is lost.

It worked, and it was imperceptible. **`Time Until Next Search For Target` is a live countdown, not
configuration** -- 0 in all 573 shipped sites, which is only the authoring default, but 0.2, 0.1 and
0.0666 in a save. Enemies re-pick the nearest target five to ten times a second, so a scripted
retarget survives a fraction of one. The companion's share of incoming attacks went from about
nothing to **10 of 35**, which is real, but it arrives as an alternation rather than a redirection
and reads in play as being hit slightly less often.

`Only fight back` survives the same arithmetic because it never touches an enemy: it changes the
companion's own filter, which is configuration rather than a decision re-made every tick.

The cut removed 241 vanilla cans the mod had promoted into itself, and with them the coverage gaps
it had introduced -- 613 hostile AI blocks placed inline in maps, 265 runtime
`CSetDamagedScriptActionAction` sites that replace the hook slot, two act bosses held in Character
Templates, and twenty Sewer Thief cans that are hostile without carrying `Category=Enemy`.

## 0.84.0 - how your companions are doing

Two halves that share one installer, and they are not worth the same.

**The status report is the feature.** Max hit points, best weapon and fighting skill are numbers
the game shows nowhere else, for a companion the player cannot otherwise inspect.

**The hover text works and adds little.** `HV3` proved `CSetCharacterDisplayNameAction` is
repeatable, which no vanilla use demonstrates -- but the display name is only visible with Quick
Status enabled, and Quick Status already draws a health bar, so the band label sits beside the
information it duplicates. Kept because it is built, self-syncing and free; not the reason to
install the release.

The watcher arms on the **first companion conversation**, so it reaches a save where companions
joined long ago. Deliberately not gated on `Fixt Companion <name>` the way the growth installer is,
because that flag is written by the Fixt Companion Joined cans and is 0 forever on a save that
predates them.

| # | Step | Say | Expect |
|---|---|---|---|
| HV1 | Click a companion to open the order menu | How are you holding up? | The conversation closes and the combat log carries **one line from each group**: how hurt, `Health at full strength: N.`, `Armor class: N.`, a best-weapon line, `Fighting skill: N.` Five lines, no duplicates within a group. **Updated 0.99.21:** the ranges became exact numbers and armor was added (CX1); `Experience: level N` was cut long before |
| HV2 | HV1 at full health | - | `Not a scratch on me.` and nothing else from the health group |
| HV3 | **PASSED.** Open the order menu to sync the label, then heal the companion past 75% and open it again | - | `Fang (Injured)` and then plain `Fang`. Confirmed in play: *"the injured status was there and then got removed after healing"*. **`CSetCharacterDisplayNameAction` is repeatable** -- it fired twice on one entity in both directions, which no vanilla use does; all six rename the player once inside a conversation |
| HV4 | Drive the same companion below 40%, then below 15% | - | `(Badly Injured)` then `(Near Death)`. Healing back up walks the same three states in reverse |
| HV5 | On a save where companions joined **before** this release, open the order menu once | - | The watcher arms from that conversation. No re-recruiting, no new game |
| HV6 | Hover **Fernand** while he is hurt | - | `Fernand Desoto (Injured)`. His scripting name is `Distressed Sailor` and only the display name changes, so the label must read the name his dialogue uses. If his hover read something else before, this release changes it |
| HV7 | **Negative, the one that could break the game.** After a companion has been renamed, level up and watch for the growth balloon | - | It still appears over them. The balloon anchors on `Name of Position=Fang` and every quest lookup uses `Name To Check For=Fang`; only the *display* name is rewritten, so nothing that resolves a companion by name may break |
| HV8 | **Regression.** Release a companion | Release Companion | They leave and `A companion has left your party` prints, exactly as before. The reply gained one canned action and lost nothing |
| HV9 | Open the menu on one companion, then immediately on a second | How are you holding up? | The second report describes the **second** companion. `Character to get attributes from=$Trigger` must resolve to whoever you clicked |
| HV10 | Report a companion's level against your own | - | Plausible, and not stuck at `level 1` for someone who has travelled with you for ten. `CVariableCharacterLevel` has never been read off a non-player character in this project |
| HV11 | Hover **Cervantes before recruiting him** while he is hurt | - | He may show a band. Not a defect: the fifteen names are companion scripting names and the watcher arms on any of them present in the map |
| HV12 | Open the menu twice on the same companion and release and re-recruit between | - | One watcher, not two. The per-companion `Fixt Companion Health Watch <name>` guard blocks the second install |
| HV13 | **The hole HV3 first fell into.** Arm the watcher while the companion is *already* below 75%, then hover without healing them | - | The label is correct **immediately**, from the ungated current-band sync. Without that sync nothing appears: `CAIHealthPercentThresholdTrigger` is edge-triggered, so a watcher armed on a wounded companion records their percent as its baseline and fires nothing until they heal past a threshold and come back down. Fang sat at `Previous Health Percent=57.0512` with `Is Valid=1`, a correct six-threshold watcher, and no band at all |
| HV14 | Open the order menu twice at different health levels | - | The label resyncs each time. The sync is deliberately **ungated** so a missed crossing cannot leave a stale label forever |
| HV15 | **The shipped defect this playtest found.** Recruit a companion and **never open the order menu**. Level up | - | The growth balloon still appears. Before this release both installers were invoked from *one* place -- a reply in `Generic Companion Dialog` -- so a player who never clicked a companion got **no growth for the whole game**. A save with Fang in the party for several levels had `Fixt Companion Growth Watch`, `CXRPGAITriggerWhenLevelUp`, `Fixt Companion Health Watch` and `CAIHealthPercentThresholdTrigger` all at zero |
| HV16 | HV15 on each of the fourteen companions | - | All fourteen `Fixt Companion Joined/<name>.can` files now call both installers, outside their own `Fixt Companion <name> == 0` test so a re-recruit arms too. Both installers are internally guarded, so arming twice is a no-op |
| HV17 | **Regression on the growth watcher's target.** Level up with a companion present | - | The companion gains the modifiers. The growth installer's `CAddAIAction` now targets `Player1` instead of `$Instigator`, because `$Instigator` is only the player when the can is called from a dialogue reply -- pinning it is what lets the Joined cans call it at all. `CXRPGAITriggerWhenLevelUp` must sit on the **player** |
| HV18 | Check the attributes window | - | None of the fifteen `Fixt Companion Health Watch <name>` variables appear. They carry `Display In Attributes Window=0`, cloned from `Fixt Companion Fang` |

## 0.83.5 - William will not speak to you

Dialogue and a scripting variable, so the **Crossroads branch works on any save** -- but the
variable is only written from this release onward, so a character who crossed him *before*
installing has no record of it and will still get the cheerful greeting. A fresh crossing sets it.
`SW1` and `SW8` are 0.60.0's rows this sits on.

| # | Step | Say | Expect |
|---|---|---|---|
| WR1 | **The reported row.** Recover the muse, then cross him -- extort Shylocke (`270 threat`) or tell him *"Sounds like you deserve your fate"* (`400 shylocke continued`). Then go to the Crossroads | - | He is standing on the road as before, and the **first and every** approach gives *"Thou art a villain to impugn me thus. So I bid you farewell, and pray you pester a soul more deserving of your slander!"* -- `800 shakespeare hates you`, which is recorded. No arrival scene, no play named after you |
| WR2 | **Regression, the whole point of the release.** Recover the muse and **do not** cross him | - | Unchanged from 0.60.0: arrival on the first approach, the Richard II pitch and the stay-or-go choice on the second, *"return later"* on every one after |
| WR3 | Having crossed him, take the hostile line and then try to talk again | - | The same line again. It is reply-less, so the conversation ends on it each time |
| WR4 | **Negative.** Having crossed him, check that no reply appears offering *"But I have recovered your muse Sytheria"* | - | **It must not.** That reply belongs to `4 Shakespeare Hates you` and leads to `200 saved muse`, which would flip him to grateful, re-complete the quest and pay experience from a `Muse Quest XP` marker that exists in Shakespeares Home and **not** in the Crossroads. `800` was chosen over `4` for exactly this |
| WR5 | Cross him by **each** of the two routes, on separate characters | - | Both suppress the arrival. Four separate moments raise the old `shakespeare hates you` checker across two maps and two replies, and all four now also set the variable, because no single one of them is on every route |
| WR6 | Having crossed him, choose *"This place is too dangerous for you. Return to Barcelona."* | - | **Not offered** -- that reply lives on `1000 in wilderness 2`, which a hostile player never reaches. He stays on the road, refusing you, which is the intended end state |

## 0.83.4 - what a cast is worth

Two fields on `Wand Charge.InventoryItem`. Resource-level, so the **price** reaches any save
immediately, but the **stack size** is stamped when an instance is created -- charges already in
your pack or already on a merchant's shelf keep the old count of five. 0.74.0's `WC` rows are the
wand cases this sits on top of.

| # | Step | Say | Expect |
|---|---|---|---|
| WV1 | Buy a Wand Charge from Weng Choi or the Herbalist | - | **50 gold each**, not 10. At 10 a charge undercut every comparable potion; a Wand of Revelation cast did an 80-gold potion's job for 10 |
| WV2 | Find a fresh stack, in a shop or as loot | - | **Two** charges, not five. Vanilla's own pattern: Arrow and Bolt stack 50 at 1 gold, Gem is 1 at 25, so a 50-gold item belongs near the Gem end |
| WV3 | Buy or loot several stacks | - | They **merge without limit**, as before. `Maximum Count` is still 999 and that is deliberate -- accumulation is fine, and merging is what makes charges work as ammunition at all |
| WV4 | Cast from a wand, then check the pack | - | One charge gone per cast, and the wand refuses when the pack is empty. Unchanged from 0.74.0; the removal lives in the `Fake Wand Spells` skill payload, not on the wand addition |
| WV5 | **The open question.** Enter Weng Choi's shop, leave, wait past his 900-second restock, and return -- repeatedly. Watch the Wand Charge **and the arrow** stacks on his shelf | - | **If his stacks grow each restock, the reported pile of 20 was merchant-side merging, not our stack size** -- and arrows would grow too, since they stack the same way at `Current Count=50`. If neither grows, the 20 came from somewhere else and this row is how we find out |

## 0.83.3 - the Irish drink was a tap

Dialogue, so **any save works**. `AB5`-`AB7` are the 0.9.1 rows this repairs; they have never been
run, which is why nobody caught it.

| # | Step | Say | Expect |
|---|---|---|---|
| ID1 | **The reported row.** Port District tavern, Brendan. Take the drink, then re-open the conversation and take *"That accent is odd - where are you from?"* | *"I'll take that drink now, if you're still buying."* | **The reply is not there.** That was the tap: six of the seven replies reaching `200 drink` checked the `took irish drink` flag and this one did not |
| ID2 | From the same greeting, work through **every** way back to the drink: *"Who are you?"* (`200 name`), *"Why did you say you will fight the English?"* (`200 english`), the singer's return nodes, and `1500 other questions for irish` | - | None of them offers it either. Seven paths, seven gates |
| ID3 | **Before** taking the drink, check the same seven paths | - | Each one **does** offer it. The gate is "not yet taken", so a first-time player loses nothing |
| ID4 | **Luck 3 or less.** Take the drink, get Sullivan's Clover, then try to reach it again by any route | - | **One clover only.** `200 low luck` and its `lass` twin are reached from `200 drink` and nothing else, so this loop closed with the drink -- it was farmable the same way |
| ID5 | Regression: the drinking song and the insult route | *"You're Irish? I don't drink with Irish."* | Unchanged. Only one reply gained a requirement; the song relay, the insult node and the goodbye are untouched |
| ID6 | **Gate 0, negative-tested**, which this doc requires of every validator | `git stash` the Bar Patrons fix, run `python tools/validate.py`, restore it | A0.19 reports exactly one problem and names the door: *"'200 drink' hands out \"Serpent's Bile\" ... Ungated door(s): '200 irish'"*. With the fix in place, 906 files and all checks pass. Four other trees have the same *shape* and A0.19 is silent on all four, which is the point of walking reachability instead of counting incoming replies |

## 0.83.2 - the Queen's second stinger

One line in `Wasp Queen.can`. Needs a save that has **not** yet loaded
`2 Montserrat/4 Animal Cave`, since a creature's death script is baked into the entity at spawn.
The rows that already cover her are **PM24** (0.11.0, which named two and was signed off while she
dropped one) and **WS9** (0.83.1). These two are the floor arithmetic her second stinger changes.

| # | Step | Say | Expect |
|---|---|---|---|
| QS1 | Kill the Wasp Queen on a fresh `4 Animal Cave`, with your own damage on her | - | **Two** Wasp Stingers, as one stack of 2 -- the item merges. One is the defect this release fixes; zero means you never damaged her, since the drop is gated on `CWasDamagedByPlayerAction` |
| QS2 | **The floor that matters.** A character **above mojo 5** who clears every wasp in the game and the Queen, then counts | - | At least five. Before this the worst legal roll gave that player **four**, because the upper bands trade whole-tainted groups for mixed ones with no floor. It is now exactly five, so **do not** let a companion take any of the kills |

## 0.83.1 - five stingers, from a source that has them

Reported from play: Quinn asks for five Wasp Stingers and clearing the main Scar Ravine area
repeatedly yields none, while the caves give about three from ten kills. Map-level, so **it needs
a save that has never entered Scar Ravine or River** -- a map records its contents the first time
it is entered. 0.4.0, which built the quest, has no cases of its own; WS5 onward are its first.

The thing to understand before testing: **there is no drop rate.** The stinger sits in the wasp
can's `Destroyed Effect Action` with no `CRandomAction` and no `CIfExpression` in the block, gated
only on `CWasDamagedByPlayerAction`. Tainted and Cursed wasps drop one **every time**; plain
`Wasp`, `Wasp Tough` and `Wasp Super` contain no reference to the item at all. So the fix changes
which variant spawns, not a chance.

| # | Step | Say | Expect |
|---|---|---|---|
| WS1 | **The reported row.** A character at mojo 5 or below, on a Scar Ravine that has never been entered. Clear the main area, counting wasps killed and stingers taken | - | Roughly **one stinger per three wasps**. Five stingers should cost about fifteen kills, where before the fix the band was 9% and cost about fifty-five |
| WS2 | The same character in **Ravine Cave West** | - | **Unchanged** at about a third. The caves were already correct and must not have moved |
| WS3 | **River**, a map never entered, at mojo 5 or below | - | Wasps there can now drop at all. That band was **0%** -- a pack that could never produce a stinger |
| WS4 | **Regression.** A character above mojo 5 in Scar Ravine | - | Unchanged. Only the `Max Party Mojo=5` band was touched; the 10, 50 and 65 bands keep their exact weights |
| WS5 | Kill a wasp that a **companion or a summon** finishes without you ever damaging it | - | **No stinger**, and that is correct, not a bug: the drop is gated on `CWasDamagedByPlayerAction`. Worth knowing before reporting a bad rate |
| WS6 | Hand Quinn five stingers | *"I have five wasp stingers for you."* | He accepts and the quest advances. Four is refused -- the tree checks the item five times and removes it five times |
| WS7 | **The sibling, for comparison.** Bring Quinn three wolf pelts | *"I brought you three wolf pelts, as you asked."* | Accepted. All ten wolf cans drop a pelt, so three pelts is three kills; this row exists to keep the two quests' difficulty in view of each other |
| WS8 | **Negative.** The **Wolf Trapper** perk, with wasps | - | **No effect on stingers whatsoever.** It is wolf-specific -- its own checker attribute and its own `Wolf Pelt Perk Quality` item -- and never touched wasps in vanilla or in Fixt |
| WS9 | The Wasp Queen in `2 Montserrat/4 Animal Cave` | - | **Two** stingers, which 0.11.0 designed and 0.83.2 finally implemented -- she dropped one for thirty-two releases. Needs a save that has not yet loaded that cave, since a creature's death script is baked in when it spawns |

## 0.83.0 - a slot of their own

Resource-level, so **any save works** for the slot itself and for the set bonus. Two caveats that
are the point of TK4: a cloak already sitting in a save keeps the old Body slot, because a save
bakes `Slot Used In` per item instance, and the three new enchantments only appear on cloaks
generated after installing.

| # | Step | Say | Expect |
|---|---|---|---|
| TK1 | Any character, a cloak and any body armour in the pack | Equip the armour, then the cloak | **Both worn at once.** The cloak occupies its own slot; the armour is not displaced. Expect no paper-doll square for it -- equip from the item list, where the equipped background marks it |
| TK2 | TK1, holding a second cloak | Equip the second cloak | It **replaces** the first. Two cloaks must never both be worn |
| TK3 | TK1, holding a second armour | Equip the second armour | It **replaces** the first and leaves the cloak alone. **Nothing turns red and nothing becomes unclickable** -- if an item cannot be taken off, the build has regressed to the requirement guard that trapped armour on |
| TK4 | A save made before 0.83.0 | Buy or loot a cloak, equip it over armour | The new cloak goes in its own slot. A cloak that was **already** in that save keeps the Body slot and still displaces armour; that is expected, not a defect |
| TK5 | Belt of the Thief, then Cloak of the Thief | Equip belt first, then cloak | Stealth **+8**, Evasion **+8**, Find Traps = the belt's own figure **plus 15** |
| TK6 | The same two items | Equip **cloak first**, then belt | Identical to TK5. This is the order that fails if the conditional is read only at equip rather than live |
| TK7 | TK5 or TK6 | Remove either piece | The cloak drops back to **+4 Stealth, +4 Evasion, +0 Find Traps**; the belt keeps its own bonus |
| TK8 | TK5 | Equip and unequip each piece **six times**, reading all three skills each time | Every figure returns to exactly its previous value. **Any upward creep in any of the three is the leak** -- 0.83.0's first build added 15 Find Traps and subtracted 0 on every cycle, and a row that only checked "the bonus applies" would have passed it |
| TK9 | TK5, reading Armor Class | - | AC reads **+3** over bare with the set, not +2. Evasion 23 moves `trunc(1 + 0.2*(Evasion-5))` from 3 to 4. This is correct and must not be "fixed" |
| TK10 | A character below mojo 7, looting magic misc items | - | Cloaks appear, and the only enchantments on them are Cold, Fire or Poison Resistance. Before this release cloaks could not drop in that band at all |
| TK11 | Any resistance cloak | Read its tooltip, then the character window | The tooltip states a figure between 5 and 15 and the window shows that resistance by that amount. **A zero or a mismatch means the addition is still reading the belt's amount** through its cloned self-reference |
| TK12 | Abandoned Cave, after Bernat packs up and leaves | - | **His campfire is out.** The bales and crate go with it. Before this it burned on in an empty camp |
| TK13 | Montaillou, Hamlet Exterior, the Pain and Nanghaithya exchange | Try to walk away while it plays | **You cannot.** The scene holds the controls for its thirteen seconds and the demons are held with you |

## 0.82.0 - what Sahar costs you

Dialogue, so any save works -- but the Pau lever only records a meeting that happens after this is
installed.

| # | Step | Say | Expect |
|---|---|---|---|
| PQ1 | **The reported row.** Take her ring, then walk east | - | The wooden posts are open. Before this only killing her opened them, because the only thing that opens them is Brother Montgomerie's tree and he never appears on this route |
| PQ2 | **She says no.** Ask her to send you north | - | A refusal, not the ring. *"No. I have no wagons left, no sisters to spare..."* |
| PQ3 | **A talker.** Speech 50 or better | - | *"You need a courier more than you need a corpse"*, then she asks why you would arrive. `IN 7+` or `CH 7+` answer it best |
| PQ4 | **Her own orders.** Outwit 9 | - | She makes you name who gave them. `Outwit 10` names him |
| PQ5 | **The payoff.** Reach `56 she is satisfied` by either route | - | She names the pass above Montaillou, and an old man east of here. New information; the route never gave you any |
| PQ6 | **The monk.** Speak to Brother Pau in the cells, then reach her | - | A fifth opening, gated on having met him rather than on a stat |
| PQ7 | **Lose it on purpose**, once from each of the five nodes | - | She ends the parley and the fight starts. **One strike** -- there is no second attempt |
| PQ8 | **The keypress.** Press Escape at her refusal | - | The conversation closes and **nothing attacks you**. She can be hailed again. 0.79.9 shipped the opposite of this |
| PQ9 | **No levers at all.** Speech under 50, Outwit under 9, Barter under 50, never met Pau | - | Two unmarked replies, the explicit fight, and the way out. Say if this reads as a dead end rather than a choice |
| PQ10 | **The tell.** Look at the icons on her replies | - | The safe and the fatal reply look identical. If one is marked and the other is not at any node, that is the bug this release fixed coming back |
| PQ11 | **Regression.** Her opening line | - | Ends *"...while you were lying in my cellar."* She should never sound like she is helping you decide |
| PQ12 | **The pop.** Walk into the sanctum from the Grove, and again from the prison stair | - | She is already standing on the step. Before this she was created by a trigger 230 units away and appeared in front of you |
| PQ13 | **She holds her ground.** Watch her before speaking, and again after | - | She stays on the reliquary step and turns to watch. She used to wander up to 110 units, which also contradicted her own lines |

## 0.81.0 - Sahar in red

| # | Step | Say | Expect |
|---|---|---|---|
| RD1 | **The row that proves the release.** Meet Sahar | - | She is red. SB1 in 0.80.0 and SB1b in 0.80.2 both failed this; the texture is now repainted rather than remapped |
| RD2 | **Regression.** Any other snakebreed -- boss, summoner, viper, the garrison | - | Still green. Only her forked mesh was repainted; the six cans on the donor model are untouched |
| RD3 | **Regression.** Watch her idle, walk, attack, cast and die | - | All play normally. Her descriptor still points its eight animation paths at `Snakewoman tough/`, and only the texture bytes changed |
| RD4 | **Regression.** Her shading in motion | - | Folds, scale edges and shadows look as they always did. Only hue and saturation moved; lightness was untouched, worst drift 0.0000 over 1,771 samples |
| RD5 | Watch for a missing or black texture on her at any camera distance | - | None. If one appears, the MIP chain is the suspect: the shipped texture has one level and so does the replacement |

## 0.80.2 - the garrison holds, and she stands still to say so

All of these need a character who has not yet entered the abbey's second floor.

| # | Step | Say | Expect |
|---|---|---|---|
| GH1 | **The reported row.** Accept Sahar's ring | - | The garrison stops being hostile and **stays where it is**. Before this it was deleted on the spot the instant you agreed |
| GH2 | Walk among them afterwards | - | They ignore you. They are still armed, still in the abbey, and still holding it |
| GH3 | **Regression.** Attack one of them after the stand-down | - | `truce broken` still fires: they turn on you, 100 Karma, once only |
| GH4 | The Grove and Level 1 after taking the ring | - | Same. The stand-down reaches them through `COtherMapAction`; only the walk-out was removed |
| ST1 | **She stands still.** Talk to Sahar and watch her feet | - | She stops for the conversation and resumes afterwards. Before this she wandered off mid-sentence |
| ST2 | **Regression.** Fight her | - | Unchanged. The canned AI only handles the talk message; her patrol, pursue and attack AI are untouched |
| SB1b | **Her colour, corrected.** Meet Sahar | - | **She is still green.** 0.80.0 said she would be rose; that was wrong, and the hue remapper is now known not to reach monster textures. Nothing to report here until the texture repaint lands |

## 0.80.1 - the summit picked the wrong cutscene

**SA1 is the reported case.** It needs a character who has finished the Knights of Saladin
initiation, belongs to another faction, and has not yet been to the Cathedral summit.

| # | Step | Say | Expect |
|---|---|---|---|
| SA1 | **The reported row.** As an Inquisition character who completed the Saladin initiation, ask Amir what troubles the order and accept "Of course, I will accompany you" | - | The **Saladin** summit plays: Javier welcomes Amir, Amir answers, and it runs to "Leave for Montserrat". Before this it stalled on Javier's welcome |
| SA2 | The same as a Templar | - | The Saladin summit, not the Templar one |
| SA3 | The same as a Wielder | - | The Saladin summit, not the Wielder one |
| SA4 | **Regression.** Reach the summit by the Inquisition route, with the Inquisitors | - | The Inquisition summit, unchanged. Its forcing object is set by `Inquisition Foyer1` and is still tested before the faction fallbacks |
| SA5 | **Regression.** Reach it by the Templar route, through Lord Javier | - | The Templar summit, unchanged |
| SA6 | **Regression.** Reach it as a Wielder or Dark Wielder from Calle Perdida | - | Unchanged |
| SA7 | **Regression.** Complete the Saladin summit, then return to the Cathedral later | - | Nothing re-fires. `End Saladin NIS Relay` switches the forcing object off, which the three shipped routes do not do for theirs |

## 0.80.0 - the captain in red, and what Machiavelli makes of her

**RL3 is the row that matters most** -- it is the one unverified mechanism that does not fail safe.
SB1 through SB3 need a character who has not reached Montserrat; MA1 through MA5 need Montaillou.

| # | Step | Say | Expect |
|---|---|---|---|
| RL1 | **The rally.** Fight Sahar and her garrison | - | They hit harder than the same snakebreed elsewhere: +15 AC and +25 to each offensive damage percent |
| RL2 | Break the truce after taking the ring, and fight | - | The same rally applies -- it hangs off `truce broken` as well as `sahar fights` |
| RL3 | **Kill Sahar with her garrison still standing, and keep fighting** | - | They get **measurably weaker**. If they do not, `CRemoveCharacterModifierFromCharacterAction` did not fire -- it has one shipped use in the whole game, in a test map -- and the rally must be cut. **Say so before anything else** |
| RL4 | **Regression.** Snakebreed anywhere outside her sanctum | - | Unchanged. The rally names only the four `sahar fights` enumerates, in her map |
| SB1 | ~~**Her colour.** Meet Sahar on a fresh character~~ | - | **This row failed, and the answer is settled: she is green.** The flag does not reach a monster's texture. Her forked model is live -- proven by a render-scale probe -- so the fault was the remapper, not the fork. Superseded by SB1b in 0.80.2 |
| SB2 | **Regression.** Any other snakebreed boss or summoner | - | Still green. Six cans share the donor model and it still reads `Hue Remap Textures=0` |
| SB3 | **Regression.** Her animations -- idle, walk, attack, spellcast, death | - | All play. Her descriptor still points its eight animation paths at `Snakewoman tough/`, so a missing one means the fork broke |
| SC3b | **The 0.79.9 repair.** Open her conversation, close it with Escape, walk up and click her | - | It reopens. 0.79.9 claimed this and shipped it into her *death* script, so it has never worked |
| MA1 | **The betrayal.** Take her ring, then kill her, then reach Machiavelli in Montaillou | - | `233` or `303`, depending on whether you saved him in Barcelona. He approves -- the keeping-faith line from chapter 18 |
| MA2 | On the ambush path, after the betrayal | - | The ambush is called off. He fires `machiavelli leaves` |
| MA3 | **The blunt kill.** Kill her without ever taking the ring, then reach him | - | `234` or `304`: *"Those who rely simply on the lion do not understand what they are about."* On the ambush path **the assassins still come** |
| MA4 | **Regression.** Take the ring, leave her alive, then reach him | - | The existing `232` / `301`, unchanged |
| MA5 | **Regression.** Never go to the sanctum, then reach him | - | The existing default, unchanged. Before this release the blunt kill was indistinguishable from this |
| MA6 | Check the journal after killing her | - | **No new entry.** The outcome is carried by player-scoped scripting variables, not a quest, specifically so a murder does not get a journal line |

## 0.79.9 - the captain, and a staff on a narrow canvas

Three maps, one tree, one icon. **SC1 and SC3 need a character who has not yet reached Montserrat**;
SC5 and SC6 work on any save.

| # | Step | Say | Expect |
|---|---|---|---|
| SC1 | **The reported row.** Come up the prison stair into Level 1, cross to Level 2 and head east toward the sanctum | - | She stops you. Before this the tripwire covered 271 units of a 1,974-unit gap, so this approach missed it and she was never spawned -- an empty chamber |
| SC2 | **The warden.** Talk to him in the cell, close the conversation, and watch him | - | He stands still on his stool. No skating, and no drifting west into Brother Pau's cell door. Click him again and he talks |
| SC3 | **The keypress.** Open Sahar's conversation and close it with Escape, then walk up and click her | - | Her conversation reopens. Before this the close started the fight and nothing could reopen it |
| SC4 | **The ring.** Take the ring, leave, then come back and click her | - | `60 the ring is on your hand` -- *"Still here. The ring says what you are and the road says where."* Choosing `<Draw.>` there should cost **100 Karma**, because it fires `truce broken` |
| SC5 | **The icon.** Open the skills window and look at the staff group | - | Centred in its slot, not hard against the left edge |
| SC6 | **Regression.** Every other skill group icon | - | Unchanged. Only the staff's canvas was resized; its 541 drawn pixels are byte-identical |
| SC7 | The escort route, for the camera | - | Arriving before Sahar, the view is framed on the scene rather than leaving her a small shape 462 units away. **If the camera sticks after the conversation, say so** -- it is activate-only, like 108 of the game's 115 camera attractors, and a release is one line |
| SC8 | **Regression.** Refuse her outright with `<Draw.>` from her opening node | - | The fight starts as before, via `sahar fights`, with no Karma penalty -- that is refusing a parley, not breaking a truce |
| SC9 | **Regression.** Attack her after the ring without talking | - | `truce broken` still fires from her damaged script: she and anything standing turn on you, 100 Karma, once only |

## 0.79.8 - the garrison finally leaves

Four maps and one tree. **Every row but RT2 needs a character who has not yet reached Montserrat.**
RT1 is the row fourteen releases have been waiting for.

| # | Step | Say | Expect |
|---|---|---|---|
| RT1 | **The row the release is for.** Resolve Sahar either way -- her word or her death -- then watch the sanctum, and walk back out through Level 1 and the Grove | - | The garrison **walks off and is gone** on all three maps. Before this they were pacified and stayed exactly where they stood, which is what "the vast majority of them are not attackable" looks like from the inside |
| RT2 | The same on the truce route specifically, which is dialogue-driven | - | Her `<Take the ring.>` reply now names the four creatures that exist instead of nine template filenames. This one row works on a save already in the sanctum |
| RT3 | **The one thing here that was measured and not proven.** Watch the sanctum's own survivors in particular | - | They should reach `rout exit L2` and vanish. Its marker is the only one of the three with no spawn point near it, so **if they jam, say so** and the marker moves |
| RT4 | **The jailer.** Talk to him in the cell, close the conversation with "Nothing." or Escape, then click him again | - | He walks back to his stool and **can be hailed again**, with the Speech-40 and Charisma-7 replies still on him. Before this he was unclickable forever from the first dismissal |
| RT5 | **Then check Barcelona.** After doing RT4, go to the Tavern in the Port District | - | **One** Cortes, not two. Closing the jailer's conversation used to fire the Barcelona Cortes cloner |
| RT6 | **The burned scene.** Fight in the front door, go down the prison stair before ever being captured, look around, leave, then surrender to the sentry | - | The cell block is empty on the early visit, and the **real scene still plays** when you are delivered: locked door, jailer, Brother Pau, the 45/75/100 beats. Before this the early visit spent the one-shot and the delivery woke you in an unlocked, empty cell |
| RT7 | **The great door.** Escape the cell up the stair so Level 1 is first entered from below, then try the great door switch | - | It works and the exit polygon is there. Before this you were forced out through the sanctum |
| RT8 | **Regression.** Attack the warden and let him fight | - | He is hostile, auto-targetable, and swings. His `Valid Targets` and `Enemy` category are now restored explicitly |
| RT9 | **Regression, 0.79.7.** Kill Brother Pau | - | Karma drops by exactly 200. The array that holds that penalty had its count declared in the wrong place |
| RT10 | **Montgomerie, which this release did not change.** Kill Sahar and wait | - | He comes out, says he will not last, names Brother Michel, unlocks the Plains on the world map and dies. **If he does not appear, say so** -- the files say the only reachable branch reveals him, and if that is wrong it is unfound |

## 0.79.7 - what the cellar costs you

Two maps, no dialogue. **Both rows need a character who has not yet entered Level 2 or the
Undercroft.** Note your Karma before each, because the only way to read these is the character sheet.

| # | Step | Say | Expect |
|---|---|---|---|
| KM1 | Note your Karma, take Sahar's ring, then attack her | - | Karma drops by exactly **100**, once. She and anything still standing turn on you |
| KM2 | Keep hitting her after that | - | **No further Karma loss.** The relay is `Trigger Only Once=1`; if it drops again the penalty is farmable |
| KM3 | Note your Karma, get into the pen, then kill Brother Pau | - | Karma drops by exactly **200** |
| KM4 | **Regression.** Talk to Pau and leave him alive | - | No Karma change, and his drain line still works |
| KM5 | **Regression.** Attack a calmed snakebreed during the sentry's parley | - | The fight comes back, and **no** Karma change. You gave no word, and the same relay fires if you simply refuse him |
| KM6 | **Regression.** Refuse the sentry outright, or close his conversation | - | Hostile, no Karma change |
| KM7 | **Regression.** Kill Sahar the ordinary way, without taking the ring | - | No truce to break, so no Karma penalty from this release |

## 0.79.6 - a truce you could not break

Two maps, no dialogue. **Every row needs a character who has not yet entered the Grove or Level 2.**
TR1 is the question that prompted the release; TR4 is the one that would catch an over-broad guard.

| # | Step | Say | Expect |
|---|---|---|---|
| TR1 | **The reported row.** Let the sentry hail you, then force-attack a calmed snakebreed while the conversation is open | - | The whole garrison comes back at you and the three gate packs spawn, exactly as if you had attacked the sentry. Before this it took the hit, did not fight back, and nothing noticed |
| TR2 | Let him hail you with an assassin still alive nearby, and just talk | - | Nothing attacks you. The parley pacifier now covers `Assassin`, which the accept block always did and it did not |
| TR3 | **The truce.** Take Sahar's ring, then attack her | - | She fights back, and anything still standing in the sanctum turns on you. Before this she stood there and died in silence |
| TR4 | **Regression, and the row that matters.** Take the ring and leave without touching anyone | - | The abbey stays calm, the garrison is gone from all three maps and nothing turns hostile. **If the fight restarts on its own, the damaged script is firing when it should not** |
| TR5 | **Regression.** Attack the sentry rather than his men | - | Unchanged: `sentry draws`, gate packs, the whole garrison |
| TR6 | **Regression.** Kill Sahar instead of taking the ring | - | The death ending is untouched: all three maps empty and the route completes |
| TR7 | After breaking the truce, check whether you still have the ring | - | You do. Confiscating it would close Machiavelli's two replies and the Crypt assassin's scene, which is deliberately not what this release does |

## 0.79.5 - "Still here. Good. Sit."

One map. **Every row needs a character who has not yet entered the Undercroft.** WD1 is the reported
row; WD3 and WD4 are the ones that would catch an over-broad guard.

| # | Step | Say | Expect |
|---|---|---|---|
| WD1 | **The reported row.** Take the drain out of the cell, come up by the stairs, walk back to the warden and click him | - | He draws on you. The stair assassin draws, the reinforcements spawn and the floors above are alerted. Before this he said *"Still here. Good. Sit."* to your face |
| WD2 | Pick the lock, pass the Sneak roll, then come back and click him | - | The same. `Fixt slipped out` is the other quiet escape and is guarded identically |
| WD3 | **Regression, and the row that matters.** Click him while you are still in the cell | - | `3 still here`, unchanged, with all five replies including Speech 40 and Charisma 7. **If he draws on a prisoner who is still behind bars, the guard is inverted** |
| WD4 | **Regression.** Do nothing at all and let the three beats run | - | Glance at 45s, conversation at 75s, escort at 100s. None of them touched |
| WD5 | **Regression.** Force the pins, or get caught picking the lock | - | Hostile as before, by the same relay. Nothing should fire twice or spawn reinforcements twice |
| WD6 | Escape by the drain and go straight up the stairs without approaching him | - | The abbey is still calm. The guard fires on the click, not on the escape |

## 0.79.4 - the garrison was never listening

Three maps, no dialogue. **Every row needs a character who has never entered the Grove, Level 1 or
Level 2**, because the engine bakes a map's entity list into the save on first entry. GR1 is the row
the report came from; GR3 is the one that matters most, because it is the stage players have been
reporting as broken since the route was built.

| # | Step | Say | Expect |
|---|---|---|---|
| GR1 | **The reported row.** Fight to the gates, then let the sentry hail you and hold the conversation open | - | Nothing attacks you while you talk. Before this, any Viper, Crusher or Summoner still alive kept swinging, because the pacifier named six creatures that do not exist and one that does |
| GR2 | Accept the invitation and watch the gate yard as you are taken | - | The whole garrison is standing down, not just the plain snakebreed |
| GR3 | **The row that matters most.** Take Sahar's ring, then walk back out through Level 1 and the Grove | - | **Every** survivor has gone, on all three maps. Previously the plain family walked off and every Viper, Crusher and Summoner stayed where it was, which is what "the vast majority of them are not attackable" describes from the other side |
| GR4 | **Regression.** Refuse the sentry, or attack him | - | The whole garrison comes back at you, including the Vipers and Crushers, and the three gate packs spawn. `sentry draws` had the same half-matching list |
| GR5 | **Regression.** Kill Sahar instead of taking the ring | - | The death ending still empties all three maps. It uses the same lists, so it was also half-broken and should now be complete |
| GR6 | **Regression.** The wounded assassin, and Brother Montgomerie | - | Unchanged. Neither is in any of these lists and neither was touched |
| GR7 | Check that nothing in the abbey is pacified that should not be | - | The lists gained no new targets. Only the names that matched nothing were corrected, so the undead, the vodyanoi and the wolves in the Grove are exactly as before |

## 0.79.3 - the warden in the wall

One map and one dialogue tree. **PN1 and PN4 are the rows the release is for.** The warden half
needs a save that has **never entered the Undercroft**, because the engine bakes a map's entity list
into the save on first entry; the drain half works on any save, including one already in the cell.

| # | Step | Say | Expect |
|---|---|---|---|
| PN1 | **The row the release is for.** Get delivered to the pen on a character who has never been in it, and look at the warden | - | He is sitting on his stool across the room, in the open. Before this he stood inside the wall beside the cell door |
| PN2 | Click him from inside the cell | - | His conversation opens, `1 bars` or `3 still here`. His reach is now 320 against the 298 from the stool to the bars. **If nothing happens, say so** -- the fallback is a click-poly at the bars, which is what `cell pins` and `cell drain` already are |
| PN3 | **Regression.** Wait in the cell without touching anything | - | 45s a glance and a bark, 75s he opens the conversation himself, 100s he escorts you up. All three anchor on him by name, so none depends on where he stands |
| PN4 | **The second row the release is for.** Ask Brother Pau about the drain and take either closing reply | - | A **Secret Icon appears over the grate** in your cell. Before this you were told it existed and shown nothing |
| PN5 | Then click the grate | - | You go down the drain and come up at `Drain Out`, abbey calm. Unchanged, this is only about finding it |
| PN6 | **Regression.** Find the drain with Perception 7 instead, without asking Pau | - | The icon appears, the secret-found sound plays and you get the **25 experience points**. Being told by Pau should pay nothing |
| PN7 | **Regression.** The other four ways out of the pen | - | Speech 40 or Charisma 7 through the warden, Strength 8 on the pins, Lock Pick 40 then Sneak 30, and doing nothing. Only the two loud ones turn the abbey hostile |

## 0.79.2 - the sceptre nothing could fill

One item file, two requirement cans, one map relay and Relican's tree. **SB1 is the row that proves
the release and the one the report is about.** It needs a game that reaches DaVinci's secret chamber
*before* taking the Dark Wielder initiation, which is the ordinary way round for a player who is not
following a walkthrough.

| # | Step | Say | Expect |
|---|---|---|---|
| SB1 | **The row that proves the release.** Loot the shell from DaVinci's secret chamber *before* Relican names the Sceptre errand. Then take the initiation from him | - | The journal entry reads the lifeless-sceptre state, not "recover the fabled Sceptre". Talk to him again: *"I have the Sceptre, but it is a dead thing"* is offered -> `47 Fixt Relican Binds Shell`, the spirited sceptre arrives and the quest completes. Before this release no reply was offered at all and the initiation stopped here |
| SB2 | **Regression.** The normal order: take the errand, then loot the chamber | - | Exactly as 0.39.0 left it. The journal advances on pickup and the same bind reply is offered |
| SB3 | **Equip the shell** | - | It goes in the weapon slot and swings as a club, 1-3 crushing plus the one-handed ladder. Before this it could not be equipped at all, which is the second half of the report |
| SB4 | Character sheet, shell equipped | - | **No** skill bonuses and **no** Karma change. Both belong to the spirited sceptre only |
| SB5 | **Regression.** The Enchanter route: ally him, take the ring, then offer him the shell | - | `75 Fixt Sceptre`. The shell is removed, the spirited sceptre arrives, and the journal advances to deliver it to Relican |
| SB6 | **Regression.** Equip the spirited sceptre | - | 2-8 crushing, +2 to each of the eight Thought and Tribal branches, and the Karma penalty, unchanged |
| SB7 | **A save that is already stuck** -- shell in the pack, Relican offering nothing. Install and load it | - | The bind reply appears. The shell itself stays inert in that save, because a save serializes the item's own plugin list; binding it replaces the item |
| SB8 | The workaround, for a stuck save on an older build | - | Drop the sceptre and pick it up again while the errand is active. The journal advances, which is what opens the bind reply |

## 0.79.1 - four trinkets that never scaled

Four addition files, no map and no dialogue, so **no new character is needed**. Reaches loot as it is generated.

**The common case is deliberately unchanged.** A plain Belt of Voodoo still gives exactly 1 point per Tribal branch, because today's value is the floor *and* the middle. The extra point only appears when the item carries another enchantment besides this one, which is what pushes its value toward the ceiling.

**VD3 is the row that proves the release. VD5 is the one that would catch a real break.**

| # | Step | Say | Expect |
|---|---|---|---|
| VD1 | Find a plain **Belt of Voodoo** and read the description | - | It names the figure instead of a hardcoded "1 point": "enhances all Tribal spell skills by N". Same for the necklace, the ring and the helm |
| VD2 | **Regression, and the common case.** Check that plain belt on the character sheet | - | Still exactly **+1** to each of the four Tribal branches. Nothing should have changed for a single-enchantment belt |
| VD3 | **The row that proves the release.** Find a Belt or Necklace of Voodoo that *also* carries another enchantment, so it is worth more | - | **1.5 to 2** per Tribal branch instead of a flat 1. Before this release no Voodoo piece ever gave more than 1, however rich the item |
| VD4 | A **Ring of Divine Attunement** on a richer ring, and a **Helm of the Sylvant** likewise | - | 2 to 3 per Divine branch, and 4 to 5 melee, instead of flat 2 and flat 4 |
| VD5 | **The row that would catch a real break.** Wear the Belt **and** the Necklace of Voodoo together | - | The set bonus still fires: **one extra skill point per level up**, counted once for the pair. `Number of Voodoo Items` was deliberately left a literal 1 on each piece; if it had been scaled, one belt would claim to be two items and the set would misfire |
| VD6 | **Regression.** `the Sylvant`'s Armor Class and Unarmed bonuses | - | Unchanged. Both are race-gated `CIfExpression` modifiers and only the two plain melee skills were scaled |
| VD7 | **Regression.** Armour of **"Magery"** (`Mana Stream`) | - | Untouched, and that is intentional: it adds +0.4 to a mana-rate attribute whose base is 0.0334, so it already multiplies regeneration about thirteenfold |
| VD8 | **Regression.** Everything from 0.79.0 | - | `of the Mage` still scales its skill half 1 to 5, and both it and `Deepest Winter` still top out at 9,000 |
| VD9 | **Regression.** `Feral Power`, `Wound Constriction` | - | Unchanged. Feral Power's value band is inert, so banding it would have been a no-op |
| VD10 | Check prices | - | No item should cost differently. Each addition's own `Value` field was left exactly as it was; only the band it is read against changed |

## 0.79.0 - the mage's armour, and two ceilings in a new slot

Two addition files, no map and no dialogue, so **no new character is needed**. Both are armour additions, so they reach armour as it is generated: look at fresh drops and fresh merchant stock, not something already worn.

**Finding a dear enough piece is the hard part.** Armour runs median 85 and 90th percentile 2,400 gold, so most of what drops sits at or near these additions' floor, where nothing has changed. The new numbers only show on armour above about 4,000 gold.

**AR2 is the row that proves the release.**

| # | Step | Say | Expect |
|---|---|---|---|
| AR1 | Find armour **of the Mage** and read its description | - | It now names the skill figure instead of promising "+1": "adds +N to each of the magical skill branches". If it still says "+1 skill point" as fixed text, the description edit did not take |
| AR2 | **The row that proves the release.** Compare a cheap piece of the Mage against a dear one, 6,000 gold or more, on the character sheet | - | The cheap one gives **+1** to each magical branch; the dear one gives **3 to 5**. Before this release both gave +1, however expensive the armour |
| AR3 | On that dear piece, check the four resistances too | - | Acid, Cold, Fire and Electrical all around **14 to 20%**, and reaching 20 at 9,000 rather than never. They always scaled; only their ceiling moved |
| AR4 | **Regression.** A **cheap** piece of the Mage | - | Identical to before: 5% resistances, +1 skill. The floor was deliberately left alone, checked at 3,000 price points |
| AR5 | Armour of **Deepest Winter**, 9,000 gold or more | - | The frost aura reaches its full **7** damage. Its band is unchanged at 2/4/7; only the value it is read against moved |
| AR6 | **Regression.** A cheap piece of Deepest Winter | - | Unchanged, 2 damage |
| AR7 | **Regression, and the thing most likely to be wrong.** Check the Mage's **twelve** branches, not just the one you use | - | Divine, Elemental and Tribal branches should all move together. Twelve modifiers share the one expression, so if any branch is still stuck at +1 the edit reached only some of them |
| AR8 | **Regression.** `Wound Constriction`, `Feral Power`, both `Voodoo` pieces, `Divine Attunement`, `the Sylvant` | - | All unchanged. Named in the same post and deliberately left; Feral Power in particular would have been a no-op because its value band is inert |
| AR9 | **Regression.** The three amulet auras from 0.75.2, Icy Fury, Acid Touch and Lava Burn | - | Unchanged at 2-7. Deepest Winter shares their plugin and was checked against them rather than raised past them |
| AR10 | **Regression.** Everything from 0.77 and 0.78 | - | Untouched. This release is armour only; no weapon addition is in it |

## 0.78.1 - the scale the game already had

Two addition files, no map and no dialogue, so **no new character is needed**. Reaches loot as it is generated.

This release **reverts** 0.78.0's numbers, so the thing to check is that the poisons are back to vanilla's rate while the three genuine fixes underneath them survive.

**If you tested 0.78.0 with the kit's test swords, those were pinned at its numbers.** Re-take them from the menu after this install; they now pin 0.78.1's.

| # | Step | Say | Expect |
|---|---|---|---|
| SC1 | A **dear** melee weapon of Snakebiting, 7,000 gold or more | - | Back to "an extra **6** points of damage every 5 seconds for 20 seconds", not 27 |
| SC2 | A dear weapon of **Venom** | - | Per-tick back in the **4 to 20** range, not 18-91. Chance still reads **50%** |
| SC3 | **The fix that must survive.** Check that dear Venom weapon's chance over about thirty swings | - | About **half** of landed hits show an `infected` line. Before 0.77.3 the game could only ever roll 43%, because the band was read against a weapon value nothing reaches |
| SC4 | **The other fix that must survive.** Confirm both reach their stated maximum on a 7,000 gold weapon | - | They do. Their value ceilings stay at 7,000; vanilla's 10,000 and 10,500 were reached by no melee weapon in any save |
| SC5 | Compare Snakebiting against a weapon of **Double Biting** on similar weapons | - | Snakebiting a little stronger: 1.20 a second against 0.90. Both are damage-over-time, which earlier notes got wrong about Double Biting |
| SC6 | Compare either against a **monster's** poison -- a wasp, a desert beast, a snakebreed's spit | - | The same order of magnitude. Monster poisons run 0.20 to 0.60 a second through the game's shared tiers; a weapon suffix sitting at 1.20 is the top of the scale, not a different class |
| SC7 | **Still the open question.** On a **100+ hit point** target, hit repeatedly and watch the size of each health-bar drop | - | The drops do **not** grow. Re-applying refreshes, it does not stack. Untested in play so far: every wolf died to the first application |
| SC8 | **Regression.** `Pestilence`, `Carnage`, `Ripping` | - | Unchanged. Ripping is instant slashing and is not part of this family |
| SC9 | **Regression.** The four from 0.77.1 and Pestilence from 0.77.2 | - | Unchanged: ceilings 7,000, amounts 19/24/22/21 and 2/7/26 |
| SC10 | **Regression.** A **cheap** weapon of either poison | - | Unchanged from vanilla. Only the value ceiling and, for Venom, the 0.77.0 damage rewire differ from vanilla at all |

## 0.78.0 - what a poison is actually worth

Two addition files, no map and no dialogue, so **no new character is needed**. Reaches loot as it is generated, so look at fresh drops and fresh merchant stock.

**Read this before running the rows -- it was learned from play and it changes how you test.**

The combat log reports when a poison is **applied** but never how much it **does**. A hit that
carries it reads `Antonio Gula infected Black Wolf (Poison Infection)`, or
`hit Black Wolf for 15 (Poison Infection, 15 Slashing Damage)`. The 5-second applications that
follow print **nothing**. Every `INFLICTED` number in the log belongs to something hitting
*you*, not to your poison.

So the per-application damage has to be read off the **target's health bar**, which drops in a
step every 5 seconds with no swing from you.

**Pick a target with enough hit points.** Wolves have 18 to 22, so one 27 application kills
outright and there is nothing to count. Use something with 100 or more -- a wererat boss or a
troll -- so it survives all four.

**A poison kill shows as experience gained with no "kills" line.** That is its signature in
the log, and it is how the first play test was confirmed: two wolves died that way after melee
left them on 7 and 13 hit points.

Two things to hold on to, because both make correct behaviour look like a bug:

- **The poison does not stack.** Hitting the same enemy again replaces the pending poison, it does not add to it. That is the engine, confirmed by decompiling the apply path, and it is the whole reason for this release's numbers.
- **The first tick lands 5 seconds after the hit.** Anything that dies before then takes **no poison damage at all**. Against trash this suffix does nothing; against something that survives, it does a lot.

**DT3 and DT4 are the rows that prove the release.** DT5 is the one most likely to be mistaken for a bug.

| # | Step | Say | Expect |
|---|---|---|---|
| DT1 | Find or buy a **dear** melee weapon of Snakebiting, 7,000 gold or more, and read the tooltip | - | "an extra **27** points of damage every 5 seconds for 20 seconds", not 6 |
| DT2 | A dear weapon of **Venom** | - | A per-tick figure in the **18 to 91** range, where it used to be 4 to 20. Chance still reads 50% |
| DT3 | **The row that proves the release.** Hit a **high-hit-point** enemy once with the Snakebiting sword, then stand back and watch its health bar for 20 seconds | - | **Four drops, about 5 seconds apart**, each roughly 27, totalling about 108. The log will not print the numbers, so read the bar. On a wolf this cannot be seen: 22 hit points die to the first one |
| DT4 | **The row that proves the mechanic.** Hit that same high-hit-point enemy repeatedly and watch the **size of each health-bar drop** | - | The drops stay about the same and do **not** grow. Re-applying refreshes the timer, it does not pile up. If they grow, the engine stacks after all and every number in this release is wrong. Expect an `infected` line in the log on each hit -- that is the application, not the damage |
| DT5 | **The row most likely to look like a bug.** Kill something weak in two or three swings | - | It dies to your melee alone and takes **no poison damage**, because the first application is 5 seconds out. Intended, and why the numbers are deliberately short of parity. You will still see the `infected` line on the hit |
| DT6 | **Regression.** A **cheap** weapon of either | - | The same or slightly better, never worse. Per-tick rises at every price |
| DT7 | **Regression.** Venom's chance -- and the log measures this one exactly | - | Count `infected` lines against your landed hits: about **half** on a dear weapon, 1 in 20 on a cheap one. The chance band is untouched at 5/25/50 |
| DT8 | **Regression.** Both durations | - | Snakebiting still 20 seconds, Venom still 10. Only the per-tick amount moved |
| DT9 | Hit an **undead** with either | - | No poison at all. 40% of what the game spawns is immune to poison, undead among them |
| DT10 | **Regression, and the correction this release makes.** A weapon of **Ripping** | - | Unchanged at 4/12/20, and it is **instant slashing damage, not a poison or a damage-over-time**. Earlier notes called it one; it never was |
| DT11 | **Regression.** `Pestilence`, and the four from 0.77.1 | - | Unchanged: Pestilence 2/7/26, the four at ceilings 7,000 with amounts 19/24/22/21 |
| DT12 | **Regression.** `Carnage` and `Double Biting` | - | Both unchanged. Double Biting deals Acid and **is** a damage-over-time, 0.90 a second -- earlier rows called it instant, which was wrong; it is simply not altered here |
| DT13 | **Worth timing if you can.** Count how many swings you land in ten seconds | - | Nothing to pass or fail. Every number in this release assumes a two-second swing and scales inversely with it; if it is really one second they are all half what they should be |

## 0.77.3 - the two poison suffixes, and the question that stops short

Two addition files, no map and no dialogue, so **no new character is needed**. Reaches loot as it is generated, so look at fresh drops and fresh merchant stock.

Poison is **all or nothing** like disease: 58% of spawns take the full hit, 2% partial, **40% immune**. A poison weapon doing nothing to an undead is correct.

**PO3 is the row that proves the release.** Everything else here is a regression check or a confirmation that the numbers moved.

| # | Step | Say | Expect |
|---|---|---|---|
| PO1 | Find or buy a **dear** melee weapon of Snakebiting, 7,000 gold or more | - | The poison delivers its full advertised amount. Before this release its band topped at 10,000, which no melee weapon in any save reaches |
| PO2 | A dear weapon of **Venom**, 7,000 gold or more | - | Noticeably more poison than before, about 12 a swing against 9 |
| PO3 | **The row that proves the release.** With that dear Venom weapon, watch roughly thirty swings and count how often the poison fires | - | About **half**. 0.77.0's notes promised a 50% ceiling and the game could only ever roll **43%**, because the chance is read against a weapon value nothing reaches. If it still looks like two in five, the value ceiling did not take |
| PO4 | **The row that proves the chance band itself was not touched.** A **cheap** weapon of Venom | - | Still fires rarely, around 5%. The chance band is unchanged at 5/25/50; only the value it is read against moved |
| PO5 | **Regression.** Any cheap or mid-priced weapon of either | - | Identical or very slightly better, never worse. Checked at 1,660 price points across the whole range |
| PO6 | Hit an **undead** with either weapon | - | No poison damage at all. Not less, zero. Same immunity shape as Pestilence |
| PO7 | **Regression.** A weapon of **Pestilence** | - | Unchanged from 0.77.2: 2/7/26, value ceiling 7,000 |
| PO8 | **Regression.** The four from 0.77.1 | - | Unchanged: ceilings 7,000, amounts 19/24/22/21 |
| PO9 | **Regression.** The three gated ones from 0.77.0 | - | Unchanged: 5/14/30, 6/12/26, 6/14/25 |
| PO10 | **Regression.** `Carnage`, `Ripping` and `Double Biting` | - | All unchanged. Carnage and Ripping are byte-identical to vanilla; Double Biting is itself a damage-over-time at 0.90 a second and was never in scope |
| PO11 | **Open question, not a test.** If you notice whether hitting the same enemy repeatedly makes the poison **stack** or just restart its timer, that is the one fact blocking any further work on these two | - | Nothing to pass or fail. The resource format has no stacking field, so it cannot be read statically, and the answer decides whether Snakebiting is the best or the worst paid suffix in the family |

## 0.77.2 - Pestilence is conditional, not weak

One addition file, no map and no dialogue, so **no new character is needed**. Like every addition change it reaches loot **as it is generated**, so look at fresh drops and fresh merchant stock, not a weapon already in your pack.

The thing to hold on to: disease is **all or nothing**. 63% of what the game spawns takes the full hit and 37% takes none, with nothing in between. A Pestilence weapon doing nothing to a skeleton is correct behaviour, not a bug.

| # | Step | Say | Expect |
|---|---|---|---|
| PS1 | Find or buy a **dear** melee weapon of Pestilence, several thousand gold, and read the tooltip | - | Promises up to **26**, not 14 |
| PS2 | **The row that proves the ceiling is reachable.** Check the damage you actually roll on a weapon worth about 7,000 | - | Rolls reach near 26. Before this release the band topped at 10,000, which **no melee weapon in any save reaches**, so the stated 14 was never paid either |
| PS3 | **The row that proves the gate.** Hit a bandit or a goblin with it, then hit any **undead** with the same weapon | - | The living target takes a large extra hit; the undead takes **nothing at all**. Not "less" -- zero. Undead are 4,334 of the 5,783 immune spawns |
| PS4 | The same weapon against a **wolf or bear**, and against a **sewer** creature | - | Also nothing. Animals and the Sewers are immune too, which is less obvious than the undead and is the part a player is most likely to report as a bug |
| PS5 | Carry it through the **Crypt** (act 4) | - | Effectively a plain weapon for that whole act. This is intended, and is why its number is higher than any unconditional suffix |
| PS6 | **The row that proves nothing got worse.** A **cheap** weapon of Pestilence, a few hundred gold | - | Identical to before, not merely close. The median case was held to the digit by keeping vanilla's slope; checked at 904 price points |
| PS7 | Compare it against a weapon of **Flame** or **Cold Biting** on a similarly dear weapon, against a **living** target | - | Pestilence should hit noticeably harder, 15.5 against 11.0 to 13.5. That is what it is paid for having a 37% blind spot |
| PS8 | **Regression.** A weapon of **Carnage** | - | Unchanged, and still byte-identical to vanilla |
| PS9 | **Regression.** A weapon of **Ripping** | - | Unchanged, 4/12/20 |
| PS10 | **Regression.** The four from 0.77.1: Acid, Cold Biting, Flame, Shocking | - | Unchanged: value ceilings 7,000 and amounts 19/24/22/21 |
| PS11 | **Regression.** The three from 0.77.0: Hunting, Exorcism, Goblin Slaying | - | Unchanged: 5/14/30, 6/12/26, 6/14/25 |
| PS12 | **Regression.** Venom and Snakebiting | - | Untouched in this release. Both deal poison and are 40% immune, which is the same shape as disease and is flagged in the release notes as the next thing to look at, not something done here |

## 0.77.1 - the ceiling nobody reaches

Four addition files, no map and no dialogue, so **no new character is needed**. As with every addition change, these apply to loot **as it is generated**: a weapon already in your pack has its behaviours baked into the save with the expressions resolved to constants, so look at fresh drops and fresh merchant stock.

The thing to carry into these rows: a generated magic weapon's bonus is read off **its own gold value**. Median melee value in the saves is **255**, the 90th percentile 1,986, and the dearest ever seen 7,790. So a cheap weapon showing a small number is correct, not a bug, and the big numbers only appear on expensive weapons.

| # | Step | Say | Expect |
|---|---|---|---|
| RC1 | Find or buy a **dear** melee weapon of Acid, several thousand gold, and read the tooltip | - | Promises up to **19**, not 12 |
| RC2 | A dear weapon of **Cold Biting** | - | Up to **24**, not 15 |
| RC3 | A dear weapon of **Flame** or **Shocking** | - | Up to **22** and **21**, not 15 |
| RC4 | **The row that proves the ceiling is reachable.** Compare the tooltip maximum against the damage you actually roll on a weapon worth about 7,000 or more | - | The rolls should reach near the stated maximum. This is the whole point of the release: before it, Flame and Shocking stated 15 at a price band topping at 10,000 that **no melee weapon in any save reaches**, so the number was unreachable |
| RC5 | **The row that proves nothing got worse.** A **cheap** weapon of any of the four, a few hundred gold | - | The same as before or very slightly better, never worse. Checked at 904 price points against the pristine archive, but this is the one a player would notice |
| RC6 | Look at the **low end** of the damage range on a mid-priced weapon | - | Unchanged or a touch higher. Raising the band ceiling alone would have dropped it about 1.3%, which is what the min term's output ceiling moving in step prevents |
| RC7 | **Regression, and the most important one.** A weapon of **Carnage** | - | Completely unchanged. Carnage was deliberately not touched, in either this release or 0.77.0 |
| RC8 | **Regression.** A weapon of **Pestilence** | - | Unchanged, still 2/7/14. Left alone on purpose because disease is resisted by 168 of 422 races and 37% of spawns are immune |
| RC9 | **Regression.** A weapon of **Ripping** | - | Unchanged, 4/12/20 |
| RC10 | **Regression.** 0.77.0's three creature-gated suffixes, Hunting, Exorcism and Goblin Slaying | - | Unchanged from 0.77.0: 5/14/30, 6/12/26 and 6/14/25 |
| RC11 | **Regression.** 0.77.0's Venom fix | - | Unchanged, damage still scaling with the band, chance still 5 to 50 |
| RC12 | **Regression.** The Bow of Fiery Smite in act 5's `10 Cave 5` | - | Still there. No map was touched in this release |
| RC13 | Compare the four against each other on similarly priced dear weapons | - | They should feel about equal. After the bestiary they land within 0.11 of each other, which has never been true of this family: cold's bigger number exists because only 81% of cold damage lands, against acid's 99% |

## 0.77.0 - what a condition is worth

Two halves with different requirements, and mixing them up is the easiest way to record a false pass.

The **seven addition files** reach any save, but like every addition they apply to loot **as it is generated**. A weapon already in your pack has its behaviours baked into the save with the expressions resolved to constants, so look at fresh finds and fresh merchant stock, never at a weapon you have carried.

The **bow relocation** is two map edits, and a map's entity list freezes on first entry, so it needs a character who has **never entered** act 5's `10 Cave 5` and, for the regression rows, one who has never entered act 8's `06 Chamber of Torment`.

Numbers below are the real average the `CRandom` pays, not the tooltip range, so compare against the tooltip only where a row says to.

| # | Step | Say | Expect |
|---|---|---|---|
| GS1 | Find a weapon of **Hunting** worth about 10,000 and read its tooltip | - | Promises up to **30**, not 15 |
| GS2 | **The row that proves the gate still works.** Hit a bear or a wolf with it, then hit a wererat or a thief with the same weapon | - | The animal takes a large extra hit; the wererat and the thief take **none**. If both take it, the category check broke; if neither does, the bonus is not firing at all |
| GS3 | **The row that proves the band was rewired, not just the ceiling.** Find a **cheap** weapon of Hunting, a few hundred gold | - | Still a small bonus, roughly 5 to 7. If a cheap weapon now hits for 20 the `min` scale's input range did not move with the band |
| GS4 | A weapon of **Exorcism** against the Crypt's undead | - | Noticeably larger than before, about 12.6 on a 6,000 gold weapon. Undead are 85% of act 4, so this is the easiest of the three to feel |
| GS5 | A weapon of **Goblin Slaying** in the Wilderness | - | Large, about 22 on a 6,000 gold weapon, and goblins are 20% of what the Wilderness spawns |
| GS6 | The same Goblin Slaying weapon anywhere outside the Wilderness and Barcelona | - | Nothing. It is a swap weapon by design, and that is why its number is the biggest of the three |
| GS7 | **Resistance check.** Use any of the three against an enemy with high fire or cold resistance | - | The bonus still lands in full. All three deal acid, which only 37 races resist |
| GS8 | **Regression.** `Axe of the Feral Curse`, bought from Mauldo in the Plains | - | Unchanged: 66 flat against animals, +20 Sneak, +20 Evasion, -1 Charisma, 1,722 gold, still in his stock. Nothing in this release touched it |
| EL1 | A fresh weapon of **Flame**, **Cold Biting** or **Shocking** at the top of its price band | - | Tooltip ceiling reads **15**, not 12 |
| EL2 | **Regression.** `Carnage` and `Pestilence` | - | Untouched. Carnage still caps 15, Pestilence still 2/7/14 |
| EL3 | A fresh weapon of **Venom** worth about 10,000 | - | The poison now **hurts**: about 12 a swing, where it used to be 3.5 |
| EL4 | **The row that proves the chance was left alone.** Watch roughly twenty swings with that weapon | - | It still procs about half the time, not more. The chance band was deliberately not changed |
| EL5 | A **cheap** weapon of Venom | - | Still almost nothing, about 0.35 a swing. The floor was deliberately untouched so nothing got worse |
| EL6 | **Regression.** Weapons of `Snakebiting`, `Double Biting` and `Ripping` | - | Unchanged. Only Venom was rewired in that group |
| EL7 | **Regression.** 0.75.0's three chance-gated suffixes, Demonic Bile, Lightning and Firestorms | - | Unchanged from 0.75.0, still landing around 12 a hit |
| BW1 | **New character, never been to act 5's caves.** Reach `10 Cave 5` and find the Hidden Treasure | - | It yields the **Bow of Fiery Smite**, not a random item, and still awards **50 XP** |
| BW2 | **The row that proves it is still a secret.** Walk past the spot without searching | - | Nothing appears. It is a `CAISecretReveal` and must still require detection, not be lying on the floor |
| BW3 | Read the bow's requirement with a low Ranged skill | - | Needs **Ranged 125** and cannot be equipped yet. Finding it before you qualify is intended; growing into it is the point of moving it earlier |
| BW4 | The combat text when it is found | - | Still "You have found an item buried at the base of the pole." The line was deliberately not rewritten, because it is as true of a bow as of anything else |
| BW5 | **New character, never been to the Chamber of Torment.** Trigger `secret 05` in act 8 | - | **Two** items still drop, not one: a roll from the MASTER ALL list and a random magic item. If only one appears, the swap dropped a slot |
| BW6 | The same secret, watching what else happens | - | The guards still spawn with it: two spirits, an assassin and a guard dog. Eight entities share that name, so one trigger must still do all of it |
| BW7 | **Regression.** The Bow of Fiery Smite must not exist twice | - | It is in Cave 5 and **nowhere** in act 8. This was a relocation, not a duplication |
| BW8 | **Regression.** The other three bows | - | Composite Long Bow in the Gate District, Icy Carnage in the Plains, Maelstrom in act 3's Secret Cave, all unchanged at Ranged 50, 85 and 105 |
| BW9 | **Regression, the one that would be expensive to miss.** In `10 Cave 5`, check the act 5 quest content still works, and in the Chamber of Torment check the Knight of Saladin escort still appears | - | Both intact. Each map already carried Fixt work, 2,227 changed lines and 164, and the swap had to layer on top of it rather than revert it |

## 0.76.1 - the other two elements

The **rings** are additions, so they reach any save, but like every addition they apply to loot as it
is generated: look at new finds and fresh merchant stock, not a ring you have worn for ten levels.

The **gauntlets** are a map edit to the Gate District merchant, so they need a character who has not
been there.

| # | Step | Say | Expect |
|---|---|---|---|
| EL1 | Find or buy a ring of **Killing Frost** | - | +20% Cold Damage, matching Fiery Death's fire. 5 Unique, so shop restocks beat chests |
| EL2 | A ring of **Thunderstroke** | - | +20% Electrical Damage |
| EL3 | **Regression.** A ring of Fiery Death | - | Still +20% fire, unchanged |
| EL4 | New character. Finish the RED FILE guy's quest in the Gate District and open his stock | - | **Four** things, not two: Hellfire, Hoarfrost, the Tempest and the Sword of Undead Ice |
| EL5 | Buy the **Gauntlets of Hoarfrost** and wear them | - | +25% Cold Damage **and +5 Cold Damage Threshold** on the sheet |
| EL6 | **The row that could come back wrong.** Check the threshold is really applied, not just printed | - | No item in the game has ever granted a Cold or Electrical damage threshold. If the number does not move, these two need the threshold removing and only the 25% keeping |
| EL7 | The **Gauntlets of the Tempest** | - | +25% Electrical and +5 Electrical Threshold |
| EL8 | **Regression.** Gauntlets of Hellfire | - | +25% fire and +5 fire threshold, unchanged, and still first on his list |
| EL9 | Look at all six icons together | - | Three rings and three gauntlets, each readable as fire, ice or lightning at inventory size. The rings keep their jewel; the gauntlets keep their studs |
| EL10 | **Regression.** The six Carnage necklaces from 0.75.1 | - | Unchanged, 5-15% each. Nothing in this release touched them |

## 0.76.0 - a mile in his shoes

**Needs a brand-new character.** Two reasons, and both are absolute: the XP marker is a new level
part in `Weng Choi Shop`, and an item instance in a save carries a **baked copy** of its own plugin
behaviours, so boots obtained before this release can never read the perk however the quest ends.

| # | Step | Say | Expect |
|---|---|---|---|
| MB1 | New game. Reach the ether plane under La Calle Perdida and let Marco put his spirit in his boots | - | You get Marco Polo's Boots, exactly as in vanilla. Nothing in this release changes how you get them |
| MB2 | Carry them to Weng Choi in the Gate District and talk to him | - | A new reply, *"You keep looking at my boots."* It appears whether or not you are a special customer, because both of his return hubs carry it |
| MB3 | Decline with *"They are dead men's errands."* and talk to him again | - | The offer is still there. Declining does not activate the quest, so it is not spent |
| MB4 | Accept | - | A journal entry naming an ogre tusk and a snakebreed venom sac |
| MB5 | Kill ogres in the Wilderness | - | An **Ogre Tusk**, about one kill in three. Check the icon is a broken ivory tusk with a dark root and **not** the jewelled Alamut medallion |
| MB6 | Kill the venom-spitting snakebreed in Montserrat | - | A **Snakebreed Venom Sac**, about one in three. Green, veined. The plain and boss snakebreed drop nothing, deliberately |
| MB7 | **The row the edge case is about.** Put the boots in a chest or sell them, then take both parts to Weng Choi | - | He **refuses, aloud**, and **keeps nothing**. Both parts are still in your pack afterwards. If he takes them, the quest can be stranded unfinishable |
| MB8 | Recover the boots, return with all three | - | He takes the tusk and the sac, the quest completes, **500 XP**, and **Walk a Mile in His Shoes** appears on the character sheet |
| MB9 | Wear the boots and read the sheet | - | Carry weight **+60**, not +20. The tooltip still says 20; that is deliberate, the perk's own text supplies the other 40 |
| MB10 | **The row that catches the worst failure.** Take the boots off, read the sheet, put them on, read it again | - | Off: the bonus is gone **entirely**, including the base 20. On: +60 again and **not +120**. A growing number means the modifier is stacking and the release should be pulled |
| MB11 | Walk around with them on and off | - | Slightly faster with them on. 5% is small; the sheet is the better check if the game shows it |
| MB12 | **Regression, the whole point of the release.** Travel with the boots to a map where Marco has not yet spoken | - | He still speaks. Five of the seven are once-only, so pick one you have not triggered: the Mountain Pass, Alamut or Montaillou |
| MB13 | **Regression.** Talk to Weng Choi about books, the Wind Scroll and his special stock | - | Unchanged. Four replies were added to his two hubs and nothing else was touched |
| MB14 | After finishing, talk to him again | - | No offer, no delivery reply, no refusal. All three are gated on the quest's state or on not having activated it |
| MB15 | **Regression.** An ogre or a snakebreed killed by something other than you | - | No part. The drop sits inside the existing `CWasDamagedByPlayerAction` check |

## 0.75.3 - today's number as the floor

Ten addition files, no map and no dialogue, so **nothing here needs a new character**. It wants
**newly generated loot**, like 0.75.0 and 0.75.1, because whether an item already in your pack
re-reads its addition's numbers is still unsettled.

Every row is a 3 Rare or better enchantment on a specific slot, so shopping restocks beat chests.

| # | Step | Say | Expect |
|---|---|---|---|
| AT1 | Find or buy an expensive Belt of Titan Strength or Titan Endurance | - | **+3**, where vanilla always said +2. 9000 gold or more |
| AT2 | A cheap one | - | Still **+2**. Today's value is the floor, so nothing in this release can be worse than vanilla |
| AT3 | **The row the rule rests on.** A mid-priced one, around 4000 to 6000 | - | +2 or +3. If the game shows a fraction such as **+2.2**, say so: the engine interpolates linearly and whether it floors is the open question behind this whole release |
| AT4 | Equip it and read the character sheet, not the tooltip | - | The attribute really moves by the number the tooltip claims, and drops back when the item comes off |
| AT5 | A Shield of the Charismatic Totem, expensive | - | +3 Charisma. All three shield sizes were changed, so check whichever you find |
| AT6 | A Necklace of Necromancy | - | Up to **+25** Summoning on a dear one, where vanilla always said 10. It reaches its ceiling by about 3500 gold |
| AT7 | Armour of Giant Strength, a Gauntlet of Heroic Strength, a Helm of Focused Logic | - | Up to +2 each, +1 at the bottom. These were flat +1 |
| AT8 | A Cloak of Charisma | - | +2 rising to +3 by about 3500 gold |
| AT9 | **Regression.** Anything with `Mastery`, `Haste`, `Speed` or `Lethargy` | - | Unchanged and still flat. Rates and multipliers were deliberately left out |
| AT10 | **Regression.** The six Carnage necklaces and the three aura amulets | - | Unchanged from 0.75.1 and 0.75.2 |

## 0.75.2 - where a curve ends, for the three that have none

Three addition files, no map and no dialogue, so **nothing here needs a new character**. Unlike
0.75.0 and 0.75.1 it does not need fresh loot either, because these additions are not rolled: they
come from one trigger.

**Getting them is the whole test.** They are handed over together by a single trigger in the
Wilderness map `Bounty Hunter Camp`. If you have already taken them on this character, you have them
and cannot take them again.

| # | Step | Say | Expect |
|---|---|---|---|
| AU1 | Reach the Bounty Hunter Camp in the Wilderness and walk into the trigger | - | Three amulets at once: Icy Fury, Acid Touch and Lava Burn |
| AU2 | Read each tooltip | - | *"Inflicts 2-7 points of cold / acid / fire damage to any enemy within melee range of the character."* Vanilla said 1-3 |
| AU3 | **The row that has never been run, in vanilla or here.** Wear one, stand next to something hostile and do nothing | - | It takes damage about every two seconds without you attacking. **If nothing happens, the aura is dead in vanilla too** and that is a separate bug worth a report of its own |
| AU4 | Watch the combat log while it ticks | - | 2 to 7 of the right damage type, and the figure respects the target's resistance to it |
| AU5 | Stand further away | - | It stops. The radius is 110 and was not changed |
| AU6 | **Regression.** A suit of armour of Deepest Winter, if you have one | - | Unchanged, 1-2 to 2-7 every six seconds in radius 80. It was the reference for this release, not a target of it |
| AU7 | **Regression.** `Evasion` and `Luck`, the other two UNIQUE additions | - | Unchanged. Only the three aura files were edited |

## 0.75.1 - a curve the jewellery already had

Six addition files, no map and no dialogue, so **nothing here needs a new character**. As with 0.75.0
it wants **newly generated loot**, because whether an item already in your pack re-reads its
addition's numbers is still an open question.

| # | Step | Say | Expect |
|---|---|---|---|
| CN1 | **The row the report is about.** Find or buy an expensive necklace of any Carnage and read it | - | 15%, where it used to say 10%. 4000 gold or more for Crushing, Piercing or Slashing; 3500 for Fire, Cold or Electrical |
| CN2 | A cheap one, early game | - | It **exists**, which it could not before, and reads 5%. The band's floor dropped from 3700 to 400 |
| CN3 | Wear one and check the damage it names | - | The bonus matches the number in its own tooltip. Both are read from the same expression, so a mismatch means the modifier is not reading it |
| CN4 | Read the sentence itself | - | Unchanged except the number, including the double space in Fire Carnage's *"enhanced  15%"*. If any of the six reads differently from vanilla, the prose edit went too far |
| CN5 | **Regression.** The necklace's price in a merchant window | - | Still 3700 or 4000. The addition's `Value` was deliberately not touched, only its band |
| CN6 | **Regression.** `Necromancy` and `Voodoo`, the other two necklace additions | - | Unchanged and still flat. Only the six Carnage files were edited |
| CN7 | **Regression.** 0.75.0's work, a weapon of Firestorms or Lightning and a Shield of the Frostwyrm | - | Unchanged from 0.75.0 |

## 0.75.0 - what a chance is worth

Six addition files, no map and no dialogue, so **nothing here needs a new character**. What it does
need is **newly generated loot**, because whether an item already in your pack re-reads these numbers
is an open question. Buy or find fresh items rather than reading a weapon you have carried for ten
levels.

These are 4 Very Rare suffixes. Expect to shop for them: a merchant restock is a far faster route
than a chest.

| # | Step | Say | Expect |
|---|---|---|---|
| IB1 | **The row the report is about.** Find or buy an expensive weapon of Firestorms or of Lightning and read its tooltip | - | The chance is well above the old flat 10% and 5%, up toward 50% on a dear weapon, and the damage range is wider: Lightning to 38, Firestorms to 44 |
| IB2 | Swing it at something and watch | - | It fires on something like half your hits, not one in twenty. Before this release you could finish a fight without ever seeing it |
| IB3 | A weapon of Demonic Bile | - | Chance up to 12% on a dear one, and the 40 to 105 damage untouched. It is still the lottery the text describes, now priced like one |
| IB4 | **Regression, the floor.** A cheap weapon of Firestorms, early game | - | Still 10%. The chance scales from today's value, so nothing at the bottom of the curve moved |
| IB5 | **Regression.** Weapons of Carnage, Shocking, Heartseeking, Acid, Venom, of Fear | - | Unchanged. Only three files were touched and none of these is one of them |
| IB6 | A Shield of the Frostwyrm | - | The tooltip now names three bonuses, and the One-Handed Melee one runs 5 to 20 with the shield's price exactly as the Firedrake's does |
| IB7 | Equip it and open the skill window | - | One-Handed Melee is higher by the number the tooltip claims, and drops back when the shield comes off |
| IB8 | **Regression.** A Shield of the Firedrake | - | Unchanged, all three bonuses as before. The Frostwyrm was cloned from it; it was not edited |
| IB9 | **Regression.** The Frostwyrm's cold resistance and cold damage | - | Unchanged. Only the third modifier was added, and the two curves were not touched |

## 0.74.1 - the gift, with DaVinci's commentary out of the way

Needs a **brand-new character** -- the fix is an edit to a Gate District level part, and a map's
entity list is frozen into the save the first time that map is entered.

One fault, reported from play: his idle commentary talked over the gift line. `davinci banter relay`
is fired by the turn-idle he parks into after the stroll, once per completed turn, and vanilla
deactivates that relay before each of its own two DaVinci conversations. 0.58.1's gift trigger was
the third and the only one that did not.

| # | Step | Say | Expect |
|---|---|---|---|
| GB1 | **The row the report is about.** New game. Finish the opening talk, then dawdle -- let him finish the whole stroll and park in the courtyard, turning in place and commenting on things. Now walk north into the gift spot | - | The gift scene opens and runs to the end, 25 seconds of it, with **no hovertext line cutting in**. His commentary stops the moment the scene opens and does not come back |
| GB2 | Now the other way: new character, walk north with him instead of lagging | - | The gift still fires partway up the walk, and his arrival line at that same spot does not land on top of it. That waypoint is where the trigger sits, so this is the near-certain collision, not the unlucky one |
| GB3 | **Regression.** On that walk, before the gift fires, listen | - | He still banters during the stroll. Nothing is silenced until the gift scene opens |
| GB4 | **Regression.** After the gift, keep walking with him into the city | - | He still comments on the portcullis and on the market as he goes. Those two are played straight from his walk, not through the relay, so the fix must not have touched them |
| GB5 | **Regression.** Walk up and talk to him | - | His return dialogue opens as before, and the faction quest and the opening autosave both still happen |

## 0.74.0 - the wands that were never wands

An addition rolls its instance when the item is generated, so **a wand already in your pack keeps
its old behaviour**. Every row below needs a freshly looted or bought wand, the same caveat WT1 to
WT4 carry.

| # | Step | Say | Expect |
|---|---|---|---|
| WC1 | **The row that matters.** Get a newly generated wand of Revelation, Lockpicking, Lesser Healing, Greater Healing or Rigor Mortis, and some Wand Charges | Equip the wand, pick its spell out of **Wand Magic > Charged Spells**, cast it | It casts and the effect lands. All five were uncastable in vanilla, gated behind `Display and Cast Requirements=CIsEqualTo(0,1)` |
| WC2 | **Zero mana, the whole point.** Note the mana bar, then cast from any of the five | - | The bar does **not** move. Each spell carries `ManaUse=CConstant 0`, which is the author's own model for a wand-only spell |
| WC3 | **The charge is spent.** Watch the Wand Charge stack in the pack while casting | - | It falls by one per cast. The spell's payload holds a `CActionRemoveInventoryItem`, because `CPlugInBehaviorWand`'s own count never decremented and an item plugin cannot see a cast |
| WC22 | **The organ gives once, ever.** Play `F A C E`, take the wand, spend every charge, then play it again | Read the replies on the drawer node | There is no **Take the wand.** reply the second time, only **Leave the drawer alone.**, whatever you are carrying. The marker is the perk **Leonardo's Gift**, which should appear on the character sheet with no effect. The other four sequences are gone and vanilla's `C, E, C, C, A` still reaches the secret chamber |
| WC20 | **Charges can be bought.** Visit Quinn and Weng Choi, trade, leave, wait for a restock, return | Look for **Wand Charge** in their stock | It turns up about one restock in thirty-one. Four shop slots carry it: Quinn's non-Inquisitor and Wielder stores, Weng Choi's ordinary and special inventories |
| WC21 | **Charges drop.** Open chests over a long session | Watch for Wand Charges | They appear at **weight 2** in `All Misc Items except Potions`, the same weight as a wand, so a stack of five turns up about as often as a wand does |
| WC19 | **A crossbow cannot eat your charges.** Carry Wand Charges and bolts, equip a crossbow and fire it | Watch both stacks | Bolts fall, charges do not. The charge sits in no slot at all, `Slot Used In=Character Slot Types/!None`, the shape eight vanilla pack stackables use |
| WC4 | **An empty wand does nothing and says so.** Spend every charge, then cast again | Watch for floating text | `The wand has no charges left`, no effect, nothing consumed, and **the wand stays in the pack**. It is useless, not destroyed: nothing in the engine can destroy it at the right moment |
| WC5 | **Anyone can use it.** Repeat WC1 on a character with no magic skill at all | - | Identical. The pin sets the spell's level, so a fighter casts it exactly as a mage does |
| WC6 | **Nobody gets them free. This row caught a real defect in play.** Hold no wand | Open the skill window and **read the number** on each of the five | Each reads **0 or negative** and refuses to cast. The resting value is `parent - differential` against a parent pinned at 0. **If any reads 450**, a pre-made character file is still baking it: that number lives in `Preexisting Characters/*.Character.txt`, not in any `.Skill` |
| WC7 | **A buffed caster still gets nothing.** Max Divine Protective, take the perks, hold no wand | Try to cast | Refused. The five hang off a group whose value nothing can move, so no branch bonus can reach them |
| WC8 | **One wand, one spell.** Collect wands from the organ and from chests | Read each name | `Wand of <one spell>`, optionally with a non-wand bonus after it such as `, Evasion`. **A second spell, or the same one twice, means the additions are back in `Wand Additions`** and the generator is stacking them |
| WC9 | **The wand group.** Open the skill window | Look below Tribal | **Wand Magic**, holding one branch **Charged Spells**, holding the five spells, each at its own row. Its tab icon is a wand, head and shaft, cropped at native resolution from the Rigor Mortis wand's own inventory art |
| WC10 | **The sign error.** Rigor Mortis, cast at an enemy | - | It stands still about 5 seconds, then moves and attacks **slowly**. Vanilla stored `amount=75` on a percent modifier, which would have made it 75% faster |
| WC11 | **The friend filter.** Greater Healing, with an ally beside you and an enemy adjacent | - | You and the ally heal 19-23. The enemy does not. The `CCheckCategoryAction{Player,Player Friend}` filter is lifted from the real `Healing.Skill` |
| WC12 | **Lesser Healing actually heals.** Take damage, cast it on yourself | Watch Hit Points | Up by 10 to 13. It read 0 before, because the amount was fetched from the item rather than declared on the spell |
| WC13 | Lockpicking | Cast it, then try a lock previously refused as too complex | It opens. +50 covers 188 of the 197 locks carrying a numeric `Lock Pick Adjustment`; the nine it misses sit at -300, the game's not-pickable marker |
| WC14 | Revelation | Cast it, then read the character sheet | Find Traps/Secret Doors up by **60**, falling back after 30 seconds |
| WC15 | **Regression.** Poisonous Touch | Hit something with it | Unchanged. It is the one strike wand and it was already working |
| WC16 | **Regression, and the one that would break something invisible.** Fight anything that casts Magical Shield at you | - | Still cast. `ENEMY Magical Shield` is parented to `Fake Wand Spells/Cure Major Wounds`, which is why that file was left alone |
| WC17 | **Regression.** Cast a Fireball or Lightning wand | - | Unchanged, including vanilla's own trap of pinning a real caster's skill **down** to the wand's level. Those eleven were not touched |
| WC18 | **The rename.** Look at the Lesser Healing wand and at Divine > Protective | - | The item reads **Lesser Healing** and does not collide with the real `Healing` spell in that branch |

## 0.73.1 - the man who never spoke to you

All dialogue, so it works on a save already in progress. The peaceful record is written when Sahar
gives her word, so a save already past that scene will read as the violent route -- which is the
right failure, since those players did hear the original lines.

| # | Step | Say | Expect |
|---|---|---|---|
| BM1 | **The row that matters.** Take the peaceful route at Montserrat, then report to your patron | - | He credits **the assassin**, not Brother Montgomerie. Before this release all three patrons named a man you never met |
| BM2 | Check the quest log on that route | - | *"You have been asked to cross the Pyrenees Mountains"*. No Montgomerie |
| BM3 | **The row that stops BM1 going too far.** Fight through Montserrat, meet Montgomerie, then report | - | The original lines, naming him, exactly as before |
| BM4 | On the peaceful route, hand your patron Sir Tomas' journal and continue | - | You come back to the **assassin** version, not the Montgomerie one. This was the leak the first two passes missed |
| BM5 | **Regression, and the important one.** On the peaceful route, go on to Montaillou and talk to Brother Michel | - | He recognises you and the act proceeds. His entry tests `SAXRA7U2` seven times, which is why the route keeps that state |
| BM6 | Do the same having fought through | - | Michel behaves identically |
| BM7 | **Adjudication, not a bug.** Peaceful route, no kills in the sanctum | - | Brother Montgomerie does **not** appear, and nothing waits on him. This is deliberate |

## 0.73.0 - what became of the people who travelled with you

The slides fire at the very end of the game, so most of these are one playthrough's worth of setup
and then one screen. `CG` rows from 0.72.0 still apply and still gate the growth half.

| # | Step | Say | Expect |
|---|---|---|---|
| CE1 | **The row that matters.** Finish the game with at least one companion alive beside you | - | After the faction slides, a paragraph about that companion. Before this release there was none for anybody |
| CE2 | **The row that proves the record, not the slide.** Recruit Cervantes, lose him in a fight, finish the game | - | His **died in your service** slide, not his surviving one |
| CE3 | **The repair.** Walk into Joan's gallery in the Crypt without talking her down, and level up | - | **No balloon and no grant.** On 0.72.0 she gained +5 HP and +3 AC per level while still hostile |
| CE4 | Talk Jehanne down and leave her holding the Lance, then finish the game | - | The slide where she raises the gate and goes back to standing where she stood |
| CE5 | Free Jehanne and her knights with the lamp, then finish the game | - | The **released** slide. Her knights go in the same minute, down the corridor, without being told |
| CE6 | Kill her for the Lance instead | - | The **killed** slide, and not the released or passed one |
| CE7 | Judge the Cortes and Shylocke dispute for Shylocke, never recruit Cortes, finish | - | *"here I thought you would vindicate me"*, the ship sold inside a month |
| CE8 | Take the Dark Inquisitors' contract on Bishop Diego and finish the game | - | The **sold** slide, not his ordinary death |
| CE9 | Never free Darsh from the goblin camp, report it to Raphael, finish | - | The Warrens argue about the red spice against the grey |
| CE10 | Save Juan, keep Fernand, finish | - | The slide with the small boat that leaks. Then fail to save Juan on another run and get the other one |
| CE11 | **The two repaired beats.** Talk Don Quixote out of existing at Barcelona Coast | - | A feather comes down where he was standing. Before this release the scene ended on nothing at all |
| CE12 | Kill Cervantes for Don Quixote instead | - | The shade thanks you: *"Thank you for helping me destroy that madman!"* 39 KB of recorded audio that has never played |
| CE13 | **Regression on Grace.** Recruit Grace, let her die, finish the game | - | Her death slide, and **not** `900 order omalley` claiming she took prizes for twenty years |
| CE14 | **Regression on the series.** Finish the game having recruited nobody at all | - | The faction slides play exactly as in 0.72.0 and nothing stalls between them |
| CE15 | Gate 0 | `python tools/validate.py && python tools/reachability.py` | 792 files clean; every node this mod adds is reachable |

## 0.72.0 - what the Inquisition knows, and a repair to 0.71.10

All of it is map work, so all of it needs a save that has **not** entered `Inquisition Chambers2`,
`Inquisition Foyer1` or `4 Undercroft`. Those are act 1 and act 2, so in practice this is a new game.

| # | Step | Say | Expect |
|---|---|---|---|
| TQ1 | **The row that matters.** Get past the tithe inquisitor and step into the Grand Inquisitor's chamber for the first time | - | The apparition forms out of the fog, **Torquemada speaks first** -- *"It is a great honor to speak with you again, Asha."* -- then the Old Man gives his order about the Cathars, then he dissolves |
| TQ2 | **The row that stops TQ1 going too far.** Watch it to the end without fast-forwarding | - | Controls come back, and the secret door behind him can now be found. A series that stalls on a balloon leaves the player locked in the cutscene with no controls, which is the only way this change can hurt |
| TQ3 | Fast-forward it instead | - | Same ending: controls back, secret findable |
| TQ4 | On a magic-using character, let Torquemada try to purify you with fire | - | He now says *"You resist? The flames do not harm you..."* **before** *"I do not know whether divine providence or fiendish charms guard your body"* |
| TQ5 | **Regression.** Take each of the three replies on *"do you wield your magic for good or for dark purposes?"* | - | Good goes to `204 saved`, own needs to `220 no reasoning`, dark purposes starts the fight. Unchanged |
| RJ1 | Draw on Inquisitor Raphael in the foyer, serve the jail, walk back to the foyer and approach him | - | He balloons *"For your sake, I pray your time in prison has soothed your belligerence."* Before this release he said *"Welcome back, child"* |
| RJ2 | **The row that stops RJ1 firing twice.** Leave the foyer and come back | - | Nothing on approach. Clicking him opens the ordinary return conversation |
| RJ3 | **Regression.** A character who never attacked anyone walks past him | - | No balloon, ever, on any visit |
| WD1 | **The row 0.71.10 claimed and could not pass.** Fresh save, delivered to the cellar by the peaceful route, thrown in the pen, wait and do nothing | - | At about 75 seconds the warden's conversation **opens by itself**. On 0.71.10 nothing happened at all |
| WD2 | **Regression on the repair.** The same wait, watched through | - | The t=45 bark still fires and the t=100 escort still fires, both unchanged |
| WD3 | Gate 0 | `python tools/validate.py` | Passes. Run it against 0.71.10's `4 Undercroft.zax` and A0.18 reports four lines |
| CG1 | **The row that decides the feature.** Recruit Cervantes, then level up with him beside you | - | He says *"I am writing all of this down. Including the parts where I improve."* If no line ever appears, `CXRPGAITriggerWhenLevelUp` does not fire and the timer fallback is needed |
| CG2 | **The row that proves the grant, not just the line.** Level up a few times with him, then `python tools/savecheck.py grep Cervantes --save latest` | - | His `Derived Character Attribute Permanent Modifiers` has grown by 9 HP and 8 AC per level |
| CG3 | **The row that stops the watcher installing twice.** Click a companion several times, dismiss and re-recruit, then level | - | Exactly one line per companion per level, never two |
| CG4 | A tier B companion: level up beside Joan of Arc or Grumdjum | - | +5 HP and +3 AC, not +9 and +8 |
| CG5 | Two companions at once | - | Both speak, each in their own voice |
| CG6 | **Regression.** Beatrice | - | No line, no grant, ever. She is excluded on purpose |
| CG7 | **Reaches a save in progress.** On a save that already has a companion, click them once, then level | - | The line appears. This is the point of installing from the companion overlay's tree rather than from a map |

## 0.71.10 - the warden comes to the bars

Map and dialogue both, and the map half is what makes the scene happen, so these need a save that
has **not** entered `4 Undercroft`. Get delivered by the peaceful route.

| # | Step | Say | Expect |
|---|---|---|---|
| HW1 | **The row that matters.** Get thrown in and wait, doing nothing | - | At about 45 seconds he glances over and barks. At about 75 he **walks to the bars and starts talking**. Before this release he never came and could not be clicked |
| HW2 | **What t=75 is protecting.** In that first minute, go to the east bars and talk to Brother Pau | - | You have time for his whole tree, the drain included, before the warden arrives |
| HW3 | On a Speech 40 or Charisma 7 character, take his offer | - | He walks you up. You arrive in Druid Council Level 2 and the abbey is calm. This route was unreachable until now |
| HW4 | Instead, dismiss him with *"Nothing."* | - | He **walks back across the room** to his stool and can no longer be reached. The offer is gone |
| HW5 | **The row that stops HW4 going too far.** Ask him about the monks, or about the old man | - | He answers and the conversation ends, but he **stays at the bars**. Click him again and he says *"Still here. Good."*, offer intact |
| HW6 | Escape by the drain, the pins or the lock before 75 seconds | - | He never walks over, and no conversation opens behind you |
| HW7 | **Regression.** Wait past 100 seconds without talking to him at all | - | He still comes and escorts you, exactly as before |

## 0.71.9 - the brief, and the men who did not come

The sentry rows are dialogue, so they reach a save standing anywhere in Montserrat. The wounded
assassin's second opening is dialogue too, but the gate that chooses it is map work, so `WA4`
onwards need a save that has **not** entered `02 Druid Council Level1`.

| # | Step | Say | Expect |
|---|---|---|---|
| SN1 | Walk up to the Grove sentry on any character with no Outwit and no Demokin or Sylvant blood | *"I came to learn what happened to this house."* | The reply is **there**. Before this release a plain character's only way in was *"I am. Take me to your captain."* |
| SN2 | Take it through | - | He demands your steel exactly as before, and you are delivered. Nothing about the route changed |
| SN3 | Start again and name the trap | *"This is a trap, but I suppose I have no choice."* | He answers *"I was told to bring you up alive..."* and does **not** reassure you. Then you can go on, or still draw |
| SN4 | **Regression.** Run the Outwit 6 bluff, and the Demokin or Sylvant line | - | Both unchanged, both still deliver you armed or unsearched as before |
| SN5 | **Regression.** Pick the fight instead, at every step including the new node | - | `sentry draws` fires every time. There is still no node you can get stuck in |
| WA1 | Enter Level 1 by **fighting**, clear the hall and the pack beyond it, then talk to the wounded assassin | - | *"You are late. They have gone on without me."* His original line, unchanged, because now it is true |
| WA2 | **The row that matters.** Get delivered to the pen, escape by the drain, then find him with his own side still alive nearby | - | *"They can see me from there. I am not worth the walk."* If he says *"gone on without me"* while they are standing there, the gate did not take |
| WA3 | From either opening, ask him everything | - | The same eight replies, the same answers, the same Speech 40 and Demokin branches. The two openings differ only in their first line |
| WA4 | Talk to him, walk away, come back | - | *"Still here? Finish it, or go."* -- the return node, from either opening |
| WA5 | **The thing that used to be invisible.** Click him on a save where the hall ambush is alive and unsprung | - | He is reachable and says something. He used to do nothing at all, with no way to tell him from scenery |

## 0.71.8 - the sneak that counted as loud, and Pau's cell

Map edits only, so these need a save that has **not** yet entered the Undercroft. Get delivered to
the pen by the peaceful route.

| # | Step | Say | Expect |
|---|---|---|---|
| UC1 | **The row that matters.** Pick the cell lock, cross the warden's room and pass the Sneak 30 check -- the balloon says you slip past -- then go up the stairs into Level 1 | - | **The abbey is calm.** Nothing aggros. If Level 1 turns on you, this release did not take: that is exactly the 0.71.7 bug |
| UC2 | Same run, but fail the Sneak check and let the warden catch you | - | Level 1 **is** hostile. The loud half still works, which is what 0.71.7 was for |
| UC3 | Break the pins with Strength 8+ instead | - | Hostile above. Unchanged |
| UC4 | **The gap.** Pick the lock, then stay in the cell block for two full minutes without crossing into the warden's room | - | **Nothing fetches you.** Before this release the warden escorted you upstairs at 100 seconds while the cell door hung open |
| UC5 | **The regression UC4 risks.** Get delivered and then do nothing at all, leaving the cell door shut | - | The warden still comes at 100 seconds and walks you up. If he never comes, the door guard is over-reaching and UC4's fix is too wide |
| UC6 | Take the drain instead | - | Nothing above reacts. Unchanged |
| UC7 | Wake in the pen and walk to the east bars | - | Pau speaks **without being clicked**, and he is visibly behind bars in a compartment of his own with its own door -- not standing in the open beside the cells |
| UC8 | After that conversation ends, click Pau again | - | *"Still here. Good..."* -- **not** the opening line a second time. If he repeats it, the series swap did not take |
| UC9 | Try to reach Pau by clicking him from the far side of your cell | - | You walk to the bars and talk, or you stop at the bars. Either is fine; being teleported or stuck on the geometry is not |
| UC10 | Walk south through the cellar after escaping by the drain | - | A dressed larder: crates, barrels, litter. Nothing floating, nothing inside a wall, nothing overlapping |
| UC11 | Open the chest down there | - | It opens, pays loot scaled to your level, and does not re-open for a second payout |
| UC12 | **Crash check.** Simply enter the Undercroft | - | It loads. Pau's door was a `Door2` carrying `Cur Sequence=Idle`, an animation that model does not have |

## 0.71.7 - the loud escape, and the wounded assassin (issue #11)

Map edits only, so these need a save that has not yet entered Montserrat.

| # | Step | Say | Expect |
|---|---|---|---|
| LE1 | **The row that matters.** Take the peaceful entry, then pick the cell lock instead of using the drain | - | The warden turns on you **and the abbey above now knows**. Go up the stairs and see the difference: 47 checks that could never fire now can |
| LE2 | Compare with the quiet route: take the drain instead | - | Nothing above reacts, which is the intended half and was the only half that worked |
| LE3 | **Regression.** Walk the delivered route through to Sahar without escaping at all | - | Unchanged from 0.71.6 |
| LE4 | **The one to watch.** Play the loud route all the way out | - | Harder than before, deliberately. None of this had ever run, so if anything is now unwinnable rather than merely hunted, that is worth reporting |
| WA1 | Enter Level 1 and go to the wounded assassin **before** springing the hall ambush | - | He can still be spoken to. The ambush starts switched off, so his scene is not lost |
| WA2 | Spring the hall ambush, then try to talk to him while any of them live | - | **He says nothing.** He is a body on the floor until his own side is dead |
| WA3 | Kill the ambush, then talk to him | - | His conversation plays exactly as before, including the return node if you had already questioned him |

## 0.71.6 - Thierry's death was never recorded (issue #9)

One map and one dialogue tree. The tree half reaches a save already in Toulouse.

| # | Step | Say | Expect |
|---|---|---|---|
| TD1 | **The row that matters.** Let Thierry die in Toulouse, then talk Lethos into leaving | `Then I will let you settle this matter amongst yourselves.` | Back in Montaillou, Esclarmonde offers a new reply: *"I'm sorry, but your husband is dead, he..."* |
| TD2 | Take that reply | - | She answers **"No! No, it can't be!"** and the rescue quest resolves. Before this release the reply never appeared and the quest sat open forever |
| TD3 | **Regression, and the one that must not break.** Keep Thierry alive and take the peaceful ending | - | He is waiting in Montaillou at the north of the hamlet, exactly as before, and Esclarmonde thanks you |
| TD4 | Same for the other three resolutions: the prisoners escaping, the quest completing normally, and Memnos returning to his tribe | - | Thierry alive sends him home; Thierry dead records it. All four behave the same way now |
| TD5 | **Esclarmonde's bubble** | - | She stops asking for help once Thierry is accounted for, alive or dead |
| TD6 | Walk past the prisoner pen with Thierry alive | - | His prompt still works. The prompter also tests whether he is alive and was deliberately left alone |

## 0.71.5 - Brother Michel and the Nostradamus quest (issue #8)

Dialogue only. Reaches a save already in Montaillou.

| # | Step | Say | Expect |
|---|---|---|---|
| NQ1 | **The row that matters.** Take DaVinci's quest, go to Montaillou, ask Michel about the Caverns and follow it through to his warning | any reply on *"But if you go, take care"* | The **Caverns of Nostradamus appear on the world map**, and the quest step changes to *"Brother Michel has shown you the location of the Cave of Nostradamus"* |
| NQ2 | Check the world map afterwards | - | The Caverns are selectable. Before this release only the witch or the titan Menoetius could do that |
| NQ3 | **The no-rewind check.** Get the location from the witch **first**, then go through Michel's warning | - | The quest step does **not** change back. His reveal is gated on the quest still sitting at DaVinci's step |
| NQ4 | **Regression.** Michel's other conversations: the Crypt, the demon, his prayers, the Montaillou quests | - | All unchanged. Only two replies on one node gained an action |
| NQ5 | Go to the Caverns and finish the act | - | The quest completes and pays its experience on arrival at Nostradamus' demesne, as before |

## 0.71.4 - Level 2's rout on the peaceful ending

One dialogue reply. Reaches a save already in the sanctum.

| # | Step | Say | Expect |
|---|---|---|---|
| RL1 | **The row that matters.** Take Sahar's ring, then watch the sanctum | `<Take the ring.>` | Any snakebreed or assassin still standing in Level 2 **walks east and leaves**. Before this they stood pacified in place forever |
| RL2 | Walk out through Level 1 and the Grove | - | Still empty, as in 0.71.2 |
| RL3 | **Sahar herself** | - | **Stays where she is, alive.** She is not in the roster, deliberately: removing her would flip `Snakebreed dead relay` and summon Brother Montgomerie as a side effect of accepting a ring |
| RL4 | **Regression.** Fight her instead and win | `<Draw.>` | Level 2 empties exactly as it did before this release. The death ending is untouched |
| RL5 | **Regression.** Check the ring, the Montaillou quest state and her balloon | - | All unchanged |

## 0.71.3 - Sahar's two lines

Dialogue only. Reaches a save already in the sanctum.

| # | Step | Say | Expect |
|---|---|---|---|
| SL1 | Reach Sahar as a **delivered** prisoner and read her opening without asking anything | - | It ends *"The Crown you came for is already over the mountains, if that helps you decide anything."* So the reason to go north is on screen before you can accept |
| SL2 | Take *"Then send me north"* immediately, asking no questions | - | The bargain now reads as a trade rather than as surrender to no purpose. The ring and the stand-down work exactly as in 0.71.2 |
| SL3 | Reach Sahar having **fought** your way in | - | Her opening ends *"I had wagons for this once, and sisters I could spare. You have spent both on your way in."* |
| SL4 | On that same character, look for a peaceful reply | - | There is still none, and that is deliberate. SL3 is the line that tells you why |
| SL5 | **Regression.** Ask her about the master, the Crown and the monks | - | All three answers unchanged |
| SL6 | **Regression.** Fight her | - | Unchanged, and her death still routs the garrison |

## 0.71.2 - Montserrat's peaceful route (issue #11)

One dialogue tree. Reaches a save already inside the sanctum.

| # | Step | Say | Expect |
|---|---|---|---|
| MP1 | **The row that matters.** Take the peaceful entry, reach Sahar, and take her ring | `<Take the ring.>` | The abbey **stands down**. Assassins and snakebreed stop being hostile, the Grove and Level 1 garrison walk off and vanish, and you can leave the way you came |
| MP2 | Walk out through Level 1 and the Grove after taking the ring | - | Nothing attacks. Before this release the garrison was still hostile and a delivered prisoner had no way through it |
| MP3 | **Regression.** Reach Sahar and fight her instead | `<Draw.>` | Unchanged: she fights, and on her death the garrison routs exactly as before |
| MP4 | **Regression.** Check you still receive the ring | - | `Sahar Ring` in inventory, once, and act 5's assassins still read it as safe conduct |
| MP5 | Check the Montaillou quest after taking the ring | - | Still advances, as before |
| MP6 | **Machiavelli.** Reach Sahar with Outwit 7 but without ever taking Machiavelli's task | - | The *"I carry Machiavelli's word"* reply **does not appear** |
| MP7 | Same, but after taking Machiavelli's task in the Temple District | - | The reply appears, on both her opening node and her delivered-prisoner node |
| MP8 | **The funnel.** Reach Sahar with Outwit 7 and Machiavelli's task taken, use the Machiavelli line | `I carry Machiavelli's word...` | She answers, and you can still ask her questions or say *"Then send me north"*. Before this release `<Draw.>` was the only reply and the ring was gone for good |
| MP9 | Same, as a **delivered** prisoner | - | *"Then send me north"* is offered on that node too, so the Outwit line costs nothing |

## 0.71.1 - the Cathedral summit (issue #10)

Dialogue trees plus one map part. The tree half reaches saves already in progress; the map half
needs a save that has not yet entered the Cathedral.

| # | Step | Say | Expect |
|---|---|---|---|
| CS1 | **The row that matters.** Join one order, go through the Cathedral summit, then join a second order and take its chapter-2 briefing | - | The briefing plays and the conversation ends normally. **No second trip to the Cathedral**, no empty room, no lost controls |
| CS2 | **Regression, and the one that must not break.** On a fresh character, join one order and take its chapter-2 briefing | - | The summit runs exactly as before: the cast is present, Javier speaks, you are sent to Montserrat |
| CS3 | Load the save attached to issue #10 and talk to the Wielder guildmaster | - | No warp to the Cathedral. That save already ran its summit, and the guard detects it from the Montserrat quest in the log rather than from the marker, which it cannot have |
| CS4 | **The wrong-scene fix.** On a character who has never entered the Cathedral, join the **Wielders** and take Cedric's briefing | - | **The Wielder scene**, not the Saladin or Templar one. Before this release the `if wielder` flag was lost in transit and the player got whichever scene the fallback pointed at |
| CS5 | Same for the **Inquisition** (Raphael) and the **Dark Wielders** (Relican) | - | Each order's own scene |
| CS6 | **Saladin.** Reach the summit as a Knight of Saladin | - | Jafar's Saladin summit, now reached because you hold Saladin rank rather than because every other test failed |
| CS7 | Check your quest log after the summit | - | The Montserrat quest belongs to **your** order. A Wielder should not be carrying `Knights Saladin Initiation/Travel to Montserrat` |
| CS8 | **Attributes window** | - | `Fixt Cathedral Summit Done` does not appear. It is a scripting variable with `Display In Attributes Window=0`, like `Fixt Undead Warning Given` |

## 0.71.0 - the ending slides

Dialogue and one map relay, in the endgame map. Needs a save that can reach the ending, or a
character taken through it. **0.70.0 must be uninstalled or overwritten** -- it put slides in
Nostradamus's tree, and this release takes them out again.

| # | Step | Say | Expect |
|---|---|---|---|
| ES1 | **The row that matters most.** Finish the game on any character | - | After Lord Javier's last line, one or more closing paragraphs appear, and then **the credits roll**. The credits live inside the new relay, so if they do not roll, nothing else about this release matters |
| ES2 | Look at the box the slides appear in | - | **No name and no portrait.** If it says *Nostrodomus*, the wrong tree is being spoken and 0.70.0 is still installed |
| ES3 | **Regression.** Watch Nostradamus's own prophecy and all four of Javier's lines | - | Unchanged, in the same order, same pacing. His tree is vanilla again apart from one previously-empty field |
| ES4 | **The soft-lock check.** Press escape out of one of the slides | - | The sequence continues and the credits still roll. Also try escaping Nostradamus's own prophecy, which stalled in vanilla |
| ES5 | Finish as a **Templar** who did **not** talk Ahriman to death | - | Javier swears the order; three tiers by rank. A Templar who has also killed Templars gets a different paragraph again, ending *"struck out by a hand nobody signed for"* |
| ES6 | Finish as a **Templar** who **did** talk Ahriman into dying | - | The order endures **without** a benefactor, and no record of it was ever written |
| ES7 | **The Wielders, three ways.** Finish (a) as a Wielder with the city intact, (b) having told Raphael where La Calle Perdida was, (c) having used Relican's ring | - | Three different paragraphs. (b) also fires an Inquisition slide, since you did them a service. (c) calls you Dark Lord of a place that no longer existed |
| ES8 | **The Horde, five ways.** Chum, Blooded, Champion, `Goblin Traitor`, and none of them | - | Highest standing wins, and the traitor paragraph beats all of them. Remember the titles accumulate: a Champion still carries Chum and Blooded, so the order of testing is what makes this correct |
| ES9 | **Enemy of the ...** Finish as an Inquisitor, Knight of Saladin or Wielder who has killed that faction's own | - | The hostile paragraph rather than the ordinary one. These are 0.47.0's titles, so they are earned by killing a member anywhere in the game |
| ES10 | **The Savage Heart.** Take Raylark's contract and finish; then on another character take it and kill him for the Khan | - | Two different paragraphs. A character who never took the contract gets neither |
| ES11 | **England.** Finish carrying `Servant of the Queen`, and separately `Grace's Regard` | - | One paragraph each, and **both** if you hold both |
| ES12 | Finish as a character who joined **nothing** and holds none of the fate titles | - | *"All four accounts survive in the archives, and not one of them is true."* And **only** that one -- if any other slide also fires, a gate in the no-allegiance chain is wrong |
| ES13 | **For later.** Record a line and save it as `<Node ID>.ogg` in `Fixt Ending Slides VOs/` | - | It plays, with no change to the mod. `vo_reach.py` will also start listing it, which cross-checks the filename |

## 0.70.0 - what became of your order

Dialogue and one map relay, in the endgame map. Needs a save that can reach the ending, or a
character taken through it.

| # | Step | Say | Expect |
|---|---|---|---|
| OE1 | **The row that matters most.** Finish the game on any character | - | After Lord Javier's last line, Nostradamus speaks once more about your order, and then **the credits roll**. The credits moved into the new relay, so if they do not roll, nothing else about this release matters |
| OE2 | Finish as a **Templar** who did **not** talk Ahriman to death | - | The white cross takes the hand from the eastern desert. Three tiers: sworn, banner-carrier, or near enough to Javier to be remembered as his |
| OE3 | Finish as a **Templar** who **did** talk Ahriman into dying | - | A different paragraph: the order endured **without** a benefactor, and *"they would never know how near a thing it was"* |
| OE4 | Finish as an **Inquisitor**, a **Knight of Saladin**, a **Wielder**, and a **Horde** character | - | One paragraph each, and the closing sentence changes with rank: two tiers for the Inquisition, Saladin and the Wielders, three for the Horde |
| OE5 | Finish as a character who joined **nothing** | - | *"every order would claim the Lion anyway"* |
| OE6 | **The soft-lock check.** Press escape out of one of the new slides | - | The sequence continues and the credits still roll. That slot was empty before this release |
| OE7 | **Regression.** Check Nostradamus's own prophecy and all four of Javier's lines | - | Unchanged, in the same order, with the same pacing. Only what happens *after* Javier changes |
| OE8 | **For later.** Record a line and save it as `<Node ID>.ogg` in `Nostrodomus Ending VOs/` | - | It plays, with no change to the mod. `vo_reach.py` will also start listing it, which cross-checks the filename |

## 0.69.1 - one heart each, graded by tier

Still needs a save that has not loaded the Mountain Pass. These replace the drop halves of RT1 and
TC1.

| # | Step | Say | Expect |
|---|---|---|---|
| TG1 | Kill a good number of **basic** Rock Titans | - | A **sphere** about one in four, worth **100** now rather than 200. **No crystal** |
| TG2 | Kill **Tough** ones | - | A sphere about one in three. Still no crystal |
| TG3 | **The row that matters.** Kill **Super** ones | - | A sphere about one in two, **and** a crystal about one in four -- so roughly one Super in eight leaves **both**, which no other titan can |
| TG4 | Sell one of each | - | Sphere **100**, crystal **200**. The sphere now matches all four Stone Hearts and Lucius' Mneme; the crystal is double, as the rarer organ |
| TG5 | Add up a dozen kills per tier | - | Rising roughly 25, 33 and 100 gold expected per kill against 100, 130 and 160 HP |
| TG6 | **Regression.** Check XP and the ordinary loot | - | 1509 XP and the same gold and spirit charge on all three, untouched |
| TG7 | **Regression.** Andre's errand in Toulouse | - | Still wants the four named Stone Hearts. Neither of these stones is one of them |

## 0.69.0 - the Titan Crystal

Monster cans reach only creatures the game creates after you install, so this needs a save that has
not yet loaded the Mountain Pass. 0.68.0's RT rows cover the sphere; these cover the crystal.

| # | Step | Say | Expect |
|---|---|---|---|
| TC1 | Kill **basic** Rock Titans in the Mountain Pass until one drops a crystal | - | Roughly **one in four** leaves a **Titan Crystal**, beside the gold and spirit charge |
| TC2 | **The row that matters.** Look at it in your inventory | - | **Green over the whole icon**, not green at the edges and violet in the middle. The whole-image recolour is the point of this release; a partial one would look exactly like a bug |
| TC3 | Look at it on the ground before picking it up | - | Its own model, `TitanCrystal_PU`, used by this item alone and never displayed in the game before |
| TC4 | Sell it | - | **200 gold**, the same as the sphere and the Expensive Gem |
| TC5 | **Regression.** Kill the Tough and Super tiers | - | The **sphere** as in 0.68.0, blue, and **no crystal**. Each tier drops one stone, not both |
| TC6 | **Regression.** Lucius' Mneme, from Toulouse | - | Still **violet**, unchanged. It shares the original icon; only the loot copy was recoloured |
| TC7 | **Regression.** Check every other inventory icon you own | - | Unchanged. An identity recolour reproduces all 259 of the game's icons byte for byte, both planes included |

## 0.68.0 - the Titan Sphere as titan loot

Monster cans only reach creatures the game creates **after** you install, so this needs a save that
has not yet loaded the Mountain Pass, or any other map with Rock Titans in it.

| # | Step | Say | Expect |
|---|---|---|---|
| RT1 | Kill Rock Titans in the Mountain Pass until one drops a sphere | - | Roughly **one in four** of the Tough and Super tiers leaves a **Titan Sphere** on the ground, beside the gold and spirit charge they already drop |
| RT2 | **The row that matters.** Look at it on the ground before picking it up | - | Its own model, not the generic gem the stone hearts use. `TitanSphere_PU` has never been displayed in the game before |
| RT3 | Pick it up and find it in your inventory | - | **Blue**, under **Miscellaneous**, not under Quest Items. The four Stone Hearts are the amber version of the same shape and stay amber |
| RT4 | Sell it | - | **200 gold** before barter, vanilla's own value. For scale: a wolf pelt is 10, a high-quality pelt or a lava troll hide 25 |
| RT5 | **Regression.** Kill the basic `Rock Titan Blue` tier | - | Gold and spirit charge as before, and **no sphere**. Only the two higher tiers drop it |
| RT6 | **Regression.** Finish Andre's errand in Toulouse with the real hearts | - | Unchanged. He wants `The Stone Heart of Lethos` and the other three by name; a Titan Sphere is not one of them and never was |
| RT7 | **Regression.** Check XP from a rock titan | - | 1509, unchanged. The drop was added beside the XP action, not in place of it |

## 0.67.0 - who stole the relic from the mosque

Dialogue only, so any save works. Amir is at the tents in the Gate District.

| # | Step | Say | Expect |
|---|---|---|---|
| AM1 | Talk to Amir, take *"Where are you from?"*, then *"What is this important matter?"* | - | His account of the theft from the mosque, and a new option: **"Do you know who is responsible?"** |
| AM2 | Take it | - | **With voiceover.** *"Unfortunately, we do not know. Our enemy must wield powerful sorcery to overcome the wards we placed around the mosque. We fear that even the Cathedral of Barcelona may be vulnerable to whoever or whatever is targeting the relics."* |
| AM3 | **The row that matters.** Click through his answer | - | You land back on *"Now, what else would you like to speak about?"* and can carry on. His answer already carried its own way out |
| AM4 | Take *"Goodbye"* from his answer instead | - | The conversation closes normally |
| AM5 | Return to the subject later through the hub | - | The option is still there. The route to that node is repeatable, so this is not a one-time question |
| AM6 | **Regression.** Take the two replies that were always on that node | - | *"I have other questions"* still reaches his hub, *"Goodbye"* still closes |

## 0.66.0 - the order the Inquisition never gave

Needs an **Inquisitor** character who has finished the induction and been to the cathedral summit,
and who has **not yet reached Montserrat**. Dialogue only, so any such save works.

| # | Step | Say | Expect |
|---|---|---|---|
| IQ1 | After the summit, return to Raphael in the Chambers of the Inquisition | - | A new option on his return hub: **"What would you have me do about Montserrat?"** |
| IQ2 | Take it | - | **With voiceover.** *"To the north is the Abbey of Montserrat... I wish you to head north to the abbey and determine what has happened."* |
| IQ3 | **The row that matters.** Check your quest log | - | **Investigate the fate of Montserrat** is now active. Before this release no node in the game could start it |
| IQ4 | Check **Aid Sir Auric** in the log | - | Failed. The Inquisition order replaces the Templar initiation, and `321` is what fails it |
| IQ5 | Go to Montserrat, speak to Brother Montgomerie, then come back to Raphael | - | The new option is **gone** (Montgomerie advances Javier's quest past the state the option is gated on) and the existing report option is there instead |
| IQ6 | **Regression.** Take the report option and finish the thread | - | Unchanged. `330 return from montserrat` already completes the quest this release can finally start |
| IQ7 | **Regression, non-Inquisitor.** Talk to Raphael as a Templar or unaffiliated character | - | No new option. It is gated `Inquisitor IS`, the same requirement its neighbour uses |
| IQ8 | Ask twice in the same window, if you can | - | Harmless. Re-activating a state that is already current is a no-op, and a failed quest cannot fail twice |

## 0.65.0 - Michel's answer about his own face

Dialogue only, so any save works. Brother Michel is in Montaillou, in the house Andre the titan
stands outside.

| # | Step | Say | Expect |
|---|---|---|---|
| BM1 | Talk to Michel and take *"You're a demokin, aren't you?"* | - | His answer as before, and a new option among the replies: **"Is that why you pray in private?"** |
| BM2 | Take it | - | **With voiceover.** *"One of the reasons why I prefer to pray in private, away from the cold stares and sneers of strangers. All my life I have strived to overcome the burden of my heritage - it took extraordinary...patience to endure the tests for knighthood, made all the more difficult because of my appearance."* |
| BM3 | **The row that matters.** Click through his answer | - | You land on *"You are a good person, and I can only wish there were more in this world like you. Is there something I can help you with?"* and can carry on. Not dropped out of the conversation |
| BM4 | **All four variants.** Repeat BM1 on a human, on an Inquisitor, on a Sylvant or Feralkin, and on a demokin Knight or Inquisitor | - | The new option is on every one of the four. They are chosen by race and order, and only one is reachable per character |
| BM5 | **Regression.** Take the other replies on that node | - | Unchanged: the Montserrat quest hands over, the sympathetic one and the Lucius one still reach their own answers, the hostile one still annoys him |
| BM6 | **Regression, karma.** Take the new reply and check your karma did not drop | - | It fires `Good karma`, which is what both of its neighbours fire |

## 0.64.0 - what they say when you attack them

**A can edit only reaches a character spawned after you install it**, so each row needs a save that
has not yet loaded that NPC's map. Torquemada, Raphael, Cedric and Shakespeare are act 1; Joan is act
4.

**AT, not AB.** The 0.26.0 Mongol-camp rows already own `AB1`-`AB7`, and this section shipped with the same prefix. Renamed here; two different releases answering to one row number is how a pass gets recorded against the wrong thing.

| # | Step | Say | Expect |
|---|---|---|---|
| AT1 | **The row that matters most.** Walk into the Temple District at all | - | **No crash.** Torquemada's node id ends in a space and a can naming a node is matched byte-exactly; getting it wrong is a load-time crash, not a missed line **PASSED** -- *"temple district loads"*, 2026-10-16, on 0.64.0 verified deployed (`'1000 attack torquemada '` read back from data.dat with its trailing space) |
| AT2 | Attack Torquemada | - | A balloon over him: *"Arrogant fool! Guards! Restrain this heretic!"* **With voiceover** |
| AT3 | Attack Cedric Alsen in La Calle Perdida | - | *"Wielders, to me! La Calle Perdida is under attack! The intruder must not leave here alive!"* |
| AT4 | Attack Joan of Arc on the Doomed Plateau | - | *"So be it, monster. We will send you back to the fires of perdition."* |
| AT5 | Attack Raphael in the Temple District | - | *"To the hellfire with you, heathen!"* |
| AT6 | Attack Shakespeare in the Port District | - | *"Time to make an honorable retreat rather than face a dishonorable foe!"* He cannot actually retreat; nothing in this engine can |
| AT7 | Let one of them drop combat and provoke the same character again | - | The line plays **once**. The transition is `Trigger=First Time`, which is what Brother Michel's uses |
| AT8 | **Regression.** Talk to all five normally, before attacking anything | - | Their conversations are unchanged. Only the combat slot was touched |
| AT9 | **Regression.** Take Joan as an ally into the Crypt and fight beside her | - | Her combat banter from 0.56.0 still plays |

## 0.63.0 - the spirit's name

All of this is dialogue except DaVinci's line, so it works on any save. The spirit conversation opens
from the skill tutorial at the start, and again from every map scene and pickup that calls your
spirit.

| # | Step | Say | Expect |
|---|---|---|---|
| SN1 | Open a conversation with your spirit and reach its hub, *"do you have other questions for me, or can we resume our journey together?"* | - | A new option, **"What is your name?"**, above *"I tire of your counsel"* |
| SN2 | Take it | - | **With voiceover.** Elemental: *"I am Armati, a divine spirit, one of the amesha spentas of fertility of the earth."* Demonic: *"Moi? I am the patron saint of discontentment... know me as Saurva."* Beast: *"Far to the east I was called Raiju, the thunder beast..."* |
| SN3 | **The row that matters.** Click through the answer | - | You are **back at the hub**, able to ask the next question. Not dropped out of the conversation, and not stuck with the controls locked |
| SN4 | **Beast spirit only.** On the hub, take **"What of good and evil?"** | - | *"Such concepts of good and evil are unknown to animals... mortals that fail to achieve perfection in life, return as animals in their next life to help the balance."* With voiceover, then back to the hub |
| SN5 | On the other two spirits, count the hub's options | - | **Six**, not seven. Only the Beast has the good-and-evil answer recorded |
| SN6 | **Regression.** Ask the three questions that were always there | - | Unchanged, and each still returns you to the hub |
| SN7 | **Regression, inside a scene.** Trigger a spirit scene that locks your controls (a mana pickup, or a cave warning), ask the name there, then leave through *"Thank you, spirit. Let's continue on."* | - | Your controls come back. The new answers exit through the hub's own goodbyes, which already end the sequence |
| SN8 | **DaVinci, needs a save that has not been to Montaillou's hamlet.** Stand near him while he works on the flying machine and listen to the rotation | - | Five lines become six, the new one being *"Oh, there is so much damage...Where to begin?"* |

## 0.62.1 - the surcharge Alvaro never charged

Needs a **non-human** character (Feralkin, Sylvant or Demokin) with **under 10 gold**, which is what
gates the beg option. TS6 needs a save that has not yet entered the Crossroads.

| # | Step | Say | Expect |
|---|---|---|---|
| TS1 | Talk to Alvaro and take *"Can you spare some coin for a poor traveller?"* | - | *"You have some nerve begging from me, you tainted lout! Be off with you!"* |
| TS2 | Note the price of something in his shop **before** begging, then beg and reopen the shop | - | The same item is **15% dearer**. Before this release begging cost nothing at all |
| TS3 | **The row that matters.** If the beg option is still offered, take it again and reopen the shop | - | Prices **unchanged from TS2**. The surcharge is once per character, and the vanilla gate that would have stopped a second beg is the checker that was missing |
| TS4 | On a **high-karma** non-human, do TS2 against his special stock | - | The 15% lands there too. Vanilla's relay named only the ordinary store |
| TS5 | On a **Horde-sworn** non-human, do TS2 | - | The 15% lands on the Horde store as well, so his 1.5 becomes 1.65 |
| TS6 | **New save only.** Beg once, leave the conversation, talk to him again | - | *"What *you* want now?"* and **no beg option**. That greeting has never been reachable at the Crossroads |
| TS7 | **Regression, human character.** Beg | - | *"What do you think I am running here, a charity?"* and **no price change**. The surcharge is the non-human branch only |
| TS8 | **Regression.** Shop as a non-human who has **not** begged | - | Normal prices. Nothing applies until you ask him for money |

## 0.62.0 - the druid finale

Needs a save that has **not yet reached** the Crossroads-to-England road in act 6, because a new
trigger in a map only reaches saves that have not entered that map. DF8 is separate and needs any
save with the **Beast** spirit.

| # | Step | Say | Expect |
|---|---|---|---|
| DF1 | Leave the Crossroads siege, cross the road map and walk up to the portal at the far side | - | Your spirit's summoning effect plays, the spirit appears beside you, and your controls lock |
| DF2 | Listen | - | The finale, **with voiceover**, in your own spirit's register. Beast: *"Now the wolf has shed its false coat"*. Demonic: *"...placing the world in *check*. Perhaps we should pursue with haste before he declares *mate*"*. Elemental: *"Now our *true* adversary has moved against us directly"* |
| DF3 | **The row that matters most.** Take any reply through to its end | - | The spirit plays its disappear animation and **your controls come back**. This scene runs inside a non-interactive sequence and four of its exits ended nothing |
| DF4 | Elemental only: take *"Do you know the identity of our adversary?"* | - | Two more nodes, the Daeva and the Disjunction, then three karma replies |
| DF5 | Elemental only: from there take *"Agreed, we must pursue our enemy and recover the relics."* | - | *"Your valor inspires strength and hope within me, rivaling even King Richard's courage."* Vanilla pointed this reply at a node that does not exist in that tree |
| DF6 | Beast only: take *"Agreed, we must pursue our enemy and recover the relics."* | - | *"Let us continue our hunt for the truth."* **Not** *"Be wary! Such instincts have led many to ruin"*, which is what both replies used to fire |
| DF7 | After the scene, walk out of the area and back to the portal | - | Nothing fires a second time |
| DF8 | Click the portal | - | You relocate to the English Shrine as before |
| DF9 | **Regression, any save with the Beast spirit.** Talk to it, work to its introduction (*"I am a spirit that has lived in your family for generations"*) and take *"I tire of your counsel. Begone."* | - | *"Stay cautious and trust your senses."* Vanilla named a node the beast tree does not have, so the dismissal answered with nothing |
| DF10 | **Regression.** Check your quest log on that road | - | *"The Druid force is falling back west through the crossroads, and the True Cross is going with them. Follow it."* unchanged from 0.32.0 |

## 0.61.0 - the Divine Ones

Needs the Demonic spirit, and the wererat cave scene where he explains the Daevas.

| # | Step | Say | Expect |
|---|---|---|---|
| DV1 | Ask him about the Daevas and hear the lecture out to its last part | - | A new third option: *"You keep saying *so-called* Divine Ones. What are they?"* |
| DV2 | Take it | - | 414 KB of him on the Ahura Spentas, the Cherubim and the Ombwiri, ending *"if you ask me, which you did"*. **With voiceover** |
| DV3 | From there, ask *"What is a Daeva?"* | - | It loops back into the Daeva explanation, which runs on to its last part again. No dead end |
| DV4 | **The row that matters most.** Take *"I've heard enough"* from the Divine answer | - | The scene ends and your controls come back. This conversation runs inside a non-interactive sequence, and every exit the new path can reach has to fire `end spirit nis` |
| DV5 | **Regression.** Count the options on his Divine answer | - | **Two**, not three. Vanilla had two identical *"What is a Daeva?"* replies and the second led to a node that does not exist in his tree |

## 0.60.7 - the horse stops following people

| # | Step | Say | Expect |
|---|---|---|---|
| HR36 | **The report.** Stand near the horse, then walk away across the camp | - | It stays where it is. It does not trail you, and it does not trail your companion either |
| HR37 | Watch it for a while | - | It still shifts about its own small area. The patrol was never the problem and is untouched |
| HR38 | **Regression.** Click it, ten times; then hit it | - | Whinnies, the tenth line, and Alvaro still objects. None of that moved |
| HR39 | **The save-reaching half.** On a character whose horse already follows, trade with Alvaro | - | It settles and stops following from that moment |

## 0.60.6 - the crash 0.60.5 shipped

| # | Step | Say | Expect |
|---|---|---|---|
| HR33 | **The report.** Enter the Crossroads | - | It loads. 0.60.5 died here with a DataCrash about an unexpected `{` while parsing `CSkeletonAI`  **PASSED** -- *"works"*, 2026-10-15 |
| HR34 | Then everything the horse was supposed to do: it wanders, it will not swing, it whinnies, the tenth click quotes Mister Ed | - | All of it, unchanged from what 0.60.5 intended  **PASSED**, which carries HR22, HR26 and HR29 with it |
| HR35 | **Regression.** Any other map that was fine before | - | Fine. The broken file was new in 0.60.5 and is referenced only by the horse |

## 0.60.5 - the horse wanders and cannot swing

| # | Step | Say | Expect |
|---|---|---|---|
| HR28 | **The report.** Provoke it however you can: hit it, let a wolf at it, fight beside it | - | It never swings, and the wrong model never appears |
| HR29 | **The half that was asked for second.** Watch it for a while | - | It still **moves**: shifts, turns, wanders its little radius. Only the attack was taken, not the behaviour around it |
| HR30 | **Regression.** Click it, ten times | - | Still whinnies, still says its line on the tenth |
| HR31 | **Regression.** Hit it on purpose | - | Alvaro still turns on you |
| HR32 | **The save-reaching half.** On a character whose horse was already standing there, trade with Alvaro, then provoke it | - | Same: it wanders, it will not swing. The shop replies swap its behaviour for the de-fanged copy |

## 0.60.4 - the horse has a voice

| # | Step | Say | Expect |
|---|---|---|---|
| HR22 | **New character.** Click the horse | - | It whinnies: a balloon over it, one of four lines, and **no attack**. Before this release the click swung at it |
| HR23 | Click it a few more times | - | The line varies. Four of them, picked at random, the way the Montaillou chickens work |
| HR24 | **The save-reaching half.** On a character whose horse was already standing there, trade with Alvaro, then click the horse | - | Same: it whinnies. The shop reply hands it the interaction with `CAddAIAction`, beside the pacifier from 0.60.2 |
| HR25 | **Regression.** Attack it on purpose from the attack cursor, and check Alvaro | - | You can still hit it, and he still turns on you. Only the **default** click changed |
| HR26 | **The tenth click.** Click it ten times | - | The tenth balloon reads *"A horse is a horse, of course, of course"*. Then it goes back to whinnying, and the tenth after that says it again |
| HR27 | Walk away, come back, keep clicking | - | The count carries on where it left off rather than restarting. `CSeriesAction` keeps its index per instance, and the instance is in your save |

## 0.60.3 - Fernand by name

| # | Step | Say | Expect |
|---|---|---|---|
| FN13 | **New character.** Reach the dying sailor on the Port District docks and look at the name over him, then at the combat log | - | **Fernand Desoto**, not Sailor. Before this release his template still carried the generic name |
| FN14 | Take him as a companion and get into a fight | - | The log names him Fernand Desoto on every line about him |
| FN15 | **The limit, and it is expected.** An existing save that already has him | - | He stays "Sailor". A character template is read when the entity is created, so a man already standing in your game keeps the name he was made with |
| FN16 | **Regression.** Look at the other sailors: the mute one, the crew on the ship, and Juan's body | - | All still "Sailor". Only his own template changed, and the shared ship-sailor template was deliberately left alone |

## 0.60.2 - the cart horse is a horse

0.45.0's `HR9` asked whether the horse's unstripped AI would look bad enough to want a patch. Play
answered: it attacks first, and swinging breaks its model.

| # | Step | Say | Expect |
|---|---|---|---|
| HR17 | **New character.** Reach the Crossroads and walk up to the merchant's camp | - | The horse stands by the cart. It does **not** approach you, does not attack, and your companion ignores it **PASSED** -- *"the horse is calm now"*, 2026-10-14 |
| HR18 | **The save-reaching half.** On a character that already met the hostile horse, trade with Alvaro once | - | It settles from that moment: no more charging, and the companion loses interest. The pacifier rides on his shop replies because dialogue is read fresh and map entities are not **PASSED in effect.** The report did not say which half delivered it, fresh spawn or shop repair, so this row is still worth walking deliberately on a save that had the hostile horse |
| HR19 | **The model.** Watch it for a while, with a companion beside you | - | It stays a horse. The "granny model" was the engine falling back when it asked for an attack animation the horse does not have; with nothing to attack it never asks |
| HR20 | **Regression.** Hit the horse yourself | - | Alvaro still turns on you. The damaged script that 0.45.0 put on it is untouched |
| HR21 | **Regression.** Buy and sell with Alvaro, including as a Goblin Horde character | - | The shop works exactly as before, on all three of his shop replies. The pacifier was added in front of the merchant window, not in place of it |

## 0.60.1 - the Montserrat briefing can always end

**This is a soft lock we shipped**, reported as issue #7. It needs a character at the act-1
Montserrat send-off in the Church, on any faction path that plays that scene.

| # | Step | Say | Expect |
|---|---|---|---|
| LJ1 | **The report.** Reach the Montserrat briefing, and when the conversation opens ask *"Before I go, tell me about the Sacred Lance."* | - | He explains the Lance. Say you will go and **the scene ends**: his farewell, the screen fades, controls come back and you are in the Temple District. Before this release the gears spun forever |
| LJ2 | Same run, watch the gear icon | - | It clears. If it is still spinning after the fade, the relay did not fire |
| LJ3 | **Regression, the main path.** Take *"I am ready to depart for Montserrat."* straight away | - | Unchanged, exactly as it always worked |
| LJ4 | **Regression, the vanilla detours.** Ask about the Crown of Thorns and about the relics, then depart | - | Both still loop back to the directions node and the scene still ends |
| LJ5 | Check the Lance text itself | - | Unchanged. Only where the reply goes changed, and no line in the tree was rewritten |
| LJ6 | Afterwards, talk to Javier again in the Temple District | - | Normal return dialogue. The quest is live and nothing about the knighting or the faction paths moved |

## 0.60.0 - Shakespeare in the Wilderness

**Needs a character who has not been to the Crossroads yet** -- two new level parts, and a map's
entity list is frozen into a save on first entry. He appears only once the **Muse** quest is
complete.

| # | Step | Say | Expect |
|---|---|---|---|
| SW1 | Recover Shakespeare's muse from Shylocke, then travel to the Crossroads from Barcelona | - | He is standing on the road a few steps in, west of where you arrive |
| SW2 | Talk to him | - | *"And enter the hero, stage right!"* -- he is visiting your battle sites to research a play. **With voiceover** |
| SW3 | Talk again | - | The pitch: **Richard II**, named for you, *"a tale whose ending *you* will complete"*, and two replies |
| SW4 | Take *"I'm pleased and flattered"* | - | *"Oh joyous moment... You must return later and I will reveal to you the opening scene of your play!"* |
| SW5 | Talk to him after that | - | *"The fruit of the tree is too young and not yet ripe for the picking."* Every time, for good -- the game contains no opening-scene node, so this is the honest end of the thread |
| SW6 | **The row that was broken before it shipped.** On a different character, take *"This place is too dangerous for you. Return to Barcelona."* | - | He says farewell **and goes**: he stops being talkable, fades out over a second and a half, and is gone. Before this release the reply had no action and he would have stood there forever |
| SW7 | After sending him home, leave the Crossroads and come back | - | Still gone. The generator is switched off too, so he does not respawn |
| SW8 | **Regression.** Visit his house in the Port District | - | Everything there is as it was: the muse thanks, the debt conversations, the arbitration. One action was added to his whole tree and no line was changed |

## 0.59.0 - the spirit warns you about the undead

**New character, or at least one that has never entered Darkwood Cave** -- the trigger is a new level
part, and a map's entity list is frozen into a save on first entry. It fires **once per game**, on
its own scripting variable.

| # | Step | Say | Expect |
|---|---|---|---|
| UE1 | Enter Darkwood Cave from the Woodcutter Forest and walk west | - | A few steps in, the screen takes over: your spirit appears beside you with its own summoning effect, says its line, and vanishes again |
| UE2 | Listen | - | *With voiceover.* Beast and Elemental: *"I sense abominations... unliving creatures animated by dark spirits."* Demonic has its own: *"Die by their hands and you'll join them in unlife. Do *try* and avoid dying, mmm?"* |
| UE3 | **The row that proves the spirit branch.** Play a character of each spirit | - | Each gets **their own** recording and their own summoning effect, Beast / Demonic / Elemental. The same three-way test the wererat cave scene uses |
| UE4 | Note where it fires | - | **Before** the first undead, not on top of them, and not as the map loads. It sits 350 units past the arrival pad and 339 short of the nearest skeleton generator |
| UE5 | **Once only.** Leave the cave and come back; find undead elsewhere | - | It does not play again, anywhere. It is guarded by a scripting variable that is set the first time, exactly as the first-mana-pickup scene is |
| UE6 | Watch the end of it | - | Controls come back, the spirit plays its Disappear and is gone. Anything left standing in the cave means the cleanup did not run |
| UE7 | **Regression.** Pick up a spirit-mana charge for the first time on a fresh character | - | The *mana* scene still plays normally. The new can is a copy of it and must not have disturbed it |
| UE8 | **Regression.** Finish the darkwood errand | - | Unchanged. Nothing else in the cave was touched: every other level part is byte-identical to vanilla |

## 0.58.1 - the gift, where the detector was meant to be

Still needs a **brand-new character**. Three faults from 0.58.0, each with its own row.

| # | Step | Say | Expect |
|---|---|---|---|
| GF9 | New game. Finish the opening conversation and then **walk north with him** | - | The gift scene fires **partway up the walk**, not the instant the goodbye closes. Roughly 500 units along **PASSED** |
| GF10 | **The row the report is about.** Listen | - | *You hear it.* 25 seconds of DaVinci in the male recording, 22 in the female. Silence here means the speaker still is not resolving **PASSED** -- *"it worked"*, 2026-10-13 |
| GF11 | Watch him while it plays | - | He is **still beside you**, on the walk. The scene sits short of the courtyard trigger that releases him, so he should not be strolling or bantering yet **PASSED** |
| GF12 | On a male character, read which line you got | - | *"Signore!"*, and the male text. Before this release the gender read happened in a context with no instigator and every character would have fallen to the female line |
| GF13 | Open the bag afterwards | - | The icon flashes, one extra Potion of Healing, two in total. Unchanged from 0.58.0 |
| GF14 | **Regression on vanilla's sequence.** After the courtyard | - | He strolls and banters as he always did, and the faction quest and the opening autosave both still happen. The goodbye reply kept all three of its own actions and only gained the arming |
| GF15 | Dawdle: finish the talk, wander back toward the city gate, then go north later | - | The scene still fires when you eventually cross that stretch. The detector stays armed; it is `Trigger Only Once=1`, not time-limited |

## 0.58.0 - DaVinci's parting gift

**This needs a brand-new character.** The scene is a new level part in the Gate District, and a map's
entity list is frozen into a save the first time that map is entered. On any existing character
nothing will happen, and that is not a bug.

| # | Step | Say | Expect |
|---|---|---|---|
| GF1 | New game. Play the opening until DaVinci sends you off to meet the factions | - | After *"Before you go, I advise you to explore this city..."* closes, he opens a second scene: *"Signore! Oh, how could I have forgotten? I have something for you!"* **with voiceover** -- the recording is vanilla's own **PASSED** (in 0.58.1's placement) |
| GF2 | Same on a **female** character | - | *"Signora!"*, and the wording differs through the whole line. The check tests for Male and falls to female, so a wrong gender shows up as a female character hearing *"Signore"* |
| GF3 | Close the scene and open the bag | - | The inventory icon flashes, and there is **one more Potion of Healing** than the kit gave you. Two in total |
| GF4 | **Regression.** Check the rest of the starting kit | - | Unchanged: the weapon or bow the kit rolls for your build, infinite arrows and bolts, and the kit's own single healing potion. The gift relay was added beside that one, not into it |
| GF5 | **The one that catches a repeat.** Finish the scene, keep playing, come back and talk to him | - | No second gift and no second potion. The relay is `Trigger Only Once=1` and deactivates itself, and nothing in the tree points at the node that fires it |
| GF6 | Check the quest log and the autosave | - | *DaVinci Tells You to Join A Faction* is active and the opening autosave still happened. The gift was added to that reply's action list, not in place of it |
| GF7 | Watch him after the scene | - | He carries on -- walks off, banters, is talkable. Both scenes end on `CSendAIDoneMessage{Target=DaVinci}`, which is what releases his AI; if he stands frozen, that message is not landing |
| GF8 | Any **existing** save | - | Nothing. Expected, and the reason GF1 says new game |

## 0.57.10 - he arrives on the beat and sounds like himself

Two reports on 0.57.9, both accepted. **The lines are the point of this release**, so these rows are
read-it-and-judge rows, not mechanism rows.

| # | Step | Say | Expect |
|---|---|---|---|
| TR35 | Seat the ring and watch the screen, not the text | - | He teleports in **about half a second** after it seats, while the paragraph about the ring is still up, and the balloon *"Ah! Do not move it, let me *see*!"* lands a second later **PASSED** |
| TR36 | Talk to him there | - | Three sentences, not eight: *"I felt that through the floor and I knew! <He pats the hull twice.> The turret will turn now..."* **PASSED** |
| TR37 | **The judgement row.** Read it next to any vanilla DaVinci line, say his *"There! It is complete."* or *"Bravisimo!"* | - | It should sound like the same man. If it still reads like a narrator rather than Leonardo, say so and it gets cut again. **PASSED** -- *"it works"*, 2026-10-13 |
| TR38 | Finish at the tank, talk to him there, then go up and talk to the workshop DaVinci | - | **The two do not repeat each other.** The chamber line is about feeling it through the floor; the workshop line reaches for the spirit's temper instead |
| TR39 | **Regression.** Hand the gear to him in the chamber instead, if you kept him there | - | `902` still plays, still has *"Hold the lamp"*, which is his own phrase and was kept, and is now about a third shorter |

## 0.57.9 - he comes back for it

**This one reaches an existing save.** Nothing in it is a map part: the whole scene is actions on a
dialogue reply, and dialogue is read at conversation time. A character who has already been in the
chamber, and already watched DaVinci teleport out of it, gets this.

| # | Step | Say | Expect |
|---|---|---|---|
| TR30 | Seat the ring at the tank and stay in the room | - | About two and a half seconds later DaVinci **teleports back in**, at his old spot by the door, and a balloon over him reads *"Do not move it yet. Let me see."* **PASSED** (0.57.10's wording and 0.5s timing) |
| TR31 | Talk to him there | - | *"I felt that through the floor. It seated true..."* -- the root eased, the turret that will turn when something in it is willing, the half he cannot see. Nothing is taken and nothing is paid **PASSED** |
| TR32 | **The one that catches a half-restored NPC.** Walk up to him and check he is solid and clickable | - | Fully opaque, not a ghost, and the conversation opens. He was faded to zero opacity on his way out, so a silhouette you cannot talk to means the fade or the specifier swap did not land **PASSED** -- he is solid and the conversation opens |
| TR33 | Talk to him again, then leave the chamber and come back | - | He is still there and still says it. He does not teleport out again -- the leave relay is spent |
| TR34 | Go upstairs and talk to the workshop DaVinci | - | 0.57.8's reaction is still offered. Two of him being pleased is intended; the chamber one is the scene, the workshop one is the fallback for anyone who finished the quest before this release |

## 0.57.8 - he looks the work over

The tank ends the quest; this is the beat after it. **Gated on the quest being completed rather than
on a marker, so it works on any save.**

| # | Step | Say | Expect |
|---|---|---|---|
| TR25 | Seat the ring at the tank, then go up and talk to DaVinci | - | *"Your ring is on the shaft. I leaned on it, as instructed."* opens his inspection: the root eased, the turret that will turn when something in it is willing, and the half he cannot see yet |
| TR26 | Read what he calls the missing half | - | **a spirit**, not a soul. Lowercase, matching his own lines about the spirit gem |
| TR27 | Before finishing the quest, check the same greeting | - | **No such reply.** It is gated on the quest being complete |
| TR28 | Ask him again later | - | He says it again. It is a reflection on his machine, not a one-time cutscene, and nothing is paid twice |
| TR29 | **Regression.** Find his vanilla line about a dark nature growing in you | - | *"There is a sinister taint in your **soul** that you must restrain"* -- unchanged. Only my own line was reworded |

## 0.57.7 - the ring is seated where the tank is

Reported from play: the quest ended in the workshop, ten feet from the engine that cut the ring, and
the tank never came into it. **Dialogue only, any save.**

| # | Step | Say | Expect |
|---|---|---|---|
| TR19 | **The report.** Buy the gear, then offer it to DaVinci **in the workshop** | - | *"No. Not to me, to it."* He **does not take it**, the quest does **not** complete, and he tells you the instrument knows the way down |
| TR20 | Check your pack and quest log after `TR19` | - | **You still have the gear** and the quest is still open. This is the row that proves he declines rather than silently accepting |
| TR21 | Go down through the Viola Organista and offer it to him **in the chamber** | - | `902` plays, the fitting scene with the lamp, the quest completes and the experience arrives |
| TR22 | Or ignore him and fit it at the **tank** | - | `(look at where the ring would go)`, then `(fit the rotary gear into the turret ring)`, same completion and the same reward |
| TR23 | Make sure the instrument still works more than once | - | It does, and it is ungated: the chamber must stay reachable, or declining in the workshop would strand the quest |
| TR24 | Carry the gear a long time, doing other quests, then try either ending | - | Both still offered. The gate now asks only whether you hold the gear, where before it also required the quest's current state to be the one the engine set |

## 0.57.6 - the tank stops taking the gear from passers-by

Reported from play: **the gear vanished on entering the chamber**, DaVinci's hand-over scene never
happened, and no experience arrived. All three from one cause. **Dialogue only, any save.**

| # | Step | Say | Expect |
|---|---|---|---|
| TR13 | **The report.** Walk into the secret chamber carrying the gear and let the tank's box open by itself, then click through it the way you would dismiss it | - | **You still have the gear.** The only options are *(look at where the ring would go)* and *(leave it as it stands)*, and neither costs anything |
| TR14 | Choose *(look at where the ring would go)* | - | `3 Fixt the empty shaft`: the ring's seat, keyed, oiled and empty. **Then** the fitting is offered |
| TR15 | From there, choose *(fit the rotary gear into the turret ring)* | - | The ring seats, the quest completes, the experience is awarded where the marker exists |
| TR16 | From there, choose *(not yet)* | - | Nothing happens and you keep the gear. This is the row that proves the second step is a real decision |
| TR17 | With the gear, hand it to DaVinci instead | - | His hand-over scene plays as before. **The tank must not have eaten the gear first**, which is what made this look like two bugs |
| TR18 | `python tools/auto_open_risk.py` | - | Passes, and allow-lists exactly one node: Relican's summoning ring, whose own text asks the question |

## 0.57.5 - the award, put back the way it works

0.57.4's award paid **nobody**, not just old saves, so this is the row to run first on any character.

| # | Step | Say | Expect |
|---|---|---|---|
| TR9 | On a character whose **first** visit to the chamber or workshop is after installing, hand in or fit a rotary gear | - | The experience arrives. 0.57.4 paid zero here, which is worse than the bug it tried to fix |
| TR10 | Check your purse | - | **No coin.** This quest pays experience or nothing, by design |
| TR11 | On the shorted save | - | **Still nothing, and it cannot be fixed.** Every working form of the award names a room entity, and that room was frozen into the save before the entity existed |
| TR12 | `python tools/validate.py` | - | Passes on 705 files |

## 0.57.4 - the reward arrives, and the ring goes in

Reported from play: the chamber hand-in took the gear, completed the quest and **paid nothing**.
**Both halves of this are dialogue, so both work on the save you are playing** -- including the one
that was already shorted.

| # | Step | Say | Expect |
|---|---|---|---|
| TR1 | **The report.** Carry the gear to DaVinci and hand it over, in the chamber or the workshop | - | **500 experience actually arrives**, the gear leaves, the quest completes. It used to pay nothing to any character who had been in that room before the quest existed |
| TR2 | **The request.** Carry the gear to the **tank** in the chamber and examine it | - | Two choices: *(fit the rotary gear into the turret ring)* and *(leave it as it stands)*. Fitting it seats the ring, completes the quest and pays the same 500 |
| TR3 | `TR2`: read what it says as it goes in | - | The ring seats, the turret swings a hand's breadth and stops, *"because nothing inside it is alive yet"*. The tank still needs the spirit, which is the other half of DaVinci's problem and a live quest |
| TR4 | Examine the tank **without** the gear | - | **Exactly as before:** the description, and no choices at all. Both replies are gated on carrying the gear, the exit included, so nothing changes for a player who has not got it |
| TR5 | Fit it to the tank, then talk to DaVinci | - | He has **no** hand-in reply left. Both routes gate on holding the gear, so the quest cannot be paid twice |
| TR6 | Hand it to DaVinci, then examine the tank | - | No fitting option. The mirror of `TR5` |
| TR7 | Examine the **catapult** and the **sweeper** | - | Unchanged. They share this tree and must not have grown replies |
| TR8 | `python tools/reachability.py` | - | Green. `2 Fixt the ring goes in` is only reachable if that gated reply parses |

**Why the old reward failed, for the record:** it drew its amount from a marker entity placed in the
chamber, and a room's entity list is **frozen into a save the first time you enter**. A character who
had been down there before the quest existed never had the marker, so the award resolved to nothing
and said nothing. The experience is now written into the conversation itself, which is how 711 of the
game's 1,259 awards do it.

## 0.57.3 - credit where it is due, and only where it is true

Reported from play: settling the engine's debt, DaVinci thanked the player for the crossbow gears as
well, on a character who had never started that quest. **Dialogue only, so it works on any save.**

| # | Step | Say | Expect |
|---|---|---|---|
| CG1 | **The report.** Take the apology route from the engine, **without ever having built the repeating crossbow**, then settle it with DaVinci in the workshop | - | He thanks you for the ring and says the engine has had a hand in every machine in the room. **No mention of crossbow gears** |
| CG2 | The same, **having finished** `Build DaVinci's Repeating Crossbow` | - | The original, richer line: *"it is the engine's ring, the crossbow gears were the engine's too"*. That line is unchanged and should read exactly as it did |
| CG3 | Either case: talk to the engine afterwards | - | It stops reproaching you. **Both endings set the same marker**, so a player who got the neutral line is not left owing it forever |
| CG4 | Either case: check the apology appears **once** | - | One reply, not two. The pair has mutually exclusive gates and identical player text, so a doubled reply means one gate is not resolving |
| CG5 | **Mid-quest**: start the crossbow quest but do not finish it, then settle the debt | - | The **neutral** line. Completed-rather-than-started is deliberate: the neutral version is never wrong, and this is the row that confirms the safe direction was taken |
| CG6 | `python tools/reachability.py` | - | Green. `904` must be reachable, which it only is if that second reply's gate parses |

## 0.57.2 - four prices for the turret ring

Reported from play: any one potion bought the gear, which made the errand trivial and made the
machine's own line a lie. **Dialogue and two new requirement cans, so this works on any save** that
has not already bought the gear.

Each route needs a different character, so a full pass wants four. `GP2` is the one with teeth.

| # | Step | Say | Expect |
|---|---|---|---|
| GP1 | Ask the engine for the turret ring carrying **one** potion | - | **The flask route is not offered.** It wants three now, and the reply is absent, not greyed |
| GP2 | **The new one.** Carry **three** potions and take that route | - | *"Three flasks, then. One for the heat, one for the cut, one for the ring itself."* **Three** potions leave your pack, and you cannot choose which three: every potion in the game is the same item wearing an addition, so the engine picks |
| GP3 | With **Endurance 6 or more**, take the blood route | - | `703 Fixt the tithe`, then *"(hold out your arm)"*, and you take **50 unavoidable damage**. Armour and resistance do nothing. **This can kill you**, deliberately, and no health floor was added |
| GP4 | With **Endurance 5 or less** | - | The blood route is absent. A frail character pays in flasks, haggles, or thinks of the apology |
| GP5 | With **Barter 50+** | - | The haggle route works as before. It used to open at 35, which was vanilla's price for the *small* crossbow gears |
| GP6 | With **Barter 35 to 49** | - | **No haggle.** This is the row that proves the raise landed |
| GP7 | With **Outwit 7+** | - | The promise route is offered, free, and still sets the debt the engine reproaches you for |
| GP8 | With **Outwit 6 or less** | - | **The promise is gone.** It was ungated before, so a dull character used to get the ring for nothing. Check the other routes are still there, because this is the gate that could strand someone if its can failed to resolve |
| GP9 | **Any** of the four routes | - | `705 Fixt the gear is cut` plays, the room **shakes**, and the rotary gear lands in your inventory with the quest state advanced |
| GP10 | Buy the **crossbow** gears from the engine, before or after | - | Unchanged, still one potion. Only the turret ring was repriced |
| GP11 | `python tools/validate.py` | - | Passes on **704** files. The two new cans are requirement cans and must be in canonical engine formatting; written raw they fail that check |

**On the blood price:** `CExpressionHitPointsRemaining` exists and would have let the reply refuse
when your health is too low. It was left out on purpose. If a character bleeds out paying a machine
for a gear, that is the price of the route.

## 0.57.1 - the turret gear, repaired from play

Reported mid-test: the gear could not be handed in anywhere. **The hand-in is dialogue, so it works
on an existing save**, including one that has already said goodbye to DaVinci in the chamber. The
XP source and the screen shake are **map** edits in `DaVinci Workshop interior`, so those two need a
save that has not yet entered the workshop.

| # | Step | Say | Expect |
|---|---|---|---|
| GC1 | **The report.** Carry the rotary gear to DaVinci in his **workshop** and talk to him | - | *"Your rotary gear. Your engine cut it."* is offered, and he takes it. Before this release the only place it could be handed in was the hidden chamber |
| GC2 | `GC1` from the **first** workshop greeting rather than the return one (`300 Enter Workshop`) | - | The same reply is there. Both hubs carry it |
| GC3 | Hand it in in the **hidden chamber** instead | - | Unchanged, and still the better scene: he fits it to the tank |
| GC4 | Either place: check the quest log and your XP | - | The quest **completes**, the gear leaves your inventory, and you are paid **500**. In the workshop this is the new XP source; if the quest completes and pays nothing, that clone did not take |
| GC5 | Say **"Goodbye"** to DaVinci in the chamber, then come back with the gear | - | He is gone from that room for good -- that is vanilla's `davinci leaves` relay and it is not changed -- **but the workshop hand-in still works**. That is the whole point of this patch |
| GC6 | Buy the gear from the engine with a **potion**, having never dealt with it before | - | *"A potion, then. More than a flask of steam, as you asked."* It must not claim you paid it **last time** |
| GC7 | Buy the **crossbow** gears from the engine as well, before or after | - | Unchanged. That transaction, its potion and its own nodes were not touched |
| GC8 | **The request.** Watch the screen as the engine cuts the ring, by any of the three routes (potion, Barter 35, the promise) | - | The room shakes, the engine's own shake: nine seconds, fading out. It is the same effect it uses when it is angry at you for pressing its button |
| GC9 | `GC8`: listen | - | **No angry steam sound.** Only the shake was borrowed; the sound belongs to the tantrum, not to work |
| GC10 | Take the promise route and then settle the debt in the workshop | - | Unchanged: `903 Fixt credit given`, and the engine stops reproaching you |

## Na Roqua answers the spirit you brought

Both halves are **map** edits, so they need a save that has **not yet entered** the room or the map
in question: a visited map is restored from the save's own snapshot, not re-read from the `.zax`.

The witch scene needs three characters to test properly, one per starting spirit. If you only run
one, run `NQ2` -- that is the bug.

| # | Step | Say | Expect |
|---|---|---|---|
| NQ1 | Enter the witch's interior in Montaillou carrying the **Ancestral** spirit | - | Your spirit names her *Druj*; she answers *"...not since we clashed so long ago as bitter enemies"*, then *"I am no longer Druj... I am Na Roqua, and I have atoned for my past"*, then *"I have a new life here among the folk of Montaillou... otherwise leave in peace."* |
| NQ2 | **The report. Do this one if you do only one.** The same scene carrying the **Beast** spirit | - | **Her answer to the beast**: *"...the beast spirit within you knew me long ago when I was *different*, when I lived in darkness. But seasons turn, and I travel a new path, one of atonement..."* In the shipped game she plays the **elemental** line here, to everyone who brought a beast spirit |
| NQ3 | The same scene carrying the **Demonic** spirit | - | He recognises her and reminisces about corrupting mortals together; **then her answer to him**: *"...you should beware of this impish spirit you keep as counsel, he has deceived others before you."* Then her two closing lines, then **his parting shot**: *"Oh, who to trust? Your dutiful spirit companion, or the witch of lies?"* |
| NQ4 | In **every** arm, watch the scene to its end | - | **Control comes back.** The whole scene runs inside a non-interactive sequence and each arm must release it exactly once. A freeze here is the Cathar hang of 0.55.0 all over again |
| NQ5 | Count her lines in any arm | - | Five of hers: the two introductions, her spirit-specific answer, and both closing lines. **No line twice**, and no silence between them |
| NQ6 | After the scene, talk to Na Roqua normally, and leave and re-enter | - | Unchanged. Only the scripted scene was edited; her conversation was not touched |
| NQ7 | `python tools/vo_reach.py` | - | **112** unreachable recordings, down from 117, and 10.51 MB down from 11.18. Five lines came back |
| CF1 | Take **Cortes** as a companion with a **female** character, then reach the point where he has to leave: the Montserrat grove, Montaillou's hamlet, the Titan village, the Crypt entrance, the Heart entrance, the Mountain Pass or the Plains | - | **He says goodbye**, in the line recorded for a woman. In the shipped game he leaves without a word |
| CF2 | **The regression row.** The same with a **male** character | - | **Unchanged**, exactly the farewell that always played. The branch tests for *female* and falls through to the male line, so a male character cannot be affected |
| CF3 | Either gender: check he actually goes | - | He is still released from the party and still walks off. `CReleaseCompanionAction` and the sequence around it were not touched; only the line he speaks is now chosen |
| CF4 | `python tools/validate.py` | - | Passes on 702 files. No new files ship in this release; eight maps changed |

**The failure mode is deliberately one-sided.** If `$Instigator` ever failed to resolve in that relay,
the gender test would be false and **every** player would get the male line, which is what ships
today. It cannot produce silence, and it cannot give a man the woman's line.

**Not in this release:** `800 cortes leaves alternate`, `800 cortes companion return` and
`800 cortes companion returned` are also recorded and fired by nothing, and none of them is
classified yet. `weirdwoman / 400 cathars` (222 KB) and `100 Return` (9 replies) are in the same
tree and are a separate question about her ordinary conversation, not about this scene.

## The companions had voices

Fifteen recorded lines that nothing in the game fired. **Thirteen are can edits**, so they reach only
companions spawned after the install -- Joan in the Crypt, Cortes and Cervantes from the point they
join. **Two are map edits** (`Barcelona Coast`, `01 Grove Exterior`), so they need a save that has
**not yet entered those maps**, since a visited map is restored from the save's own snapshot.

Every line below is vanilla voiceover that was already on the disc. If text appears with no voice,
the node id and the `.ogg` name have drifted apart and that is the bug to report.

| # | Step | Say | Expect |
|---|---|---|---|
| CV1 | Enter `7 Doomed Plateau` with **Joan of Arc** as a companion and fight | - | She calls out while fighting, **in her recorded voice**: *"Hold strong, brothers!"*, *"En nom Dieu!"*, *"Fight bravely! Pour la France, pour Dieu!"*, *"Is there no end to these abominations?"* or *"These creatures must not steal the relic!"* Roughly one per eight of her own attacks |
| CV2 | `CV1`: keep her through `8 Ante Chamber` and `9 Burial Chamber` | - | The line **varies**. All five should turn up over a long fight; one line repeating means the pool is not wired as a pool |
| CV3 | Stand with Joan while nothing is fighting | - | **Silence.** The bank hangs off completed attacks, so an idle companion says nothing |
| CV4 | **The regression row for the cutscene.** Arrive on the plateau for the first time and watch the Joan sequence | - | Unchanged: `420 wait`, then `421 Now`, then *"These creatures must not steal the relic!"*, **and control returns**. That line is now also in her bark pool; the scene must still play it in its place and end |
| CV5 | Check the dialogue log after a fight with Joan | - | Her barks are **not** logged. The cutscene lines still are. Barks repeat, and the log is not for repeats |
| CV6 | Travel with **Cortes** after the install and fight beside him | - | *"Por Espana!"*, *"You are a fool to attack a conquistador of Espana!"*, *"For God and Espana!"* or *"By my father's sword, I will be victorious!"* About one per ten of his attacks |
| CV7 | Let Cortes take hits in a fight | - | *"I need assistance!"* or *"I need healing - I will perish soon!"*, about one damage event in twelve |
| CV8 | Fight a long stretch beside **Cervantes** | - | *"Ah hah! Beast, you will not survive my flashing blade!"* -- **rare on purpose**, about one in sixteen of his attacks, because it is the only attack line he has |
| CV9 | **The regression row that matters most.** Attack Cervantes yourself in the Temple District | - | The district still reacts exactly as before -- his damaged slot relays `Damage a guard in the Temple district`. His bark bank was **wrapped beside** that action, never over it. If the guards stop caring, the wrap is wrong and this is a real bug |
| CV10 | Let an enemy wound Cervantes while he travels with you | - | *"Ayudame! Help me squire!"* or a pained grunt, occasionally |
| CV11 | **`Barcelona Coast`, not yet visited on that save**: walk up to Cervantes several times | - | He now cycles **three** lines -- his greeting, *"We must not waste any time. La bestia is lurking nearby."*, and *"Have caution, squire, la bestia is everywhere."* Two of the three are what vanilla cycled |
| CV12 | **`01 Grove Exterior`, not yet visited**: with Cortes as a companion, let his remark fire twice | - | *"I yearn to find the treasure. Let us return to our quest."* first, then *"Keep that madman Cervantes away from me."* -- **and control returns both times.** The remark plays inside a non-interactive sequence and each entry carries its own end; one that did not would freeze you exactly like the Cathar hang |
| CV13 | Find Cervantes as a **prisoner** in `Inquisition Pit3` and hurt him | - | **No bark.** That map replaces his damaged slot by name, which is expected and deliberately left alone |
| CV14 | `python tools/validate.py` | - | Passes on 702 files. **A0.7b is what caught this release's one real defect**: `800 general attack ` carries a trailing space, a can-to-node reference is matched byte-exactly, and a mismatch is a hard crash on map entry |
| CV15 | `python tools/vo_reach.py` | - | **117** unreachable recordings, down from 132, and 11.18 MB down from 11.48. Fifteen lines came back; if the count is higher, something did not take |

## No way out, no way in

Reported from play: paying the Cathar toughs 150 gold locked the game. **The Cathar fix is dialogue
only, so it works on an existing save**, including one stuck mid-hang. The summoner barks are can
edits, so they need creatures spawned after the install.

| # | Step | Say | Expect |
|---|---|---|---|
| CT1 | As a **Templar**, eat meat with the Inquisitor in the Montaillou tavern, then leave and let the toughs stop you | - | `61 the knights` -- *"What is a winter worth, brother?"* |
| CT2 | Pay the 150 gold | - | **The scene ends and you get control back.** The gears must stop. This is the whole report |
| CT3 | `CT2`: watch the three toughs | - | They stand down and walk off, the same way they do if you frighten them off as a Wielder. They must not stand there frozen |
| CT4 | `CT2`: check your purse | - | 150 gold gone. The reply is gated on having it, so it is absent if you cannot pay |
| CT5 | As a **Wielder**, reach `70 Challenge Answer` and give the Wielder reason | - | Same ending, same release. This route has been hanging since 0.14.0 and nobody reported it |
| CT6 | Refuse instead, by any of the insult replies | - | The fight starts and control returns. Those four exits always worked and must still |
| CT7 | After any peaceful ending, walk up to a Cathar tough and talk to him | - | *"Welcome to town."* and **nothing else happens** -- no XP, nobody despawns, no sequence ends. This is vanilla's greeting and it must stay inert. Getting this wrong was this release's first attempt |
| CT8 | `python tools/validate.py` | - | Passes on 702 files. A0.16 is what would have caught the original bug |
| SM1 | Fight a **Snakebreed Summoner** in act 2 (Grove Exterior, the Druid Council, Clan of the Hand or Skull, Cave 2) and let it summon | - | A taunt appears as it casts -- *"Come, my brood. Come."*, *"We are many. You are one."*, *"The nessst wakessss."*, or *"<It calls, and the dark answers>"* |
| SM2 | Count how often it summons across a few fights, against a pre-0.55.0 save if you have one | - | **Unchanged.** The bark is inside the summon branch, not a sibling entry, so the rate is identical. If summoning feels rarer, the bark was added in the wrong place |
| SM3 | Watch a summoner that is **not** summoning | - | No summoner taunt. These four lines fire only on the summon, unlike the shared and drone banks |
| SM4 | Fight ordinary Snakebreed, Venom and Boss variants | - | Their barks are exactly as before. Only the three summoner cans changed |
| TF1 | Ask the knight at the fire in the Crypt camp how the war goes, at each of the three tide states | - | `60 the line has moved`, `61 the line has slipped`, `62 the line is where it was`. **Unchanged.** Three superseded drafts were deleted from `The Fronts`, and this is the report that survives |
| TF2 | `python tools/reachability.py` | - | *"every node this mod adds is reachable"*. It had been failing on seven nodes |

## One supply, one thing

Reported from play, two halves of one questline. **Both fixes are dialogue only, so they work on an
existing save** -- including one already stuck. The Knights of Saladin are not a faction you join, so
these cases need a character who is **in the Templars (or the Inquisition) and also a Favored One of
Saladin**; `SV1` is the cheap way to confirm you are set up.

| # | Step | Say | Expect |
|---|---|---|---|
| SV1 | Reach Eduardo holding both commissions | - | **Both** *"I've been told you can forge a Lion Shield"* and *"...a Sacred Scimitar"* are offered. If only one is, the character is not in both orders and nothing below applies |
| SV2 | Bring him the one Magnetized Silver and take **either** item | - | It arrives as it always did. `qa.md` has no row for this because vanilla's delivery nodes are reused untouched |
| SV3 | Talk to him again | - | **The new reply: *"The silver is gone, I know that. Is there enough left for the shield?"*** (or the scimitar). Before this release there was nothing here, which is the whole report |
| SV4 | Take it | - | He explains the filings and the skin off the pour, and names **a thousand gold** -- the silver is free because you went into the mine for it, the weeks are not |
| SV5 | With Barter **below** 50 | - | Only the flat price is offered. The argument reply is absent |
| SV6 | With Barter **50+** and at least 600 gold | - | *"A thousand for sweepings? Six hundred, Eduardo, and you keep a customer."* Pay it and **600** leaves your purse, not 1000 |
| SV7 | With less gold than the price | - | That price's reply is **absent** rather than offered and failing. Both are gated on `CHasMoneyAction` |
| SV8 | Pay, either way | - | The second item arrives through vanilla's own delivery node, and its quest advances. **Check your purse** -- the gold must actually be gone |
| SV9 | Talk to him once more | - | Neither new reply is offered any longer. Both are gated on the item still being owed |
| SV10 | Deliver the **first** item and then check the silver errand | - | Unchanged. The silver path is byte-identical to before this release; if the first delivery behaves differently, that is a regression |
| SH1 | Take Jafar's **scimitar** task at the fork, then recover the Shard of Dreams from the slavers | - | No quest appears for it. That is correct and is the design -- you took the other task |
| SH2 | `SH1`, then talk to Jafar | - | **The new reply: *"I have something that belongs to your Order. Nobody asked me to bring it."*** Before this release the Shard was unreturnable |
| SH3 | Give it to him | - | `216 the shard unasked`. He presses coins on you and will not take it as a gift. **Karma and 250 coin**, and the Shard leaves your pack |
| SH4 | Check the quest log afterwards | - | **No new quest, completed or otherwise.** The task stays untaken; only the relic changed hands |
| SH5 | Check what he says next | - | He does **not** send you to the Dream Djinn trials. That is `215 shard`, the task version, and this route must not reach it |
| SH6 | Take the **shard** task at the fork instead, carrying the Shard already | - | The existing *"I already have the Shard of Dreams"* reply resolves it, with its own full reward. 0.3.0 built that and this release must not have disturbed it |
| SH7 | **The trap case.** Carry the Shard but do not reach Jafar's fork yet | - | The new reply is **absent**. It also requires that the scimitar task was actually taken -- otherwise you could hand the relic over and then be sent to find it |
| SH8 | Do the shard task normally, start to finish | - | Unchanged, including the Dream Djinn hand-off |
| SH9 | `python tools/validate.py` | - | Passes on 695 files |

## The peace you brokered

Reported from play: the troll peace could be broken one troll at a time, for experience, with no
risk. The hole was a guard -- `LT10` used to pass on *"no alarm at all"* -- and that row is rewritten
below rather than left to confirm itself.

**Needs a character who has NOT entered `05 Troll Pit`.** The can hooks reach only trolls spawned
after the install, and the relay is a new `Level Part`, which a save freezes on first visit. A save
that has already been in the pit will show none of this.

| # | Step | Say | Expect |
|---|---|---|---|
| BP1 | Make peace with the trolls by any route, then strike one | - | **The chief comes and speaks.** Nothing happening is the exact failure this release exists to fix |
| BP2 | `BP1` having also stood the rite over the old chief (`The Chief Before` complete) | - | `160 the peace broken rite` -- *"You counted our chief, and the number was true."* (reworded 0.99.24) The deepest of the three, and it should beat the other two |
| BP3 | `BP1` having carried the ore terms and taken the first ore, **without** the rite | - | `161 the peace broken ore` -- *"The same man each time. So we know the face."* |
| BP4 | `BP1` with neither -- only the case argued to Enrique | - | `162 the peace broken word` -- *"Nobody sends you now. You came for free."* (reworded 0.99.24) |
| BP5 | In any of `BP2`-`BP4`, look for a way to talk it back | - | There is none. One reply, `<There is nothing you can say to this.>`, and **no Speech check anywhere in the scene** |
| BP6 | Watch the pit for the few seconds after he finishes | - | The trolls near you come. The far side of the pit does not, until you go to it |
| BP7 | Count what engages at once | - | A handful, exactly as `LT11` still requires. **If the whole pit converges the restore has been pushed instead of restored** -- that would mean a `CGoToCombatAction` is in the relay, and none should be |
| BP8 | Strike a second and a third troll | - | No second speech. The relay is `Trigger Only Once=1` |
| BP9 | Let the fight run well past half a minute | - | **Nobody goes idle again.** The `Troll Peace Keeper` is stopped before anything else happens; a troll that stops fighting after about twenty-four seconds means its two-second tick is still running |
| BP10 | Open the quest log | - | *The Peace You Brokered* is there, and it says nobody above was paying for this one |
| BP11 | Reach Eduardo at the Gate District forge and ask whether his man has been down | - | `794 the rock does not answer` -- Mateo knocked three days running. The reply is offered in **all nine** of his greeting variants |
| BP12 | `BP11`, then **admit it**; on a separate run, **lie** | - | `795 the smith told` and `796 the smith not told`. Either closes the quest, and the lie is the worse scene. Saying nothing leaves it open |
| BP13 | Attack the **chief** first, rather than a drone | - | The scene still fires. The three boss cans had no damage hook at all before this release, so this is new ground, not a regression check |
| BP14 | Break the peace, survive, then walk onto the old chief's body field | - | **Known overlap:** the desecration scene plays as well, because that relay is not gated on the peace. Recorded rather than patched blind -- report what it looks like |
| BP15 | Tell Enrique in the Hall of Beggars | - | `713 the contract nobody paid` -- *"I am not going to ask you which."* He accuses you of nothing, and nothing is recorded from him |
| BP16 | `python tools/validate.py` | - | Passes on 695 files |

## What the wand actually does

Reported from play: a generated wand reading `(Could not evaluate expression)` and a raw
`$i[damagebonus]` token. Two vanilla defects fixed -- the only such mis-sigilled token in all 286
vanilla additions, and two descriptions that named the **target** where the mechanic affects the
**wielder** (`$Instigator`). **No mechanics changed**; these wands always behaved correctly.

**IMPORTANT, found in play 2026-10-10: these rows need a NEWLY GENERATED wand.** A wand already in
a save kept the old broken text after installing. So an item instance carries its own copy of the
description template, and only the `%i[...]` token substitution happens live -- which is why the same
wand could show `(Could not evaluate expression)` (a live failure) *and* the old wording (a baked
string) at the same time. **Do not test these on a wand you already own.** Loot or buy a fresh one,
or start a new game. If a brand-new wand also shows the old text, check that the game was restarted
after installing -- a running process holds the previous `data.dat`.

**`WT4` is the row that matters most**, and it is a *restraint* check: the two Cure wands also say
"target", and theirs is **correct** -- they heal `$trigger`. They were deliberately not reworded, and
they are what proved the convention. If their text has changed, the reword was applied too broadly.

**`WT5` was fixed in 0.52.3 and its meaning is now inverted.** It used to say to *expect*
`(Could not evaluate expression)`. That is now a **failure**. Nine wand additions printed a skill
*adjustment* where they meant a skill *level*; each gained a `displaylevel` constant and only the
description token was repointed, because the old expression is also the `N - skill` normaliser and
changing it would have turned "pin to N" into "+N".

| # | Where | Steps | Pass |
|---|---|---|---|
| WT1 | A **newly generated** `Poisonous Touch` wand -- loot or buy one *after* installing; a wand you already owned keeps the old text | Read its description | It reads **"do N points of poison damage"** with a real number, not a raw token. Note vanilla's own wording gives **"1 points"** on a roll of 1; that is left as-is |
| WT2 | A **newly generated** `Revelation` wand (not one you already owned) | Read its description | It says **"The wielder of this wand receives 60 skill points..."** -- not "the target" |
| WT3 | A **newly generated** `Poisonous Touch` wand (not one you already owned) | Read its description | It says **"All physical attacks done by the wielder of this wand..."** -- not "the target" |
| WT4 | **The restraint row.** A **newly generated** `Cure Small Wounds` or `Cure Major Wounds` wand | Read its description | It **still says "the target of this wand is healed"**. That is correct for these two -- they heal `$trigger`, not the wielder. If it now says "wielder", the reword hit files it should not have |
| WT5 | **Was known-broken, fixed in 0.52.3 -- this row now means the opposite.** A newly generated Lightning, Fireball, Spikes, Slow, Poison Ring, Fire Circle or Swarm wand | Read its description | It reads **`at skill level 5`** (or 10, 15, 20, 25, 30 -- Lightning/Fireball /Spikes Minor 5, Fire Circle 10, Slow 15, Poison Ring 20, Lightning/Fireball Major 25, Swarm 30). **`(Could not evaluate expression)` is now a FAILURE**, as is a negative number. The wand pins your effective skill to that level while selected, so the number is what you cast at regardless of your own skill |
| WT6 | Fire a `Revelation` wand, then check your own character | Look at Find Traps/Secret Doors | **Your** skill went up by 60 for 30 seconds. This confirms the reworded text is the accurate one -- the mechanic was always the wielder |
| WT7 | Hit something in melee while a `Poisonous Touch` wand is selected | - | **Your** strikes apply poison damage over time to what you hit. Again the wielder, as the new text says |
| WT8 | **0.52.3, the mechanical regression row. Use an OLD, developed save -- the mechanic is byte-identical to vanilla, so any save and any wand (new or already owned) tests it, and a fresh character cannot.** Pick whichever of the nine wands matches a spell you have actually put points in -- Lightning Bolt, Fireball, Spike, Slow, Poison Ring, Fire Circle or Insect Plague | Open the character sheet and read that skill with the wand **deselected**, then **selected**. Read the number; do not judge by damage | With the wand selected the skill reads **exactly the wand's level** (5, 10, 15, 20, 25 or 30). **If it reads your own skill PLUS the level, the normaliser was damaged and 0.52.3 must come out.** Note the gap between correct and broken is exactly **your own skill in that spell**, so the wand's level is irrelevant to detectability and **at skill 0 the two are identical and this row proves nothing** -- you need a character with real investment in the spell. Above the wand's level the number should go **down**, which is unmistakable |
| WT9 | **0.52.3.** Same wand, cast it | - | The bolt behaves as it always did. Only text changed -- the `N - skill` expression is byte-identical to vanilla and still the `Modification Amount` |

## Half as much shouting in a crowd

Reported from play: the barks are good, and when surrounded by enemies there are far too many. A bark
is diluted by padding inside a `CRandomAction`, and the attack hook is **per-creature** -- six enemies
swing six times as often, so the group barked more than once per swing-round. `Shoot Completed` is now
**1/4 -> 1/8** (the 3 shaman cans **1/7**, see below).

**`Damaged Script Action` is untouched at 1/6**, byte-for-byte as it shipped. It cannot multiply with
the crowd -- the player strikes one creature at a time -- so it was never the problem, and it is what
keeps a solitary fight talking. **So this is not half the barks in every situation**: it is half the
hook the crowd multiplies, which is most of the noise in a crowded fight and much less of it in a
duel.

**`BV1` is the pull-trigger row.** The failure mode of a rate cut is a rate cut to *zero*. If barks
have stopped appearing altogether, something is wrong with the array splice rather than with the
number, and this release should come back out.

**`BV5` and `BV6` guard the thing that nearly went wrong.** The padding is not filler --
`CActionSelectSkill` chooses the creature's next attack, and the three shaman cans encode a
**1 Spike : 2 Static Charge** spell mix in their pads. Pad counts were set by cycling each can's own
sequence, so no distribution moved; these two rows confirm that in play.

**`BV7` is the judgement row.** The two hooks are separate numbers and can move independently.

**`BV8`-`BV10` are 0.52.1.** All 12 cans carrying both hooks anchored both balloons at the same offset, so they superimposed; the wounded hook moved from -60 to -100. **`BV10` is the row that catches a wrong inference** -- the axis direction came from shipped data, not the decompiler.

| # | Where | Steps | Pass |
|---|---|---|---|
| BV1 | **The pull-trigger row.** Any fight with goblins, thieves, English soldiers, trolls or Snakebreed | Fight for a minute or two | **Barks still appear.** Floating text over a creature's head. Fewer than before, but present -- if none appear at all in several fights, the splice is broken, not the number |
| BV2 | **The row that proves it.** A fight where you are surrounded -- a goblin camp, a Mongol patrol, the Troll Pit | Let a group engage you and watch the hover text | **Noticeably less chatter than before.** There should rarely be two balloons up at once, where previously a crowd produced them faster than once per swing-round |
| BV3 | One enemy, alone | Fight a single goblin or thief | It still barks, and a solitary fight should feel **much closer to before** than a crowded one does -- the wounded hook was left alone precisely so this case did not go quiet |
| BV4 | Wound something and let it live | Hit a creature, back off, hit it again | **Wounded barks fire at exactly their old rate.** This hook was not changed. If these feel rarer than they used to, say so -- it would mean the swing cut is reading as an overall cut and the two hooks need looking at together |
| BV5 | **Mongol Goblin Shaman**, any variant | Fight one and watch which spells it casts | It still casts **both Spike and Static Charge**, with Static Charge roughly twice as common. Its pads encode that mix; if it has started casting almost nothing but Spike, the pad cycling was wrong |
| BV6 | Any **archer** can -- Mongol Goblin Archer, Soldier2 Bow, Sewer Theif3 Bow | Fight one at range | It still shoots. `CActionSelectSkill` in the padding is what selects the ranged attack, so an archer that has stopped using its bow would mean the padding was damaged |
| BV7 | **The judgement row.** After a few hours | - | Is the swing rate right now? If crowds are still loud, the attack hook comes down again. If crowds are good but the game overall feels too quiet, the wounded hook is the one to *raise* -- it is still at its original 1/6 and is the hook carrying the reactive lines |
| BV8 | **0.52.1.** Fight a goblin one-on-one -- `Mongol Goblin`, an Archer or a Shaman | Trade blows until you see both a swing bark and a wounded bark close together | **Both are readable.** The wounded line sits clearly higher above the goblin's head than the attack line. Before 0.52.1 they drew at the identical point and overlapped |
| BV9 | **0.52.1, the judgement row.** Same fight | - | Is stacked-but-readable good enough? Both barks still *fire* -- 0.52.1 separated them, it did not make one yield. If two lines at once still reads as too much, the next step is a per-creature suppression flag, which is blocked on an engine question about whether a delayed action survives its owner's death |
| BV10 | **0.52.1, the one that would mean I got it backwards.** Any goblin that gets wounded | - | The wounded balloon is **above** the goblin, not inside or below it. The offset axis was inferred from shipped values (goblins -60, taller families -70) rather than read out of the engine. If it renders low or inside the model, the sign is wrong and it is a one-character fix |

## Magic ammunition that could never drop

`Arrow selection MAGIC` and `Bolt selection MAGIC` are exact twins -- same base item, same six
enchantments at identical weightings. Arrow's was referenced by one map; **Bolt's by nothing**. And
`All Arrows and Bolts.can`, which **38 maps** use for ammunition loot, produced only *mundane*
ammunition. Both pools are now in that aggregate at weighting **6** and **4** against the mundane
**60** and **40** -- roughly **9%** of ammunition drops enchanted.

**`AM5` is the control row and it matters more than usual.** This is the broadest-reach change in the
0.45-0.51 run: everything else touched one encounter, one item or one conversation, and this touches a
file that 38 maps draw on. What it alters is the **loot economy**, so the important question is not
"does magic ammunition appear" but "does ordinary ammunition still appear as often as it did".

**`AM8` is a judgement row.** 9% was chosen on paper. Because the pools are `Chance Has Additional
Magic=1`, that weighting is the only thing setting the rate, so it is a single number to turn.

| # | Where | Steps | Pass |
|---|---|---|---|
| AM1 | Anywhere with chests or ammunition drops | Collect ammunition over a normal play session | Arrows and bolts drop as they always did. Most are plain |
| AM2 | **The row that proves it.** Keep collecting ammunition | Watch for an enchanted one | **An enchanted bolt appears** -- Acid, Cold, Extra Chance to Hit, Extra Damage, Fire or Poison. Before this release enchanted bolts could not drop anywhere in the game |
| AM3 | Same, for arrows | - | Enchanted **arrows** appear too, outside the Sewers. They were previously reachable from one map in two hundred |
| AM4 | Equip an enchanted bolt in a crossbow and shoot something | - | The enchantment does what it says -- extra damage, a better chance to hit, or elemental damage of the right type. These additions are vanilla's own and were always implemented; only the route to them was missing |
| AM5 | **The control, and the one that matters most.** Play normally and pay attention to ammunition | - | **Ordinary arrows and bolts are still the common case** -- roughly ten of eleven. If most ammunition is suddenly magical, the weighting is wrong and should come down. This file is used by 38 maps, so a mistake here is felt everywhere |
| AM6 | The Sewers, `01 Sewer Main Entrance` | Trigger the generator that used to give magic arrows | It now gives **either** magic arrows or magic bolts. It is the one place that always gave enchanted ammunition and should still do so |
| AM7 | Check nothing else in loot shifted | Open ordinary chests across a couple of areas | Weapons, armour, potions and scrolls are unchanged. Only the ammunition aggregate was touched |
| AM8 | **The judgement row.** After a few hours of play | - | Does roughly one ammunition drop in eleven being enchanted feel right? Too generous makes elemental ammunition unremarkable; too mean leaves these six enchantments as rare as they effectively were. The fix either way is one weighting |

## The book nobody could find

`Inquisitor Feralkin Journal` was the only one of the twelve books in `Quest Items/Books/` obtainable
nowhere -- no shop, no map, no dialogue. The item itself was always complete, so this is wiring: an
11th entry in Weng Choi's stock rotation, a 10th check in his rare-book gate, and an inquisitor who
notices you carrying it.

**`FJ2` proves the release.** **`FJ8` is the regression** -- this release reached into the middle of
the `CSeriesAction` that hands out all ten of Weng Choi's other books, so those must still cycle.

**How Weng Choi's stock works, which matters for testing:** it is a series that gives **one book per
visit** and then cycles back to the start. So the Journal is the eleventh thing he offers, not
something that appears immediately. Expect to go back and forth.

| # | Where | Steps | Pass |
|---|---|---|---|
| FJ1 | The Gate District, Weng Choi's shop | Become a valued customer and collect his rare books, returning as many times as it takes | You are given a different book each time, cycling through his stock |
| FJ2 | **The row that proves it.** Keep collecting from `FJ1` past the tenth book | - | **The `Feralkin Journal` is among them.** Before this release it existed in the files and could not be got hold of anywhere in the game |
| FJ3 | Look at the Journal in your inventory | - | It is called **`Feralkin Journal`** -- with **no trailing full stop**. It was the only one of the twelve books whose name ended in one. Its description mentions the life and trials of a Feralkin at the hands of the Inquisition |
| FJ4 | Pick it up and put it down | - | It plays the scroll/book pickup and putdown sounds. Those were always in the item; nothing here changed them |
| FJ5 | **He buys it too.** Sell the Journal back to Weng Choi | - | His *"What is this you have sold me? A rare book?"* response fires, exactly as it does for the other ten |
| FJ6 | **The reaction.** Carry the Journal and talk to any ordinary inquisitor | Read the replies | A new reply offers to tell him you are carrying an account of what his order did to a feralkin. Taking it gets his answer about the wretch having written it *alive* |
| FJ7 | After `FJ6`, check your inventory | - | **You still have the book.** He demands it and nothing takes it -- that is deliberate. If the Journal is gone, something is wrong |
| FJ8 | **The regression.** Collect Weng Choi's books again on a fresh character | - | **All ten of the originals still appear** -- Eloquent Works, Art of Barter, the five History books, Centuries, Tome of Geomancy, Book of Death, Poetry Book. This release inserted into the middle of the series that gives them out |
| FJ9 | Without the Journal, talk to an inquisitor | - | The new reply is **absent**. It is gated on actually carrying the book. The 0.47.0 *"Enemy of the Inquisition"* reply, if you have earned that title, is unaffected and still works |
| FJ10 | Judge the **scene**, which no check settles | Do `FJ6` as a feralkin character, if you can | Does his answer land? He is being shown an account of his own order's cruelty and refuses the accusation rather than denying the facts. If it reads as toothless, the node is worth rewriting |

## The two wands that were only a description

`Fire and Ice` and `The Mage` shipped as a name, an icon, a `5 Unique` rarity and a paragraph of
text above an empty behaviour array. Both are now built from `Swarm`'s shape and pooled at weighting
5 beside it.

**Getting hold of them is the hard part of testing this.** They are `5 Unique` at weighting 5 in a
pool of 18, so they are rare by design. The **Playtest Kit** is the sane way to test these -- toggle
it on with `playtest_kit.py on`, and **remember to turn it off again**.

**`FI2` proves the harder half.** No wand in vanilla casts two spells, so `Fire and Ice` offering
both Fireball *and* Ice Storm is the one genuinely unprecedented thing here. If only one spell
appears, the two-behaviour approach does not work and that wand needs rebuilding around a single
spell.

**`FI7` is a judgement row, not a pass/fail.** `The Mage` at +4 across twelve base skills is +48
total, against the Sceptre of Bone's +16. That was chosen deliberately and has never been felt in
play.

| # | Where | Steps | Pass |
|---|---|---|---|
| FI1 | Obtain **`Fire and Ice`** (kit, or a magic wand drop) | Look at it in the inventory | It is called *Fire and Ice*, is magical, shows the fire-circle wand icon, and its description reads **15%** fire and cold resistance -- the number is interpolated from the implementation, so if it shows a placeholder or a zero the expression is not resolving |
| FI2 | **The row that matters.** Select `Fire and Ice` | Look at what you can cast with it | **Both Fireball and Ice Storm are available.** If only one appears, the two-wand-behaviour approach failed -- report it, because nothing in vanilla does this |
| FI3 | Cast from it repeatedly | - | It has between **5 and 10** charges, and both spells draw on them. When they run out it stops casting |
| FI4 | With it selected, check your resistances | - | Fire and cold resistance are each **15% higher**. Deselect it and they drop back |
| FI5 | **The deviation, not a guard -- see the correction in `releases.md`.** Take it to a character with a *high* Fireball or Ice Storm skill | Select it and check that skill, then cast | The skill is **not reduced**, and that is now known to be a *departure* from vanilla rather than a fix. Nine vanilla wand additions deliberately **pin** the effective skill to the wand's level (`N - skill` under `ModifyCharacterWhenSelected`); these two top up only. So a strong caster gets more from these wands than from any other wand in the game. **Report whether that feels right**: the choice is to adopt the vanilla normaliser, or keep the buff and reword the descriptions, which currently say *at Skill level 10* |
| FI6 | Obtain **`The Mage`** | Look at it | It is called *The Mage*, shows the lightning wand icon, and its description reads **4** skill points and **10%** resistances, both interpolated |
| FI7 | **The judgement row.** Select `The Mage` on a caster and compare the character sheet before and after | - | **+4 to all twelve base magic skills** -- Thought's Defensive/Electrical/Fire/Ice, Tribal's Defensive/Domination/Summoning/Wounding, Divine's Defensive/Divine Favor/Fortitude/Smite. Then judge: is +48 across the board too strong for one wand? The comparison point is the Sceptre of Bone at +16 |
| FI8 | Cast from `The Mage` | - | **Lightning Bolt five times and Fear five times**, each at a useful strength. Both should feel like skill 20 even on a character with no lightning or fear training |
| FI9 | With `The Mage` selected, check resistances | - | Fire, cold **and** electrical are each 10% higher |
| FI10 | Deselect both wands | - | Every bonus goes away cleanly. These are `Modification is permanent=0`, so nothing should stick -- a bonus that persists after deselecting is a real bug and worth reporting at once |
| FI11 | **The regression.** Obtain `Swarm` | Select it and cast | Swarm works exactly as it did in 0.38.0 -- insect plague, ranged-damage resistance while charges remain. It was deliberately **not** modified -- originally because of a "top-up bug" that, as corrected on 2026-10-09, **was never a bug**: its `30 - skill` pins the effective skill to 30 by design. Leaving it alone was right for the wrong reason |
| FI12 | **The control.** Collect ordinary wands from the magic pool | - | The other 16 wands still appear and still work. Adding two entries must not have disturbed the pool -- `Array Count` went 16 to 18 |

## The English army's one-time self-buffs

Seven buffs across **36** cans, one per archetype, all hanging off `Damaged Script Action` so each
fires when the creature is hit. Every one is **timed** (15-20s) rather than permanent, and fires
**once per creature** through the same `CSeriesAction` mimic as 0.34.0's draughts.

**`BF2` proves the release** -- a buff has to visibly happen. **`BF14` is the regression**: the 12
cans that already carry the healing draught must still heal and must **not** have gained a buff.

**What is no longer in question.** `PO2` used to be the row that decided whether this whole mechanism
worked, because the one-shot depends on `CSeriesAction`'s index being per-instance. That is now
settled by decompilation -- the index is a field at offset `0x14` inside the object -- and by
vanilla shipping the identical idiom in monster cans, where `Snakebreed Summoner` and four others run
one-shot summon sequences that would fire only for the first creature ever spawned if the index were
shared. **So a repeat-firing buff here is a build error on my side, not a wrong assumption about the
engine**, and worth reporting as such.

| # | Where | Steps | Pass |
|---|---|---|---|
| BF1 | Act 6 or 7, find ordinary English infantry (`Soldier1`) | Hit one once, then watch it | A visual effect plays over it, and it becomes **more durable** than its unhit companions for about 20 seconds |
| BF2 | **The row that proves it.** Any of the seven archetypes | Hit it and watch for the effect over its head | **Something visibly happens.** If no effect ever plays on any archetype, the hook is not firing and nothing else in this section is testable |
| BF3 | `Soldier1` again | Keep hitting the same one well past 20 seconds | The buff **does not re-apply**. One per creature, ever |
| BF4 | Swordsmen / axemen (`Soldier2`, `Soldier2 Axe`) | Wound one to **below half health** | Only *then* does it buff -- it should hit noticeably harder and faster afterwards, not from the first blow |
| BF5 | Same, but kill one quickly from full health | - | It **never** buffs. The trigger is a health threshold, so a fast kill should skip it entirely |
| BF6 | English archers (`Soldier2 Bow`) | Hit one once, then back off and let it shoot | It fires **faster** and should hit more often. This is the one buff whose effect is easiest to misread -- watch the rate, not the damage |
| BF7 | English priests or priestesses | Hit one once, then let it cast | It casts **faster**. Compare against an unhit one beside it if you can |
| BF8 | War golems -- fire, cold or electricity | Wound one below 40% | It buffs, and the effect differs by element: venting, riming, arcing |
| BF9 | **The element check.** Bring the matching damage type to a golem -- fire against a fire golem | Wound it below 40%, then keep using that element | It gets **harder to hurt with its own element specifically**, not with everything. If all three golems feel identical, the per-element resistance is not landing |
| BF10 | Fight a mixed English group | - | Buffs fire **independently per creature**. One soldier bracing must not brace the others, and must not consume their one-shot |
| BF11 | **The timing.** Trigger a buff, then disengage and wait ~30 seconds | Re-engage | The buff has **expired**. These are windows, not permanent upgrades. If it never wears off, the duration is not being applied |
| BF12 | Any buffed creature | Let it buff, then check it is not healing | These 36 cans buff and do **not** heal. Healing belongs to the 12 veteran cans only |
| BF13 | The two excluded cans | Find `Priest Near Death` and a deactivated war golem | Neither buffs. Both were deliberately left out |
| BF14 | **The regression.** Find a veteran soldier from 0.34.0 (`Soldier3` / `Soldier4` lines) | Wound it to 40% health | **It still drinks and heals, exactly as in 0.34.0, and gains no buff.** Those 12 cans were meant to be untouched by this release |
| BF15 | **The control.** Fight any non-English enemy -- goblins, undead, thugs | - | Nothing changed anywhere outside the English army |
| BF16 | Judge the **feel**, which no check settles | Fight several English groups | Does the army read as reacting to you, or as arbitrarily getting stronger? The two trigger styles were chosen so stiffening-on-contact and escalating-near-death feel different. If they are indistinguishable in play, the triggers want rethinking rather than the numbers |

## The five titles nothing awarded

Five finished title perks that the shipped game grants to nobody, now granted -- and answered. The
grants are idempotent, so re-killing cannot double-award.

**`PK13` is the regression that matters most in this release.** Several member cans are spawned by
generators that set their own destroyed script, which **replaces** the can's death slot rather than
adding to it -- the bug that left the Lava Troll Hide dead from 0.10.0 to 0.30.1. Those actions were
**wrapped**, not overwritten. If a wrap went wrong, the symptom is not a missing perk: it is a
**quest that silently stops failing** when it should. `PK13` is the cheapest way to see that.

**`PK1` and `PK5` prove the two halves** -- the counter-driven title and the death-hook titles.

**`PK16` is a judgement row.** The rogue inquisitors were deliberately excluded, on the grounds that
a rogue has left the order and the Grand Inquisitor's own tree has a `413 rogue inquisitors` node
about hunting them. If that reads wrong in play, it is a one-line change.

| # | Where | Steps | Pass |
|---|---|---|---|
| PK1 | **Proves half one.** Kill goblins in the Goblin Warrens or the Mongol Camp until the Raylark bounty or the Savage Heart quest ticks over (twelve) | Check the character sheet | The title **Goblin Slayer** is now listed. It should arrive at the same moment the bounty or quest advances, because it hangs off that same branch |
| PK2 | After `PK1`, talk to any goblin villager | - | A new reply is offered: *"You know what I am. Say it."* Taking it gets the *"you are weather"* speech, and notably **the villager does not offer to eat you**, which every one of its other 17 greetings does |
| PK3 | After `PK1`, return to **Raylark** | - | A new reply about the vale being quieter. He approves, and complains that every goblin you take is a bounty he never collects |
| PK4 | **The contradiction.** Hold `Goblin Slayer` **and** goblin rank (be in the horde), then speak to the **Goblin Khan** | - | A reply appears admitting you wear his mark and have killed his people. His answer should be approval, not condemnation. **With no goblin rank this reply must not appear at all** |
| PK5 | **Proves half two.** Kill any ordinary Inquisition member -- a generic inquisitor in the Temple District will do | Check the sheet | **Enemy of the Inquisition** is listed |
| PK6 | After `PK5`, talk to any other inquisitor | - | From *"Greetings, child"*, a new reply leads to the ledger-and-arithmetic line |
| PK7 | Kill a Knight Templar (the Port District has them) | Check the sheet | **Enemy of the Knights Templar** is listed |
| PK8 | After `PK7`, talk to a Templar -- **and if you are a Templar yourself, use that path** | - | The reaction is reachable from the ordinary greeting *and* from *"Well met, brother"* / *"Well met, sister"*. The *"I will not call you brother again"* line should land hardest there |
| PK9 | Kill a Wielder in La Calle Perdida | Check the sheet | **Enemy of the Wielders** is listed |
| PK10 | After `PK9`, talk to a Wielder wizard there -- **especially if you are a Wielder**, so you get *"Welcome, fellow Wielder"* | - | The candles-down-a-long-hall reply is offered, and the room turning cold is in the line |
| PK11 | Kill a Knight of Saladin, or **Jafar** | Check the sheet | The Saladin title is listed. **This one was dead in vanilla too** -- its shipped grant sits on an inactive part that nothing activates |
| PK12 | After `PK11`, talk to a Knight of Saladin, ideally one who greets you with *"Word of your deeds have come before you, brother"* | - | The *"do not call me brother where the others can hear you"* reply is offered |
| PK13 | **The regression. Do this one first if you only do one.** Kill **Inquisitor Fournier** in Montaillou's church while at least one of his three quests is active | Check the quest log | **All three quests still fail** -- `Find the Witch for the Inquisitor`, `Talk with The Mayor for the Inquisitor`, `Purify the Shadow Dryad` -- **and** you gain Enemy of the Inquisition. If the quests no longer fail, a wrap replaced an action instead of adding to it |
| PK14 | Kill a **second** member of a faction you have already angered | - | Nothing happens twice: no duplicate title, no error, no message. The grant checks for the perk before giving it |
| PK15 | **The control.** Play Barcelona normally, killing none of these factions | - | No faction title appears, none of the new replies is offered, and every one of these NPCs behaves exactly as before |
| PK16 | **The judgement row.** Kill a **rogue** inquisitor (the Inquisition Chambers and Plains have them) | Check the sheet | Enemy of the Inquisition should **not** be granted. A rogue has left the order. Decide whether that reads correctly -- the Grand Inquisitor hunts them himself |

## The creatures sent after Machiavelli, and the level gate

An act-1 escort quest that works end to end, whose four attackers spawned from a can pointing at a
**player** race -- no armour class, no hit points, no weapon skill, and labelled *"Demokin"* on
screen. They are now a tiered Snakebreed group, and the quest is gated at **character level 5**
because the man you protect is **AC 40 / HP 35** and the fight was available immediately.

**`MA2` and `MA3` prove the release together.** They are the two halves of the gate, and the gate
uses `CVariableCharacterLevel`, which has **60 shipped uses in perk requirements and zero in a
dialogue requirement can**. If it fails to resolve, the symptom is `MA2` passing for the wrong
reason -- the offer absent at *every* level -- so `MA3` is what distinguishes a working gate from a
broken one. Do not report `MA2` without `MA3`.

**`MA9` is the judgement row.** Level 5 was chosen against act-1's enemy band, not measured in play.
If Machiavelli still dies at level 5 with a competent player, the threshold is wrong and should go
up; if he never comes close, it can come down.

| # | Where | Steps | Pass |
|---|---|---|---|
| MA1 | Temple District, Machiavelli's door. Talk to him on a **new game**, below level 5 | Pick any of mercenary / soldier / general, reach his task offer | He describes his dangerous opponents as shipped. The conversation works exactly as before |
| MA2 | **Half one of the gate.** Same conversation, still **under level 5** | Read every reply on the task offer | *"I'm interested. You can count on me for support."* is **absent**, and a new reply *"I could not protect you as I am. Not yet."* is present. Choosing it gives his refusal line about buying company in the grave. **Not a pass on its own -- see MA3** |
| MA3 | **Half two, and the one that matters.** Reach **level 5**, return and talk to him again | Use his return greeting, then ask about work | *"I'm interested..."* is now **present** with its quest icon, and the *"I could not protect you"* reply is **gone**. If the offer is still missing at level 5, the level check is not resolving and the release must be pulled |
| MA4 | After `MA3`, accept the task | - | The quest `Task for Machiavelli` activates in your log exactly as it always did |
| MA5 | **The lockout check.** Before reaching 5, exhaust his conversation -- refuse, leave, come back, refuse again | - | He never runs out of replies, the goodbye option is always there, and returning later still leads back to the offer. The quest must never become permanently unavailable |
| MA6 | **The composition.** Accept at level 5+, then leave the house to trigger the ambush | Look at the four attackers | Four snake-women, not four identical ones: **one visibly larger** leader near the door, two of the same smaller build, and one that **attacks from range** rather than closing |
| MA7 | During the ambush, read the name under any attacker | - | It is **no longer "Demokin"**. That label was the player race leaking through |
| MA8 | Fight them | - | They take a real number of hits rather than dropping instantly, and they land real blows. Before this release they had no armour class or hit points at all |
| MA9 | **The judgement row.** Play the ambush properly at level 5 and try to keep Machiavelli alive | - | He survives if you play well. He has **AC 40 / HP 35**, so he is meant to be genuinely at risk -- but if he dies even when you fight well, level 5 is too low and the gate needs raising |
| MA10 | Watch the ranged one specifically | - | It spits at range for piercing and poison damage. Judge whether it can reach Machiavelli past you from the far corner -- that is the one new threat vector this release adds |
| MA11 | Listen during the fight | - | All four speak, the leader included -- hissing barks over their heads. Before this release the leader was the only mute one |
| MA12 | Save Machiavelli, then talk to him | - | His thank-you plays, he asks you to let him go, and the Barcelona reward is paid as shipped |
| MA13 | **The Montaillou payoff.** Much later, meet him again in Montaillou | - | `300 machiavelli helps you in montaillou` still fires. Nothing in this release touches that chain, and it must not have broken |
| MA14 | **The control.** Deliberately let him die, or refuse the task entirely and continue the game | - | The failure and refusal paths behave exactly as they always have. Only the enemies and the gate changed |

## Alvaro's horse at the Crossroads

The game shipped a complete horse -- 54 KB can, 36 KB model, cached render, its own death sound --
with an animation set of **Idle, Walk, Death and nothing else**, and placed it in **zero** maps. It
is now the Crossroads merchant's cart horse.

**`HR1` is the row that matters.** Everything else is consequence; first the horse has to actually
be standing there, on the ground, rendered. It is placed at 1356,1848 inside a quad bounded by two
working spawn points in the same map, but a position being proven for one entity is not proof for
another -- this project has made that mistake before.

**`HR9` is the honest one:** the horse has no attack or get-hit animation, because it was never
built to fight. Its can's AI was left intact rather than stripped (zero vanilla precedent for
that), so it may try to retaliate and look stiff doing it. That is a known cost, not a bug to
report -- unless it looks bad enough to be worth stripping after all.

| # | Where | Steps | Pass |
|---|---|---|---|
| HR1 | **The row that matters.** Travel to the Crossroads in the Wilderness and look near Alvaro the merchant | - | A **horse** is standing there, rendered, on the ground, close to him. If it is absent, floating, or sunk into the terrain, the placement is wrong and nothing else in this section can be tested |
| HR2 | Walk around it | - | It is solid and does not drift. Its can is `Stationary=1`, so it should hold its spot rather than wander |
| HR3 | Watch it for a while | - | It idles. It has an Idle and a Walk animation and nothing else, so expect stillness, not grazing or tail-flicking -- there is no Fidget |
| HR4 | **The consequence.** Attack the horse once | - | Alvaro shouts *"Away from her! She has pulled my cart these nine years and you raise a hand to her?"* in a balloon over his head, **and then turns hostile and attacks you** |
| HR5 | After HR4, try to trade with him | - | You cannot. He is hostile. This is a real cost for a petty act, which is the point |
| HR6 | Reload and instead **rob** Alvaro (pickpocket/steal), without touching the horse | - | The **shipped** reaction still happens: he cries *"Thief! THIEF!"*, walks to the guard captain, and goes hostile. The new relay must not have replaced or broken that one |
| HR7 | Reload and attack **Alvaro** directly, leaving the horse alone | - | His own vanilla damaged script still fires `Merchant1 requests help`. Unchanged |
| HR8 | Reload and kill the horse outright | - | It dies, plays its death animation, and you should **hear the horse death sound** -- a 27 KB recording that has never played in this game |
| HR9 | **The honest look.** During HR4, watch the horse itself rather than Alvaro | - | It has no attack and no get-hit animation. If it tries to fight back it will look stiff or freeze mid-pose. Judge whether that is acceptable or whether its AI should be stripped in a follow-up |
| HR10 | Leave the Crossroads and return | - | The horse is still there, and if you had already angered Alvaro he is still hostile. The relay is `Trigger Only Once=1`, so the shout must not repeat endlessly |
| HR11 | **The ignore case.** Play the Crossroads normally without touching the horse at all | - | Everything is exactly as it was before this release. Alvaro trades, the bandits behave, nothing else changed |
| HR12 | Judge the **fiction**, which no check can settle | - | Does a cart horse with no cart read as odd? No map in the game places a cart model, so the cart exists only in his line. If the absence is glaring, that is worth knowing -- the alternative is placing an unverified model |

## The hangover cure, across two acts and three people

The drunkard who teaches **Drunken Boxing** had a live, map-opened return node with **no replies on
it at all**. Quinn's `30 Special Order` has always offered to brew for "any affliction of the mind
and body" with nothing in the game able to bring him one. `Gather Nightshade Root for Quinn` was a
**0-state stub**. This chain joins them.

**`NR3` is the row that proves the gate fix.** The gates began in Barcelona's Gate District folder
and the witch is in **act 3** -- and cross-level requirement resolution **never happens in vanilla**
(0 cases against 335 global and 26 cross-district). A Barcelona can read from Montaillou would
evaluate as nothing and silently hide the reply, with no error from any gate. All five moved to the
global root. If NR3 fails, that fix did not take.

**`NR12` is the timing gate** -- he must not ask before Montserrat.

| # | Where | Steps | Pass |
|---|---|---|---|
| NR1 | **Baseline.** In the Port District tavern before Montserrat, spare the drunkard a gold and learn Drunken Boxing | - | Unchanged vanilla. He teaches the style; your Unarmed goes up 3 |
| NR2 | Speak to him again, still before Montserrat | - | *"Good to see you again, friend. Grab an ale and enjoy yourself"* and **nothing else**. In vanilla this node had no replies at all and before Montserrat it still must not |
| NR3 | **The row that proves the gate fix.** Get the quest to the nightshade step, travel to **Montaillou**, and talk to the weird woman | - | A `Quest Icon` reply about nightshade root appears. **This is a gate file living in Barcelona's global requirements folder being read by an act-3 dialogue tree** -- if the reply is missing, the gate is resolving as nothing |
| NR4 | **The ask.** After Montserrat, return to the drunkard | - | He admits he has been drinking since the news from the abbey and asks you to see Quinn. The journal gains `Gather Nightshade Root for Quinn`, which in vanilla had no states and could never appear |
| NR5 | Decline him (*"Drink less."*) | - | Conversation ends, no quest, and the ask is still offered next time |
| NR6 | **Quinn.** Take the ask to Quinn in the Gate District | - | He knows the affliction, explains nightshade does not grow south of the mountains, and points you at a woman in Montaillou -- asking you not to say he sent you. Try this from several of his greetings; the reply is on **7** of his hubs |
| NR7 | Check the journal after NR6 | - | It names Montaillou and the unlicensed woman, not a vague "find an ingredient" |
| NR8 | **The root.** Take the witch's reply | - | She gives it **free** -- *"a thing like this is given or it is nothing"* -- with the warning that a thimble quiets a man and a spoon quiets him permanently. You receive **Nightshade Root** |
| NR9 | Check the root in your inventory | - | It has proper art and a real description. It reuses the rare-herb model `Darkwood` uses, so it must not appear as a missing-art placeholder |
| NR10 | **The brew.** Carry the root back to Quinn | - | He takes it without asking where it came from, grinds it, and gives you the **Hangover Cure Potion** -- an item referenced by nothing in the shipped game. The root is **consumed** |
| NR11 | **The delivery.** Take the potion to the drunkard | - | He drinks it in one go, goes quiet, and teaches **Clear Head**: +3 Find Traps and Secret Doors. The potion is consumed and the quest completes |
| NR12 | **The timing gate.** On a fresh character, try to reach any of the above **before** Montserrat | - | The drunkard's ask is absent, Quinn's reply is absent, the witch's reply is absent. Nothing in the chain is reachable early |
| NR13 | **No double perk.** After NR11, check your perk list, then talk to him again | - | **One** `Clear Head`, and he does not re-offer. The grant is guarded by a `CHasPerkExpression` |
| NR14 | **Nothing shipped disturbed.** Run Quinn's own `Troll Hide` and `Wasp Stingers` fetches and his shop tiers; run the witch's Nostradamus, caverns and Cathar branches | - | All unchanged. Three heavily-used trees were edited and none of their existing content may shift |
| NR15 | Check the drunkard still works for a character who **never** gave him gold | - | He stays in his gibberish state. The whole chain hangs off the kindness in NR1 |
| NR16 | Judge the **writing**, which no check can settle | - | Does the drunkard read as pitiable rather than comic? Is Na Roqua's warning about the dose unsettling? And is `Clear Head` a joke that lands, or one that explains itself too much? |

## The turret ring, and a promise that outlives its quest

`DaVinci Tank Gear` was the last hand-authored quest item nothing referenced. Half its quest already
ships: the hidden chamber, the machines modelled and examinable in it, and DaVinci saying the engine
needs a spirit -- which feeds the **live** `Obtain the Spirit Gem for DaVinci`. These rows cover the
gear half.

**The gear comes from the talking steam engine in the workshop**, not the blacksmith. An early draft
of this release used Eduardo and was discarded for making the quest a conversation; if any row below
sends you to the blacksmith, something shipped that should not have.

**`MC9` and `MC12` are the rows that prove the design.** The promise deliberately outlives the
quest: the gear is handed over and the quest completes in the chamber, but the debt can only be
settled afterwards in the workshop where the engine can hear it. There is **no betrayal option** --
it is broken by never going back.

| # | Where | Steps | Pass |
|---|---|---|---|
| MC1 | **The setup.** Reach DaVinci's hidden chamber and talk to him | - | Unchanged from vanilla, plus a new reply asking whether the gears are finished -> `901`. He sends you to his engine, **not** to a blacksmith |
| MC2 | Examine the machines in the chamber | - | `1 Catapult`, `1 Sweeper`, `1 Siege Tank` all still work and still say the machines are incomplete. Untouched vanilla |
| MC3 | Check the quest log after MC1 | - | `Create Mechanical Gears for DaVinci's Siege Tank` appears and names the steam engine. In vanilla this quest had **no states at all** and could never appear |
| MC4 | **The machine.** In the workshop, pull the lever and raise the turret gear | - | `700` -- it sizes the job up at forty-one teeth and asks what you are bringing. Three replies plus a walk-away |
| MC5 | **Route 1, pay.** Carry any potion and offer it | - | The gear is cut, **and the potion is gone from your inventory**. If you keep the potion, the cost is not being charged |
| MC6 | **Route 2, haggle.** At Barter 35+, out-argue it | - | `704` -- it concedes, resentfully, and cuts the gear for nothing. Below Barter 35 this reply is absent |
| MC7 | **Route 3, promise.** Offer to tell DaVinci who built it | - | `702` -- it names its terms: say it to him, **in that room**, out loud. The gear is free |
| MC8 | All three routes | - | Each ends at `705`, you receive one Rotary Gear, and the journal advances. **Never more than one gear** |
| MC9 | **The row that proves the design.** Take route 3, hand the gear to DaVinci in the chamber, then leave and come back to the workshop | - | The quest is **complete** and paid, but the engine is **still owed**. A new reply to DaVinci in the workshop offers to say it. The debt survived the quest ending |
| MC10 | After MC9, take that reply | - | `903` -- DaVinci stops, is embarrassed rather than angry, and says he has been too proud to walk ten feet for thirty years. He credits the crossbow gears too |
| MC11 | After MC10, go back to the machine | - | It no longer raises the subject. The debt is settled and it returns to its normal hissing |
| MC12 | **The other row that proves it. Never go back.** Take route 3, finish the quest, and simply never credit the engine. Talk to it a few times | - | `706` every time -- *"One sentence, where I can hear it. Until then I have nothing to say to you that is not this."* There is **no reply anywhere that betrays the promise on purpose**; it breaks by neglect |
| MC13 | Take routes 1 or 2 instead, then talk to DaVinci in the workshop | - | **No** crediting reply appears, and the machine never reproaches you. The obligation only exists if you made it |
| MC14 | **The crossbow must be untouched.** Run the vanilla crossbow-gear trade at `650 collect gears` | - | Still works exactly as before, still gives `DaVinci Crossbow Gears` for a potion |
| MC15 | **The spirit half must be untouched.** Ask him why the engine needs a spirit, and run `Obtain the Spirit Gem for DaVinci` | - | Unchanged. The two halves of the machine are independent and neither blocks the other |
| MC16 | Judge the **writing**, which no check can settle | - | Does the engine read as aggrieved rather than merely rude? Does DaVinci's embarrassment land? And is the promise worth keeping when nothing mechanical rewards it? That last one is the whole point of the release |

## Andre's own reaction to being sold

0.41.0 made the betrayal possible. These rows cover Andre answering it -- his two post-betrayal
greetings, both voiced, both with **0** incoming links in vanilla.

**Unlike 0.41.0, nothing here is a rename.** These two recordings were always correctly named; they
were silent because nothing could reach the nodes. If a line is subtitled and silent in these rows,
that is a *different* bug from the one 0.41.0 fixed and worth saying so in the report.

**`AG4` is the row to walk** -- it ends in a fight that has never happened in this game.
**`AG8` is the regression guard**: betrayal alone must not shadow 0.41.0's `1003`. If AG8 fails,
0.42.0 has undone 0.41.0.

Two markers drive it: `Lucius thrown out` (declared in 0.41.0, set by the mayor) and
`Lucius extorted` (vanilla's own, set by the five replies that take his gold).

| # | Where | Steps | Pass |
|---|---|---|---|
| AG1 | **Baseline, no betrayal.** Meet Andre on the Montaillou road, keep his secret, come and go several times | - | Normal dialogue throughout -- `02 Return Dialogue`, or `03 Return accepted Lethos quest` once the Mneme quest is active. **Neither `900` line appears** |
| AG2 | **Betray him, no money taken.** Never accept his gold; tell the mayor; return to Andre | - | *"You are a very, very bad man and you lead a trite and meaningless existence. Now leave me alone."* **And you should hear it** -- 96 KB that never played |
| AG3 | After AG2, approach him repeatedly | - | Same brush-off each time. He does not attack and does not revert to normal dialogue |
| AG4 | **The row to walk. Take his money, then betray him.** Accept gold at `830 Extortion`, then tell the mayor, then return to Andre | - | *"I paid you your blood money and still you betray me! I have had all I can stand from you, runt!"* -- audible (84 KB) -- **and then he attacks you.** That `CGoToCombatAction` has never fired in this game |
| AG5 | Survive or flee AG4, then re-approach | - | He stays hostile. He must not fall back into dialogue mid-fight |
| AG6 | **Both map paths.** Repeat AG2 and AG4 having reached him by the *other* route -- fighting past him versus talking past him | - | Identical behaviour. The two selectors (`Lucius Wrasslin`, `Talked past Lucius`) were edited identically and must agree |
| AG7 | **Order check.** Take his gold **and** betray him, with the titan hunt **unfinished** | - | The extorted line wins, not the generic brush-off. Extortion-then-betrayal outranks everything |
| AG8 | **The regression guard.** Betray him (no gold taken), **complete `Kill the Titans of Toulouse`**, then return | - | He uses **`1003`** -- *"I think our dealings are at an end, fleshling"* -- **not** the generic `900` brush-off. If the brush-off appears instead, 0.42.0 has shadowed 0.41.0's wiring and must be pulled |
| AG9 | As AG8 but **with** gold taken | - | The extorted line and the fight still win. Combat outranks the post-quest dismissal |
| AG10 | **The shipped cascade survived.** Without betraying him, verify `02 Return Dialogue`, `03 Return accepted Lethos quest`, `1100 Surrender`, `120 Andre Defeated` and `3000 Unlocked the door` all still work as before | - | Unchanged. The whole shipped chain was demoted inside the new tests and must be byte-identical in behaviour |
| AG11 | **Hand over the hearts** after betraying him, where he is not hostile (AG2 path) | - | `1002 Hearts in Hand but Lucius betrayed` still fires, as 0.41.0 intended. The two releases must compose |
| AG12 | **The Blacksmith, which must NOT have changed.** In the Gate District, commission a Lion Shield or Sacred Scimitar, collect it, and take *"Yes, I need the shield and something else"* | - | You reach `07 what more` with its full menu **including the Red Ore hand-in**. Node `80 Do You Have The Item I Need?` is a superseded draft and was deliberately left unreachable -- if it appears, something was wired that should not have been |

## The Lucius betrayal, and six silent recordings

Andre the rock titan on the Montaillou road is really **Lucius**. He hides in the village
pretending to protect it, and asks the player to kill the elders of his own tribe in Toulouse. The
player can keep his secret or tell the mayor.

**Telling the mayor did nothing in vanilla.** `951 Furious Mayor` activates a marker named
`Lucius thrown out`, and no entity of that name was declared in any map, so the flag could never be
set. Everything below hangs off declaring it.

**`LU5` proves the release. `LU9` is the regression that matters most** -- in vanilla *every*
post-quest return used the "our dealings are at an end" line, so a loyal player got a cold shoulder
they never earned. If LU9 fails, the gate is worse than before.

**Voiceover is the other half.** Audio resolves purely as `<Tree> VOs/<Node ID>.ogg` with no
indirection, so these lines were silent because filenames and node IDs disagreed by a letter. Rows
that say *you should hear him* are testing exactly that -- if the line is subtitled but mute, the
rename did not take.

| # | Where | Steps | Pass |
|---|---|---|---|
| LU1 | **The secret.** Meet Andre on the Montaillou road, get through to `805 Sticky Situation` and hear his story | - | Unchanged from vanilla. He asks you to keep his secret and kill the Toulouse titans |
| LU2 | **Keep the secret.** Take `820 PC Saves the day`, never speak to the mayor | - | Unchanged |
| LU3 | **Take his money.** `830 Extortion` | - | You get gold and the `Lucius extorted` marker sets, as in vanilla |
| LU4 | **Betray him.** Go to the mayor, take *"I've spoken with Lucius. He has been lying"* through to `951 Furious Mayor` and the reply that gets you hired | - | The mayor is furious. **This now sets a flag that persists** -- in vanilla it activated nothing |
| LU5 | **The row that proves it.** After LU4, kill the four Toulouse titans, return to Andre and hand over the four stone hearts | - | He uses **`1002 Hearts in Hand but Lucius betrayed`**: *"I've heard that you exposed me to the mayor despite the agreement we reached... you'll get not one more ounce of gold from me."* **And you should hear him say it** -- 306 KB of recording that never played |
| LU6 | Do LU5 **without** betraying him | - | He uses `1000 Hearts in Hand` and pays you, exactly as vanilla did. The two replies are mutually exclusive -- **never both** |
| LU7 | **Brother Michel.** After LU4, find him in the house interior and talk to him | - | He meets you with *"Lucius, despite his flaws, was a harmless, lonely soul. Your meddling has cast him out of the only home he is likely ever to have."* Audible (149 KB). Talk again: *"Leave. Now."* (25 KB) |
| LU8 | Talk to Brother Michel **without** betraying Lucius | - | Normal dialogue. And if Andre is dead, his shipped `05`/`07` Andre-Slain greetings must still work -- that chain was demoted to the `Else` and must be intact |
| LU9 | **The regression that matters.** Keep the secret, complete `Kill the Titans of Toulouse`, then return to Andre | - | He must **not** say *"I think our dealings are at an end, fleshling."* In vanilla he always did. A loyal player gets normal return dialogue |
| LU10 | Do LU9 **after** betraying him | - | Now he **does** use `1003` -- and you should hear it (55 KB) |
| LU11 | **`1001 Lucious Exposed`.** Reach the node where he explains whose hearts you brought | - | Audible -- 293 KB that never played. *"These cold hearts belonged to the other elders of my tribe, the ones who forced me to run for my life."* |
| LU12 | **Shylocke**, Temple District. Reach his *favors you* return greeting | - | Audible -- 91 KB. Unrelated to Lucius; same filename-drift cause |
| LU13 | **No duplicate journal.** Check the quest log through all of the above | - | Only `Retrieve the Crystal Mneme from Lucius` appears. `Help Andre the Titan with his tasks` is a superseded duplicate and must **stay** dormant |
| LU14 | **The extortion combination.** Take his gold (LU3) **and then** betray him (LU4), then return with hearts | - | `1002` fires. Note that Andre's own angrier `900 Lucius extorted and thrown out of town` greeting is **still not wired** -- that is known and deliberate, not a failure of this row |

## Convince DaVinci to Join the Dark Wielders

Implemented rather than restored -- the quest shipped as a stub with **no states**, and DaVinci's
112 dialogue nodes and 127 recordings contain **nothing** about the dark path. So there is no
vanilla behaviour to regress against here; every row below is new ground.

**Persuasion-only, by necessity.** `Races/NPCs/Wielders/Leonardo DaVinci` is **AC 1000 / HP 10000**
-- the deliberate-immortality pattern used for the game's children -- because `08 Final
Encounter.zax` holds 232 DaVinci references and its endings are a matrix over {Old Man escapes /
killed / talked to death} x {DaVinci alive or dead} x {Galileo alive or dead} x {player good or
evil}. **Do not test for a kill option; there is none, and adding one was rejected on the merits.**

**The task is optional and offered on Relican's hub**, outside the task 1-2-3 chain. A player who
never speaks to DaVinci should notice no difference at all -- `LD15` checks exactly that.

**`LD4` is the row that matters most**, and `LD9` is the only place 0.40.0 and 0.39.0 interlock.

**Expect silence.** 106 of DaVinci's 112 nodes are voiced; the three new ones are not. That is a
known, unfixable gap, not a bug to report.

| # | Where | Steps | Pass |
|---|---|---|---|
| LD1 | **The offer.** On Relican's path, talk to Lord Relican at his hub | - | A `Quest Icon` reply asks about Leonardo in the Gate District -> `90 Fixt DaVinci task`. He says he will not have him killed, *"a corpse invents nothing"*. The journal gains `Convince DaVinci to Join the Dark Wielders` |
| LD2 | Decline the task (*"Leave the tinker to his toys"*) | - | Conversation ends, no quest activated, and the reply is still offered next time |
| LD3 | **The approach.** With the task active, talk to DaVinci | - | A `Quest Icon` reply about carrying another man's words -> `800 Fixt Relican Offer`. It must appear from **all five** of his entry nodes: first meeting, the two other first-meeting variants, `3 Return Dialogue`, and `3 Return Dialogue Workshop` |
| LD4 | **The row that matters. Refuse him** -- take the ungated *"Relican is offering you power"* reply -> `802` -- then check everything he still does: his shop talk, the Wielder referral to Quinn, and `Build DaVinci's Repeating Crossbow` if you have it | - | **Nothing is withdrawn.** He argues you off the path and takes nothing away. If his crossbow quest breaks or the Quinn referral vanishes, the refusal has teeth it was explicitly not meant to have |
| LD5 | After LD4, talk to him again | - | He does **not** re-offer the conversion; the quest has moved to the refused state. He is cold but functional |
| LD6 | **The ideological route.** At Speech 50 or above, take the reply about the man left in the ether pocket | - | He concedes -> `801 Fixt DaVinci Joins`, journal advances to "return to Relican" |
| LD7 | Try LD6 **below** Speech 50 | - | That reply is absent. Only the ungated attempt and the back-out remain |
| LD8 | **The arcane route.** With General Thought **or** General Tribal at 80+, take the mastery reply | - | Present and it works. Check **both** disciplines independently -- the gate is a `COR` of vanilla's two 80-threshold cans, so either alone must suffice |
| LD9 | **Where 0.39.0 interlocks.** Carrying the **Ring of the Trapped Spirit** from the Enchanter's pact, talk to DaVinci | - | A third route appears -- *"I have been down the well... He wears my bargain now"* -- and succeeds. Without the ring it must be absent |
| LD10 | Take the back-out reply (*"Nothing. Forget that I raised it"*) | - | Conversation ends and the quest stays open: the approach reply is offered again next time. **This must be retryable** |
| LD11 | **Report success.** After LD6/LD8/LD9, return to Relican | - | A reply reports Leonardo will not stand against him -> `91 Fixt DaVinci joined`. Quest **completes** and you gain **650 XP** |
| LD12 | **Report the refusal.** After LD4, return to Relican | - | A reply reports Leonardo refused -> `92 Fixt DaVinci refused`. Quest **completes** -- it must not sit open or show as failed -- and pays **no** XP |
| LD13 | Check the journal after both LD11 and LD12 | - | No dangling entry in either case. Both paths close the quest |
| LD14 | **No interference.** Run the Quinn task and `40 dark wielder task 3` with the DaVinci quest active, and again after completing it | - | Unchanged. The DaVinci task sits on the hub, not in the numbered chain |
| LD15 | **The ignore case.** Play the whole Dark Wielder initiation and never speak to DaVinci about Relican | - | Identical to 0.39.0. The task is optional and nothing waits on it |
| LD16 | Judge the **writing**, which no check can verify | - | Does Relican's refusal to have him killed read as his own judgement rather than an engine limit? Does DaVinci's warning land as concern rather than a lecture? This is the only row that can fail on craft |

## The Enchanter's Bargain, and the Dark Wielders' missing bind step

The Trapped Ether Plane is reached through a well in La Calle Perdida -- `Well 5 door`,
`Trigger Only Once=0`, `Is Locked=0`, no key and no requirement, so it is freely re-enterable.
**Everything in this section is in a questline that has never been played**, so treat the whole
Dark Wielder path as new ground rather than as a regression surface.

The non-lethal resolution of the Enchanter is **ungated** -- `Requirement=!None` at every step of
`03 Conversation Start at Island` -> `50 Escape` -> `55 Escape 2` -> `57 Escape 3` -> `59 Winner`.
At `50 Escape` two replies read almost identically; the one mentioning that he *lost his mind*
routes to `53 Whoops` and a fight. That is vanilla behaviour, not a new trap, but it is the easiest
way to fail these rows by accident.

**`EB7` and `EB12` are the rows that prove the release.** EB7 is the Relican fallback, the only
thing standing between the DaVinci swap and an unfinishable questline. EB12 is the bind itself.

| # | Where | Steps | Pass |
|---|---|---|---|
| EB1 | **The well.** La Calle Perdida, find and enter the well | - | You reach the Trapped Ether Plane. Re-enter it a second time to confirm the door is not once-only |
| EB2 | **Kill him.** Fight the Enchanter to death as in vanilla | - | He drops `Kublai Khans Sword` and gold, exactly as before. **Nothing in this release may change this route** |
| EB3 | **Talk him to death.** The `63/65 Self Destruct` route | - | Unchanged from vanilla; he destroys himself and the crystal powers |
| EB4 | **Spare him.** Take `50 Escape` -> `55` -> `57` -> `59 Winner` without insulting him | - | He spares you, then **`61 Fixt Bound Token`** fires and you receive the **Amulet of the Trapped Spirit** |
| EB5 | After EB4, leave the plane by powering the crystal from the spirits | - | You get out **with the Enchanter still alive**. This is the shipped route; confirm 0.39.0 did not break it |
| EB6 | After EB4, re-enter the plane and talk to him | - | He is non-hostile and opens at `05 Return Dialogue 1` |
| EB7 | **The fallback, and the row that matters most.** On Relican's path, take the Sceptre shell from DaVinci's secret chamber, then **kill the Enchanter** (or never enter the plane), then talk to Relican | - | A reply offers *"I have the Sceptre, but it is a dead thing"* -> **`47 Fixt Relican Binds Shell`**. He binds it, you receive `Rod Bone WITH Spirit`, the quest completes and you continue to `40 dark wielder task 2`. **If this reply does not appear, the Dark Wielder initiation is unfinishable and the release must be pulled** |
| EB8 | **The shell is now the drop.** Open DaVinci's secret chamber | - | You get the **empty** Sceptre of Bone -- *"Fashioned darkwood that is but an empty shell without a spirit to power it"* -- not the finished one |
| EB9 | Check the quest journal after EB8 | - | `Create a Rod Of Bone` reads the new middle state about the sceptre being lifeless, not still "recover the Sceptre" |
| EB10 | **The pact.** On Relican's path, with the Enchanter spared, talk to him | - | A `Quest Icon` reply offers the hidden city of wielders -> `70 Fixt Pact 1` -> `71 Fixt Pact 2`. You receive the **Ring of the Trapped Spirit** |
| EB11 | Try EB10 **without** having joined Relican | - | The pact reply is **absent**. It is gated on the Dark Wielder initiation having been activated |
| EB12 | **The bind.** After the pact, carrying the shell, talk to him again | - | A reply offers the empty sceptre -> **`75 Fixt Sceptre`**. The shell is removed, `Rod Bone WITH Spirit` arrives, and the journal advances to "deliver the Sceptre to Lord Relican" |
| EB13 | Try EB12 **without** the shell in inventory | - | The reply is absent. It is gated on holding the shell *and* being at the bind step |
| EB14 | **The exploit, which must be gone.** Equip `Rod Bone WITH Spirit`, note Thought and Tribal, then **drop it and pick it up** five times | - | Skills do **not** climb. As shipped this granted +2 to eight disciplines per pickup, without limit. If they still climb, the fix did not take |
| EB15 | Equip and unequip the spirited Sceptre | - | The +2 to each Thought and Tribal discipline appears **only while equipped**, and is fully removed on unequip |
| EB16 | **The set bonus.** Wear the Amulet alone, then the Ring alone, then both, noting Mana Capacity each time | - | +20, +10, and **+40** -- the pair is worth 10 more than the sum. Spell Resistance +5 comes from the amulet only |
| EB17 | **The bluff route completes the pair.** Resolve him by the `40 Barter` -> `43` -> `45 Barter 3` bluff instead of `59 Winner`, then take the pact | - | You receive **both** items, not just the ring. `Trigger Only Once=1` must yield **exactly one** amulet -- if two arrive, the guard failed |
| EB18 | **The title.** Finish the dark path and answer **Yes** to Relican's Summoning Ring | - | You gain **`Ruler of Calle Perdida`** / "Dark Lord of Calle Perdida". Karma still drops 800 and the three good quests still fail, exactly as before -- the only change is that the ending now names you |

## The magic loot pipeline was never connected

From the unused-content survey, and it took tracing a chain to the end rather than one link.

`1 MASTER ALL Items in the game` is drawn by real maps -- `04 Maw of the Assasin`,
`06 Chamber of Torment`, `07 Dark Temple`, `Cortez Cave`. Walking down from it, the miscellaneous
branch yielded:

| | |
|---|---|
| weighting 17 | eight **plain, unenchanted** base items -- Amulet, Belt, Boots, Bracers, Gauntlet, Helmet, Necklace, Ring |
| weighting 2 | `All Scrolls` -> `Scroll selection MAGIC` |

And nothing else. The `*selection MAGIC` cans -- the things that pair a base item **with an
enchantment** -- were reachable for potions and scrolls only. Seven were referenced by **nothing at
all**: `Amulet`, `Belt`, `Bracer`, `Cloak`, `Helmet`, `Ring` and `Bolt`. `Wand selection MAGIC` was one
dead link from the same fate, reachable only through `All Wands`, which nothing drew from.

So **magic equipment did not drop in this game.** Only its plain versions did. The enchantment half of
the system was built and never wired in.

> This section replaces an earlier claim in the survey that 62 of 65 orphaned magic recipes were
> "redundant duplicates whose enchantments reach the player anyway." That check confirmed a selection
> can *listed* an enchantment and never asked whether the selection can was itself reachable.

### What was connected

| | |
|---|---|
| `All Wands` -> `All Misc Items except Potions` | weighting **2**, copying the `All Scrolls` entry's exact shape |
| **`Wand of Swarm`** into `Wand selection MAGIC` | weighting **5**, matching `Rigor Mortis` -- the one other `5 Unique` already in that pool |
| new `All Magic Equipment.can` | the six orphaned pools at weighting **10 each**, the same equal weighting the eight plain base items use |
| `All Magic Equipment` -> `All Misc Items except Potions` | weighting **2**, matching scrolls and wands |

**One intermediate can rather than six branches**, which is the decision worth recording. Six separate
branches at weighting 2 each would have made magic equipment **12 of 33** -- about 36% of misc drops,
against the ~9% scrolls and wands each get. The composition is now:

| branch | share |
|---|---|
| plain equipment | **74%** |
| scrolls | 9% |
| wands | 9% |
| **magic equipment** | **9%** |

All **40** enchantments across the six pools were checked before wiring and every one is implemented.

### Mojo gating, added in 0.38.1

0.38.0 connected the pools with **no progression gating**, so a `5 Unique` ring could drop in act 1
where median party mojo is 3-10. The pools weight rarity only softly -- mean weight falls Common 22.5,
Uncommon 17.1, Rare 13.7, Very Rare 12.1, Unique 8.6 -- but `Ring Metal Fist` and `Helmet Sylvant` are
both `5 Unique` at weight **20**.

`All Magic Equipment` is now a **`CInventoryItemGeneratorMojoList`** with
`Mojo Expression=CAverageMojo`, at thresholds **7 / 16 / 999** -- the same thresholds vanilla's
`All Armor` uses, not invented ones. And each tiered pool follows the `Armor LOW Mojo` idiom: it keeps
**every entry its parent had** and sets `Weighting=0` on the too-good rarities, so a diff shows weights
moving rather than entries disappearing.

| average party mojo | pools | live enchantments | rarities |
|---|---|---|---|
| **<= 7** | 2 -- Amulet, Ring | **9** | Common, Uncommon |
| **<= 16** | 6 -- all | **22** | + Rare |
| **> 16** | 6 -- all | **40** | + Very Rare, Unique |

**Belt, Bracer, Cloak and Helmet have no Common or Uncommon enchantment at all** -- every one is Rare
or above -- so at the LOW band all four would have been pools with every weight zeroed. Viability was
checked before building and they are left out of that band rather than shipped empty. That is a
property of vanilla's rarity assignments, not a design choice.

For scale, from the mana survey: act 1 median mojo is 3-10, the Crypt 18, Nostradamus 26, Alamut 40.

### What was deliberately left out

**`Fire and Ice` and `Mage`**, the other two wands in `Wands/Special/`, are **description-only
shells** -- 1,036 and 1,161 bytes with **no behaviours and no modifiers at all**. Their text promises
Fireball-and-Ice-Storm-together and +4 skill points in every magic skill; none of it exists. Wiring
them would ship unique wands that do nothing. `Fire and Ice` also carries **value 0**.

**`Boot`, `Gauntlet` and `Necklace selection MAGIC`** are each already reachable from one specific map
-- narrowly available rather than absent -- so changing their rate is a different decision from
connecting something unreachable. `Bolt` and `Arrow` are ammunition in the same position.

| # | Step | Say | Expect |
|---|---|---|---|
| WD1 | **The row this exists for.** Play act 4 or act 8 -- the Crypt, Alamut's Maw of the Assasin, Chamber of Torment, Dark Temple -- and look at what drops | - | **Magic rings, amulets, belts, bracers, cloaks and helmets.** 40 enchantments that have never appeared on those slots in this game. Previously only the plain versions dropped |
| WD2 | Compare against a vanilla install in the same maps | - | Plain equipment still dominates -- it keeps its weighting of 17 against the magic branch's 2. If plain gear has become scarce, the weighting is wrong |
| WD3 | **Wands.** Watch for any wand at all dropping | - | Wands now appear. In vanilla only `Wand Lightning Major` was placed anywhere, and the random pool was disconnected, so this is 16 enchantments appearing for the first time |
| WD4 | Specifically: a **Wand of Swarm** | - | `5 Unique`, summons insects via `Insect Plague`, and confers ranged-damage resistance while it still has charges. Weighting 5 of 255 in the wand pool, so rare -- do not expect it quickly |
| WD5 | Try a wand you find | - | It casts, and spends a charge. The `CPlugInBehaviorWand` machinery was always complete; only the placement was missing |
| WD6 | **The balance row.** Judge whether loot now feels too generous | - | Magic equipment is **9%** of one branch of one generator. If the game now rains magic items, that share is the dial. This is the row I would most expect to need adjusting |
| WD7 | Check whether magic equipment appears in **shops** as well as drops | - | Whatever vanilla does. Merchant inventories were not touched, so if shops draw from the same generator they will stock it too -- worth knowing either way |
| WD8 | Judge the **power** of the new enchantments at the act you find them | - | **Gated as of 0.38.1** -- see the three bands below. 0.38.0 shipped this branch with no progression gating at all, which was the one real defect in it |
| WD8a | **Act 1, low mojo.** Play the Gate District, Port District and sewers and watch magic equipment | - | **Amulets and rings only**, and nothing rarer than Uncommon -- 9 live enchantments. No magic belts, bracers, cloaks or helmets at all, because none of those has a Common or Uncommon enchantment to offer |
| WD8b | **Mid game, mojo 7-16.** Montserrat, Montaillou | - | All six slots now, up to **Rare** -- 22 live enchantments. Still nothing Very Rare or Unique |
| WD8c | **The Crypt onward, mojo above 16** | - | The full **40**, including Very Rare and Unique. A `Ring Metal Fist` or `Helmet Sylvant` is fair here and was not in act 1 |
| WD8d | **The row that proves the gate is real.** Find any magic equipment in act 1 and check its rarity in the item description | - | Never above Uncommon. If a Very Rare or Unique turns up early, the mojo list is not being consulted and the gating has failed |
| WD8e | Compare against **vanilla armour** drops at the same points | - | They should feel consistent -- the thresholds are literally vanilla's own 7 / 16 / 999 from `All Armor`, so magic equipment and armour now step up together |
| WD9 | Look for an item that appears **unenchanted but named** as if magic | - | None. All 40 enchantments were verified implemented before wiring, unlike the two wand shells |
| WD10 | Fight in act 1 and 2 and watch drops | - | Changed only as much as those acts draw from `1 MASTER ALL Items in the game`. Most early maps use their own tables, so the shift should be smaller there |
| WD11 | **Potions and scrolls** | - | **Unchanged.** Both branches were already connected and their weightings were not touched |
| WD12 | The eight **plain** base items | - | All still present and still at weighting 17. Verified in the shipped bytes, but this is the row that proves it in play |
| WD13 | Look for a **Wand of Mage** or a **Wand of Fire and Ice** | - | **Neither should ever drop.** They are shells with no implementation and were deliberately excluded. If one appears, something wired them by accident |
| WD14 | Boots, gauntlets and necklaces | - | Their magic versions still only come from the one map each that references them. Unchanged by design -- if that inconsistency is annoying, it is one entry each to fix |
| WD15 | Sell a new magic item to a merchant | - | It prices by its enchantment's own value. Nothing here set a price; all values are vanilla's |
| WD16 | **The regression row.** Confirm armour and weapon drops are untouched | - | `All Armor and Shields` and `All Weapons` are separate branches of the master and were not edited |

## Monster Summoning: the top two tiers were unreachable

From the unused-content survey: **`Summoned Cans/Monster Summoning Level 4 01/02/03` and
`Level 5 01/02/03` are referenced by nothing at all.** Six cans, each with its own dedicated `.Race`
and a working model, finished and disconnected -- the top two tiers of the Tribal summoning line.

One tell that they were abandoned mid-polish: **all six races are named `Black Wolf`**, copied from
the wolf summon and never renamed. The same signature as the Templar helm keeping its shield art.

### Where the tier table actually lives

Not in the skill. `Monster Summoning.Skill` references **no cans at all** -- it fires a `Spellcast`
relay, and selection happens in
`Spell Projectiles/Monster Summoning Instant Hit Projectile.InventoryItem`. That file branches on
`CSkillsNamedExpressionExpression(Monster Summoning, "single")`, and **the two sides are shaped
completely differently**:

| branch | shape |
|---|---|
| **single** | a tier ladder on skill value -- `CIsLessThan 50`, `CIsLessThan 100`, else |
| **multi** | **no skill gating at all** -- two sequential draws, a low/mid pool of 5 and a high pool of 3 |

Tier 3 previously covered skill **100 all the way to the cap**, two thirds of the range on one tier,
which is itself a sign the ladder was meant to continue.

### What changed

**The single ladder now continues**, keeping vanilla's own 50-point spacing:

| skill | summons |
|---|---|
| < 50 | Guard Dog 01, Wolf 01 |
| < 100 | Guard Dog 02, Vodyanoi 02, Wolf 02 |
| **< 150** | Guard Dog 03, Vodyanoi 03, Wolf 03 -- *contents unchanged, now bounded* |
| **< 200** | **Snake Women** (90 HP), **Ogre variant** (120), **Wererat Boss** (90) |
| **200+** | **Rock Titan Blue** (170 HP), **Desert Beast** (120), **Sand Spirit** (120) |

**The multi pool grew from 3 to 9**, adding all six new cans to the high draw. No new threshold there:
multi is already gated behind high skill by the spell's own `multi` expression, and restructuring that
side into a ladder would be a much larger change for no gameplay gain.

**The tier-4 and tier-5 blocks are clones of the tier-3 block with the can names swapped.** Every tier
carries a `CAddAIAction` that drains mana for upkeep -- the thing that makes a summon cost something --
and cloning preserves it byte-for-byte rather than rebuilding it by hand. Both new tiers verified at
**3 mana** upkeep, the same as every existing tier.

**Three attempts, two instructive failures.** The first assumed the single and multi branches were
identical ladders; they are not. The second got the conditional's fields wrong -- in this game
`CIfExpressionAction` takes **`If Expression`** (not `Expression`), plus
`Character to get attributes from`, and carries **no** `Return failure` tail, unlike
`CConditionalAction`.

| # | Step | Say | Expect |
|---|---|---|---|
| SM1 | **The row this exists for.** A Tribal caster with **Monster Summoning at 200+**. Cast it | - | A **Rock Titan**, a Desert Beast or a Sand Spirit. No summon above tier 3 has ever appeared in this game |
| SM2 | The same caster at **150-199** | - | Snake Women, an Ogre variant or a Wererat Boss -- tier 4 |
| SM3 | At **100-149** | - | Guard Dog 03 / Vodyanoi 03 / Wolf 03, exactly as before. **This tier's contents did not change**, it is only bounded above now. If it changed, the splice hit the wrong block |
| SM4 | At **under 50**, and then **50-99** | - | The two lowest tiers, unchanged. These were not touched at all |
| SM5 | **The upkeep row.** Watch your mana while a tier-4 or tier-5 summon is alive | - | It drains, at the same rate as a low-tier summon -- **3 mana** per tick. If a high summon is free to maintain, the cloned `CAddAIAction` did not come across and that is a real bug |
| SM6 | Let a tier-5 summon expire or die | - | It vanishes cleanly like any other summon, and the drain stops. The clone carried the whole lifecycle, not just the creation |
| SM7 | **The multi row.** Cast with multi-summon available (high skill) | - | Two creatures, and the second draw can now roll any of **9** options including the new six. Previously it drew from 3 |
| SM8 | Cast single, then multi, then single again | - | No interference. The two branches are separate structures in the same file and the edit touched each independently |
| SM9 | Judge whether a **Rock Titan** is too strong as a summon | - | It is 170 HP against the previous ceiling of a Wolf 03. This is the one number worth arguing about -- the cans are vanilla's own, but nobody has ever fought alongside one. If it trivialises fights, say so |
| SM10 | Check the summon's name in the combat log and on hover | - | It will probably read **"Black Wolf"** -- all six races carry that display name in vanilla, copied from the wolf summon and never renamed. **Expected, not a new bug**, but worth confirming so it can be fixed deliberately rather than found by surprise |
| SM11 | Try to maintain two summoning spells at once | - | Still refused. `CDisableRecastingOfSpellForSpellsDuration` was untouched, and the skill description says you may not |
| SM12 | Cast `Raise Undead` and `Spiritual Knight` | - | **Unchanged.** They use their own projectiles -- `Raise Undead Instant Hit Projectile` draws `Zombie 01`, `Spiritual Knight` draws the five `Knight Templar` cans. Only Monster Summoning's projectile was edited |
| SM13 | A **non-Tribal** character | - | Nothing changes. The edit is inside one spell's projectile |
| SM14 | Watch for a summon appearing with no model or dropping through the floor | - | None. All six cans resolve to real `Cache/Models/*.mdl16` files and `Rock Titan Blue` also has a `Models3D/.../Rock Titan Blue.MODEL.GR2`, so no art is missing. But these have never been spawned, so this is the row that proves it |

## The Templar set - two items, one of them broken

Asked in play: *"what are the other unused items? I didn't know the mine deed existed."* The full
survey is in [`unused-content.md`](unused-content.md); this is the first item pair taken off it.

**`Helm of the Templars` was unfinished, not merely unplaced** -- which is very likely why nobody ever
placed it. It is a `Character Slot Types/Head` item that carried **shield art in every other field**:

| field | vanilla | repaired from `Inventory Items/Helmet.InventoryItem` |
|---|---|---|
| `On the ground` | `Special Items/LionShield_PU` | `Items/PickUps/Misc Items/Helmet_PU` |
| `Basic` / `Better` / `Special` | `Armor/Shield Large Better` | `Items/Inventory Images/Armor/Helmet1` |
| `Catagory for display Grouping` | `Grouping Catagories/Shield Large` | `Inventory/Grouping Catagories/Armor` |

Someone cloned the shield, changed the name, description and slot, and stopped. `Encumbrance=2` and `Value=100` are untouched.

**And then they were given stats, because they had none.** As shipped, both pieces' only behaviours
were `CPlugInBehaviorPickUpAction` and `CPlugInBehaviorPutDownAction` -- the *sounds* they make when
handled. No armour class, no resistances, no `Wearing a Helmet` flag, no model override, and
`Inventory Addition Group=!None` so they could never be enchanted. An item described as *"shines with
the power of the Templars"* was **strictly worse than a plain helmet off any thug**.

Every number is taken from the vanilla item of the same weight rather than invented:

**The first pass of these numbers was wrong and was retuned.** It copied `Helmet` (+3) and
`ShieldMedium` (+4) because they match the pieces' encumbrance -- but encumbrance is the wrong
yardstick for a unique. A player reaching act 3 already carries `ShieldLarge` at +7 and can stack a
Rare AC addition worth +4 to +6, so the set was outclassed by gear found in acts 1 and 2. The
yardstick that matters is the **ceiling for the two slots the set occupies**:

| | the set | the best alternative for that slot |
|---|---|---|
| Helm, enc 2 | AC **+6** | `Helmet` AC **+3** -- the best base, and `Helmets/Protection` adds **+0** AC, so nothing in the game beats +3 in the head slot |
| Shield, enc 5 | AC **+8**, Piercing **+15**, Slashing **+12**, Crushing **+12**, speed **-0.03** | `ShieldLarge` AC **+7**, P15 S10 C10 -- but at encumbrance **10** and speed **-0.08** |
| both worn | **+4** AC more | the best AC *enchantments* in the game are +4 to +6, rarity 3 Rare |

**Pair total: +18 AC** against the roughly **+10** those two slots otherwise allow. For scale, base AC
is `2*(Agility+10) + 10 + Evasion` -- about 42 at Agility 6 -- and upgrading body armour from Hard
Leather to Hauberk Mail is +10. So the set is a strong reward for committing two slots to it, without
rewriting the character.

The distinguishing feature is **weight**: it protects like a great shield and carries like a medium
one, which is what a blessed Templar kit should feel like. Encumbrance and value stay at vanilla's 2
and 5, and 100.

**Two more bonuses were added on request**, and neither could be a *set* bonus. The +4 AC works
because `(AC) Armor Class` is a **computed** derived attribute, so a conditional term in its
expression re-evaluates when the counter changes. `Skills/Fighting/OneHandedMelee` is a Skill and
`Character Attributes/(LK) Luck` is plain storage with no `Expression=`, so neither has an expression
to host a condition. Both sit on the pieces unconditionally:

| | | calibration |
|---|---|---|
| Shield | `OneHandedMelee` **+5** | unique weapons give +10 to +20 (`Kublai Khans Sword` +10, `TRUE CROSS` +10, `Axe Unholy Smite` +20 Evasion) and enchantments +8 to +15 (`Falcon` +8, `Evader` +15). +5 sits below the enchantment floor, which is right for armour rather than a weapon. A Templar fights sword-and-shield, so it belongs on the shield |
| Helm | `(LK) Luck` **+1** | the blessing |

**The Luck point has no unconditional precedent, and that is worth knowing.** Of the 18
`InventoryItem`s that use `CCharacterModifierAttribute`, the shape is always *conditional* --
`Crossbow` grants +1 Perception only with the `Sharpshooter` perk. So this is the only flat attribute
bonus on any item in the game, and Luck is not a cheap stat: `Fortune`, `CriticalChance` and the Cold,
Fire and Electrical resistances all read it. The field shape is copied from the Crossbow exactly; it
is the *unconditional* part that is new, and that is a balance judgement rather than a technical one.

**The set bonus follows the Voodoo set exactly**, which is the engine's only shipped precedent. There
is no equipment *check* in this game -- `CHasItemEquipped` and every similar class return zero files.
Instead each piece increments a derived attribute with `Allow Accumulation=1`, and a **computed**
attribute reads the total. `Skill Points Per Level` is literally
`10 + Intelligence + (Number of Voodoo Items == 2 ? 1 : 0)`; the Templar bonus is the same shape added
to `(AC) Armor Class`, with a new `Number of Templar Items` counter cloned from the Voodoo one.

**Two risks worth naming.** The set bonus edits `(AC) Armor Class`, a core attribute every character
and creature uses -- `TS12` and `TS13` exist to prove the conditional is inert for everyone without
both pieces. And this adds a **130th** derived character attribute to a game that ships 129, the same
residual risk as the 93rd `.Skill` file in 0.33.0: every can carries a keyed attribute map with no
`Item Count`, so a missing key should default to 0.

**`Spirit Templar Shield` needed nothing.** `Hand` slot, `LionShield_PU`, `Shield Large` icon and
grouping, `Encumbrance=5`. It is coherent in vanilla and only ever lacked a placement.

**Both are carried by `Dead Knight Templar 5`**, inlined as full `CInventoryItem` blocks inside the
corpse's `CAIInventory` -- which is how the Amulet those corpses already carry is stored, since the
array holds definitions rather than paths. Of the five dead-Templar templates that is the only one
used just **twice**, both in act 3's `02 Hamlet Burned`, where Templars died; the other four serve 9
to 15 corpses each and would have scattered a unique set far too widely.

Editing the template rather than the map means **no new map entity**, so this reaches any save that
has not yet entered that map.

**Gate 0 caught two faults in the first splice**, both worth recording. The inventory array closes at
**4 tabs** while each item closes at **5**, so a reverse search for a 4-tab brace matched *inside* the
5-tab one and spliced the new items into the previous item -- the array then declared 3 items and held
1. The fix is `balanced()` plus the start of that brace's own line, and a round-trip through
`resource_format` so formatting is canonical by construction. This is the array-splice trap that has
cost a release before.

| # | Step | Say | Expect |
|---|---|---|---|
| TS1 | **The row this exists for.** Act 3, `02 Hamlet Burned`, on a save that has **not** been in that map. Find the dead Knight Templars and search them | - | **Two** of them carry a **Helm of the Templars** and a **Spirit Templar Shield** alongside the amulet they always had. Neither item has ever appeared in this game |
| TS2 | **The repair row.** Look at the Helm in your inventory | - | It looks like a **helmet** -- helmet icon, and a helmet on the ground when dropped. In vanilla it would have shown a large shield. If it still looks like a shield, the art repair did not take |
| TS3 | Check where the Helm sorts in the inventory list | - | With **armour**, not with shields. Its grouping moved from `Shield Large` to `Armor` |
| TS4 | **Equip the Helm** | - | It goes on your **head**. The slot was always correct in vanilla; this confirms the art change did not disturb it |
| TS5 | Equip the Shield | - | Off hand, as any shield. It needed no repair at all |
| TS6 | Drop both on the ground and look at them | - | A helmet and a shield, two different models. Both previously used the same `LionShield_PU` |
| TS7 | **Equip the Helm and watch AC.** Note your Armor Class, put it on, note it again | - | **+6** -- double the best plain helmet, and nothing enchanted beats it because `Helmets/Protection` grants +0 AC. As shipped the Helm gave **nothing at all** |
| TS7b | Equip the Shield and watch AC and resistances | - | **AC +8**, **Piercing +15, Slashing +12, Crushing +12**, attack speed **-0.03**. That beats `ShieldLarge` (+7, P15 S10 C10) on AC at **half its encumbrance** and with a lighter speed penalty -- the set's identity is protection at medium weight |
| TS7c | **The set bonus.** Wear **one** piece and note AC. Then wear **both** | - | Wearing both grants **+4 AC on top**, equal to a Rare AC enchantment. One piece alone gives no set bonus. Total for the pair: 6 + 8 + 4 = **+18 AC** |
| TS7d | Take one piece back off | - | The set bonus **goes away** and AC drops by 4 more than the piece itself. If it sticks, the counter is not decrementing and that is a real bug |
| TS8 | Search the **other** dead Templars in that map and in Montserrat | - | **Only the amulet.** Templars 1 to 4 are untouched, so the set stays rare |
| TS15 | **Equip the Shield and check your one-handed skill** | - | **+5 OneHandedMelee**. Below the +8 that enchantments give, so it should feel like a competent shield rather than a weapon upgrade |
| TS16 | **Equip the Helm and check Luck** | - | **+1 Luck**. Watch what moves with it -- `Fortune`, `CriticalChance` and the Cold, Fire and Electrical resistances all read Luck, so a single point touches several numbers. **No other item in the game grants a flat attribute**, so if this feels disproportionate, say so: it is the one number here with no vanilla precedent to anchor it |
| TS17 | Take the Helm off and confirm Luck returns | - | Back to its old value, and the derived numbers that read Luck follow it down. An attribute bonus that sticks after unequipping is a real bug |
| TS14 | **The calibration row.** Compare the set against a `ShieldLarge` plus the best helmet you can find | - | The set should be **clearly better**, or it is not worth two slots and a unique find. If it still feels outclassed, the numbers are the dial and this is the row that says so |
| TS9 | A save that **had already entered** `02 Hamlet Burned` before installing | - | The items are **absent**, by engine design -- the corpses were spawned on first entry. Expected, not a bug, and the reason TS1 specifies a fresh approach to that map |
| TS11 | **The latent-bug row.** Confirm the Helm registers as a helmet | - | It now sets `Wearing a Helmet`, which **three shipped files read**, including `Resurrect player.can`. As shipped it did not, so a Templar helm was not a helmet as far as the game was concerned |
| TS12 | **The blast-radius row.** Make a character with **neither** piece and check AC against a vanilla install | - | **Identical.** The set bonus lives in `(AC) Armor Class`, a core attribute every character uses, so the conditional must return 0 for everyone else. If base AC moved at all, back this out |
| TS13 | Check an **enemy's** behaviour in combat after the AC change | - | Unchanged. Enemies cannot equip items so the counter stays 0, but `(AC) Armor Class` is in every creature's attribute map and this is the row that proves the edit is inert for them |
| TS10 | Judge whether the placement reads | - | A battle-weary helm on a fallen Templar in a burned hamlet. If it feels like loot scattered at random rather than something left on a body, say so -- the alternative was a scripted scene rather than a corpse |

## Enemy-laid traps - caltrops from assassins and thieves

Asked in play: *"do any enemies lay traps? Is that possible?"* No, and yes.

**Traps in the shipped game are static map features** -- a `CRenderablePolygon` in **44 maps**, with a
`CTouchingPolygonTriggerAI` (`Triggered By Players=1`, everything else 0) plus a `CAISecretReveal`
that hides it behind Find Traps at `Skill Adjustment=15` and attaches a `GetCloseThen Disarm Trap`
specifier. Damage is **mojo-scaled**: 25-35 at mojo >= 16, 15-25 at >= 10, else 10-20. Nothing places
one at runtime.

**But 32 monster cans already carry trap machinery**, which was the surprise. The 18 **WarGolems** and
14 **Undead** (`Disedira`, `Festering Undead Walk`, `Second Guardian`) each have a
`CTouchingOvalTriggerAI` as an activity **on themselves** -- `X Radius=125`, `Triggered By Players=1`,
spawning a Fire Circle on entry and doing 1-2 damage every 2 seconds while the player stands in it. A
proximity hazard tied to an enemy is shipped, working behaviour; it just walks around with the golem
instead of being left behind.

(The first survey here reported all 478 cans carrying trap machinery. False positive: `Trap` matches
`Wolf Trapper Perk Checker`, which every can's attribute map lists. Third over-broad pattern of this
kind -- see also the healing one in the 0.33.0 section.)

### Everything needed was already shipping

| piece | where vanilla already uses it |
|---|---|
| spawn an entity at my own feet | `CCreateEntityFromCanAction{New Location=$Trigger}`, **73 uses** |
| the trap's trigger | `CTouchingOvalTriggerAI`, already on 32 enemy cans |
| the damage | `CActionDoDamage` + `CXRPGDamage`, mojo-scaled, as in every map trap |
| fire once per enemy | the `CSeriesAction` one-shot, as the Priest's shield and 0.34.0's draughts |
| clean up afterwards | `CDeleteAction`, how vanilla's spawned pickups remove themselves |

### The two questions that had to be answered first

**Can it hurt other enemies, or the player's companions?** **No.** The map trap and the golem aura use
an identical pattern -- `Triggered By Players=1` with `Anything`, `Player Friends`, `Enemies`,
`Projectiles` and `Companions` all **0** -- so `Character To Damage=$instigator` can only ever resolve
to the player. Copied field for field, and confirmed in the deployed bytes as `(0, 1, 0, 0, 0)`.

**Does it survive its creator, and does it clean up?** Spawned entities are independent of their
creator, and vanilla's spawnable pickup can uses `CDeleteAction` to remove itself after use. This one
is `Trigger Only Once=1` and then deletes itself -- with the delete placed **last**, because an action
after a `CDeleteAction` never runs.

### What was built

`Resources/Common Objects and Scripts/Fixt Caltrops Entity.can` -- cloned from vanilla's spawnable
spirit-pickup can so it carries every field the engine writes, with the template's 32KB mana
specifier replaced by the trigger above. **Radius 55**, `Piercing` damage on vanilla's own three mojo
tiers but at about half a map trap's numbers, because these are improvised and a fight can hold
several:

| player mojo | caltrops | a map trap, for comparison |
|---|---|---|
| >= 16 | 12-18 | 25-35 |
| >= 10 | 8-12 | 15-25 |
| below | 5-9 | 10-20 |

**48 cans lay one**, each exactly once, from their previously empty `Damaged Script Action`: **12
assassins** (`Assasin`, `Bow`, `Zealot`, `Master`, each in three tiers) and **36 thieves** (the
`Thugs/Theif` and `Sewers/Sewer Theif` ladders). Laid on **first being hurt** rather than on engage,
which is better flavour -- a thief scattering caltrops to cover itself -- and keeps the unknowns down,
since no health gate is involved.

**The patch is visible** and deliberately does *not* use `CAISecretReveal`. A dedicated map trap you
must find with Find Traps is fair because it was laid in advance; one dropped mid-fight that you
cannot see would only be a damage tax. Visible is what makes **position** matter, which is the whole
point: the healer made target priority matter, this makes ground matter.

**A balance concern, raised once.** Forty-eight layers means a crowded sewer fight could produce five
or six patches. Each is one-shot, small and self-deleting, so it should self-limit -- but `CT9` is the
row that will say otherwise, and the dials are the radius and the damage rather than the number of
layers.

| # | Step | Say | Expect |
|---|---|---|---|
| CT1 | **The row this exists for.** Fight a thief or assassin, wound it once, then watch the ground | - | A **visible patch appears at its feet**. Walk into it: you take Piercing damage and the patch disappears. Nothing in Lionheart has ever had an enemy place a hazard before |
| CT2 | Wound the same enemy repeatedly | - | **One patch only.** If it scatters caltrops every time it is hit, the `CSeriesAction` one-shot is not holding -- the same failure `PO2` watches for, now backed by decompilation showing the index is per-instance, so a failure here would be a build error rather than a wrong assumption |
| CT3 | **The safety row.** Lure *other enemies* across a patch | - | **They are unharmed.** Only `Triggered By Players` is set. If an enemy triggers it, the trigger flags are wrong |
| CT4 | Take a **companion** across a patch | - | **Unharmed.** Companions and player friends are both 0. This matters more than CT3 -- a trap that kills Fernand would be a serious fault |
| CT5 | Walk around a patch rather than through it | - | **Nothing happens.** It is avoidable, and that is the design -- if patches land where you cannot avoid them, say where |
| CT6 | Kill the layer, then walk into its patch | - | The patch **still works**. It is an independent entity, not tied to its creator's life |
| CT7 | Leave a patch untriggered and fight on for a while | - | It stays until walked on. It only removes itself after firing, so an unused patch persists for the fight |
| CT8 | Leave the map with patches still on the ground, then come back | - | Whatever the engine does with the save snapshot. Not a designed behaviour, just worth knowing -- report what you see rather than judging it |
| CT9 | **The balance row.** A crowded fight: the Thieves Congregation, or a sewer room with five thieves | - | Five patches at most, one each. Judge whether the floor becomes unmanageable. The dials are radius 55 and the damage, not the number of layers |
| CT10 | Compare the damage against a real map trap in the Crypt or Alamut | - | The caltrops should hurt **noticeably less** -- about half -- and scale with your mojo the same way |
| CT11 | Try **Find Traps** near a patch | - | **Nothing to find.** These are visible by design and carry no `CAISecretReveal`. If that reads as a missed opportunity rather than a kindness, say so -- the machinery exists and could be added |
| CT12 | Try to **disarm** a patch | - | **Not offered.** Same reason. The map traps' disarm specifier was deliberately not copied |
| CT13 | **The regression row.** Listen to the thieves while fighting them | - | Barks intact on all 36 thief cans. The assassins never had any, which is why 12 of the 48 are silent and that is not a fault |
| CT14 | Watch an assassin's attacks after it lays a patch | - | **Unchanged.** The hurt slot was empty on all 48 and nothing else in any can was touched |

## Potion mimics - the veterans carry one draught each

Asked in play: *"can we give enemies a skill they can only use once to mimic an item?"* Yes, and
vanilla already ships one -- the Priest's shield. Two things had to be settled before building on it.

**Can a one-shot be gated on health?** Yes. There is no health-test *action* in the game --
`CCheckHealthAction`, `CIsHurtAction`, `CVariableHealth`, `CCheckHitPointsAction` are all **zero
files** -- but **`CExpressionHealthPercent`** exists and is used **33 times**, including by the
`Die Hard`, `Adrenaline Rush`, `Grace Under Fire` and `Displacement` perks and by the Jafar duel,
always in one shape: a `CExpressionAction` wrapping
`CIsLessThanOrEqual{CExpressionHealthPercent, CConstant}`. Separately, `(HP) Hit Points` gives the
**maximum** and `CExpressionHitPointsRemaining` the **current** -- vanilla subtracts one from the
other to heal to full in the Gate District, which is how the two were told apart.

**Does one-shot mean once per spawn?** Yes. `CSeriesAction` advances one item per execution and
`When Done=Repeat Last Action` then loops the final item -- that is how the Priest shields itself once
and attacks forever, and how a Mana Tome walks down six declining grants. The index is per
**instance**, not per can: `Next Action Index`, `Executed Action`, `Number Of Times Triggered` and
`Has Triggered At Least Once` are all written into the template as zeroed mutable counters, and if the
index were shared then only the very first Priest in the game would ever shield.

### How it is wired, and one structure that was rejected

The obvious build puts the health test *inside* the series as a `CIfAction` with
`Return failure if the If failes=1`, so a failed test does not advance it. **That value has zero uses
in vanilla** -- all **2,526** are `=0` -- so it was avoided rather than trusted.

Instead the test sits *outside* the series. The series only ever executes when the soldier is already
low, so its first execution is the drink and every execution afterwards lands on an inert
`CSucceedAction`. Identical semantics, and every field value used is one vanilla exercises.

It goes in **`Damaged Script Action`**, which was empty on all twelve cans -- a free hook that fires
when the soldier is hurt. The draught restores **35% of the soldier's own maximum**, which self-scales
across the family rather than needing a number per can, and fires at or below **40%** health. A
`Divine Strength` effect plays so the player can see it happen.

| can | max HP | drinks at | restores |
|---|---|---|---|
| `Soldier3` | 100 | 40 | 35 |
| `Soldier3 Tough` | 123 | 49 | 43 |
| `Soldier3 Super` | 148 | 59 | 52 |
| `Soldier4` / `Soldier4 Mace` | 147 | 59 | 51 |
| `Soldier4 Tough` / `Mace Tough` | 173 | 69 | 61 |
| `Soldier4 Super` / `Mace Super` | 206 | 82 | 72 |
| `Soldier4 Bow` | 115 | 46 | 40 |
| `Soldier4 Bow Tough` | 137 | 55 | 48 |
| `Soldier4 Bow Super` | 168 | 67 | 59 |

**`Soldier1` and `Soldier2` are deliberately excluded** -- twelve cans, byte-identical to what they
were. Only the veteran tiers carry a draught, which is also the in-fiction reason: a conscript does
not have one.

These cans are **shared with act 3 Montaillou and act 7**, so unlike 0.32.0's mana this is not
act-6-only. That is intended here.

**A mistake worth recording.** The first build of this sourced each can from the **vanilla** archive
rather than through `lhbuild.read()`, which prefers `files/`. All twelve were already Fixt overrides
carrying 13 bark references and an attack bank from the bark release, and all of it was destroyed --
**and Gate 0 passed**, because the result was still structurally valid. It was caught only because
regenerating `mod.json`'s file list reported *"added: 0"* when twelve additions were expected. The
files were restored from `HEAD` and the build now asserts that the bark count is unchanged and that
the only textual difference is the hurt slot itself.

| # | Step | Say | Expect |
|---|---|---|---|
| PO1 | **The row this exists for.** Fight a `Soldier4 Super` (act 6 sieges, act 3 Montaillou, act 7). Take it below **40%** health without killing it | - | It **heals once**, about **72 HP**, with a visible `Divine Strength` flash. Then never again, however long the fight runs |
| PO2 | Keep fighting the same soldier after it has drunk | - | **No second draught.** One per soldier, per spawn. **No longer a structural unknown:** decompilation puts `Next Action Index` at offset `0x14` *inside* the `CSeriesAction` object, and vanilla ships the same one-shot idiom in monster cans -- `Snakebreed Summoner` and four others run a one-shot summon sequence that would only ever fire for the first creature spawned if the index were shared. This is now an ordinary confirmation row |
| PO3 | Hit a soldier **once** for light damage, well above 40% | - | **Nothing.** It does not waste the draught on a scratch. This is the half that the health gate buys, and the reason the potion is not simply in series position |
| PO4 | Kill a fresh `Soldier4 Super` in one burst from full health | - | **No heal at all.** It never got below 40% while alive, so the draught is never drunk -- burst damage beats it, which is the intended counterplay |
| PO5 | Fight a **`Soldier1`** or **`Soldier2`** of any variant | - | **No draught.** Only the Soldier3 and Soldier4 tiers carry one |
| PO6 | Fight each of the twelve: `Soldier3` ×3, `Soldier4` ×3, `Soldier4 Bow` ×3, `Soldier4 Mace` ×3 | - | All drink, scaled to their own maximum -- 35 at the bottom of the ladder, 72 at the top |
| PO7 | **The regression row.** Listen to the veterans in a long fight | - | Their **barks still work**. The first build of this destroyed the bark bank on all twelve cans; they were restored, but this is the row that proves it in play rather than in a diff |
| PO8 | Watch a soldier's attacks after it drinks | - | **Unchanged.** The draught is in `Damaged Script Action`; the attack bank in `Shoot Completed` was not touched, and `Skill to select` counts are identical to before |
| PO9 | Judge whether it changes the fight | - | A veteran should feel like it has **one more round in it** than before, not like a different enemy. If a `Soldier4 Super` now feels spongy, the dial is the 35% fraction or the 40% threshold -- say which direction |
| PO10 | Fight a **mixed group**: a Priest plus veteran soldiers | - | The Priest heals them *and* they drink their own draught. That stacking is intended but has never been seen -- if it makes a group unkillable, this is the row that will say so |
| PO11 | Check the drops after killing one | - | **Unchanged.** No drop table was touched; the veterans still drop no spirit energy, which is a separate note in the act 6 section |
| PO12 | Look for the effect being visible | - | A `Divine Strength` flash at the soldier, with sound. If the heal happens invisibly the mechanic is unreadable and the effect needs changing -- it matters that the player can tell a potion was drunk |

## The first enemy healer in the game

Asked in play: *"are there any enemy healers? I've never seen that."* There are none, and the
measurement is exhaustive rather than a spot check. Across all **478** vanilla monster cans, the
complete set of skills any enemy ever selects is ten entries:

| skill | cans | | skill | cans |
|---|---|---|---|---|
| `Fighting/OneHandedMelee` | 104 | | `…/Ice Javelin` | 13 |
| `Magic Thought/Offensive/Lightning Bolt` | 42 | | `…/Ice Missile` | 11 |
| `…/Spike` | 37 | | **`Defensive/ENEMY Magical Shield`** | **3** |
| `…/Fire Orb` | 28 | | **`Defensive/Magical Shield`** | **3** |
| `…/Static Charge` | 26 | | `Magic Divine/Offensive/Celestial Smite` | 2 |

Eight are damage. Two are a defensive buff. Nothing heals, nothing cures, nothing summons a medic.
(An earlier pass of this survey reported all 478 cans referencing healing; that was an over-broad
match on enemy **drop tables** carrying `Potion Mass Healing`. Dropping a healing potion is not
casting one.)

### Why there were none, and it is one line

`Magic Divine/Defensive/Healing` is blocked from enemies two separate ways:

1. A single `CCheckCategoryAction` on `Target Name=$Trigger` checking **`Player,Player Friend`**. The
   skill's area oval actually carries `Trigger Anything=1`, so it catches *everyone* in radius -- that
   category test is the only thing deciding who gets healed.
2. Its magnitude reads `CVariableSkill` on the **caster's own** Healing value, with *output 0 if input
   is below input base*. An enemy has no Healing skill, so even ungated it would heal **zero**.

### Vanilla already ships the recipe

Diffing `Magic Thought/Defensive/Magical Shield` against `ENEMY Magical Shield` -- the only
enemy-variant spell in the game -- gives the exact transformation in five parts: drop the *Player has
cast a spell* bookkeeping modifier, flip the oval's `Trigger if Player` / `Trigger if Enemy` flags,
drop a `CIfAction` gating on category `Player`, reparent to an unlistable parent with `Image=!None`
and a zeroed initial range, and add an **always-false** `Display and Cast Requirement` (`0 == 1`) so
the player can never see or cast it. The English Priest then carries it by a **race preset of 150**,
while its can lists the skill at `0` like every other can in the game.

`Skills/Magic Divine/Defensive/ENEMY Healing` follows that recipe, with **one deliberate departure**:
`ENEMY Magical Shield` left its magnitude expressions pointing at the *player* skill's name, so on a
Priest those read 0 and the preset's only real job is making the skill selectable. All **13**
self-references here are repointed to `ENEMY Healing` instead, so the 150 preset is what the heal
actually scales from -- about **11-18 HP** per trigger, and the oval's `Max Times To Trigger=2`.

### What carries it

The Priest's `Shoot Completed` was already the mechanism this project has been looking for, and it is
vanilla: shield itself **once**, then a `CRandomAction` over three offensive spells which
`When Done=Repeat Last Action` repeats forever. The heal is a **fourth entry in that random bank**, so
roughly one cast in four is a heal.

**All three English Priest tiers carry it**, on vanilla's own ladder for these cans: `ENEMY Magical
Shield` is preset 150 / 200 / 250 across `Priest` / `Tough` / `Super`, so the heal matches it exactly.
With `MinHeal` base 3 step 17 and `MaxHeal` base 6 step 24 over an input range of 1 to 300, that is
about **11-18**, **14-22** and **17-26 HP** per trigger.

The base tier shipped alone in 0.33.0 so one can could prove the mechanism first; the other two were
added at the request of the person playing it, **before `EH5` or `EH1` had been played**. That is a
deliberate trade and it widens the untested surface from one can to three -- if `EH5` fails, three
cans and a skill come back out rather than one.

Three priests are deliberately **not** included. `Priest Near Death` selects no skill at all and is a
scripted one-off rather than a tier. The **Nostradamus Priest trio** is a separate can family in act 5
that casts the plain `Magical Shield` rather than the ENEMY variant and rotates six selections instead
of four, so it needs its own pass. And the **Priestess** line is a different line -- it was given four
offensive spells earlier and never had a shield.

**The heal radius is a flat 200.** Of the 24 Priest generators in the game, **17 sit within 200 of a
soldier or golem generator** (median 135) -- Crossroads to England at 40, Gate District Siege at 57,
Temple District at 84, Hamlet Burned at 119. In the other 7 the Priest can only reach itself.

**The one unverified assumption.** This is the **93rd** `.Skill` file in a game that shipped 92, and
every character can carries a `Skill Values` map enumerating all 92. That map declares **no
`Item Count`** -- it is a keyed map, like `Tree List=CSortList2D` -- so a missing key should simply
default to 0, which is what every can already holds for every skill it does not use. That reasoning is
why `EH5` exists and why it is the row to run first if anything behaves oddly.

| # | Step | Say | Expect |
|---|---|---|---|
| EH5 | **Run this before the rest.** Start a new game and play any ordinary fight -- thugs in the Port District will do. Also skim your character sheet's skill list, and fold in `EH3` while you are there | - | **You are looking for nothing to happen.** Port thugs are not the Priest family, so no new behaviour should appear; this only confirms that adding a 93rd `.Skill` to a 92-skill game broke nothing. **Checked 2026-10-10 and the risk is narrower than this row used to claim:** `Skill Values` is keyed by **full path name** with **no `Item Count`** (184 entries of `Skills/<path>=v,min,max`), so there is no positional index and **adding a skill cannot shift anything**. The only live question is whether a name-lookup miss returns 0 or errors. Fail looks like an enemy standing inert or using a visibly wrong attack, a blank or duplicated entry in the skill list, or a crash on entering combat or opening the skill tree -- **not** odd numbers. If it fails, the fallback needs no new skill at all: `CGiveHealthToCharacterAction` fired from a can makes an enemy heal itself. **PASSED 2026-10-10** -- Port District thugs fought normally on a fresh game. The 93rd `.Skill` breaks nothing, so **0.33.0 and 0.34.0 are no longer at risk of wholesale removal** and the name-keyed `Skill Values` reading is confirmed in play. Note this clears the *structural* gate only: the healing feature itself is still unproven, and `EH1` (act 6, a Priest and soldiers together) remains the row it exists for |
| EH1 | **The row the feature exists for.** `Gate District Siege` or `Temple District Siege`, a fight with a **Priest and soldiers together**. Wound a soldier, do not kill it, and watch the Priest | - | The soldier's health **goes back up**. This is the first time anything in Lionheart has healed an enemy, and it is the one thing that cannot be proved statically |
| EH2 | Fight a Priest **alone** and wound it | - | It heals **itself** -- the Priest is `Category=Enemy` like everything else, so it is inside its own oval |
| EH3 | **The safety row.** Cast your own **Healing** on yourself with enemies nearby | - | It heals **you and your friends only**, exactly as before. The vanilla `Healing.Skill` was not touched and is still gated to `Player,Player Friend`. If your heal is now topping up enemies, stop and report immediately |
| EH4 | Open your skill tree and look under Magic Divine / Defensive | - | **No `ENEMY Healing` anywhere**, not castable, not listed, no icon. It is reparented under Fake Wand Spells with `Image=!None` and an always-false display requirement |
| EH6 | Watch a Priest over a long fight and count | - | Roughly **one cast in four** is a heal; the other three are Fire Orb, Spike or Lightning Bolt. If healing feels relentless, the bank weighting is the dial -- say so rather than guessing a number |
| EH7 | **Does it change how you fight?** Take the same Priest-and-soldiers fight twice: once ignoring the Priest, once killing it first | - | Killing the Priest first should be **noticeably better**. That is target priority, and it is the entire point -- the first thing in this game that makes *your* behaviour change rather than the enemy's |
| EH8 | Judge the magnitude: about **11-18 HP** per trigger, up to twice per cast | - | Enough to matter, not enough to make a soldier unkillable. If it out-paces your damage, the race preset of 150 is the dial |
| EH9 | `Crossroads Siege` -- where the nearest soldier generator is **308** away, beyond the radius | - | The Priest heals **only itself**. Expected, not a bug: 7 of the 24 Priest placements are out of reach of anyone else |
| EH10 | Act 3 `02 Hamlet Burned` and the act 7 shrine chambers, which also place Priests | - | Same behaviour. The can is shared, so this is not act-6-only -- unlike the mana change in the same release |
| EH11 | Kill a Priest and check the drops | - | **Unchanged.** `English Priest Drop Action` was not touched; it carries no spirit energy, which is a separate note in the act 6 section |
| EH12 | Fight **`Priest Tough`**, then **`Priest Super`** | - | Both heal, and **harder**: presets 200 and 250 against the base tier's 150, so roughly **14-22** and **17-26 HP** per trigger. If a Super Priest out-heals your damage outright, that is the row to report and the preset is the dial |
| EH13 | Compare the three tiers side by side if you can | - | The heal should scale with the tier the same way their shield already does -- the presets are copied from `ENEMY Magical Shield`'s own 150/200/250 ladder on these exact cans, not chosen freshly |
| EH14 | Fight **`Priest Near Death`** | - | **No healing.** It selects no skill at all in vanilla and is a scripted one-off, so it was left alone |
| EH15 | Fight the **Nostradamus Priests** in act 5 (`English in Caverns of Nostrodomus`) | - | **No healing.** A separate can family that casts the plain `Magical Shield` and rotates six selections rather than four; it needs its own pass rather than the same edit |

## Act 6 - the siege had no mana in it

Reported by a player: *"mag builds suffer from lack of mana during war with England and later on in
the game. Possibly add more mana in cavern of Nostradamus and crypt?"*

**The report is right about the war and wrong about the other two**, and measuring it says why. Mana
reaches the player two ways -- `Spirit N Generator` founts placed in a map, and spirit energy dropped
on death -- and every act in the game is generous in one of them:

| | founts | placed mana | tomes | drop rate |
|---|---|---|---|---|
| act 4 Crypt | 171 | 9,733 | - | **94%** |
| act 5 Nostradamus | 122 | 6,895 | - | **97%** |
| act 7 English Shrine | 46 | 3,419 | **4,909** | 19% |
| act 8 Alamut | 183 | 14,207 | - | 73% |
| **act 6 war with England** | **64** | **4,156** | - | **10%** |

The Crypt and Nostradamus are the two **highest** drop-rate acts in the game. Their thin fount
placement is a deliberate trade -- the mana comes from kills instead -- so adding founts there would
re-solve a solved problem. Act 7 looked like the worst in the game on placement alone until the
**Mana Tomes** were counted: ten of them, only in the shrine, a mechanic that exists nowhere else.
Each is `Trigger Only Once=0` over a `CSeriesAction` of declining grants (125-150, then 75-100, 50-75,
25-50, 20-30) whose sixth item is a balloon with **no mana** (`Node ID=03 Empty`), and `When Done=
Repeat Last Action` repeats *that* -- so a tome is a canteen, not a font, worth 170-905 each and
**4,909 for the act**. That more than doubles act 7 and settles it.

**Act 6 is the only act at the bottom of both axes at once**, and within it the starvation is almost
entirely two maps:

| act 6 map | spawns | founts before | mana before | per spawn |
|---|---|---|---|---|
| **Crossroads Siege** | 427 | 14 | 897 | **2.10** |
| **Crossroads to England map** | 79 | 1 | 95 | **1.20** |
| Gate District Siege | 149 | 19 | 1,077 | 7.23 |
| Temple District Siege | 154 | 30 | 2,087 | 13.55 |

Crossroads Siege carries **40% of the act's enemies on 14 founts.** Gate District and Temple District
are already healthy and were **not touched**; `7.23` -- Gate District's own ratio, an in-act reference
rather than an invented target -- is what the two Crossroads maps were brought to:

| | founts | mana | per spawn |
|---|---|---|---|
| Crossroads Siege | 14 -> **43** | 897 -> **3,061** | 2.10 -> **7.17** |
| Crossroads to England map | 1 -> **8** | 95 -> **551** | 1.20 -> **6.97** |

**Why founts and not drops.** The other axis is where the real oversight looks to be. Of the 50
`Monster Cans/English Enemies` cans, the split is exact:

| | spirit drop |
|---|---|
| 19 **WarGolem** cans | `5Huge Spirit Charge Drop Action` -- **174**, the largest charge in the game |
| 6 **Priest / Priestess** cans | `4Large Spirit Charge Drop Action` -- 95 |
| **24 Soldier** cans (+ `Priest Near Death`) | **none at all** |

So the English were not designed dry -- their golems drop the biggest charge in the game and their
priests the second biggest. The **soldiers specifically were skipped**, and the soldiers are the bulk
of the siege, which is the whole of act 6's 10% drop rate. Vanilla even ships the mechanism to fix it:
`Chance 1 in 2 Small2 Spirit Charge Drop Action.can` and `Chance 1 in 3 XtraSmall1 Spirit Drop
Action.can`.

It was **rejected on scope**, not on merit: of the 52 monster cans act 6 spawns, **not one is exclusive
to act 6.** Every English can is shared with act 3 Montaillou and act 7, so a drop-table edit cannot
be confined to the siege -- it would land in an act deliberately left alone and in the act the tomes
already fix. Map founts are the only lever that is act-6-only. **If a wider pass is ever wanted, the
24 soldier cans are the better repair** and this is the note that says why.

Each new fount is templated from the **verbatim vanilla fount block**, so it carries every field
vanilla writes, and each is placed **inside an enemy generator's own oval** -- walkable by
construction, because the engine spawns enemies across that area. Vanilla itself puts founts as close
as 6 units to a spawn point in these maps; the new ones run 0-134, well inside that. The edit is
provably additive: every original byte of both maps is unchanged.

| # | Where | Steps | Pass |
|---|---|---|---|
| MN1 | **Crossroads Siege**, as a mage, on a save that has **never entered act 6** | Fight the siege normally and do not go out of your way to hunt pickups | You run dry **noticeably less** than before. This is the row the whole change exists for, and it is a feel question -- report whether it still runs out, not whether you saw the orbs |
| MN2 | The same map, same character | Count roughly how often a spirit orb is within reach of a fight | Mana now appears **where the fighting is**, because every new fount sits inside an enemy spawn area. If orbs feel like they are in empty ground instead, say so |
| MN3 | **Crossroads to England map** | Walk it end to end | Eight founts rather than one. This map had the worst ratio in the act at 1.2 mana per spawn |
| MN4 | **Gate District Siege** | Play it | **Unchanged.** 19 founts, 1,077 mana. If this map feels different, something leaked and the change is wrong |
| MN5 | **Temple District Siege** | Play it | **Unchanged.** 30 founts, 2,087 mana. Same test as MN4 |
| MN6 | Any new orb | Walk over it | It is picked up and credits mana like any other. The blocks are copies of vanilla's own fount, so a difference here means the template is wrong |
| MN7 | Watch for an orb inside a wall or on unreachable ground | - | None. Placement is inside generator ovals only, but *walkable is not reachable* -- if one is stranded behind geometry, report the map and roughly where |
| MN8 | Two orbs stacked on the same spot | - | None. All 36 positions are distinct and checked against the existing founts |
| MN9 | A **melee** character through Crossroads Siege | - | No worse than before. Nothing was removed and no enemy changed; the only risk is orbs cluttering a fight visually |
| MN10 | **Act 3 Montaillou** and **act 7 English Shrine** | Play any English fight | **Unchanged.** No can was edited, so no drop behaviour anywhere in the game moved |
| MN11 | **Act 7**, find a Mana Tome and use it repeatedly | - | Declining grants, then an *"empty"* balloon forever. This is vanilla behaviour, measured but **not modified** -- confirm it matches the description above |
| MN12 | A save that **had already entered** Crossroads Siege before installing | - | The new founts are **absent**, by engine design: a map's entity list is baked into the save on first visit. This is expected, not a bug, and is why MN1 specifies a fresh save |

**What was deliberately not done.** Act 3 Montaillou measures 7.6 mana per kill at an 11% drop rate,
worse on drops than the act that was reported -- but that figure counts generator groups only and
excludes individually placed named enemies, so the number is not trusted and nobody has reported it.
It is left alone. Act 6's **health** pickups are also worth a look some day: all four siege maps carry
**zero** `Health N Generate Action` founts, which is its own anomaly and outside what was asked for
here.

## 0.31.0 / 0.31.1 - Butu Khan's heir takes the Ravine Cave

`Mongol Goblin Hat Super` was **placed nowhere in the game**, and its race is the toughest goblin
statline there is -- **250 HP, AC 225, harder than the Khan himself**. The hat line steps 60 -> 80 ->
250 where every other goblin ladder steps about 1.25x, so it was never a third tier: it is a boss
statline filed under hats, which vanilla lent to `Mongol Goblin Khan` for its numbers until 0.30.1
gave that can a race of its own.

And vanilla names a second Khan, exactly once, in a flavour line on an item:

> *"Collected by **Butu Khan**, this book of poetry contains many free verses of Goblin Poetry."*

The `Butu Khan Poetry Book` sits in the **Goblin Warrens**, in Plumjum Khan's own cave, and
`WengChoi.DialogTree` buys it as a rare book without anyone saying whose it was. So a second goblin
dynasty exists in the fiction, and its Khan's book is a curio on the floor of the goblin who outlasted
him.

**After Montserrat, Ravine Cave East belongs to Butu's heir.** Act 1 is untouched.

| | |
|---|---|
| gate | `CWasQuestEverActivatedAction` OR'd over the three Montserrat quests `Brother Montgomerie` hands out -- `Calle Perdida.zax` already uses that class on one of them as a progression gate |
| the flip | entry trigger at the `Start Here` spawn (1364, 1721), once: deactivate `Khan Goblins` and `Goblin Cave Post`, delete them and the three arguers, activate 8 Butu posts and Hrargrub |
| precedent | the deactivate-and-delete swap is at **101 sites**, e.g. `Calle Perdida`'s *"RESET MAP for Invulnerable Cedric"* |
| the tribe | **24 of capacity** plus the heir, recoloured `07 Red` -- of the engine's 17 hue palettes, **16 are used nowhere** in vanilla |
| the heir | `Characters/Monsters/Mongol Goblin King`, which belongs only to the Warrens Khan and the Rumjun Khan. He already looks like a Khan, which is the argument he is making |
| where he stands | the furthest post from the entrance, **(2319, 748)**, about 1360 units in |

**The snapshot rule cuts the wrong way here and must be said out loud.** New map entities only exist
for a save that had **not** entered `Ravine Cave East` when the mod was installed. The players most
likely to walk back in are exactly the ones who were there in act 1, so anyone installing
mid-playthrough after visiting East gets none of this.

| # | Step | Say | Expect |
|---|---|---|---|
| BU1 | **Act 1**, fresh `Ravine Cave East` entered from `Scar Ravine`. Fight through it | - | **Exactly as 0.30.0 and 0.30.1 left it** -- the Khan's goblins, four `Goblin Cave Post` hat posts, the officer alarm, the three-goblin argument. No red goblins, no Hrargrub |
| BU2 | Reach Montserrat and talk to **Brother Montgomerie**, then return to `Ravine Cave East` | - | The cave is **Butu's**. Red goblins at the four post positions, and nothing of the Khan's left alive or spawning |
| BU3 | Count what is there | - | About **24 of capacity** plus the heir, so a shorter fight than act 1's 93 -- the point is that it changed hands, not that it got bigger |
| BU4 | Look at them | - | **Visibly a different tribe.** `07 Red`. If they read as ordinary goblins in the cave's lighting, say so -- `11 Black` and `08 Purple` are the alternatives |
| BU5 | Walk to the far end, **(2319, 748)** | - | **Hrargrub**, on the Goblin King model, and he **talks instead of attacking**. 250 HP / AC 225 if it goes wrong |
| BU6 | Read what he calls himself in the log if you fight him | - | **Hrargrub**, from his own race. His tribe log as *Butu Officer*, *Butu Archer*, *Butu Goblin* |
| BU7 | Re-enter the cave again after the takeover | - | Still Butu's. `Trigger Only Once=1` on both the trigger and the relay |

### What he says depends on what you did about the Khan

| # | Step | Say | Expect |
|---|---|---|---|
| BU8 | Arrive having **killed Plumjum Khan** | *"Plumjum Khan is dead. I killed him."* | `20 you emptied the chair` -- *"You emptied the chair. I am standing in it. I had six winters of reasons and you did it in an afternoon"* |
| BU9 | Arrive as the Khan's **Champion** (`Goblin Rank` 3) | *"I am the Khan's Champion."* | `30 take off his mark`. He offers the choice; **refusing fights him**, and so does choosing the fight reply |
| BU10 | Arrive at **rank 1 or 2** | *"The Khan gave me a rank."* | `40 he gives everyone ranks` -- *"He gives ranks the way he gives speeches, and both cost him nothing. Butu gave his goblins poems."* |
| BU11 | Arrive having completed **`Rid the Dryad's Forest of the Goblins`** | *"I have been killing his goblins for weeks."* | `50 a qualification` -- *"I am not fond of you. I am extremely interested in you."* |
| BU12 | Arrive with **no goblin history at all** | *"Who was Butu?"* | `60 who was butu`, and the line the whole scene is built on: *"He has drawn plans for six winters. Have you seen the plans? They are very good plans."* |
| BU13 | All five routes | - | Each leads to `90 the book`. Five entry reads, two of them quest tests in `Custom Requirement=` and two from Fixt's `Goblin Horde *` cans |

### The book

| # | Step | Say | Expect |
|---|---|---|---|
| BU14 | At `90 the book`, **without** the poetry book | *"I will find it."* | `95 agreed`. He does not stand the cave down yet |
| BU15 | Get the `Butu Khan Poetry Book` from the **Goblin Warrens** and bring it back | *"I have it here."* | `100 the book returned` -- *"He takes it in both hands, and does not open it."* The book leaves your inventory, XP, and the cave stands down |
| BU16 | **If the book is already gone**, tell him so | - | **You cannot buy it back** -- an earlier draft of this row said you could, and that was wrong. The turn-in removes the item, Weng Choi's two merchant inventories hold **no books at all**, and the Goblin Warrens copy is the only one placed in the game. So the errand would have been unwinnable; `BU38`-`BU40` are the two routes that close it |
| BU17 | After the handover, walk the cave | - | The red goblins **do not attack**. `Butu alliance` clears targeting and drops `Enemy` on `Butu Warriors` |
| BU18 | Open the journal after `95 agreed` | - | **`Butu Khan's Poems`** is listed. An earlier draft of this section said there would be no journal entry and that a tracked quest was out of scope -- wrong on both counts, since Fixt has authored fourteen `.Quest.txt` definitions already |

### Two quests, and they fork

The feature was a boss fight with one untracked errand until this was added. Both ends now pay, and
they are mutually exclusive.

| quest | states | |
|---|---|---|
| **`Butu Khan's Poems`** | `BTU4K7ZQ` -> `BTU8M3XV` | the heir's errand. Return the poems and the cave stands down |
| **`The Goblin of Butu's Line`** | `BTU5P9HK` -> `BTU2W6RJ` | Plumjum's contract. Kill the heir and **Goblin Rank advances** |

| # | Step | Say | Expect |
|---|---|---|---|
| BU29 | Accept the heir's errand, then check the journal | *"I will find it."* | **`Butu Khan's Poems`** at its first state -- *"His Khan's book of poems is somewhere in Plumjum Khan's warren, where it is being kept as shiny."* |
| BU30 | Return the book | *"I have it here."* | The quest **completes** -- *"You put Butu Khan's poems back in the hands of his line."* The book leaves your inventory, and the red goblins stand down |
| BU31 | Arrive already **holding** the book, having never taken the errand | *"I have it here."* | It still appears in the journal **and then completes**, rather than completing something that was never listed. Both states fire in order on that path deliberately |
| BU32 | Take the Khan's contract | *"It will be done, Great Khan."* | **`The Goblin of Butu's Line`** opens -- *"The Khan wants him dead and does not want to hear his name."* |
| BU33 | Kill Hrargrub **with the contract taken** | - | The quest completes, and **`Goblin Rank` advances** -- invoked through `Advance Goblin Rank` with `CUseCannedActionAction`, the way the Khan's own tree already invokes it. Check the perk and faction actually changed |
| BU34 | Kill Hrargrub **without** ever taking the contract | - | **No quest completes and no rank is given.** The death hook is guarded on `CWasQuestEverActivatedAction`, so killing him on your own account pays nothing |
| BU35 | After killing him on the contract, go back to the Khan | *"The east rock is yours again. I will not say the name."* | `382 you did not say it` -- *"Then there was never anybody there, and I never sent anybody east, and you have gone up in the world for doing nothing at all. That is how it works, morsel."* |
| BU36 | Try to do **both** | - | You cannot. Returning the poems stands the cave down and shuts the act 8 gate; killing him closes the other. Confirm neither route leaves the other's quest stuck open in the journal |
| BU37 | Check the heir's death hook was not overridden | - | His `Destroyed Script Action` is the one slot that was free on his can, and **no generator sets `CSetDestroyedScriptActionAction` over it** -- the trap that made the Lava Troll Hide dead code from 0.10.0. Gate 0's A0.14 guards it, but a kill confirms it |

### Where the poems went, and why a collector is not a buyer

The errand could become unwinnable, and the ordering made that likely rather than unlikely: Weng
Choi's rare-books job is an act 1 Gate District errand, and Hrargrub does not exist until after
Montserrat. Measured rather than assumed -- the turn-in runs `CActionRemoveInventoryItem` and pays
250, Weng Choi's merchant inventories hold **6 and 18 items and no books**, and the Warrens copy is
the only placement in the game.

Vanilla already draws the distinction the scene needed. The quest is called **`Complete Weng Choi's
Book Collection`** and its own text calls him *"an avid collector of unique tomes"* -- so giving a
dead Khan's poems to a collector is not the same act as selling them by weight, and the heir cares
which.

| # | Step | Say | Expect |
|---|---|---|---|
| BU38 | Turn the book in to **Weng Choi** in act 1, then meet Hrargrub and tell him | *"I gave them to a collector in the city. He keeps rare books, and he will read it."* | `101 the collector` -- *"A human who keeps words he cannot eat... Then Butu is read in a city that never heard of him, which is further than Plumjum has ever carried anything."* The cave stands down and the errand **completes**. Gated on that quest, so the reply only exists if it is true |
| BU39 | On a character who never dealt with Weng Choi, look for that reply | - | **Not offered.** The player cannot claim the collector without having used him |
| BU40 | Tell him you sold them | *"I sold them."* | `102 the price of poems` -- he puts his hand out and **takes 250**, the exact figure vanilla pays for it, with `CTakeMoneyAction`. *"I did not pick the number. A human did, and you took it."* The errand still completes; the insult is the price, not a refusal |
| BU41 | Do BU40 with **less than 250 gold** | - | He deals anyway. The take is wrapped in `CHasMoneyAction`, so a poor player is not softlocked out of the alliance -- confirm no money goes negative |
| BU42 | Across all three routes -- returned, collector, sold | - | **Three ways to close `Butu Khan's Poems` and no dead end.** Returning the book is still the best of them: it is the only one where he holds it |

### The late game remembers

`01 Desert Sprawl`'s `Fixt goblin gate` already decided whether Plumjum Khan meets you in Persia and
whether **Grumdjum joins you as a companion**, on two conditions: you are his Champion, and he is
alive. It now has a third.

| # | Step | Say | Expect |
|---|---|---|---|
| BU19 | Be the Khan's **Champion**, leave him **alive**, **do not** side with Hrargrub, then reach `01 Desert Sprawl` | - | Unchanged from 0.30.0: the **Rumjun Khan appears** and **Grumdjum joins as a companion** |
| BU20 | Same run, but **hand Hrargrub the book** first | - | **Neither appears.** A mid-game choice in an optional cave costs a late-game companion. This is the row the whole feature exists for |
| BU21 | Check the marker is doing it and not something else | - | `Sided with Butu's heir` lives in `01 Desert Sprawl` itself, `Active=0`, flipped from Ravine Cave East by `COtherMapAction`. It is **not** in the Wilderness, because the expiry door closes those maps before act 8 |
| BU22 | **Open question, and it predates this build.** Kill Plumjum Khan in act 1, then reach `01 Desert Sprawl` as his Champion | - | He should **not** appear. But `Goblin Khan is Dead` lives in `Inquisition Chambers2` and `Grumdjum Dead` lives in `Lake`, and **both maps are expired** by `3 Montaillou/02 Hamlet Burned`'s `From Crypt or Nostro Portal` spawn point before act 8. If the Khan turns up in Persia anyway, those markers are being read out of expired maps and Fixt's act 8 gate has never worked |

### The Khan tells you, because otherwise nobody would

Hrargrub sits in a cave the game never sends anyone to: the Sacred Scimitar needs the silver in
**West**, East has its own entrance off `Scar Ravine`, and the halves connect only by a crystal-node
teleport. Plumjum Khan is the right source -- he is the one who loses by it -- and the node hangs off
`1 Conversation Start` and `05 Return Friends of Khan`, the same two entries 0.30.0's
`375 the khan has eaten well` uses, gated on the same three Montserrat quests that flip the cave.

| # | Step | Say | Expect |
|---|---|---|---|
| BU24 | Talk to the Khan in the Goblin Warrens **before** reaching Montserrat | - | **No mention of the east cave.** The reply is gated on the same quests as the takeover, so he never refers to something that has not happened |
| BU25 | Reach Montserrat, then talk to the Khan again | *"Someone is sitting in your east cave, and he is not one of yours."* | `380 the east rock is taken` -- *"Butu's line were nobodies when I was young and they are nobodies with a cave. He has my east rock and my shiny and he tells my goblins that I draw maps."* **He never says Hrargrub's name**, and tells you not to bring it back |
| BU26 | Take the Speech reply | *"He says you have been drawing those maps for six winters."* | `381 do not repeat that` -- *"He does not move at all, which from him is the loudest thing available."* No punishment, which is the joke |
| BU27 | Both of the Khan's entry nodes | - | The reply appears from a first conversation and from `05 Return Friends of Khan` alike |
| BU28 | Kill the Khan, then look for the pointer | - | Gone with him, as it should be. A player who killed Plumjum and never went east simply never hears about Hrargrub -- fair, and worth confirming it fails quietly rather than leaving an orphan reply |

**Pre-existing, found while adding this and not caused by it:** vanilla's own `GoblinKhan.DialogTree`
points at a node `130 the job` that **does not exist** in the tree. One dangling reply, vanilla's,
unrelated to the Khan's war campaign or to this build. Recorded for `reachability.py` rather than
patched blind.

### What expiry actually does, settled from the saves

The question was whether an expired map's entities can still answer `CCheckExistenceAction`, because
Fixt's act 8 gate reads two markers out of maps the door closes. Measured rather than guessed:

* **`Has Expired` is a per-layer flag in the save**, not a deletion -- the layer mapping and its
  `Current Temp File` stay in `CSwappedLayerFilenameMappingTable`. The engine simply refuses to touch
  it: *"Attempting to load expired map... (--Loren)"*, *"Attempting to save to expired map... This
  shouldn't happen"*.
* **Across all 65 saves in this install, exactly one map has ever been expired:**
  `Wilderness Maps/Slave Pit Exterior INTRO MOVIE.zax`, retired at the start of every game. The
  130-map block has never fired in any of them.
* The furthest-progressed save, `mountaillouinn.sav` at 78 layers, is **in Montaillou with the door
  still shut** -- and no save has ever visited `02 Hamlet Burned`, which is where it lives.
* `CCheckExistenceAction` **is** a global lookup, not map-local: vanilla does it across maps **124
  times**, for instance `Church Interior` checking `Torquemada irritated`, which is defined in
  `Inquisition Chambers2`.

So the idiom is sound and the door is narrower in practice than it looked -- but whether a *flagged*
layer still answers a lookup is still untested, which is why the new marker lives in
`01 Desert Sprawl` and `BU22` exists.

### Siding with the heir: what it costs and what it pays

0.31.0 shipped with no consequence in the horde at all -- you could be Plumjum's Champion and his
betrayer at once and he never found out.

**The Khan's two settlements turn on you.** `Make Goblins Hostile Relay` already existed in
**fourteen** goblin maps and is fired over a hundred times in vanilla, including from
`GoblinEntranceGuard`, `GoblinVillager` and `Rakeb`. The `Butu alliance` relay now throws it in the
**Goblin Warrens** and the **Mongol Camp** by `COtherMapAction`, and deliberately leaves the outlying
villages alone, because the horde is large and news travels slowly.

**The standing swaps rather than being stripped.** The goblin bonus was never a title: Fixt's own
goblin factions, modelled on vanilla's `Saladin Aswaran`, apply real modifiers through
`CPlugInBehaviorModifyCharacterWhenSelected` with `Modification is permanent=1`. An earlier build of
this release subtracted them with sixteen negative modifiers in a `Revoke Goblin Standing.can`; that
can is **gone**, because `Advance Goblin Rank` branches on `rank == 0 / 1 / 2` against factions that
set rank to an absolute 1 / 2 / 3, which only works if selecting a faction **replaces** the previous
one's contribution. The engine takes it back by itself.

**And the defection is tiered**, because Hrargrub gains more by taking the Khan's Champion than by
taking a chum -- an untiered version made betrayal a free upgrade for a rank-1 player:

| rank given up | you lose | `Join Butus Line.can` assigns | you gain |
|---|---|---|---|
| none | nothing | **Goblin Traitor - Foe** | OneHandedMelee +10 |
| Chum (1) | Sneak +10, Poison +10, Carry +10 | **Goblin Traitor - Bad Blood** | OneHandedMelee +20, Crushing +15 |
| Blooded (2) | Sneak +18, Poison +20, Carry +10, Barter +8, Disease +10 | **Goblin Traitor - Bad Blood** | OneHandedMelee +20, Crushing +15 |
| Champion (3) | Sneak +30, Poison +35, Carry +30, Barter +14, Disease +10 | **Goblin Traitor - Fallen Champion** | OneHandedMelee +35, Crushing +30, Slashing +20, Carry +20 |

| # | Step | Say | Expect |
|---|---|---|---|
| BU43 | **The row this release most needs.** As a Goblin **Champion**, write down Sneak, Barter, carry weight and poison/disease resistance. Side with Hrargrub. Read them again | - | Sneak, Barter, poison and disease should have **dropped by the Champion faction's amounts**, and melee/crushing/slashing/carry risen by the Fallen Champion's. **If the old numbers are still there on top of the new ones**, factions accumulate rather than replace, the inference this build rests on is wrong, and the revoke can has to come back. Report the actual numbers, not a yes or no |
| BU44 | Same as a **Chum** (rank 1) | - | **Goblin Traitor - Bad Blood**: melee +20, crushing +15. The poison resistance and carry weight go away entirely, so it is a different build rather than a better one |
| BU45 | Same as **Blooded** (rank 2) | - | Also Bad Blood. Ranks 1 and 2 share a tier on purpose |
| BU46 | Same having **never joined the horde** | - | **Goblin Traitor - Foe**: melee +10 and nothing else. He is taking a nobody and pays accordingly |
| BU47 | Check the perk list after any of them | - | A **Goblin Traitor** title perk, and the old goblin title **still there** -- nothing in the engine can remove a perk, and the titles carry no modifiers of their own. *"The Horde has a word for it and the word is not Champion."* |
| BU48 | Go to the **Goblin Warrens** afterwards | - | **They attack**, Khan included, so there is no conversation with him. Confirm the game does not try to open one |
| BU49 | And the **Mongol Camp** | - | Also hostile |
| BU50 | And an **outlying** village -- any `Goblin House Interior`, the vendor hut, `ShamanInterior` | - | **Still neutral**, by design. If that reads as an oversight rather than as distance, say so: each one has its own `Make Goblins Hostile Relay` and adding them is one line each |
| BU51 | Try a `Goblin Horde IS` gate elsewhere afterwards -- the Scar Ravine goblin, the Crossroads patrol | - | The rank is 0 now, so those routes are closed. **This is the leak worth watching**: the Mine Foreman is the one that matters, and the deed is why it is survivable |

### The deed, and three things to do with it

`Inventory/Specific Item Cans/Quest Items/Silver Mine Deed` is one of **twelve unique item cans the
shipped game references from nothing**: *"Legal document proscribing ownership of the Silver Mine."*

Two earlier ideas for it were **mistimed and dropped**: solving Eduardo's silver quest and opening the
mine are both act 1 problems, and the deed does not exist until after Montserrat, so for most players
they would be answers to a question already settled. Shylocke is not time-locked -- he is reachable
from act 1 until the expiry door, he holds Shakespeare's muse as collateral and sues Cortes over a
contract clause, and a mine deed is his actual trade.

| # | Step | Say | Expect |
|---|---|---|---|
| BU52 | Side with the heir by any of the three book routes, then check inventory | - | **Silver Mine Deed.** Handed over in the reply rather than the relay, because `$Instigator` only reliably resolves to the player in a reply's Custom Action |
| BU53 | Take it to **Shylocke** in the Temple District, from `5 Questions` | *"I hold the deed to a silver mine…"* | `700 the deed` -- *"You are selling me a hole in the ground full of creatures, and the law of Spain agrees the hole is yours to sell. Twelve hundred, and I will never visit it."* |
| BU54 | Accept at the opening price | *"Done."* | **1200 gold**, the deed leaves your inventory |
| BU55 | With **Barter 40**, haggle | *"It pays whether you go or not. Eighteen hundred."* | **1800** |
| BU56 | With **Barter 70** | *"…you know what the smiths pay for what comes out of it."* | **2500**, which is vanilla's own ceiling for a dialogue payout |
| BU57 | Sell it, then try to sell it again | - | **Not offered.** The deed is removed on all three price routes, so there is no selling it twice |
| BU58 | Keep it instead and take it to the **Mine Foreman** at Ravine Cave West | *"The mine is mine. I have the paper that says so, and a goblin gave it to me."* | `90 the paper` -- *"He takes it, holds it the wrong way up, and hands it back with enormous care… Nurg saw nothing."* The mine opens by title instead of favour |
| BU59 | Confirm the symmetry that makes the deed the right gift | - | Betraying Plumjum **closes** the `Goblin Horde IS` route past the foreman; the deed **reopens** it. A player who sides with the heir must not be locked out of the Sacred Scimitar as a side effect |
| BU60 | Check the foreman's other routes on a character who never met the heir | - | Horde mark, Barter 40, Speech 40, Schmooze 7, the ungated demand, the fight, the exit. **Nine nodes now, was eight** |
| BU61 | Loot the silver after using the deed | - | Exactly one *Magnetized Silver*. The deed moves the guards, not the ore |
| BU62 | Sell the deed to Shylocke **and** then try the foreman | - | One or the other, not both. That is the intended choice, so confirm the foreman reply is simply absent rather than failing oddly |

### The door nobody had noticed

Worth recording outside this feature, because it constrains everything Fixt adds to the Wilderness.
A spawn point in `3 Montaillou/02 Hamlet Burned` named **`From Crypt or Nostro Portal`** carries
**130 `CExpireMapAction`s** and closes Barcelona, the Sewers, **every Wilderness map**, Montserrat,
Montaillou, the Crypt and Nostradamus. The engine is blunt about what that means:
*"Attempting to load expired map."* It fires on returning to the burned hamlet from the Crypt or the
Nostradamus portal.

| # | Step | Say | Expect |
|---|---|---|---|
| BU23 | Reach the Crypt or Nostradamus, return to the burned hamlet, then try to travel to any Wilderness map | - | **You cannot.** Confirm where the world map stops offering them. Everything in acts 1-4 is one-way after this point, and all 780 goblins live behind it |

## 0.30.1 - what the combat log calls people

Reported from play: **Fernand Desoto is logged as "Sailor" when he takes damage.**

The log line is `<Attacker> hit <Defender> for ...`, and the defender's name comes from the
creature's **race**, not its can. All 753 cans in the game say `Display Name=unnamed` and **not one
sets a real name**; 58 races do, which is why a wolf reads *Black Wolf* rather than *Wolf Black
Super*. `Races/NPCs/Sailor` has an **empty** Display Name, so the engine falls back to the race's own
name and a companion who fights beside you for most of the game is called "Sailor".

That race is shared by five cans -- `DrunkSailorsin Bar`, `Mute Sailor`, `ShipSailorsonShipCanned`
and two more -- so it was **cloned, not edited**: naming it in place would have renamed every sailor
in Barcelona to Fernand Desoto. The clone carries all three stat presets unchanged.

Sweeping the rest of the class found the goblin officers reading **"Goblin Grumjun"** -- Grumdjum's
race name copy-pasted onto all four hat and khan races -- which is reachable in six maps and is now
Fixt's problem in particular, since 0.30.0 gave those officers barks and the post alarm and
`Mongol Goblin Hat Tough` is the Mine Foreman.

| who | was logged as | now |
|---|---|---|
| Fernand Desoto | *Sailor* | **Fernand Desoto** |
| goblin officers, incl. the Mine Foreman | *Goblin Grumjun* | **Mongol Goblin Officer** |
| the Warrens' Goblin King | *Goblin Grumjun* | **Goblin Khan** |
| Fixt's Rumjun Khan in `01 Desert Sprawl` | *Goblin Grumjun* | **Rumjun Khan** (own race) |
| Grumdjum, the companion | *Goblin Grumjun* | **Goblin Grumdjum** |

Race and can edits, so they reach creatures spawned after install. **If a name is still wrong, try a
save that has not entered that map before reporting it** -- whether the engine resolves the display
name at log time or baked it into the entity snapshot is exactly what `DN1` settles.

| # | Step | Say | Expect |
|---|---|---|---|
| DN1 | Recruit Fernand, take a hit for him or let an enemy hit him, and read the log | - | **"Fernand Desoto"**, not "Sailor". If it still says Sailor on a save that already had him, repeat on a fresh character -- that answers whether display names are snapshot or resolved live, and the answer is worth recording either way |
| DN2 | Hover the cursor over Fernand before you ever talk to him on the dock | - | He will read **Fernand Desoto** rather than Sailor, which is a small spoiler and deliberate: it is the same thing vanilla does with Cervantes and Inquisitor Diego, both of whom carry their names on their races from the moment they are placed |
| DN3 | Every other sailor: the drunks in the Port District tavern, the mute sailor, the crew on the ship, Cortez Cave | - | **Still unnamed sailors.** `Races/NPCs/Sailor` was not touched; Fernand got a clone. If any of them says "Fernand Desoto", that is the bug this avoided |
| DN4 | Check Fernand's stats are unchanged -- HP, AC, how hard he hits | - | Identical. The clone carries `Races/NPCs/Sailor`'s three presets verbatim; only the name differs |
| DN5 | Fight a goblin in a hat anywhere -- `Bounty Hunter Camp`, `Waterfall Passage`, `Random Ethereal Ring`, `Random Forest Map 1`, `Ravine Cave East` | - | **"Mongol Goblin Officer"**, not "Goblin Grumjun" |
| DN6 | Attack the **Mine Foreman** at Ravine Cave West instead of parleying | - | He logs as **Mongol Goblin Officer**. His dialogue still calls him Nurg; the log cannot show that without giving him a race of his own, which is noted as a refinement rather than done |
| DN7 | The Warrens' Khan, and Fixt's Rumjun Khan in `01 Desert Sprawl` | - | **"Goblin Khan"** and **"Rumjun Khan"** respectively. Rumjun got his own race cloned from `Goblin Hat Super`, carrying 0.30.0's boss damage profile unchanged, so he should still take -10 from fire and shrug off poison |
| DN8 | Grumdjum as a companion, taking damage | - | **"Goblin Grumdjum"**, with the d. Vanilla's race spelled it *Grumjun* while all twelve of his map entity names and his whole dialogue tree spell it Grumdjum |
| DN9 | Any ordinary goblin, and any goblin shaman | - | Unchanged -- *Mongol Goblin* and *Goblin Shaman*. Only the hat and khan races were touched |

### The rest of the class, fixed in the same pass

Three more wrong names, and fixing them forced three others into view because the races are shared.

| who | was logged as | now |
|---|---|---|
| Leonardo da Vinci | **River Dryad** | Leonardo DaVinci |
| Galileo (Barcelona, and the final encounter) | *River Dryad*, then *Leo* | Galileo, by two cloned races |
| the endgame Leonardo in `08 Final Encounter` | *Leo* | Leonardo DaVinci |
| Sir Roger Templeton | **Knight Templar 5** | Sir Roger Templeton |
| Guard Esteban | *Knight Templar 5* | Guard Esteban |
| Sir Jorge | *Knight Templar 3* | Sir Jorge |
| every dead, burned, siege and bar-patron Templar | *Knight Templar 1* through *5* | Knight Templar |
| `English in Caverns of Nostrodomus/Priest` | **Jerk** | Priest |

Two things worth stating plainly rather than claiming more than is true.

**Nothing in the game ever read "Jerk".** No can points at that race. The earlier note that it was
placed in four maps was wrong -- those cans use `English Enemies/Priest`, whose Display Name is empty
and so falls back to "Priest" correctly. It is fixed because the string is one edit away, not because
anyone was seeing it.

**Guard Esteban nearly got a serious regression.** Vanilla already ships
`Races/NPCs/Knights Templar/Guard Esteban.Race`, used by nothing, which looks like exactly the right
place to point him. It presets **AC 1000 and HP 10000** -- the deliberate invulnerability pattern. Had
he been repointed at it he would have become unkillable, silently breaking 0.1.1's counter-contract,
0.1.4's `Esteban Death Consequences` and the 0.10.3 repair that exists *because* the Templar
initiation died with him. That file is instead overridden with `Knight Templar 5`'s own stats and his
name: the label changes and nothing else does.

| # | Step | Say | Expect |
|---|---|---|---|
| DN10 | Fight or watch **Leonardo da Vinci** take damage -- the Gate District, the workshop, the secret chamber, `01 Hamlet Exterior`, `04 Inn Interior` | - | **"Leonardo DaVinci"**, not "River Dryad" |
| DN11 | **Galileo** in the Temple District, and again in `08 Final Encounter` | - | **"Galileo"** both times. He shared Leonardo's race in Barcelona and the endgame pair race at the end, so he was reading *River Dryad* and then *Leo* |
| DN12 | The endgame **Leonardo** in `08 Final Encounter` | - | **"Leonardo DaVinci"**, not "Leo" |
| DN13 | **Sir Roger Templeton** as a companion, taking a hit | - | **"Sir Roger Templeton"**, not "Knight Templar 5" |
| DN14 | **Guard Esteban** at the Crossroads: hit him once, then let him live | - | Logs as **"Guard Esteban"**. Critically, **he must still be killable** -- if he shrugs off everything, this is the row that caught it, and the fix is to re-check his race presets are 200/200 and not 1000/10000 |
| DN15 | Kill Esteban deliberately, then take the Templar initiation to Javier | - | Exactly as before this patch: `Esteban Death Consequences` fires and Javier's alternative line is reachable. His stats did not change, only his name |
| DN16 | **Sir Jorge** in the Port District | - | **"Sir Jorge"**, not "Knight Templar 3" |
| DN17 | Any anonymous Templar -- the dead ones in `02 Hamlet Burned`, the siege Templars, the two bar patrons, the cathedral guard | - | **"Knight Templar"**, with no tier number. Five races stopped leaking it |
| DN18 | Check Sir Roger, Esteban and Sir Jorge all still fight as they did | - | Each got a clone of the tier race they were using, presets carried verbatim; only the name differs |


## 0.30.0 - the goblins: a voice, a damage profile, an officer who calls for help

Goblins are the **largest enemy population in the game** -- 780 of spawn capacity across 30 maps,
more than the thieves, soldiers, snakebreed and trolls together -- and until now the only major
family with **no barks and no damage resistances at all**. Every goblin change Fixt had made was
about *not* fighting them.

**105 distinct lines**, 92 authored and 13 of vanilla's own. The banks are deliberately much larger
than any shipped family, because the player hears goblins more than every other family combined:

| bank | lines | made of |
|---|---|---|
| rabble | **40** | 18 shared + 16 its own + **6 restored from `GoblinVillager`** |
| shamans | **37** | 18 shared + 16 its own + 3 reused from the `Goblin Shaman` tree |
| archers / officers | **34** | 18 shared + 16 its own |
| hurt (all tiers) | **14** | 10 its own + **4 restored** |

For comparison the shipped families run 11-14, where a repeat turns up after about five barks. At
34-40 it takes about eight. `GoblinVillager.DialogTree` had 11 nodes fired by nothing in the whole
game; the restored lines are referenced at their own vanilla node IDs rather than copied, so vanilla's
dead nodes start firing.

Can and race edits throughout, so **every row needs a save that has not entered the area**.

| # | Step | Say | Expect |
|---|---|---|---|
| GB1 | Fight any `Mongol Goblin` on a fresh map | - | Floating text **over the goblin's head**, not in the combat log. About one attack in four |
| GB2 | Fight them for a long stretch -- several minutes | - | **It should take a long time to hear a repeat.** 40 lines for the rabble. This is the row the first build would have failed |
| GB3 | Listen for the register | - | They talk about **eating you**, which is vanilla's own goblin voice: *"The pot is already hot, morsel."*, *"Your bones go in the broth. The rest of you goes in the bowl."*, *"Me eat brain! Then me am smart!"* |
| GB4 | Fight a goblin **archer** and a plain goblin in the same run | - | Different registers. The archer talks distance -- *"No closer, meat. I like you at this distance."*, *"I do not have to be brave at this range."* |
| GB5 | Fight a `Mongol Goblin Hat` / `Hat Tough` / `Hat Super` | - | Orders, not hunger -- *"Form! Form, you stupid things!"*, *"It is one of them and twelve of you. Explain that to me."*, *"I will tell the Khan who fought. I will also tell him who did not."* |
| GB6 | **Hurt** a goblin without killing it, repeatedly | - | A second register entirely, rarer (about one hit in six): *"They are too mighty!"*, *"We must flee and make haste!"*, *"Run! AIIIIiiiiIIII!"*, *"Where is the one with the hat? Where is he!"* **Three of those are vanilla lines `Bounty Hunter Camp` was the only map ever to fire** |
| GB7 | Fight a `Mongol Goblin Shaman` and watch it **attack** | - | It barks too, which the first build could not manage. Its `Shoot Completed` is a spell *picker*, so the bank went in as a fourth item: *"Flesh is a borrowed thing, and I am calling it back!"*, *"Rakeb taught me this one."* |
| GB8 | Watch the shaman's **spells** across a long fight | - | **Still Spike and Static Charge, still roughly 1:2.** The picker kept all three of its selections and gained the bark as a fourth. If a shaman stops casting, this is the row that failed |
| GB9 | Talk to the **Khan**, **Rakeb**, **Grumdjum**, the Warrens' **Goblin Girl** and **Goblin Guard**, and the **Crossroads Patrol Leader** | - | All six exactly as before. **Named and talkable goblins were deliberately given no barks** -- a named character must not speak the rabble's lines |
| GB10 | Check the combat log during all of the above | - | Barks are **not** in it. `Include In Log=0` |

### The damage profile -- the actual answer to "why does every goblin fight feel the same"

Every other family has one. Animals resist slashing and crushing 38 and take extra cold; English
Enemies are armoured and fold to crushing at **-44**; wererats are immune to fire; undead shrug off
electricity. Across 417 races and nine damage types the goblins' 19 races were **blank in all nine
columns**. They now read as one family with one weakness:

| tier | Slash | Pierce | Crush | Fire | Cold | Elec | Poison | Disease |
|---|---|---|---|---|---|---|---|---|
| rabble and archers | -10 | - | -20 | **-25** | 20 | 15 | 100 | 100 |
| shamans | -10 | - | -20 | **-25** | 20 | **50** | 100 | 100 |
| hat officers | **20** | **20** | 0 | **-25** | 20 | 15 | 100 | 100 |
| Khan, Hat Super, Grumjun, Rakeb | 25 | 25 | 10 | **-10** | 25 | 25 / 50 | 100 | 100 |

| # | Step | Say | Expect |
|---|---|---|---|
| GB11 | Burn a goblin. Any fire source, any tier | - | **Noticeably more damage.** Fire is the family signature. Nothing else in the game is reliably fire-vulnerable -- wererats are immune and the English resist it 73 |
| GB12 | Poison or disease a goblin | - | **Nothing.** Both 100, vanilla's own immune value. They eat carrion and brains. The log should say *"resists all of your damage"* |
| GB13 | Hit the **rabble** with a blunt weapon, then a blade | - | Crushing -20 against slashing -10: the club should beat the sword. Small bodies, no armour |
| GB14 | Now hit a **hat officer** with the same two weapons | - | **It inverts.** Slashing and piercing +20, crushing 0. The officer wears real kit and needs a different answer than the rabble around him |
| GB15 | Hit a **shaman** with Static Charge or Lightning Bolt | - | Electrical 50, about half. They throw lightning themselves, so lightning is the wrong tool. Burn them |
| GB16 | Check the log on a resisted hit | - | `hit ... for <UnresistedDamage> ... (Resisted <n>) INFLICTED <Damage>`. The save logs every hit with its damage type, so one save file settles GB11-GB15 exactly |
| GB17 | **Grumdjum as a companion**, with a fire-casting player | - | He is `Goblin Grumjun`, so fire-vulnerable too -- but at the boss tier's **-10**, not -25. If he still burns down noticeably faster than other companions, say so: the taper exists for this and can go further |
| GB18 | A goblin in the **Djinn dream arena** (`Dream Djinni Map`) | - | Same profile. `DjinnArenaMonster1` shares the `Goblin Archer` races and is a goblin archer by model -- correct spillover, not a leak |

### The officer calls for help

Fixt's own troll idiom, inverted. A generator's `New Name` applies to **every** creature it spawns,
so a post holding two archers and a Hat cannot name the Hat alone without being cloned -- so the
*post* is named and the *officer* is the trigger. `Ravine Cave East` only: its four archer posts at
(1269, 851), (1914, 647), (2319, 748) and (2342, 1719) are now `Goblin Cave Post`.

The Hat appears **only in the generator's top `Max Party Mojo` group, at weight 1 against the
archer's 2**, so about one spawn slot in three is an officer. The bound there is 50, but the engine
picks the group whose bound the party falls *under* and the next one down is 10 -- so that group is
entered at a party mojo of about **11**, not 50. It makes officers uncommon; it does **not** gate the
alarm behind a strong party. **Worst case measured: 12 creatures, once per level.**

| # | Step | Say | Expect |
|---|---|---|---|
| GB19 | A **high-level** party, fresh `Ravine Cave East`. Find a goblin wearing a hat and hit it once | - | The archer posts converge. `COnlyOnceAction`, so it happens once. **Count them and report the number** -- the design budget is 12 and the troll pack alarm had to be rescoped after exactly this measurement |
| GB20 | Hit the same officer again, or a second officer | - | **No second alarm.** `Trigger Only Once` |
| GB21 | Hit the rabble and the archers, never the officer | - | **No alarm at all.** Only the hat raises it. If striking an ordinary goblin brings the cave, report it |
| GB22 | A **low-level** party in the same cave | - | Likely no alarm, because likely no officer -- the Hat is top-tier only. Worth confirming the cave still plays as it always did |
| GB23 | The **Mine Foreman** in Ravine Cave West: attack him instead of parleying | - | He is `Mongol Goblin Hat Tough`, so he carries the alarm -- but `Goblin Cave Post` does not exist in that map and the alarm is guarded on the name existing, so it must be a **no-op**. `Mine Guards` should wake exactly as they did via the dialogue's fight reply, and nothing else |
| GB24 | Fight hats in `Random Ethereal Ring` (12 of them), `Waterfall Passage`, `Bounty Hunter Camp`, `Random Forest Map 1` | - | **No alarm** -- those maps have no `Goblin Cave Post`. Only Ravine Cave East was wired this pass |

### The argument vanilla wrote and never staged

Three consecutive `GoblinVillager` nodes, fired by nothing in the whole game, that are not three
interchangeable barks but one exchange between three goblins who are losing:

> **Drubjub** -- *"They have butchered our brothers with alarming ease. Perhaps discretion would be
> the more prudent course of action?"*
> **Wumjup** -- *"Nonsense, we are Mongol-trained goblins, the scourge of the land!"*
> **Lumgrub** -- *"Yes, Wumjup is right! Muster up your courage and attack! AIIIIiiiiIIII!"*

Line C names its own middle speaker, so **B had to be Wumjup** -- which is also why the rabble's
barks keep mentioning a Wumjup nobody ever met. `Drubjub` and `Lumgrub` are vanilla's too: they are
the goblins talking to each other in `GoblinGuards` and `GoblinLt`. None of the three was an entity
name anywhere in the game.

Staged on vanilla's own `goblin attack banter` relay from `Crossroads`: `CSeriesAction` with
`Next Action Index=0`, which advances **one item per trigger**. So the trigger is a goblin dying, and
the argument escalates as the fight goes worse -- the coward speaks over the first body, the boaster
over the second, the charge over the third. `Ravine Cave East` only, the three standing together at
**(2174, 1197)**, about 965 units in from the map's `Start Here` spawn at (1364, 1721) -- far enough
to have fought on the way. Note the cave's real shape, which an earlier draft of this section got
wrong: **`Ravine Cave East` is not behind the mine.** It has its own entrance off `Scar Ravine` at
(2834, 519), the two halves connect only by the `Crystal Node Ravine Cave Teleport` pair, and the
magnetized silver is in **West only** -- so the Sacred Scimitar never requires entering East at all.
Capacity there
goes 90 to 93.

| # | Step | Say | Expect |
|---|---|---|---|
| GB30 | Fresh `Ravine Cave East`, entered from `Scar Ravine` (not from the mine -- there is no passage between the halves). Fight inward until **one** goblin is dead | - | Over **Drubjub**: *"They have butchered our brothers with alarming ease. Perhaps discretion would be the more prudent course of action?"* |
| GB31 | Kill a **second** goblin | - | Over **Wumjup**, a different goblin: *"Nonsense, we are Mongol-trained goblins, the scourge of the land!"* |
| GB32 | Kill a **third** | - | Over **Lumgrub**, a third goblin: *"Yes, Wumjup is right! Muster up your courage and attack! AIIIIiiiiIIII!"* **This is the payoff -- Lumgrub names Wumjup, and Wumjup is the one who actually said it** |
| GB33 | Keep killing goblins after that | - | **Nothing more.** `When Done=Do Nothing`, so the series stops on the third line and does not loop |
| GB34 | Check that the three balloons appeared over **three different goblins** | - | The whole point. If all three stack over one goblin, `Name of Position` is not resolving by name and the build has failed |
| GB35 | Find the three of them before killing anything -- mid-cave, around (2174, 1197) | - | A plain goblin, a `Mongol Goblin Tough` and another plain goblin standing together. They fight normally; nothing about them is pacified |
| GB36 | Kill **Wumjup first**, then three other goblins | - | The exchange still runs and simply skips his line. `Require Success To Advance=0`, so a dead speaker does not stall the series -- the alternative was it jamming forever on line B |
| GB37 | Fight `Mongol Goblin` / `Tough` / `Super` in any **other** map -- `Lake`, `Plains`, `Woodcutter Forest` | - | **No exchange, and no errors.** The death trigger is guarded on the relay entity existing, and `goblins losing heart` exists in one map of the sixteen that spawn those cans |
| GB38 | Watch for the hide-style failure: does killing a goblin do anything it did not before? | - | Their `Destroyed Script Action` was empty in vanilla and no `Ravine Cave East` generator sets one, so nothing was overridden -- checked, because `CSetDestroyedScriptActionAction` on a generator is what made the Lava Troll Hide dead code from 0.10.0 |
| GB39 | **The row this repair exists for.** Find a goblin fighting **alone** -- `Mongol Goblin` spawns alone in 48 of its 64 groups, so this is the common case rather than a hunt. Hurt it and read the bank out | - | **Nothing refers to a companion**, a line, or anyone standing behind it. The reported line was `<He looks for the goblin who was beside him a moment ago.>`; it is now `<He looks around for help, and takes his time about believing there is none.>` |
| GB40 | A **lone officer** -- `Mongol Goblin Hat`, which is alone in **12 of its 13** groups | - | No *"Hold the line!"* and no *"the line tightens"*. He now points and keeps pointing until something moves, which is the joke when nothing does. These were the most frequently wrong of the seven |
| GB41 | A goblin fighting **in a group**, any type | - | The reworded lines must still read correctly *with* company -- that is the half a deletion would have got for free and a rewrite has to earn. If any of the seven now sounds wrong in a crowd, say which |
| GB42 | Count the barks across a long fight | - | **Still 92 nodes**, 105 distinct lines with the vanilla ones. Nothing was removed: four banks would have been thinned by deleting the seven, and bank size is the whole defence against repetition |

### They answer each other

| # | Step | Say | Expect |
|---|---|---|---|
| GB25 | **Open question.** Attack one goblin at the edge of a group on a fresh map | - | Do the others come? `Respond to calls for reinforcements` is now `1` on all 16 hostile goblin cans; it was `0` on 21 of 23, leaving goblins alone with the Animals and Thugs while the Undead run it on **88 of 92**. Its description: *"will make this character aquire a target when a friend asks for help"* |
| GB26 | The control for GB25 | - | `CCallForReinforcementsAction` -- the explicit "ask for help" action -- is registered in the exe and used **zero** times in all of vanilla. So either being attacked calls implicitly (and the undead have swarmed all along), or the field is inert everywhere and this changes nothing. **Static analysis cannot separate those two; GB25 can.** Harmless either way, and the answer is worth having |
| GB27 | If GB25 swarms: fight in `Lake` (153 capacity) | - | It must stay a *local* response, not a map alarm. It is per-creature by design -- a creature acquiring a target, not a broadcast -- but if a whole map arrives, report it and it comes straight out |

### One repair carried along

| # | Step | Say | Expect |
|---|---|---|---|
| GB28 | Fight a bow thief, a bow soldier and a Snakebreed Venom | - | They should shoot as they always did. **21 archer cans shipped since 0.27.0 with a bark filler selecting `Skills/Fighting/OneHandedMelee` -- a skill not present on their race at all.** Vanilla uses that action in that slot to choose the next attack (`Priest Super` casts its shield, then picks Fire Orb or Spike), so it was never inert. Each is now repointed at its own race's primary. `Soldier4 Bow Super` has Ranged 97 and was told to select melee three attacks in four |
| GB29 | Specifically: did bow units get *better*? | - | If archers were visibly fumbling before and are not now, that is GB28 landing, and it means the defect was live rather than silently ignored. Worth knowing either way |

## 0.30.0 - Ravine Cave: the silver mine can be talked past

The Sacred Scimitar is a **Knights of Saladin initiation** step, and its first task had exactly one
solution: kill the cave. There is one source of magnetized silver in the entire game -- a bone pile in
`Ravine Cave West` -- no merchant sells it, `Ravine Cave West` had **zero dialogue trees**, and
Eduardo closes every alternative in his own voice (mercenary, suppliers, the city guard).

Now a foreman holds the mouth of the cave with the archer post around him, bows up and not firing, and
there are four ways past him. **The three deeper posts stay hostile until a parley succeeds**, so a
player who attacks gets the cave exactly as vanilla built it.

A map change, so it needs a character who has **never entered `Ravine Cave West`**. A Sacred Scimitar
run arrives there naturally, and is also the character most likely to have **no goblin standing**,
which `MF2` depends on.

| # | Step | Say | Expect |
|---|---|---|---|
| MF1 | Enter `Ravine Cave West` from Scar Ravine and walk in about 800 units | - | A `Mongol Goblin Hat Tough` -- **Nurg** -- challenges you instead of attacking, with archers around him. *"Far enough… every bow in the dark comes up at once, and none of them wavers."* **They do not shoot** |
| MF2 | With **no goblin standing**, choose *"I have come for the silver. Stand aside."* | - | `60 refused`. He warns you and nothing attacks -- *"Come for it with coin, or a mark, or a better tongue than that."* You can walk off and come back, so the routes are discoverable without a fight |
| MF3 | With `Goblin Horde IS`, choose *"I wear the Khan's mark."* | - | `20 the khans man`. The bows go down before he speaks -- *"Then it was never ours to keep."* |
| MF4 | With Barter 40+, choose *"I am the buyer you have been waiting on."* | - | `30 the price`. This is the one the fiction asks for -- Eduardo says they are driving the price up, so they are sellers with no buyer. *"Four months we sit on rock nobody comes for"* |
| MF5 | With Speech 40+, take the reasoned route | - | `40 reasoned past` -- *"The Khan hears about dead humans in his mine. He does not hear about rock."* |
| MF6 | With Schmooze 7+, take the charm route | - | `50 charmed` -- *"You talk like a goblin."* |
| MF7 | After any of MF3-MF6, walk deeper toward the silver | - | **The three deeper goblin posts do not attack either.** `Mine passage granted` clears targeting and drops `Enemy` on all four posts. This is the whole point: the parley opens the road |
| MF8 | Reach the bone pile at roughly (1983, 455) and loot it | - | *Magnetized Silver*, **exactly one**. Negotiation moved the guards, never the ore -- the pile is where vanilla put it |
| MF9 | Take it to Eduardo | - | He forges the Sacred Scimitar as normal. Nothing in his chain was touched |
| MF10 | On a fresh character, choose *"Then your people can decide."* | - | Nurg **and** the whole archer post turn on you at once. `CGoToCombatAction` on `$Trigger` and on `Mine Guards` |
| MF11 | On a fresh character, attack Nurg without talking | - | He fights, and so does his post. The deeper posts are hostile as they always were -- the combat route is unchanged |
| MF12 | Choose *"Another time, then."* | - | He lets you leave -- *"Walk out the way you walked in, and we stay bored."* No state change; you can return and parley |
| MF13 | The wasps, on every route | - | **Still hostile, and still 57 of them.** A parley gets you past the goblins; it does not clear the nest, and a pure talker may still have to survive the walk to the pile |
| MF13a | **Open question.** Toggle Sneak on and walk in without talking to anyone | - | Does anything notice? `Sneak` is a real skill with a HUD toggle and tiers at 10/20/25/35, the wasps carry `Sneak Adjustment=0` and every goblin `+15` -- but what that field *means* is unresolved. Its extremes are Wererat Minions at **-300** and Assassins at **-85**, against Skeletons and Zombies at **+25 to +50**, which reads like the creature's own stealth rather than its alertness. Static analysis cannot settle it; one walk with Sneak up will. **Report what happens** |
| MF13b | If MF13a gets you to the pile untouched, try it again with Sneak **off** | - | The control. If sneaking made no difference, the field is about the creature's own stealth and the cave has no stealth route -- which is worth knowing before anyone designs one |
| MF14 | Count the archers at the mouth on a weak and then a strong party | - | It scales -- the post spawns 1 Archer at `Max Party Mojo=3`, up to 2-3 Archer Supers at 25. The threat is meant to read as serious |
| MF15 | Parley successfully, leave the cave, come back | - | The posts should still be stood down. `Mine passage granted` is `Trigger Only Once=1`, so if they are hostile again on re-entry, report it -- that is the entity-snapshot question |

## 0.30.0 - Scar Ravine: the hostage gets an evil outcome, and her father finds out

Four tiers. The hostage scene north of the Crossroads had five ways to save Gloria, **no way to
decline** (both refusals fired `CGoToCombatAction`), and no evil outcome at all -- while her father
never learned anything, because the `daughter attacked` marker was set and read only to *withdraw* one
reply.

**Needs a character who has never entered `Woodcutter Forest`**, because `daughter taken` is a new
entity on that map and entity lists are snapshotted on first visit. A Sacred Scimitar run reaches Scar
Ravine first -- the magnetized silver is in `Ravine Cave West`, through Scar Ravine -- so that is the
natural test character, and it is also the character most likely to have **no goblin standing**, which
`GL7` depends on.

| # | Step | Say | Expect |
|---|---|---|---|
| GL1 | Talk to the goblin, choose *"I was never here, and neither were you."* | - | **He lets you go.** No combat, no state change. The scene is still running and you can come back and save her |
| GL2 | Talk again and choose *"It's no concern of mine what you do with her"* | - | He still attacks, exactly as vanilla. That route was deliberately left alone -- the fix adds a way out, it does not remove one |
| GL3 | With Speech 55, choose *"Let me take this child to the Goblin Khan…"* | - | The reply is tagged **`<Lie>`**, and it resolves as it always did: he backs down, she escapes, the quest completes as a rescue. The label is the fix -- the words and the outcome finally agree |
| GL4 | Regression: ST 8+, Barter 55, and killing him | - | All three still free her. `71 backs down`, `72 the trade`, and the fight are untouched |
| GL5 | **With goblin standing**, choose *"I carry the Khan's favour…"* (Quest icon) | - | `73 the handover`. Grimek steps back, disowns her, and names himself. You take her |
| GL6 | After GL5, watch both of them | - | **She walks off and vanishes; Grimek also leaves and is gone.** He is disposed of exactly as the rescue routes do it -- if he is still standing there, that is the bug this tier fixed |
| GL7 | **With no goblin standing at all**, choose *"The Khan would want to know who fed him this well…"* | - | `74 a way in`. He sponsors you, and you become a **Goblin Chum** -- first standing, earned by the act. `savecheck save` should show `Goblin Rank=1` |
| GL8 | After either delivery, check your character | - | **Slayer of Innocents** title gained, and **-50 karma**. `savecheck save` shows the karma; the title shows in the perk list |
| GL9 | After delivery, go to the woodcutter's house | - | She is **not** there. Her home generator is deleted, as on the attacked path |
| GL10 | Deliver her **without** having taken the quest, then meet Felipe | - | He asks for help as normal, and the accept reply is **absent**. Nothing records a failure, because there was no quest to fail -- `CSetQuestSatusToFailedIfActiveAction` |
| GL11 | Take his quest first, then deliver her, then return | - | The quest is **failed** |
| GL12 | Talk to Felipe after delivering or striking her, choose *"I am the reason she did not come home."* | - | `31 she never came home`. He does not shout and does not attack. **He shuts the cave** |
| GL13 | The same, choosing *"I searched the forest and found nothing."* | - | Tagged `<Lie>`, and it lands on the same node. He is not fooled; the cave still closes |
| GL14 | After GL12, try to get the Darkwood | - | You cannot. The cellar never opens -- `COpenDoorAction` lives in a task only he performs. The **Wielders'** first task is closed, and that is intended: the **Dark Wielders** remain open through Relican, reachable via Brambles or on sight |
| GL15 | Strike Gloria instead of delivering her, then talk to Felipe | - | The same `31` response. From his side the outcomes are identical -- she never came home either way |
| GL16 | Reach the Goblin Khan after delivering, on a **first** meeting | - | A Quest-icon reply about the child. `375 the khan has eaten well` -- Grimek's runner beat you there by three days with his own name in front |
| GL17 | Reach him again later as a goblin friend | - | The same reply is offered from `05 Return Friends of Khan` |
| GL18 | Deliver, then check `python tools/savecheck.py save latest` | - | Karma down 50, `Goblin Rank` set, and the title in the perk list. This is also the cheapest check that `$Instigator` resolved to the player in the reply action |

## 0.29.0 - the Inquisition Chambers CTD

Reported by a player: a crash to desktop on entering the Inquisition Chambers.

> Invalid class type -- Tried to use an unknown class "ClsQuestStatusCompletedAction" for a "Action"
> (CAction). Last file opened = "Resources/Levels/1 Barcelona/Dialog/Temple
> District/GrandInquisitor.DialogTree:Node:Reply:Custom Requirement:Operand2:Operand1"

The report is accurate and the name in it is only disguised by the crash dialog's font -- a capital I
rendering as a lowercase l. The file named `CIsQuestStatusCompletedAction`, which does not exist. The
real class is `CIsQuestCompletedAction`; the three sites already carried its exact field set, a lone
`Quest=`, so only the name was wrong. Most likely a blend of it with `CSetQuestSatusToCompletedAction`,
whose "Satus" typo is vanilla's own -- and `CIsQuestStateCompleatedAction` is also real, also
misspelled, and takes different fields.

**Shipped in 0.13.0 and present in 27 tagged releases, through 0.28.2.** It survived because the three
sites are the Grand Inquisitor's *return* nodes gated on a Wilderness quest, so a player has to get
that far and then come back.

A dialogue tree change, so it needs no fresh save.

| # | Step | Say | Expect |
|---|---|---|---|
| IQ1 | With `Bring the Rogue Inquisitors to Justice` **completed**, enter the Inquisition Chambers | - | **No crash.** This is the whole fix |
| IQ2 | Talk to the Grand Inquisitor on a normal return (`3 Return Dialogue`) | - | He greets you and the conversation opens |
| IQ3 | Ask *"Does the Inquisition have any tasks for me?"* on the irritated return (`2 Irritated Return Dialogue`) | - | The reply appears and resolves. It is gated on that quest being complete, which is the gate that was crashing |
| IQ4 | The same on the favored return (`5 Favored Return`) | - | Likewise |
| IQ5 | Enter the Chambers **without** that quest complete | - | No crash either. The requirement now evaluates instead of failing to load |
| IQ6 | `python tools/validate.py` | - | Passes. A0.15 fails on any class the engine does not register, which is what should have caught this in 0.13.0 |

## 0.29.0 - the lava trolls: barks, the stomp, regeneration, a pack alarm

All four are can / race / item level, so one fresh Troll Pit covers them together with `TH1`-`TH8`.
**Needs a character who has not entered 05 Troll Pit.**

| # | Step | Say | Expect |
|---|---|---|---|
| LT1 | Fight the drones | - | Hover text over their heads, roughly one attack in four, broken and terse -- *"You no belong!"*, *"Hot now, yes?"* -- and sometimes a wordless line like *"<It grunts, and keeps coming.>"* |
| LT2 | Fight the chief | - | A different register, measured and counting: *"I will count you with the others."*, *"Hold him. He is one and we are many."* **No drone should ever speak a chief line, or the reverse** |
| LT3 | Watch the ground when a troll connects | - | The **Troll Stomp** effect plays. The radius-120 area pulse was always there; this is the first time it is visible |
| LT4 | Take a hit from the chief and count the damage lines | - | Fire damage, one or two pulses of 6-16. That is the stomp, not a separate attack |
| LT5 | Wound a troll, then break off and watch it | - | It **closes its own wounds** -- 0.6 HP/sec for a drone, 1.0 for the chief, against your own ~0.37. Visible over several seconds, not instant |
| LT6 | Fight the chief to the end with a **piercing** weapon | - | Hard. Troll races resist piercing at 50 percent, and the simulation puts this near a coin flip |
| LT7 | Fight him again with **cold** | - | Markedly easier: `Cold Damage Resistance=-15` is their one weakness and it already shipped in vanilla |
| LT8 | Hit a lone drone away from the others | - | **The chief comes.** One ally, not the pit. Fires once per drone |
| LT9 | Hit a second drone | - | The chief does not come twice. `COnlyOnceAction` is per troll, and he only has to arrive once |
| LT10 | Make peace with the trolls first, then strike one | - | **CORRECTED 2026-10-10 -- this row was a false pass and is now covered by `BP1`-`BP16`.** It used to pass on *"no alarm at all"*, on the reasoning that an accidental swing should not blow the peace. Play showed that was a hole rather than a guard: the pit could be killed one troll at a time for experience at no risk. Striking a troll at peace must now bring the chief and turn the pit hostile, and **nothing happening is a failure** |
| LT11 | Count the trolls that engage after an alarm | - | A handful, never the whole level. The pit holds 80-94 trolls with a 4000 leash -- a group-wide call was built, measured, and deliberately cut back. **0.53.0 holds to this**: breaking the peace restores hostility rather than pushing a charge, so engagement is still bounded by the 550 acquisition range and not by the 4000 leash |
| LT12 | Kill the chief | - | The *Lava Troll Hide* still arrives in your pack (`TH1`). None of this touched the drop |

## 0.28.2 - Fernand's combat AI stops freezing

Reported from play: he freezes after a kill and only reacts when attacked. He is the only companion
whose skeleton AI is hand-built in a map relay, and vanilla gave it `Vision Cone=90` and
`Max Distance=300` -- sentry values, where every other companion and 1317 uses across the game have
`360`, and 1019 have `550`. After a kill, re-acquisition only saw a 90-degree arc of his facing;
`Target shooter if hit=1` bypasses acquisition, which is why being hit woke him. Now `360` / `550`.

The relay writes his AI at join time, so this needs a **fresh recruit** -- an existing companion keeps
the old eyes.

| # | Step | Say | Expect |
|---|---|---|---|
| FA1 | Recruit Fernand, take him into the Vodyanoi fight at the north island | - | After killing one, he **moves to the next enemy on his own**, including one behind or beside him. Before this he stood still until something hit him |
| FA2 | Stand him where an enemy is roughly 400-500 units off and out of his facing | - | He acquires it. The old 300 range and 90-degree cone could see neither |
| FA3 | Let an enemy attack him while he is idle | - | He fights back, as he always did -- `Target shooter if hit=1` was never the broken part |
| FA4 | Take his health below 40 percent | - | **He breaks off and retreats.** Deliberate: `Retreat when=40` is kept, unlike Cervantes who never flees. Not a bug |
| FA5 | Walk far enough away mid-fight | - | He disengages and returns to following. `Max dist from home=500` is unchanged |
| FA6 | Compare against Cervantes in the same fight | - | Broadly similar engagement now. He still retreats where Cervantes does not, by choice |

## 0.28.1 - Fernand Desoto can be taken back (attempts six and seven)

See the section below for the five that failed. The cause was never in his dialogue tree: while an NPC
is a companion the engine lays `Player Data/Companion AI Interaction Specifier.can` over the top --
`Use=Shared Global Instance`, opening `Levels/Generic Companion Dialog` node `01 Conversation Start` --
so talking to a follower opens the **generic companion menu** and his own conversation is unreachable.
His standing specifier is seen only once he is released, so it must open the *released*-state node.

Needs a character who has **not yet recruited him** -- the specifier is entity state, snapshotted on
first visit. `FN8` is the exception and is the interesting case for an existing save.

**Signed off 10/01/26: the release and rejoin cycle was exercised by hand and works.** FN11 and FN12 were verified from the save first.

**0.28.0 fixed only half of this and 0.28.1 fixes the rest.** The engine's overlay is a *swap that
remembers*: `FUN_005e7870` looks for an existing `CAIInteractionSpecifier`, parks it in the
`CCompanionManagerAI` as `Original AIInteractionSpecifier`, and replaces it -- and only appends if the
entity has none. Fernand's join node triggered the relay that removes his specifier and re-adds it
0.1s later, while `CSetCompanionAction` also fired at 0.1s. The companion call won that race, found an
empty slot, appended the overlay and parked nothing, so release had nothing to put back and the generic
menu stayed on him permanently. The companion call now waits 0.5s. Cervantes never had a race to lose:
his specifier is standing map data, present before anyone recruits him.

| # | Step | Say | Expect |
|---|---|---|---|
| FN1 | Recruit Fernand, then talk to him | - | The **generic companion menu**: *"What would you like your companion to do?"* with *Release Companion*. That is the engine's, not his, and is expected. **PASSED** 10/01/26, release and rejoin exercised by hand |
| FN2 | Choose *Release Companion* | - | He stops following. **PASSED** 10/01/26, release and rejoin exercised by hand |
| FN3 | Talk to him again | - | **His own conversation opens**: *"Shall we continue, or is my place here for now?"* with *Walk with me again, Fernand.* This reply is the whole release. **PASSED** 10/01/26, release and rejoin exercised by hand |
| FN4 | Choose *"Walk with me again, Fernand."* | - | **He rejoins and follows.** This is the bug, reported five times across seven attempts. **PASSED** 10/01/26, release and rejoin exercised by hand |
| FN5 | Talk to him while he follows again | - | The generic menu once more. His node is hidden while he follows -- correct, not a regression. **PASSED** 10/01/26, release and rejoin exercised by hand |
| FN6 | Cycle release and rejoin three times | - | Works every time. No flag, nothing to desynchronise |
| FN7 | Choose *"Hold this spot a while longer."* | - | The conversation closes and he stays put. Talking again re-offers the rejoin |
| FN8 | On a save that recruited him under 0.25.3-0.28.0 | - | **Not achievable, and the expectation here was wrong.** 0.28.0 assumed giving node 100 the rejoin would repair such a save; 0.28.1's own finding rules it out. That character lost the join race, so the generic overlay was appended with nothing parked and still sits first in the AI array -- he opens the generic menu and no node of ours is reachable. Node 100 keeps the rejoin anyway, which costs nothing. Needs a fresh recruit |
| FN9 | A save that recruited him **before 0.25.7** | - | Still broken: that save has a *balloon* specifier baked in, so he floats a line and opens nothing. Needs a fresh recruit, and cannot be repaired from our side |
| FN10 | `python tools/savecheck.py grep "Fernand Is Waiting" --save latest` | - | Absent. 0.25.4's scripting variable is deleted and nothing depends on it. **PASSED** -- absent in every save checked |
| FN11 | **Save immediately after recruiting him, before releasing.** `python tools/savecheck.py grep "Original AIInteractionSpecifier" --save latest` | - | **The decisive check, and it needs no release at all.** It must be present, and the specifier parked inside it must open `103 fernand waiting`. That is the engine's own restore slot -- Cervantes' holds `3 Return after release as a companion`. **PASSED** 10/01/26 -- parked and opening `103 fernand waiting` |
| FN12 | In the same save, count his active specifiers | - | **Exactly one**, the generic `Generic Companion Dialog` at `X Radius=30`. Two means the join race is back: the engine appended the overlay instead of swapping his out, nothing was parked, and release will have nothing to restore. **PASSED** 10/01/26 -- exactly one, the generic at `X Radius=30` |

## 0.28.0 - the troll chief drops the hide when killed

Reported from play: *"I'm killing the lava troll boss and all trolls, but I'm not getting a hide."*
Correct report. 0.10.0 put the drop on the three `Lava Troll Boss` cans, but the chief is spawned
through a generator whose `After Action` runs `CSetDestroyedScriptActionAction` -- which *changes* the
spawned entity's destroyed action, overwriting the can's slot the moment he appears. The can's drop was
dead code from the day it shipped, so the kill route could never yield a hide while the **peace** route
handed one over in two different nodes.

Both chief generators now carry `CActionGiveStandardInventoryItem`, the same action the Titan bosses use
for their stonehearts and the same one the peaceful trolls already use. It goes **straight into the
killer's pack with a notification**, so nothing can land in the lava.

A map change, so it needs a character who has **not yet entered 05 Troll Pit** -- the entity list is
snapshotted on first visit.

| # | Step | Say | Expect |
|---|---|---|---|
| TH1 | Fresh Troll Pit. Kill the troll chief (the big one, any difficulty) | - | *Lava Troll Hide* arrives **in inventory** with an on-screen notification. Not on the floor |
| TH2 | Check the quest log | - | `Troll Hide for Quinn` can now be completed. Killing him still completes `Destroy the Lava Troll Menace` as before |
| TH3 | Listen as he dies | - | The sewer ambience still switches from monsters to quiet. The vanilla bookkeeping is untouched -- the give was appended, not substituted |
| TH4 | Kill the ordinary trolls, tough and super included | - | **No** hide from any of them. Only the chief carries one, deliberately |
| TH5 | Take the hide to Quinn | - | He takes it, removes it from the pack, and goes to `850 troll hide turned in` |
| TH6 | Peace route instead: ask the chief for a hide (`133 the hide`, or `30 troll trade`) | - | He hands one over as before. Unchanged by this fix |
| TH7 | Peace route, then desecrate the field and kill the angry chief | - | A hide, exactly one. His generator got the same give, so both chiefs behave alike |
| TH8 | Already hold a hide, then kill the chief | - | A second one. Harmless, and the same as vanilla's behaviour for a Titan heart |

## 0.27.0 - Fernand, the fourth attempt (FAILED - superseded by 0.28.0)

Nothing to test. This attempt gave him a dedicated released-state node reached by specifier swaps
fired from canned objects, and the swap never ran -- like the three before it, it edited a reply the
player could not reach. The cause and the working fix are in the 0.28.0 section above, which carries
the test cases; the swap objects are deleted.

## 0.27.0 - hover-text barks, a voice per family and a sub-bank per type

67 cans, 71 lines. Each creature draws from its family's shared lines plus its own type's sub-bank, so
a thief archer and a thief boss say different things and neither says a soldier's line. Roughly one
attack in four. Can edits, so each needs a save that has not entered the area.

| # | Step | Say | Expect |
|---|---|---|---|
| BK1 | Fight thieves | - | Floating text **over the thief's head**, not in the combat log |
| BK2 | Fight a thief **boss** and a thief **archer** in the same run | - | Different registers. The boss gives orders -- *"Hold him! He is worth more breathing!"*; the archer talks range -- *"Keep your distance from him!"* |
| BK3 | Fight the same thief for a long stretch | - | **It varies.** One creature should not repeat one line. This is the fault the first build had |
| BK4 | Act 7, English soldiers: a Super and a Bow | - | Officer *"Not one step back, do you hear me!"* against archer *"Nock and draw!"* -- and no thief line from either |
| BK5 | Fight Snakebreed, including a Venom and a Boss | - | Sibilant throughout; Venom talks poison -- *"Feel it ssspreading?"*; stage directions like *&lt;It rears to its full height&gt;* |
| BK6 | Watch the frequency over a long fight | - | About one bark in four attacks. **If it reads as chatter this is the row that fails** -- the fix is one Item Count |
| BK7 | Check the combat log | - | Barks are **not** in it. `Include In Log=0` |
| BK8 | Fight `Snakebreed Summoner`, and both PROBE archers | - | No bark. All three have an attack slot already in use and were deliberately skipped |

## PROBES - deploy-only, on top of 0.27.0. NOT in any release

Re-applied by hand after 0.27.0 shipped. They live as **uncommitted modifications** to two tracked
cans, so the release version is one command away:

    git checkout -- "files/Resources/Monster Cans/Thugs/Theif3 Bow.can"                     "files/Resources/Monster Cans/Thugs/Theif4 Bow.can"

then reinstall. **Gate 0 fails while they are installed** -- `check_no_probes` rejects any can whose
display name begins `PROBE `, so a release cannot be cut over them by accident. That failure is
expected and is the guard working.

Both wear their names in-game and in the combat log: **PROBE A Strafe** and **PROBE B Step**. Neither
carries a bark -- probe A because the bark would sit *inside* the `CStrafeAttackAI` block it installs,
so a load failure could no longer be blamed on the class rather than the field

Two experiments deployed 2026-09-30, both on bow thieves in the RED FILE bonus level: 31 `Theif3 Bow`
and 22 `Theif4 Bow`, neither touched by the backstab or Sniper work, which were Super-tier only.

**If the game refuses to load the bonus level or the sewers, that is probe A answering**, not a
regression. Say so and both come straight out.

| # | Step | Say | Expect |
|---|---|---|---|
| PA1 | Enter the bonus level | - | It loads. A DataCrash naming a field means `CStrafeAttackAI` is real but takes different fields -- **record the field name**, it is the whole answer |
| PA2 | Fight a **`Theif3 Bow`** (the plain one, not Tough or Super) | - | Watch its feet. Does it **circle** you, or close and shoot like every other archer? |
| PA3 | If it circles, which way, and does it keep facing you | - | Direction and facing decide whether four unused attack AIs are usable |
| PA4 | If it behaves exactly as before | - | `CStrafeAttackAI` is a registered stub. Question closed, and worth knowing |
| PB1 | Fight a **`Theif4 Bow`** | - | After each shot it should **displace about 120 units**. Does it move at all? |
| PB2 | Move around it and watch which way it steps | - | **Circles you as you move** = angle is relative to the instigator, flanking is buildable. **Always the same compass direction** = absolute, flanking is not |
| PB3 | Fight one near a wall or a corner | - | Does it **slide through** the wall? If so it is timed displacement, not navigation -- good for knockback, useless for flanking |
| PB4 | Note whether it still shoots normally between steps | - | A displacement that interrupts shooting is a different cost than one that does not |

## 0.26.0 - the combat plan, parts 1, 3 and 5

Three independent changes. **Judge each separately** -- that is what these rows are for.

### Item 1, Sniper on the thief archers

Needs a save that has not entered the sewers or the bonus level. Super tier only.

| # | Step | Say | Expect |
|---|---|---|---|
| SN1 | Fight a **Super** bow thief, save, run `savecheck events latest --combat` | - | Critical hits from the archer, far more often than from a base or Tough bow thief |
| SN2 | Fight base and Tough bow thieves | - | Unchanged. Only the Super pair carries it |
| SN3 | Fight a `Thug3 Bow` or `Thug4 Bow` anywhere | - | Unchanged. Thugs do not share the new races |
| SN4 | Judge whether the bonus level is now unfair at range | - | **The row that decides whether this stays.** 100 bow thieves stand there |

### Item 3, the Assassin Masters telegraph

Slave Pits, act 1.

| # | Step | Say | Expect |
|---|---|---|---|
| TG1 | Fight an `Assasin Master` | - | Roughly one attack in four spawns a visible effect on him, pauses about a second, then lands an extra hit |
| TG2 | Watch for the pause | - | **The point of the item.** If the warning does not read as a warning, it failed even if the damage lands |
| TG3 | Compare Super against base | - | Same shape, bigger extra hit: 12-22 against 6-12 |
| TG4 | Judge whether it makes the fight more readable or just longer | - | The row that decides whether this stays |

### Item 5, the Bonecaller's wounded wave

Act 4, the Doomed Plateau. Needs a save that has not entered it.

| # | Step | Say | Expect |
|---|---|---|---|
| PH1 | Fight a Bonecaller down past **40%** health | - | It raises a burst of ghouls once, with the summoning effect. 3, 4 or 5 by tier |
| PH2 | Keep fighting below 40% | - | The burst does **not** repeat. It is a threshold crossing, not a state |
| PH3 | Kill one from above 40% in a single burst of damage | - | Crossing below still fires it, or it dies first. Either is acceptable; note which |
| PH4 | Judge whether the Plateau is still winnable | - | The row that decides whether this stays. The only item that adds enemies mid-fight |

## 0.25.7 - Fernand's conversation opens

**Needs a character who has not yet recruited Fernand** -- this is an entity change and the old
interaction is snapshotted into any save that already triggered it.

| # | Step | Say | Expect |
|---|---|---|---|
| FC1 | Recruit Fernand, then walk up to him | - | A **conversation** opens, not a floating line over his head. This is the whole release |
| FC2 | In it, choose *"Wait here, Fernand"* | - | He stops following, and `savecheck grep "Fernand Is Waiting"` reads 1 |
| FC3 | Talk again | - | Only *"Walk with me again"* -- the gating from 0.25.4 finally has a conversation to run in |
| FC4 | Use the stat bar's **Companion Follow / Stop Following** toggle instead, then talk | - | That stops him following without releasing him, and does not touch the variable. The dismiss line shows; choosing it sets the variable and the rejoin appears after |
| FC5 | On a save that already recruited him before 0.25.7 | - | Still the old balloon. Expected, and the reason this row exists |

## 0.25.5 - the Knight of Saladin's replies are gated

Act 8, `02 Shifting Dunes`. `KS1` is the state that never worked.

| # | Step | Say | Expect |
|---|---|---|---|
| KS1 | Meet him, do **not** recruit, then talk again | - | Only *"Let's go."* is offered. **No** "Hold this ground" -- he is not with you to dismiss |
| KS2 | Recruit him, then talk | - | Only *"Hold this ground and wait for me."*. **No** "Let's go." |
| KS3 | Dismiss him, then talk | - | *"Do you need my help again?"* with "Yes, please rejoin me." -- the `666 Rejoin` node |
| KS4 | Rejoin, then talk | - | Back to only the dismiss line |
| KS5 | Recruit him the first time through `30 go` | - | Works as before; that node still has its default reply |
| KS6 | Cycle dismiss and rejoin three times, then talk | - | Still exactly one of the two replies, never both and never neither. The variable must not drift |
| KS7 | `python tools/savecheck.py grep "Saladin Knight Follows" --save latest` | - | 1 while he follows, 0 or absent otherwise |

## 0.25.4 - Fernand's replies are gated

| # | Step | Say | Expect |
|---|---|---|---|
| FG1 | With Fernand **following**, talk to him | - | Only *"Wait here, Fernand"* is offered. **No** rejoin line |
| FG2 | Dismiss him, then talk again | - | Only *"Walk with me again"* is offered. **No** dismiss line. This is the reported bug |
| FG3 | Rejoin, then talk again | - | Back to only the dismiss line. The pair alternates cleanly |
| FG4 | Dismiss him, walk to another district, talk to him there | - | Still only the rejoin line. The state is on the player, not the Port District map |
| FG5 | On a save dismissed **before** 0.25.4 | - | The dismiss line shows once; choosing it is harmless and switches him to the rejoin line thereafter |
| FG6 | `python tools/savecheck.py grep "Fernand Is Waiting" --save latest` | - | Reads 1 while he waits, absent or 0 once he rejoins |

## 0.25.3 - Fernand can be taken back

Port District, after saving Juan. Needs a character who can recruit him (Speech 20 or Barter 20 at the
ask) or a save where he is already following.

| # | Step | Say | Expect |
|---|---|---|---|
| FD1 | Recruit Fernand, then talk to him | - | *"Where you go, I follow."* now offers replies instead of closing. That node is his only interaction once he has joined |
| FD2 | Choose *"Wait here, Fernand. I will come back for you."* | - | He stops following and stays put, and answers that the Armada can spare him a while longer |
| FD3 | Talk to him again and choose *"Walk with me again, Fernand."* | - | **He rejoins.** This is the bug: before, there was no route back at all |
| FD4 | Release him by any means other than that reply, then talk to him | - | The rejoin reply is still there. It is deliberately ungated so he is recoverable from any state |
| FD5 | Rejoin without meeting Speech 20 or Barter 20 | - | Allowed. The recruit check is not re-applied -- he has already been persuaded once |
| FD6 | Take him through a map transition after rejoining | - | He follows normally, as on the first recruitment |

## 0.25.2 - the trees that named themselves

Four conversations that crashed the game outright. Each row is "talk to them and the game survives".

| # | Step | Say | Expect |
|---|---|---|---|
| SR1 | Port District: board the ship and talk to **Captain Isabella** | anything | The conversation opens. No "infinite loop while trying to load" dialog. **PASSED**, on several separate conversations rather than one |
| SR2 | Take **Grace** as a companion, then dismiss her with *"Wait here. I will come back for you."* | - | She stays put and a balloon appears over her. That balloon is the line that crashed |
| SR3 | La Calle Perdida: complete a favour for **Brambles** | - | One of three thank-you balloons appears, varying between runs |
| SR4 | Wilderness: take **Grumdjum** as a companion | - | Conversation survives, and walking up to him again opens the companion nodes, not the first-meeting ones |
| SR5 | Dismiss Grumdjum, then approach him again and rejoin | - | Both transitions survive; his interaction rewires each time |
| SR6 | Alamut: dismiss the **Knight of Saladin** companion and rejoin him | - | The rejoin node opens |
| SR7 | Run `python tools/validate.py` | - | Passes. Reintroducing any self-reference must exit 1 |

## 0.25.1 - the startup crash

Any save, or none. `SU1` is the whole release.

| # | Step | Say | Expect |
|---|---|---|---|
| SU1 | Launch the game | - | It reaches the main menu. No "DataCrash Explanation - Fatal Not Found Error" dialog naming `Skills/Fighting/Melee` |
| SU2 | Load any save and check the character screen | - | Normal. Nothing about this touched the player |
| SU3 | Meet Grace O'Malley on the act 7 landing beach and let her fight | - | She survives it -- 190 AC, 165 HP, OneHandedMelee 110, Evasion 55, which is what 0.19.0's review intended |
| SU4 | Run `python tools/validate.py` | - | Passes. Reintroducing `Skills/Fighting/Melee` must make it exit 1 |

## 0.25.0 What They Were Built To Do - the Priestesses cast

Act 7. Needs a save that has **not yet entered** `05 Exalted Chambers`, `09 Secret Chamber` or
`10 Inner Sanctum`. The Priests are the control: they behaved this way already.

| # | Step | Say | Expect |
|---|---|---|---|
| PC1 | Fight a **Priestess** in act 7 | - | She casts **Spike** at you instead of only closing to melee |
| PC2 | Fight a **Priestess Tough** | - | Fire Orb or Spike, varying between casts |
| PC3 | Fight a **Priestess Super** in `05 Exalted Chambers` | - | Fire Orb, Lightning Bolt, Spike or Static Charge, varying |
| PC4 | Watch a Priestess of any tier over several attacks | - | She does **not** cast `ENEMY Magical Shield` -- that is the Priests' opener, and no Priestess race knows it |
| PC5 | Fight a **Priest**, **Priest Tough** or **Priest Super** | - | Unchanged: shield first, then Fire Orb / Spike / Lightning Bolt |
| PC6 | Judge the Exalted Chambers approach as a whole | - | Meaningfully harder: eleven Priestesses and six Supers in that room now cast. **This is the row that decides whether the tier stays** |
| PC7 | The Inner Sanctum (14 of them) and the Secret Chamber (12) | - | The same change, and the same question |
| PC8 | Watch one **Priestess Super** over four or more casts | - | She works through all four spells before repeating any. She should not cast the same one twice running |
| PC9 | Watch a **Priestess Tough** | - | Fire Orb and Spike alternate rather than randomly repeating |
| BL1 | Fight the **Bonecaller** on the Doomed Plateau | - | Roughly one attack in four is a summon: a spellcast animation, then ghouls rising beside him with a summoning effect |
| BL2 | Count what the base Bonecaller raises across a whole fight | - | Four ghouls, then no more. Tough raises five, Super six |
| BL3 | Check what comes up | - | Ghoul Male and Ghoul Female and their Tough/Super variants -- the Plateau's existing `ghoul clone generator`, not a new creature |
| BL4 | Kill the Bonecaller mid-summon | - | No orphaned clone generator is left behind and nothing keeps spawning |
| BL5 | Talk the Bonecaller down instead, as 0.21.0 allows | - | He stops summoning along with everything else. The stand-down is unaffected |
| BL6 | The Old Man of the Mountain and the finale | - | **Unchanged in every respect.** No file for that fight was touched |

## 0.25.0 What They Were Built To Do - the thieves of Barcelona backstab

Act 1. Needs a save that has **not yet entered** the Slave Pits or the sewers -- these are can and race
changes, so they reach only thieves spawned after the install. `BS1` is the row that matters most: it
checks that presetting an engine-owned attribute did not break the creature.

| # | Step | Say | Expect |
|---|---|---|---|
| BS1 | Walk into `Sewers/01 Sewer Main Entrance` and just **look** at a thief before fighting | - | He appears normally, walks at normal speed, is visible and targetable. **If thieves are invisible, creeping, or missing, stop and revert** -- that means `Sneak Enabled` reached the engine's sneak state after all |
| BS2 | Fight a `Sewer Theif4 Sword` head-on, facing him | - | No backstab line in the log. The facing condition needs at least 90 degrees of difference |
| BS3 | Engage one thief, let a **second** close on you from behind, then **save** | - | `python tools/savecheck.py events latest --backstab` prints a line with the **thief** as attacker: *"... sneaks up on ... and hits for ... (25 percent backstab bonus)"*. This is the whole point of the release. The log is a rolling 300 events, so save soon after the fight |
| BS4 | Same in `02 Thieves Congregation`, where 51 thieves spawn | - | Same, and more often -- crowds make flanking happen by itself |
| BS4a | **The RED FILE preorder bonus level**, entered from the Gate District, on a save that has never been in it | - | The densest test in the game: **90** spawns carry the new races (Pale x33, 4 Sword x23, 3 Mace x12, plus Tough). Crowds this size are where the behind-attack geometry should happen on its own. Its 100 bow thieves must **never** produce a backstab line |
| **BS3/BS4a: PASSED 2026-09-29** | Fought surrounded in the RED FILE bonus level, saved, read the log | - | `Thief Swordsman sneaks up on Antonio Gula and hits for 8 (9 Slashing Damage) (25 percent backstab bonus)` -- 1 backstab in 7 landed melee thief attacks. Note the log **wraps**: the bonus text lands on a second row |
| BS5 | Note the bonus percentage in the log across tiers | - | 25 for base, 35 for Tough, 50 for Super |
| BS6 | Fight a `Sewer Theif3 Bow` or `Theif4 Bow` | - | **Never** a backstab line. Archers were deliberately left out |
| BS7 | Judge whether the sewers are harder in an interesting way or simply harder | - | **The row that decides whether the release stays.** Remember AC and HP also rose with the repoint |
| BS8 | Compare a `Thug4 Sword` in the Gate District, or `Thug Boss` in act 8 Alamut | - | Unchanged -- still 95 AC, no backstab. Thugs share nothing with the new thief races |
| BS9 | Kill a thief and check its XP and drops | - | Unchanged. The repoint touched `Race=` only; XP lives on the can |
| BS10 | `1 Barcelona/Slave Pits` at low level | - | Survivable. If a level-2 character is being killed by 25 percent backstabs here, drop the base tier to 0.15 before anything else |

**Note on BS1.** The enemies do **not** visibly sneak, and that is by design rather than a failure. The
engine's sneak setter writes two separate things -- the real sneak-state field at `+0x134`, which drives
movement and rendering, and the attribute the backstab gate reads. The race preset sets only the second,
so a backstabbing thief walks, looks and fights exactly as before. The **only** observable difference is
the damage number and the log line.


## 0.24.0 - the register

Act 3, Montaillou. Needs a **Knight of Saladin** who has not yet spoken to the Bishop of Pamiers in
`05 Church Interior`, and a save that has never entered `05 Church Interior` or `01 Hamlet Exterior`.

| # | Step | Say | Expect |
|---|---|---|---|
| RG1 | As a Knight of Saladin, meet the Montaillou gate guard **before** visiting the church | - | The vanilla welcome: *"you are an ally of the Templars - and thus welcome here"* |
| RG2 | Go to the church and talk to the Bishop of Pamiers | - | A new reply: *"Your grace. I am a sworn knight of the Order of Saladin."* |
| RG3 | Take it | - | He writes you down. The quill does not stop |
| RG4 | Leave, and give the guard the same Saladin answer again | - | The **cold** version. He still lets you pass; he is no longer pleased about it |
| RG5 | Repeat RG2 as a sylvant, a feralkin and a demokin | - | The introduction is offered on all four openings, including the untainted one, which offers no order introduction at all in vanilla |
| RG6 | As a Knight of Saladin, never speak to the Bishop, and use the guard repeatedly | - | The warm welcome every time. The cost is only paid if you introduce yourself |
| RG7 | As a **Templar** or an **Inquisitor**, do RG2 | - | Their own introductions, unchanged, and no register entry |
| CC1 | Corpses on the Plateau, then the truce begins (the herald in a fight, or the oath) | Click a corpse once, then cast Absorb Spirit on it | The first click does nothing; the spell then takes the corpse. Bot, 2026-12-19, twice: 20 corpses had the talk click after the truce began; one click put the corpse click (`GetCloseThenFightWhenDead`) back. The spell itself is not tested |
| CC2 | Same, after the truce ends or breaks | Same | Same. Bot, 2026-12-19, twice: not restored, but the player never reached the corpse either time; inconclusive |
| CC3 | **Regression.** Under the truce | Click a living dead, a captain, the Bonecaller | Their lines and challenges, as before |
| HF1 | `beforefloor2`, leave the arrival door any way | Watch the scene start | A flash beside you, *"Bone-light flares..."*, and the offer about 1.5 seconds later with the herald a step or two away. Bot, 2026-12-19, teleported into each: ring 7 mid-fight (8 second wait, offer at 11 s, 35 from the player), ring 6 mid-fight (11 s, 48), Misc Crypt 4 calm (3 s, 10), Ante Chamber gate mid-fight (11 s, 21). One herald each time, Enemy removed, no targets, its click; the follow-up line plays after "I will hear him." |
| DG1 | `beforefloor2`, sworn to the Bonecaller | Walk back north from the Bonecaller into the intro knights' ground | The door knight steps out and gives *"Stop there. They have stopped pretending with you..."*. Bot, 2026-12-19: fired on entering at 6974,4367; the knight reached his marker, 283 from the player. 2026-12-20, with the camera: in frame while he speaks, and the view back on the player after |
| HF2 | **Negative.** Same, in a fight, and at the Ante Chamber gate's narrow approach | Watch the scene | One herald, inside the walls, not an enemy: nobody attacks him and he attacks nobody until you answer |
| RG8 | Carrying no order, talk to the Bishop | - | His vanilla openings, unchanged |
| RG9 | After RG3, check the Bishop's other business still works -- the witch, the mayor, the gem | - | All unchanged. The register is a flag, not a gate |
| TB1 | As a **Knight Templar** with 150+ gold, eat in the Montaillou tavern and let the Cathar toughs start on you | - | The line *"I'm not a priest, nor are they my friends"* is **absent** |
| TB2 | Take the reply that is there instead | - | *"No. I am a knight of the Temple, and I have eaten at the mayor's table this week."* then `61 the knights` |
| TB3 | Pay the hundred and fifty | - | `100 Welcome`, no fight, and **150 gold gone** |
| TB4 | Repeat carrying **less than 150 gold** | - | The paying reply is absent. Only the two answers that start the brawl remain |
| TB5 | Take either of those instead | - | `40 Super Insult` and the brawl, as every other wrong answer in that tree does |
| TB6 | Repeat the whole scene as an **Inquisitor** | - | Unchanged: his own reply, and the disclaimer still closed to him as in vanilla |
| TB7 | Repeat as a **Wielder** | - | Unchanged -- he still talks his way to `100 Welcome` for free at `70 Challenge Answer` |
| TB8 | Repeat carrying **no order** | - | The disclaimer is available exactly as in vanilla, and no Templar reply appears |
| HC1 | Sworn to the **Goblin Horde**, buy from Alvaro at the Crossroads | - | `21 the horde price` and his speech about the three carts, before any shop opens |
| HC2 | Buy something and compare the price with a non-Horde character | - | Visibly worse: 1.5 against 1 |
| HC3 | Repeat at **high karma**, where he offers his special supplies | - | Also gated. The special stock does not dodge the surcharge |
| HC4 | Take *"Keep them"* | - | `10 goodbye`, no shop, no hostility. He is a trader, not a guard |
| HC5 | Repeat carrying **no Horde allegiance**, at both normal and high karma | - | `Vendor 1 Inventory` and `Good Karma Store for Alvaro` exactly as in vanilla |
| HC6 | As a Horde member, buy from **Hub'blub** in the warrens | - | Still 0.75. The Horde's own discount is untouched |

## 0.23.0 - what the Crescent is worth

Act 8, the Knights of Saladin. `SR16`-`SR29` need only a knight of any rank; `SR1`-`SR15` need an
**Exalted** knight: take the Dream Djinni initiation,
take Jafar's Montaillou or Montserrat errand, and find all five green Way Crystals. `SR5`-`SR8` need a
knight who is **not** Exalted, and one of each other order as a control. Needs a save that has never
entered `02 Shifting Dunes`.

| # | Step | Say | Expect |
|---|---|---|---|
| SR1 | As an Exalted **male** knight, meet the Knight of Saladin in the dunes | - | *"Salaam - Exalted... Command me, Brother"* -- not the vanilla "You do much honor to Saladin's name" |
| SR2 | The same as an Exalted **female** knight | - | The same greeting, addressed Sister |
| SR3 | Ask what the order says about this place | - | `24 the standing order`: the oath every Aswaran takes, and that you are the one who is nearest |
| SR4 | Reach the Old Man and read the replies at `40 ruse` | - | **Two** Saladin lines: the vanilla-era *"I am what came back"* and the new standing-order one. Both lead to the fight |
| SR5 | Repeat SR1 as a knight who took the initiation but **not** all five crystals | - | The vanilla Brother/Sister greeting. No Exalted line, no standing order, no second Old Man reply |
| SR6 | Repeat as a **Templar** | - | The vanilla Knight Templar greeting and the tribute reply, unchanged |
| SR7 | Repeat carrying **no order** | - | `1 Conversation Start`, unchanged |
| SR8 | As an Exalted knight, dismiss the companion and pick him up again | - | `666 Rejoin` and `3 Return` behave exactly as before; the rank greeting is a first-meeting only, as vanilla's are |
| SR9 | As an Exalted knight, take `24 the standing order` and then *"Then come the whole way in"* | - | `25 the order rides`, and he agrees to come as far as the Old Man's door |
| SR10 | Walk on into 03 Sand Dragon, then 04 Maw of the Assasin | - | A Knight of Saladin is standing at each arrival and fights with you. He is talkable and gives `3 Return` |
| SR11 | Continue through 05 Acid Wash, 06 Chamber of Torment and 07 Dark Temple | - | The same on each. He is the 220 HP / 215 AC companion race, not a citizen |
| SR12 | Enter 08 Final Encounter | - | **He does not follow.** The finale plays exactly as vanilla, with no extra body in the scripted scene |
| SR13 | Do **not** take the ride reply, then walk in | - | No escort on any of the five maps. The act is unchanged |
| SR14 | Take the ride reply, then walk *backwards* to a map you already crossed | - | No escort there until you leave and re-enter -- the checker is read on arrival. Recorded, not a defect |
| SR15 | Reach the Maw as a Templar or with no order | - | No escort, no ride reply, no Exalted greeting |
| SR16 | As **any** Knight of Saladin (rank does not matter), talk to the desert merchant in `01 Desert Sprawl` | - | A new first reply about riding for the Sultan's house, then `40 the order` |
| SR17 | Buy something, then compare with a non-Saladin character | - | Visibly cheaper: his multiplier drops 2.0 to 1.5 |
| SR18 | Talk to him again, take the Saladin reply's node a second time | - | The reply is gone -- the discount lands once, not once per conversation |
| SR19 | As a Knight of Saladin with Barter 40 and then 95, haggle after taking the discount | - | Both haggle steps still work and stack on top: 1.5, then 1.4, then 1.3 |
| SR20 | Open his shop as anyone at all | - | `Great Healing` x3, `Superior Healing` x2 and `Supreme Healing` x1 on the shelf -- Quinn's tiers, available in act 8 for the first time |
| SR21 | Buy and drink a Supreme Healing bought from him | - | Heals as the herbalist's does. It is the same addition on the same base potion |
| SR22 | As a Knight of Saladin, walk up to Fazeem in `01 Desert Sprawl` **without** having spoken to the merchant | - | A first reply about the men in black who use this road. The Speech 70 route is still absent until the merchant mentions them |
| SR23 | Take it, then answer his challenge truthfully | - | `31 the bargain`, and the bird men turn on the Assassins -- the same outcome the con produces |
| SR24 | Check your gold before and after | - | **No payment.** The con's gold is on the Barter branches only; the honest route pays nothing |
| SR25 | Check XP | - | The same `Talked Fazeem into Fighting Assassins XP` award the con gives |
| SR26 | Afterwards, walk into the Assassins on that map | - | Fazeem and the bird men near him fight them, as they do after the con |
| SR27 | As a Knight of Saladin with Speech 70 who **has** heard the merchant | - | Both routes offered. The Saladin reply sits above the Speech one and does not replace it |
| SR28 | Take the new route's "I think I will kill you instead" or its exit reply | - | `Make All Bird Men Attack`, exactly as every other exit in that tree |
| SR29 | Approach Fazeem carrying no order | - | The vanilla encounter, unchanged |

## 0.22.0 - the Talker and the Thief

Four sections' worth of checks ship in this one release: `DM1`-`DM8` (the Druid Master reads your order),
`DS1`-`DS8` (she can be talked down), `SN1`-`SN9` (Sneak), and `AF1`-`AF6` (triggers that must fire on a
second visit). The act-7 rows all need a save that has **never entered** the act-7 maps -- new map parts
do not appear on a save that has already visited a level.

### 0.21.5 - the field the builder forgot

Repeat-visit triggers. Each of these is a polygon you are meant to enter, leave, and enter again after
something changed elsewhere; before this release they lacked the field that re-arms them.

| # | Step | Say | Expect |
|---|---|---|---|
| AF1 | In `Mountain Pass`, walk through a charm sweep polygon **before** breaking the ogre charm | - | Nothing happens |
| AF2 | Break the charm, then walk back into that same polygon | - | `the charm lifts` fires. This is the case the missing field put at risk |
| AF3 | Repeat AF1/AF2 in `Ogre Cave` and `Ogre Sprawl` | - | Same behaviour on all ten sweeps |
| AF4 | In `4 Undercroft`, cross `guard room poly`, leave the room, cross it again | - | It responds on the later crossing as well as the first |
| AF5 | In `9 Burial Chamber`, secure the relic, then re-enter Jehanne's polygon | - | She reacts to the relic being secured |
| AF6 | Every one-shot trigger from earlier releases -- the gate parley at the Grove, the Montaillou gate strip, the four Misc Crypt hovers, the two cave hovers, the two Crossroads Siege hovers, the Plains rogue strip | - | Unchanged. They still fire exactly once |

### 0.21.3 - act 7's Speech route and the three Sneak cans

Act 7. `DS1`-`DS8` need a character with **Speech 130 or better** who has not yet reached the Druid
Master; `SN1`-`SN9` need one with **Sneak 25**, one with **Sneak 10-19**, and one with **Sneak 20+**.
All of it needs a save that has **never entered** the act-7 maps -- new map parts do not appear on a
save that has already visited a level.

| # | Step | Say | Expect |
|---|---|---|---|
| DS1 | Reach the Druid Master at Speech 130 and take *"And what kind of power do you offer?"* first | - | No Speech reply on the temptation node. The route is on the lore branch only |
| DS2 | Ask *"How are you going to raise the dragon?"*, then sit through `30 ley lines` and `40 ley lines 2` | - | A Speech-icon reply about Richard's blood and the grave nine paces away |
| DS3 | Take it | - | `50 the bloodline`: *"If you are wrong I lose a night of work. If you are right I lose the hill"* |
| DS4 | Press it home | - | She calls the fires out, `51 the fires out` plays as a balloon, **3,000 XP**, and **no fight starts** |
| DS5 | After DS4, walk the chamber | - | Controls work, the camera has let go, the ambush door stays shut, no golems, and she does not attack |
| DS6 | Walk out to the Alamut crossing without touching her | - | `Stop the Druids` completes and the 4,000 XP fires exactly as it does after killing her |
| DS7 | Repeat at Speech 129 or below | - | The Speech reply is absent; the three vanilla replies and the four faction refusals are unchanged |
| DS8 | On `50 the bloodline`, take the other reply instead | - | The normal fight, ambush and all |
| SN1 | At Sneak 25, enter 02 Temple Initiate and open the secret door at the south-west wall | - | A balloon about two lines of wear in the flagstones, **250 XP**, the room revealed, the strongbox usable |
| SN2 | After SN1, walk to the far end of that room | - | A passage that relocates straight to 05 Exalted Chambers, skipping 03 and 04 |
| SN3 | At Sneak 10-19, open the same door | - | Only the draught balloon. No strongbox, no passage |
| SN4 | At Sneak 9 or below, open the same door | - | Nothing at all, exactly as vanilla |
| SN5 | Reach 05 at Sneak 20+ **with sneak mode switched on** and cross the floor in front of her | - | A fifth reply on her opening node naming the men behind the wall |
| SN5a | Cross that same floor at Sneak 20+ **not** sneaking, then step back out, switch sneak on and cross again | - | No reply the first time; the reply is there the second time. The check retries |
| SN6 | Take it | - | The fight starts and her golems appear, but **the ambush door stays shut and no soldiers come out of it**. 500 XP |
| SN7 | Repeat SN5 as a sylvant, a feralkin and a demokin | - | The same reply on each of the three race openings, each node's own refusals still reading correctly |
| SN8 | Reach 05 at Sneak 19 or below, sneaking | - | No fifth reply. The vanilla fight, ambush included -- the toggle alone is not enough |
| SN9 | Come back into 02 from 05 the vanilla way, having never passed a Sneak check | - | The secret opens on arrival as it always did, and no Fixt balloon plays |

### 0.21.2 - the Druid Master hears you

Act 7, the Inner Sanctum's boss. Needs a character who has **not yet reached the Druid Master**, and one of
each order to see all four lines. Her race greetings are vanilla and unchanged.

| # | Step | Say | Expect |
|---|---|---|---|
| DM1 | Reach the Druid Master as an **Inquisitor** and hear her temptation, then look at the replies | - | A refusal no one else gets: *"You have just offered the destruction of the Holy Office to a sworn officer of it."* |
| DM2 | The same as a **Wielder** | - | *"You are offering me the one thing I have ever wanted, and you are offering it with a dragon."* |
| DM3 | The same as a **Templar** | - | *"My Order crossed a sea to keep a relic out of your hands, and you have just told me why."* |
| DM4 | The same as a **Knight of Saladin** | - | *"You are promising to settle a quarrel I am not in."* |
| DM5 | The same carrying **no order** | - | Her three vanilla refusals and the question about the ley lines. None of the four new lines appear |
| DM6 | Pick any of the four | - | The fight starts exactly as it does from her vanilla refusals -- same `Fighting the Druids Last Chamber` relay, same Fight Icon |
| DM7 | Check her **race** greetings still work: arrive as a Sylvant, a Feralkin, a Demokin and a human | - | Four different openings, unchanged from vanilla. The race layer is hers, not ours |
| DM8 | Ask *"How are you going to raise the dragon?"* first, then refuse with a faction line | - | `30 ley lines` then `40 ley lines 2` as before, and the faction refusals are still offered afterwards |

### 0.21.1 - the Daeva

Act 3, Montaillou, and one act-1 decision that feeds it. Needs a character who has **not yet
entered `01 Hamlet Exterior`**. `DV1` needs the **Ring of the Prophet** from `15 Witch SecretCave` and `DV2`
the **Amulet**. `DV7`-`DV13` each need a different outcome at the Barcelona Inquisition Pit -- the wizard lured
to the demon, the crosses broken yourself, the demon killed, or never met -- so they want four characters, or
four saves before that choice.

| # | Step | Say | Expect |
|---|---|---|---|
| DV1 | Carrying only the **Ring of the Prophet**, cross the Prophet Polygon in the hamlet | - | `4 Ring`: *"You bear a powerful relic, mortal. Something of the prophet Zarathustra's if I'm not mistaken."* In vanilla this played the Amulet's line instead |
| DV2 | Carrying only the **Amulet**, same approach | - | `4 Amulet`, unchanged: *"Ah, you have a bauble from that accursed prophet."* |
| DV3 | Carrying **both** relics | - | The Amulet's line. The fork checks the Amulet first, so it wins the tie |
| DV4 | Carrying **neither** | - | The scene does not trigger at all, exactly as before -- the outer check is unchanged |
| DV5 | Fail to kill the Daeva in Montaillou and let it break off | - | `3 Undefeated`: *"this exertion has left me ravenous... that lake town has all of my favorite flavors."* In vanilla it left in silence |
| DV6 | Compare with the Toulouse escape on Titan Village | - | `35 teleport out of toulouse` still plays there. The two lines are a pair and should now read as one chain |
| DV7 | In act 1, get **Faust lured to the demon** so it frees itself, then reach the Daeva in Montaillou with **no relic** | - | The clone loop stops, the true form comes up, and **the Daeva of Pain arrives and fights it**. HP 900 / AC 200, tagged `Player Friend` |
| DV7a | Watch exactly where the Daeva of Pain appears on the Faust route | - | At the **Giants Cave mouth, (280,260)**, behind you and facing the fight -- **not** inside the shapeshifter. He spawned on the true form's own point until this was caught |
| DV7b | Watch the arrival to the end without acting | - | A **cutscene**: camera moves to (421,345), and the two of them trade three barbs -- his, hers naming him **Aeshma**, then his -- before the sequence ends and they fight. He should not be clickable during it |
| DV7c | Try to click him during or after the barbs | - | Nothing. The inherited `GetCloseThenTriggerAndFight` specifier is gone; on this route he is a combatant, not a conversation |
| DV9a | On the **lesser** debt route, walk to where your spirit warns you something is ahead | - | He is **sitting there**, at (1377,1058), waiting and not fighting. The spirit's warning and the informant are the same beat |
| DV9b | Talk to him | - | `1 the warning`, then `2 the name`. Taking the name sets `Fixt knows Nanghaithyas name` |
| DV9c | Refuse him at `3 declined`, then reach the shapeshifter with Speech 95+ | - | **No Speech reply.** The route now needs the name to have actually been given, not merely the demon freed |
| DV9d | On the **Faust** route, check the wall at (1377,1058) | - | Nobody there. The informant seat is gated on the lesser debt **and not** the larger, so the two routes never both fire |
| DV8 | Check the true form is killable on that run | - | It should die and stay dead. It is the bound template: same race and 2750 XP, with the 20-25 HP/sec heal removed |
| DV9 | Instead **break the crosses yourself**, then reach it with **no relic and Speech under 95** | - | The loop still breaks and the bound form comes up, but no ally arrives |
| DV10 | Break the crosses yourself, then reach it with **no relic and Speech 95+** | - | A new reply: *"Nanghaithya. A demon in a Barcelona cell gave me your name, and it owed me the favour."* It opens `2000 using speech`, which was relic-only |
| DV11 | **Kill** the demon in act 1 instead, then fight the Daeva with no relic | - | Nothing changes. The loop is unbreakable and the fight cannot be finished, exactly as vanilla |
| DV12 | Never visit the demon at all, then fight with a relic | - | Unchanged vanilla behaviour: `Prophet Polygon` puts up the ordinary healing true form |
| DV13 | Watch what happens on the wave where the debt fires | - | Expect the last clones to spawn **alongside** the true form. The debt check is first in `Form Relay` but deactivating a relay mid-array may not abort it. Note whether that reads well or badly |

### 0.21.0 - the Doomed Plateau

Act 4. Needs a character who has **not yet entered `7 Doomed Plateau`** -- all of it is level parts.
`DP2`-`DP5` need Speech 80+, Divine 80+, or Wielder standing, and `DP4` needs Speech 110 or Divine 80.
`DP5b`-`DP5f` need **karma below 600**, and `DP5g` a high-karma character. `DP16` is on a different map.

| # | Step | Say | Expect |
|---|---|---|---|
| DP1 | Enter `7 Doomed Plateau` and find the Bonecaller, north-east of the slope | - | A lich in rotted mail that **does not attack on sight**: `1 the bonecaller`, *"you are the first new thing on this plateau in ninety years"* |
| DP2 | Talk to it as a **Wielder**, or with **Divine 80+**, or **Speech 80+** | - | A route into `10 bound`. Each order of approach has its own line; all three reach the same node |
| DP3 | Ask *"What are you?"* first | - | `5 the answer` -- it raises what falls, the knights cut it down, and tomorrow it raises them again |
| DP4 | At `10 bound`, use **Speech 110** or **Divine 80** | - | `20 stands down`. It stops, and is retagged into the other army |
| DP5 | Watch it after it stands down | - | **The horde attacks it and it fights back.** It is retagged `Scripted Custom 2,Undead` and pointed at `Enemy`, which is what all 81 horde generators target and what every horde spawn carries |
| DP5a | Check the journal XP after standing it down | - | **2000 XP**, from the anchor part `Fixt Talked the Bonecaller Down XP`. If the horde then kills the Lich, that kill XP is theirs, not yours -- 2000 is the whole of the peaceful route's award |
| DP5b | On a character with **karma under 600**, reach `10 bound` | - | A third reply: *"Keep your orders. I will open the keep for you, and you will owe me the spear."* -> `21 the bargain`. A high-karma character does not see it |
| DP5c | Take the bargain | - | 2000 XP from `Fixt Sworn to the Bonecaller XP`, and the Lich is retagged `Player Friend,Undead` pointed at `Undead` |
| DP5d | Walk it toward the keep | - | **The Templar garrison attacks it** -- they target `Player,Player Friend` -- and the horde ignores its own commander. It fights the knights |
| DP5e | After the bargain, talk to an Undead Templar | - | *"Are you a Knight? Have you been sent to reinforce us?"* has **no good answer left**: all three recruitment replies are gone, including the `<Lie>`. Only *"No, I came to destroy you"* remains |
| DP5f | On a separate run, release the Lich instead, then talk to a Templar | - | Recruitment still works. `Fixt sworn to the Bonecaller` is only set by the bargain |
| DP5g | On a **high-karma** character, check the release arm is still offered | - | Yes. The release arm is ungated by karma on purpose -- anyone may free it, only the wicked may recruit it |
| DP6 | Refuse it, or say you have nothing to say to the dead | - | It fights. HP 385/462/520 by party level, AC 80 -- easy to hit, huge pool, **immune to cold, poison and disease, and weakest to fire** |
| DP7 | Kill it | - | 1500/2000/2500 XP by tier. This is the first time anything in the game has spawned a `Boss Lich`: three races, a sprite and seventeen animations shipped with no template pointing at them |
| DP8 | Find the Bonewright, mid-slope west | - | `100 the bonewright` as it plants its standard, and the fallen around you start getting up |
| DP9 | Stand and fight near it for a minute without killing it | - | Waves keep arriving, roughly every 22 seconds. They are `Greater Skeleton` tiers from a generator it switches on |
| DP10 | Kill the Bonewright | - | `101 the bonewright falls`, and **the waves stop** -- the relay and its generator are both shut off permanently |
| DP11 | Check the Bonewright's own strength | - | HP 250/400/600, AC 175/215/300. In vanilla it ran on `Ghoul Male Large` at 150/200/275 while its own race sat unused |
| DP12 | Find the Revenant Sergeant, east of mid-slope | - | `110 the sergeant`. It is fighting the Templar knights and **has not looked at you** |
| DP13 | Bring it below **66%** | - | `111 the sergeant rallies` -- its section leaves the knights and closes on you |
| DP14 | Bring it below **33%** | - | `112 the sergeant fixates`. It abandons the battle: `Valid Targets` narrows to `Player` and it comes through its own dead |
| DP15 | Check the Templar garrison still works | - | `UndeadTemplar` unchanged: it still mistakes you for a monster, still recruits a Templar, still says *"Find Jehanne"* |
| DP16 | Check `2 Retreat of Souls` | - | Its three `Second Guardian` spawns are now at the restored strength too. They are weight 1, so they stay rare |

### 0.20.0 - Alamut

Act 8, all six tiers. Needs a character who has **not yet entered act 8** -- most of it is level parts.
`AL15`-`AL29` additionally need one who reached **Goblin Champion** in the Wilderness, and `AL26`
one who killed the goblin Khan for Torquemada in act 1. `AL37`-`AL47` need a character of each order.

| # | Step | Say | Expect |
|---|---|---|---|
| AL1 | Enter `05 Acid Wash` from `04 Maw of the Assassin` and walk west along the channel | - | `1 the channel` arrives **before** any acid: the cut channel and its fall to the west, the stone eaten smooth like a streambed, and the bowmen on the terraces who have no intention of being in it |
| AL2 | Keep going until the first wash fires | - | `2 the first sluice` as it launches -- it lets go up-slope to the east, and the channel is ready again about ten seconds later. The wash is unchanged: 20-40 Acid, `Defend Against=1`, so acid resistance still applies |
| AL3 | Stand clear, wait, then cross the same spot again | - | The wash fires again. `First Trap Trigger` is still `Trigger Only Once=0`, so the hazard cycles exactly as it shipped -- but neither balloon repeats |
| AL4 | Reach the western gate's trigger | - | `3 the second sluice`. The trigger polygon is vanilla's own, byte for byte |
| AL5 | Walk up to the switch beside the spiked gates | - | `4 the sluice control`: an iron switch at waist height, rock worn pale by hands, and the gates standing closed across the passage |
| AL6 | Press it | - | All five of vanilla's own effects -- the `Spike Door near Switch` gates open, the coffin-lid sound plays, both wash triggers deactivate, and **Disarmed trap** prints emphasised -- and then `5 the gates open` as a sixth |
| AL7 | Walk back over both wash triggers | - | Neither fires. Vanilla's two `CDeactivateAction`s are untouched |
| AL8 | Press the switch again | - | Nothing happens. The relay is `Trigger Only Once=1`, as it shipped |
| AL9 | On a fresh character, enter instead from `06 Chamber of Torment` and walk east | - | All four triggers still fire when crossed from that side, but the ordering is only guaranteed on the forward path: approaching from the west, `2 the first sluice` can arrive before `1 the channel`. Worth knowing whether that reads badly |
| AL10 | Check the combat log after AL1-AL6 | - | All five balloon texts are in the log. Every node carries `Include In Log=1` |
| AL11 | As a Wielder who killed Relican, talk to a wizard in La Calle Perdida and reach `60 Membership` | *"Did you have to pass such tests?"* | Four replies, not five. The dead *"Save your flattery and begone"* -- a Fight Icon that started no fight and closed the conversation -- is gone from this node as it already was from `50 Spirit` |
| AL12 | Enter `08 Final Encounter` carrying **Find Galileo and DaVinci** from act 6's blacksmith | - | It completes. DaVinci speaks in the opening cinematic, through `DaVinci Ending / 100 Respond ask about Tank`, so the find is dramatised and not only a journal tick |
| AL13 | Enter it carrying **Pursue the Retreating Druid Forces**, activated at act 6's crossroads | - | It completes when `Cross Regret for Player generator` hands over the `TRUE CROSS` -- the relics the Old Man is using in the ritual are the ones stolen in act 6 |
| AL14 | Reach act 8 with Grace O'Malley recruited in act 7 | - | She follows and has nothing to say, exactly as Sir Roger does. This is parity with vanilla, not a gap |
| AL15 | Reach **Goblin Champion** (`Goblin Rank` 3) with the Horde, leave the goblin Khan **alive**, then enter `01 Desert Sprawl` from England | - | Grumdjum is waiting near where you arrive. `300 companion`: *"Greetings, goblin friend... since my Khan has tasked me to aid with your quest, let us seek the Old Man in Alamut"* |
| AL16 | Ask *"Why do you want to help me?"* | - | `300 kill old man` -- the Great Khan's warriors died trying, and he wants the Old Man's brain as his fee |
| AL17 | Accept from either node | - | He joins as a companion. `300 companion quips 3` plays. Both accept replies now carry `CSetCompanionAction` |
| AL18 | Fight alongside him for a minute | - | `300 companion quips 1/2/3` shuffle roughly every 13 seconds, in rhyming couplets, anchored over him and not over you |
| AL19 | Let him drop below half health, then below a fifth | - | `300 grumdjum hurting` then `300 grumdjum hurting 2`. Each fires once |
| AL20 | Talk to him while he is your companion | - | `300 player speaks to goblin as companion`: *"What can Grumdjum do for you?"* -- not the recruitment node again |
| AL21 | Dismiss him with *"I work alone. Leave."* | - | `300 companion leaves you`, he stays put, and he calls `300 grumdjum asks to rejoin` as you pass |
| AL22 | Talk to him again | - | `300 companion joins you` **with two replies** -- it was recorded reply-less, asking a question nobody could answer. Accepting plays `300 grumdjum rejoins` |
| AL23 | Tell him *"I'd rather kill you where you stand"* | - | He actually fights. This reply had a Fight Icon and no action in vanilla |
| AL24 | Walk a little further in with the Khan alive | - | Rumjun Khan is there too, as a cameo: `500 Start in Persia`, **and it is voiced** -- all three Persia nodes shipped with the VO flag off and the recordings present |
| AL25 | Accept the Khan's offer, then decline on another run | - | `501 Excellent` and `502 Too bad`. He is not a companion either way -- he sows his own destruction, or takes his brethren east |
| AL26 | On a character who **killed the goblin Khan** for Torquemada in act 1, enter act 8 | - | **No goblin at all.** Neither generator activates. The gate reads vanilla's own `Goblin Khan is Dead` checker |
| AL27 | On a **Goblin Chum or Blooded** (rank 1 or 2), Khan alive | - | **Neither goblin appears.** Both are gated on `Goblin Horde Highlevel`, the same can the Khan gates his own top-tier replies on -- the Khan tasks a warrior to his Champion, not to an acquaintance |
| AL28 | As a Goblin Champion who killed Grumdjum at the Lake | - | The Khan appears; Grumdjum does not. The gate reads `Grumdjum Dead`, the marker his own vanilla generator sets |
| AL29 | As a Goblin Champion who never met Grumdjum at all | - | He still comes. Champion standing is the whole gate -- the Khan sent him, and his *"once again"* is the Horde's camp, not the lake |
| AL30 | Meet the Knight of Saladin on `02 Shifting Dunes` and ask *"What is inside Alamut?"* | - | `20 alamut` answers. Five replies pointed at `20 Alamut` with a capital A against a lowercase node |
| AL31 | Recruit him the **first** time you meet him, via *"Let's carry the battle to Alamut, then"* | - | He **follows you**. In vanilla this path set the companion flag without the escort AI, so he stood where he was |
| AL32 | Talk to him while he is following | - | `3 Return`, *"Salaam. May the Prophet give us strength"* -- **not** *"Do you need my help again?"*, which is what vanilla opened for an already-recruited companion |
| AL33 | Tell him *"Hold this ground and wait for me."* | - | He is released and stays. Vanilla had no dismissal for him anywhere in the tree |
| AL34 | Talk to him again | - | `666 Rejoin`. *"Yes, please rejoin me"* restores the escort AI as well as the flag; *"No, wait here"* now does the right thing, because he is waiting |
| AL35 | Fight beside him in `04 Maw of the Assasin` or later | - | He survives contact. Repaired to HP 220 / AC 215 from 150/145, with `OneHandedMelee 200` untouched |
| AL36 | Recruit him on a **return** visit instead, via `3 Return`'s *"Let's go."* | - | Same result as AL31. Both recruit paths now give the escort AI and open `3 Return` afterwards |
| AL37 | Reach `40 ruse` in the final confrontation as a **Knight of Saladin** | - | A sixth reply: *"Twice your knives found Saladin's tent, and twice they found nothing in it. I am what came back."* Leads to `45 combat` like the rest |
| AL38 | The same as a **Templar** | - | *"The Temple has sent you coin for sixty years to keep your knives out of our chapter houses."* |
| AL39 | The same as an **Inquisitor** | - | *"I have put men to the fire for a tenth of the heresy you have spoken since I walked in."* |
| AL40 | The same as a **Wielder** | - | *"Something else lives in me, and it has never once lied to me about what it wants."* |
| AL41 | The same as a **Goblin Champion** | - | *"The Great Khan sent proud warriors after you once and not one of them came home."* This is the Khan's attempt that `300 kill old man` describes |
| AL42 | Reach `40 ruse` with **no order and no goblin rank** | - | Exactly vanilla's five replies. None of the new ones show |
| AL43 | Carry two of those at once, e.g. Templar **and** Goblin Champion | - | Both replies offered. They are alternatives, not ranked |
| AL44 | Check the Speech path is untouched: reach `200 begin non combat solution path` at Speech 100 | - | Still gated on Speech 100, then 130, then 180, with karma branching at 600. Nothing about the talk-down route changed |
| AL45 | Greet the Knight of Saladin on `02 Shifting Dunes` as a **Templar** | - | A fourth reply about the two orders' arrangement, leading to `22 the tribute` |
| AL46 | Greet him as a **Knight of Saladin**, male or female | - | A fourth reply, *"They sent knives into Saladin's own tent. Twice."*, leading to `23 the tent` |
| AL47 | Greet him carrying **no order** | - | His three vanilla replies only. `1 Conversation Start` is unchanged |
| AL48 | Recruit Grumdjum on `01 Desert Sprawl`, walk him to `04 Maw of the Assasin` or later, then dismiss him there | - | He is released **and** his interaction switches to `300 companion joins you`. Before the review pass the switch sat on a relay that only exists on `01 Desert Sprawl` |
| AL49 | Talk to him on that far map after dismissing him | - | `300 companion joins you`, answerable, not *"What can Grumdjum do for you?"* |
| AL50 | Recruit the Knight of Saladin, walk him off `02 Shifting Dunes`, dismiss him there | - | Same: released, and his interaction switches to `666 Rejoin` on whatever map he is standing on |
| AL51 | Recruit Grace in act 7 and dismiss her on `01 Outside Shrine` | - | Unchanged from 0.19.0. Her switch replies are goto-only from the arrival conversation on that map, so they were never at risk |

### 0.19.0 - the English Shrine

Act 7. Needs a character who has **never entered act 7**. `ES21`-`ES28` and `ES37`-`ES58` additionally
need one who has **not yet finished act 1's Port District**, since the England allegiance, Grace's arc
and Surrey's third route are all decided there.

| # | Step | Say | Expect |
|---|---|---|---|
| ES54 | Carrying **Servant of the Queen** from act 1, talk to Surrey O'Connell at `Crossroads to England map` | - | A third reply, about the service the Queen set her hand to. He goes cold: *"Do not say my name where anybody writes things down."* |
| ES55 | Open the Regent's chest after ES54 | - | No shout, no guards. Same outcome as the clover and the Holy Office -- all three set `Surrey looks away` |
| ES56 | Tell him *"You have nothing to fear from me, Surrey."* | - | *"No. No, I have not, and I have not from the last four either, and here I still am weighin' out bolts on the wrong road."* |
| ES57 | Carrying the clover **and** the title | - | Both replies offered. They are different reasons, not ranked alternatives; either works |
| ES58 | Carrying neither, and no Inquisitor rank | - | Only his vanilla replies plus the PE 8 and Speech 70 routes. Unchanged |
| ES1 | **A save that has never entered act 7.** Fight through `02 Temple Initiate` | - | **Druids among the English soldiers.** Vanilla fielded the `Druid` template nowhere at all, in the act whose enemy faction is the Druids |
| ES2 | Compare `02 Temple Initiate` with `09 Secret Chamber` and `10 Inner Sanctum` | - | Druids are occasional at the entrance and common in the deep rooms. The placement is deepest-first on purpose |
| ES3 | Fight through the three Meditation Chambers | - | Druids alongside the golems and priests. These rooms had no soldiers at all in vanilla |
| ES4 | Reach `05 Exalted Chambers`, the Druid Master's chamber | - | **Priestesses**, including `Priestess Super`. All three Priestess templates were fielded nowhere in the entire game, while the Druid Master herself has the race `Priestess Super` |
| ES5 | Fight priestesses at all three tiers | - | They should feel like priests who hit harder and shield less. The shipped ladder had AC **260 / 80 / 150** and no damage resistance at any tier; it is now 260 / 280 / 310 with 50 / 60 / 65% |
| ES5a | Hit a priestess with cold, electrical or fire damage | - | It resists, 50-65% by tier. In vanilla no priestess resisted anything |
| ES5b | Watch whether priestesses ever cast `ENEMY Magical Shield` | - | **They should not.** That is the priests' signature and was deliberately withheld, so the two lines stay distinct |
| ES6 | Check XP gain across the act against your notes, if you have any | - | Roughly **+15% act-wide**, concentrated in `05`, `09` and `10` (+40-54%). A Druid pays 950 where the identically-statted Soldier1 pays 348. **Report if this feels like too much; the weights are one table** |
| ES7 | Fight the Druid Master | - | **A real boss fight now.** She shipped on the rank-and-file `Priestess Super` race at HP 95 / AC 150 / no resistance -- weaker than her own guards, and against an `Assasin Master` on the same map at HP 400 / AC 305. She is now HP 350 / AC 300 / 65% resist, four spells at 130 and Evasion 60 |
| ES7a | Check the XP for killing her | - | **2,500**, up from 1,100. She shipped paying less than the 1,949 her own attendant priestesses pay |
| ES7b | Fight a rank-and-file `Priestess Super` in the same room | - | Distinctly weaker than the Master: HP 135 / AC 310. They no longer share a race |
| ES37 | **In act 1**, accuse Captain Isabella, hear her out, and choose *"You have persuaded me to silence."* (not the `<Lie>` variant) | - | The Morales quest completes at state `JMBN5402` and she says *"I will not forget your kindness."* |
| ES38 | **A save that has never entered act 7.** After ES37, land at `01 Outside Shrine` | - | **Grace is on the beach at 505,639**: *"You have found me! First you spared me in Barcelona and now you have come so far to rescue me."* Her generator shipped inactive, unnamed and with no AI |
| ES39 | Ask her about the druids | - | *"Once they fought the English with us, but now they have formed an alliance with the Queen."* **The shipped text saying what Sir Roger says in tier 3** |
| ES39a | **In act 1**, after ES37, let her finish -- there is a new beat after *"I will not forget your kindness"* | - | *"Two years I have worn the name of a Spanish captain, and no one ever cared to ask why. You did."* **Her continue reply had no destination at all in vanilla** |
| ES39b | Answer *"Your secret is safe with me, Grace."* with Perception **6 or lower** | - | *"...But if we both live through this war, I would see you again."* and nothing after it, and **Grace's Regard** appears among your titles. The reply is offered **once**, not twice |
| ES39e | The same with Perception **7 or higher** | - | The same line, then *"<You notice a small reddish hue in her cheeks.>"*, and **Grace's Regard** appears. The reply is offered **once**, not twice |
| ES39c | Decline instead, warmly or coldly | - | *"You have my thanks, and an Irish captain does not give that lightly."* No title |
| ES39d | Take the `<Lie>` route at *"You have persuaded me to silence."* | - | The beat still plays -- she opens up to someone deceiving her -- but **the reply that answers her is not offered** |
| ES40 | With **Grace's Regard**, accept her in act 7 with *"My dear, your companionship is most welcome."* | - | *"Together we cannot fail. My heart and my sword are yours!"* and **she joins as a companion** |
| ES40a | **Without** Grace's Regard, check her act-7 replies | - | The romantic acceptance is **not offered**. She still declares herself -- she is voiced and that line is hers -- but the routes left are the sword without the heart, and refusal |
| ES41 | Accept with *"Your sword is welcome, but I have no use for your heart."* | - | *"I will honor it, and serve you not for love, but for duty."* She joins anyway |
| ES42 | Refuse with *"Sorry, I work alone."* | - | *"Do not worry - we will not cross paths again."* No companion |
| ES43 | Instead reach act 7 having **driven her off or turned her in to the Duke** | - | **She is not on the beach at all.** The shipped `Captain Isabella fled` checker is what act 1 sets in both cases |
| ES44 | Instead reach act 7 having **taken her bribe, or lied, or never accused her** | - | `500`: *"if I can't kill the English, I will settle the score with you"* -- and she attacks |
| ES45 | With her as a companion, talk to her again | - | *"Are you ready to continue our quest?"* |
| ES46 | With Grace as a companion, fight for a minute | - | She shouts *"For Ireland."*, *"We cannot fail."*, *"I need healing!"* **Never played in vanilla** |
| ES47 | Let her drop below about 60% health, then below 25% | - | *"I require aid!"* then *"I will not survive much longer...Help me!"* -- **both are recorded lines that had no trigger** |
| ES48 | With Sir Roger along, fight for a minute | - | *"For England!"*, *"For The Queen!"*, *"For The Templars!"*, *"We shall Prevail!"*, *"On my honor!"* Five authored barks, opened by nothing in vanilla |
| ES48a | With Grace as a companion, let her take a real fight | - | **She should survive it.** Her act-1 template is HP 36 / AC 90, below every enemy in act 7; act 7 spawns her on a companion race at HP 165 / AC 190 |
| ES48b | Kill Captain Isabella in the act-1 Port District | - | Unchanged -- still HP 36. The act-7 template is separate so act 1's balance is untouched |
| ES49 | Take a companion through a map transition and keep fighting | - | Barks still play. They ride on the character's own AI list, not a relay belonging to one map |
| ES50 | Talk to Grace while she is a companion | - | *"Are you ready to continue our quest?"* -- **and you should now hear it**, because the node was renamed back to match its recording |
| ES51 | Tell her *"Wait here. I will come back for you."* | - | *"If that is your desire. I will await your return here."* She stops following |
| ES52 | Come back and talk to her | - | *"Let us continue our quest."* -- the second renamed recording -- and she rejoins |
| ES53 | Check she is not still following after ES51 | - | She should stay put until ES52 |
| ES29 | **A save that has never entered act 7.** Enter `10 Inner Sanctum` from the Antechamber | - | About a second in: *"There is a great deal of wall for a room this size -- and the wall does not ring the same all the way round."* **This map had no tree, no balloon and no label printer at all** |
| ES30 | Cross to the western corner, around 1500,1400, and look at the wall | - | *"Three stones are set into the wall here at shoulder height, worn paler than the rest..."* The hover covers all three switches |
| ES31 | Click the switch at 1482,1379 | - | A panel opens in the **eastern** wall on two strongboxes with the Temple's mark, and you are told so -- the door is 800 units away and vanilla gave no feedback whatsoever |
| ES32 | Open those two chests | - | Good weapons and arrows/bolts, on `Chest Generator Good`. **The best loot in the act outside a boss, behind an unmarked switch in vanilla** |
| ES33 | Click the switch at 1620,1364 | - | Grinding to the **north** and *"a great many boots"* -- an ambush of soldiers, bowmen and druids |
| ES34 | Click the switch at 1508,1471 | - | Grinding to the **south**, hot iron and wet stone -- war golems, a priest, a druid and a priestess |
| ES35 | Read the end of each switch line | - | Each says how many stones are left, so finding one tells you to look for the others |
| ES36 | Check that the doors, ambushes and chests behave as before | - | Unchanged. Only balloons were added to the three relays; every vanilla action on them is intact |
| ES21 | **In act 1**, take Guy Fawkes' side and reach either good ending -- decline the Duke's murder, or carry it out and collect the Queen's gold | - | **Servant of the Queen** appears among your titles. Vanilla stored the allegiance nowhere at all |
| ES22 | Betray him instead: expose him, or tell the Duke you will deal with him | - | **No title.** Both grants sit past every betrayal branch, which matters because the engine has no way to take a perk back |
| ES23 | In act 1, accept the Duke's murder -- *"I'll lure the Duke to the trap."* | - | He answers: *"you will be remembered forever in English history... When the deed is done, return here."* **In vanilla that reply ended the conversation silently** |
| ES24 | Carrying the title, talk to **Sir Roger** in act 7 -- first meeting or any return | - | A new reply about the Queen owing you a service. He tells you **the Queen keeps druids**, and that his Order came to the shrine **without her leave** |
| ES25 | Press him on it | - | *"she will call it hers when it is done, and the men who stopped it will have been brigands."* Both nodes lead into `10 accept`, so it is a way into the alliance |
| ES26 | Without the title, check Sir Roger's replies | - | The new reply is not offered, on any of his six entry nodes, and everything else is as vanilla |
| ES27 | Carrying the title, ask the Templar camp surgeon for healing as a plain human with no order | - | Healed free. A servant of the Queen counts as a knight to him |
| ES28 | Check your titles after act 6 has failed the conspiracy quest | - | **The title survives.** Act 6's bulk quest-fail is `IfActive`, so a completed conspiracy is untouched |
| ES9 | **A save that has never entered act 7.** Accept Sir Roger's offer of help, then look around the entrance of `02 Temple Initiate` | - | A Templar post: a quartermaster, a field surgeon and a guard, around 2820,1300. **Act 7 had no merchant on any of its eleven maps** |
| ES10 | **Refuse** his help instead -- *"I am not interested in help from any Englishman"* -- and look in the same place | - | **Nothing there.** No camp, no shop, no surgeon. That reply cost nothing at all before this |
| ES11 | Reach `04 Antechamber of Lore` after accepting | - | A second post around 5880,1560. It is opened from `02` by a `COtherMapAction`, so it should already be there when you arrive |
| ES12 | Talk to a camp guard | - | *"My sword is yours."* **The one dialogue tree in the act that nothing opened** |
| ES13 | Buy from the quartermaster with **none** of Quinn's three errands done | - | One "Show me what you have" reply. Potions, 40 bolts, 40 arrows, hard leather, a medium shield |
| ES14 | The same having done **one or two** of Quinn's errands | - | The reply mentions a herbalist who owes you, and the stock adds **Great Healing** potions |
| ES15 | The same having done **all three** | - | The reply says you did the herbalist some favours, and the stock adds **Superior** and **Supreme Healing** -- the potions 0.4.0 unlocked, six acts earlier |
| ES16 | Count the "Show me what you have" replies in any of ES13-ES15 | - | **Exactly one, ever.** The first draft would have shown three identical replies to a player who had done all three errands |
| ES17 | As a **Templar**, then as a **Knight of Saladin**, ask the surgeon for help | - | Healed to full, free. He treats both orders as brothers |
| ES18 | As a sworn **Inquisitor** | - | He heals you, and **charges the 200** like anyone else. Deliberate: the Inquisition is Spanish and ecclesiastical, not his brotherhood |
| ES19 | With fewer than 200 gold and no order | - | The paid reply is not offered |
| ES20 | Ask the surgeon how many he has lost, and the quartermaster whose stock it is | - | Two answers about the twenty who held the gate. Neither is a shop |
| ES8 | Everything else about the act's spawns | - | Unchanged. No generator was added or removed and no vanilla spawn entry was dropped; only weighted entries were added to existing groups |

### 0.18.0 - the Barcelona Attack

Act 6. Needs a character who has **never entered act 6**; BA22-BA26 additionally need one who has
never entered the peacetime Gate, Temple or Port districts, since the title is granted by level
parts on their citizen generators. **BA26a-BA26h are 0.18.1** and need a
character who has never entered Scar Ravine, the Port District, the Troll Pit or Montaillou.

| # | Step | Say | Expect |
|---|---|---|---|
| BA1 | **A save that has never entered act 6.** Stand in the fighting on `Gate District Siege` for a minute | - | Both sides shout. Spaniards: *"To Hell with these accursed druids!"*, *"God save Barcelona!"*; English: *"Attack! For England!"*, *"For the Queen!"* **Nineteen lines across three trees, none of which has ever played** |
| BA2 | BA1 on `Temple District Siege` | - | The same, quieter -- that map has one defender generator and three attacker generators still standing |
| BA3 | Watch where the balloons appear | - | Over the soldiers themselves, not over the player. They position on `$Trigger` |
| BA4 | Listen for about a minute on either map | - | Roughly one line per armed soldier every eight seconds, plus a steadier defender line every twenty-four. **If it reads as a wall of text, the count to reduce is the six-per-side cap** |
| BA5 | Listen for the steadier defender lines specifically | - | *"We must remain vigilant."*, *"The gall of these druids!"*, *"Spain is too powerful for the druids!"* One of the six is *"I'll secure this area."*, which can land mid-fight -- known, and noted in the release |
| BA6 | Kill every English soldier near an armed defender | - | The defender keeps talking. There is no end-of-fight event on these maps, so the lines are timed rather than triggered |
| BA7 | **A save that has never entered act 6.** Find the blacksmith during the siege and ask where Galileo and Leonardo are | *"Where are Galileo and Leonardo? Their workshops are open to the street."* | He puts the hammer down and says they were taken west with a guard who had a list. **Find Galileo and DaVinci** enters the journal -- a quest that shipped with a blank name and no states |
| BA8 | BA7, then check the journal | - | One entry, one state. Not an empty or unnamed quest line |
| BA9 | Reach `Crossroads to England map` | - | **Pursue the Retreating Druid Forces and Recover the True Cross** enters the journal about a second after you land |
| BA10 | Leave and re-enter that map | - | No second copy of the entry. `the pursuit has been called` holds it |
| BA11 | Reach `8 Alamut/08 Final Encounter` and find Galileo | - | **Find Galileo and DaVinci** completes |
| BA12 | The same, when the `TRUE CROSS` is handed to you | - | **Pursue the Retreating Druid Forces** completes. **These hooks reach two acts ahead of the release and may move when act 8 is surveyed** |
| BA13 | Ask the blacksmith for supplies as before | - | His vendor path is unchanged, and his three recorded voice-over lines still play |
| BA14 | **A save that has never entered act 6.** Cross from `Gate District Siege` into `Crossroads Siege` | - | About a second after landing: *"The crossroads is not a crossroads any more..."* **This map had no balloon, no conversation and no dialogue tree at all** |
| BA15 | Walk to the middle of the field, around 2500,1000 | - | *"Somebody has driven a standard into the stones at the centre of it..."* Once only |
| BA16 | Reach the road to England at the western end | - | *"The road west, and the ruts in it are fresh..."* |
| BA17 | BA16 **without** having asked the blacksmith (BA7) | - | The plain line, and no XP. The evidence is what the blacksmith's answer turns the ruts into |
| BA18 | BA16 **after** BA7, with *Find Galileo and DaVinci* active | - | The longer line -- the cracked lens and the wax tablet -- and **1500 XP, once** |
| BA19 | Walk back over the western end again | - | No repeat and no second payment |
| BA20 | Fight anywhere on the map for a minute | - | English soldiers shout: *"Press forward, men!"*, *"Attack! For England!"*, *"For the Queen!"* Six of the thirty-four generators are armed |
| BA21 | Compare the volume against `Gate District Siege` (BA4) | - | Similar. This map has no defenders, so only the English are heard |
| BA26a | Attack **Marisol** outside the sewers in the Port District | - | She screams *"Ahhh!"*, will not speak to you again, walks off to her disappear point, *Find the lost boy Tomas in the Sewers* fails -- all vanilla -- **and you are now Slayer of Innocents** |
| BA26b | Attack the **woodcutter's daughter** in Scar Ravine | - | The same, plus the goblin turns on you and *Find the Woodcutter's lost son* fails. Then ask the woodcutter about her: he already reads `daughter attacked` in vanilla |
| BA26c | Attack **Tomas** in the troll pit | - | He screams and flees; the title is granted |
| BA26d | Attack the **shepherd's son** in Montaillou | - | He screams, `Player hurt the son` and `Make Maury mad for hurting son` activate as in vanilla, and the title is granted |
| BA26e | Attack the **Gate District boy** while `Child Leaving` is switched on | - | The title is granted |
| BA26f | Keep hitting the same child, or attack a second one after the first | - | No duplicate grant. Each hook is `COnlyOnce` and the grant checks the perk first |
| BA26g | Let the goblin stand over the daughter, or the trolls over Tomas, and do nothing | - | **No title.** No enemy on those maps can target a neutral, so only the player can trigger a child's hook |
| BA26h | After any of BA26a-e, walk up to a Gate District guard | - | *"There have been reports of a monstrous killer of helpless children..."* -- and on *"I am the killer"* he shouts **"Have at thee, monster!"** and the district turns on you. **This chain has never fired in any playthrough** |
| BA22a | Let your own character be killed by anything, at any point in the game | - | **No title is granted by dying.** The first pass armed the player's own death by mistake; the hook belongs on the citizen, not on whoever the balloon was talking to |
| BA22 | **A save that has never entered the Gate District.** In peacetime Barcelona, kill one unarmed citizen | - | **Slayer of Innocents** appears among your titles. Vanilla never granted this perk anywhere |
| BA23 | BA22, then walk up to any gate guard in the Gate District | - | *"There have been reports of a monstrous killer of helpless children...you loosely fit the description."* Two replies: deny, or admit it and threaten him. **Five authored nodes that had never fired** |
| BA24 | BA23, then talk to the same guard again | - | The `Childkiller Return` variant, not the intro again |
| BA25 | Kill a vendor instead | - | **Merchant Slayer**, as in vanilla. The two vendor cans are deliberately not wired to the new title |
| BA26 | Attack `Barcelona Boy` in the Gate District, or any child anywhere | - | Nothing happens. Children are HP 10000 / AC 1000 in vanilla and stay that way |
| BA27 | **Without** the title, enter `Gate District Siege` and talk to the man calling for Phillipe | - | He asks you to look for a boy in a red cap. **Vanilla gave every player the accusation instead** |
| BA28 | **With** the title, do the same | - | *"Leave me alone! Haven't you done enough?!"* -- the shipped line, now on the shipped condition |
| BA29 | Walk past him without talking | - | The old polygon bark still fires: *"Phillipe! Where are you?!"* |
| BA30 | Find Phillipe around 2694,1251, behind a barrel, **before** speaking to his father | - | He talks, but the reply that sends him home is not offered |
| BA31 | Speak to the father first, then find Phillipe | - | The reply is offered; he runs; **1000 XP, once**, and a closing line about the man who stops saying one word |
| BA32 | Go back to where Phillipe was | - | He is gone, and no second payment |
| BA33 | **A save that has never entered act 6.** On `Gate District Siege`, find the woman around 2551,1520 and talk to her | - | An ordinary Barcelona citizen greeting. **She did not exist; the map's relay was positioning a balloon over her name** |
| BA34 | Murder her, or murder the man searching for Phillipe, while she is alive to see it | - | *"Ayudame! Help me! Guards!"* and about two seconds later **the whole garrison turns on you**, with a +40% AC buff -- the same consequence vanilla gives for attacking a guard |
| BA35 | Murder the man searching for Phillipe **after** killing her | - | No scream and no turn. The witness has to be alive |
| BA36 | Let the English kill defenders all around you without lifting a hand | - | Nothing happens. The scream is armed on civilians only, so the garrison never blames you for the siege |
| BA37 | Attack a defender directly, as in vanilla | - | The garrison turns, as before. Unchanged |
| BA38 | Find the `Generic Gaurd NPC` body at 1618,845 and use it | - | *"Stranger...here...take my gold. Don't let those English have it..."* and **250 gold**, once |
| BA39 | Find the `Soldier1` body at 1678,2914 | - | *"I am sorry Espana...I do not know why we came with swords drawn and bloodlust in our hearts..."* |
| BA40 | On `Temple District Siege`, walk the length of the map using bodies | - | Six of them speak, three Spanish and three English, spread west to east. **Vanilla had 62 bodies and zero talkable ones on this map** |
| BA41 | The dying Spaniard on the Temple District | - | Also pays 250, once |
| BA42 | Re-use any body that has already spoken | - | Nothing. Each specifier is once-only, and no second payment |
| BA43 | **A save that has never entered act 6**, carrying the Clover from the Port District Irish sailor. Talk to Surrey O'Connell | - | A new reply offering the clover. He stops grovelling and tells you to take what you need off the Regent's pile |
| BA44 | BA43, then open the Regent's chest | - | **No shout, no guards, and Surrey stays friendly.** In vanilla only Sneak 100 avoided the alarm |
| BA45 | The same without the clover and without Sneak 100 | - | He shouts *"That's the Regent's loot!"*, the `chest guards generator` wakes and he turns on you -- unchanged |
| BA46 | As a sworn Inquisitor, talk to Surrey | - | *"The Spanish -- no. No, guvna', I never --"* and the same look-away |
| BA47 | Without either, check the reply list | - | Neither new reply is offered. His PE 8 and Speech 70 routes are untouched |
| BA48 | As a Templar, then as an Inquisitor, talk to the blacksmith | - | Both get `30 the orders` -- what the two orders lost in the district |
| BA49 | As a Feralkin or Sylvant, talk to the blacksmith | - | `40 no flinching`. He has no attention left for a tainted face today |
| BA50 | Holding **Slayer of Innocents** (BA22), talk to the blacksmith | - | `50 the reports`. He sells to you and tells you not to come back after the city is standing |
| BA51 | As a plain human with no order and no title | - | None of the three appear, and his vanilla replies are unchanged |
| BA52 | Enter `Church Crypt Interior Siege` and look around | - | Hover lines for the room and for one slab in the wall. **This map had thirteen parts and nothing to do** |
| BA53 | Walk toward the chest at 560,600 without any Traps skill | - | Poison gas, 25-40, once |
| BA54 | The same with Traps/Perception enough to spot it (`Skill Adjustment=10`) | - | The trap is revealed and can be disarmed at Lockpick 40 |
| BA55 | Open the chest behind it | - | Locked at -40. The sacristan's plate |
| BA56 | Use the dead guard on the stair | - | A line about his sword and which way his feet are pointing |
| CR1 | Crypt, reach a talking Templar knight (`7 Doomed Plateau` or `9 Burial Chamber`), answer that you are a Knight or will help | *"Then I am at your orders. Where is she?"* | The journal opens **Release the Doomed Knights from their Torment** at state 1. Before this release the quest had no states at all |
| CR2 | CR1, then the Spirit Council on `7 Doomed Plateau`, hear the wish out to `40 Pious Child` | *"I will see what I can do."* | State 2. Also reachable from `30 Efreet`. A player who never talks to a knight should still get the quest here |
| CR3 | CR2, find the lamp of Jah'roosh in `9 Burial Chamber` and talk to the Efreeti | *"<Say nothing yet, and look at the lamp.>"* | State 3, whose text warns that the garrison is undead too. The reply loops back so the wish menu is still available |
| CR4 | CR3, wish the curse undone | *"I wish to undo the curse laid upon Jehanne's soul..."* | `100 save inga`; the quest completes and pays 2,500 XP; the existing relays (`Wished to Save Inga and Knights`, `Efreet goes away`) still fire |
| CR5 | Kill Jehanne, then talk to the Spirit Council | - | Its Joan-dead curse plays and the quest **fails** if it was active. If she dies before you ever met a knight, the quest was never active and nothing should appear in the journal |
| CR6 | Take the quest, then let Montaillou burn (`02 Hamlet Burned`) | - | The vanilla failure sweep fails it, as it always tried to -- now against a quest that has states to fail |
| TO1 | Toulouse, Lethos, reach `50 Lucius is the fugitive` by any of the five routes (nodes 20, 22, 22-tainted, 23, 24) | - | Nothing visible; the flag `PC is told Toulouse was harboring Lucius` is now set on every one of them |
| TO2 | TO1, then reach Thierry in the pen and ask about the town harbouring one of their kind | *"The titans said this town was harboring one of their kind, is that true?"* | `30 Lucius` -> `32 Lucius 2` -> `34 Alexander eaten`; offered from both `20 Questions` and `25 The rest of the townspeople`; absent to a player who never heard Lethos say it |
| TO3 | Toulouse, Iapetus, walk the caged-humans chain to `35 Humans not informed` | *"I want to talk to the prisoners."* | He refuses (`37`); afterwards Poimaino offers the bluff. Without asking Iapetus, the bluff reply is absent |
| TO4 | TO3, then Poimaino at Speech 95+ / below 95 | *"It's okay, Iapetus said I could speak with the prisoners."* | `30 bluff SUCCESS` -- he stands down and the pen is enterable without him turning hostile / `30 bluff FAILURE`, he refuses; exactly one of the two replies is ever offered |
| TO5 | Toulouse, get the flask from the rock (Mathuo's `10 Shapeshifter` -> *"Where were you when the attack occurred?"* first), then Poimaino at Speech 50+ | *"...Wouldn't a little mercury be good right about now?"* | `40 Mercury SUCCESS`; the mercury leaves inventory; he stops challenging you and answers *"Leave me alone, runt"*; the pen is enterable |
| TO6 | TO5 with Speech under 50 | The same reply | `40 Mercury FAILURE` -- *"I won't take a drink from the likes of *you*... You'll have more luck with Mathuo"*; the flask is **not** taken and the Mathuo route still works |
| TO7 | Carrying no mercury, talk to Poimaino | - | Neither mercury reply is offered (the old Wine-gated version is gone) |
| TO8 | TO5, then free the prisoners through Thierry (`100 See you in Montaillou`) | - | `Prisoners escape` runs as it does on the Mathuo route; the rescue completes and Thierry can be met in Montaillou |
| TO9 | Toulouse, Iapetus, reach `60 It feeds off titan magic` as any spirit-bearing character | *"I carry a bound spirit of my own..."* | `61 your spirit`: it would take the spirit and leave you standing empty; the three replies out all work. A Pureblood must not see the reply |
| TO10 | Toulouse, Iapetus, `65 Forms`, as a Feralkin or Sylvant | *"A bear leaves a bear's tracks..."* | `66 tracks`: the spoor by the rocks in the southeast cul-de-sac; a human or Demokin never sees the reply |
| TO11 | Toulouse, Iapetus, `75 Mercenary help`, at Barter 40+ | *"Put gold beside the gems..."* | `77 haggle`, then *"Agreed"*; kill the Daeva and return: three Expensive Gems **and** 2,000 gold. Below Barter 40 the reply is absent, and without the bargain the payout is gems only |
| TO12 | Toulouse, Rhea, walk the History branch to `30 History 3`, as an Ancestral / Beastial / Demonic spirit-bearer | The matching reply | Exactly one of the three is offered, matching your spirit, each with its own answer, then back to `30 Utnapishtim`. **This is the first `CHasSpirit` in a dialogue requirement in the game: check it fires at all, and that it fires for the right spirit** |
| TO13 | TO12 as a Demokin with a Demonic spirit | *"The thing bound to me is neither an ancestor nor a beast."* | `30 spirit demonic`. `Spirits/Demonic` is extrapolated from the model name -- if this reply never appears while TO12's other two do, that value is wrong |
| TO14 | Toulouse, Rhea, `30 Utnapishtim`, as a sworn Inquisitor | *"Utnapishtim was the first Inquisitor, then."* | `31 the first inquisitor`; absent to everyone else |
| TO15 | Toulouse, Rhea, Memory branch to `53 Sacrifice`, carrying the Necromancer title | *"You cut a crystal out of a living elder..."* | `53 necromancer`; she steps back; the three replies out all land; absent without the title |
| TO16 | Toulouse, Mathuo, `10 Shapeshifter`, at PE 7+ | *"Unready. You were deep in the mercury..."* | `11 drunk`; afterwards the flask is in the rocks (the reply fires `mercury relay`), so `25 Mercury` and the pickup both work. Below PE 7 the reply is absent |
| TO17 | Toulouse, Tereo's first challenge, as a sworn Inquisitor | *"I am the Inquisition..."* | `51 the Inquisition`; he grants the offices are alike; the four replies out all land. Absent to anyone not of the Inquisition |
| TO18 | Toulouse, Tereo, reach `24 A titan must earn his name`, carrying the Child Killer title | *"They call me a killer of children."* | `25 the name you have earned`; he steps back and refuses your birth-name |
| TO19 | TO18 carrying Goblin Champion instead | *"The goblins of the Crossroads named me their champion."* | `25 a name that was earned`; he approves. Carrying both titles, both replies show; carrying neither, neither does |
| TO20 | Toulouse, Tereo, `22 Titans aren't named at birth`, as a Feralkin, Sylvant or Demokin | *"My kind was named twice..."* | `23 named twice`; a human never sees the reply |
| TO21 | Toulouse, Tereo, `41 Ogres`, at Outwit 7+ | *"One human, or two?"* | `43 counting`: two, perhaps three, and the ogres are not watched closely. Below Outwit 7 the reply is absent |
| TO22 | Toulouse, Lethos, `101 Lucius must die`, as a tainted or demokin character with Speech under 50 | *"Your tribe decided what he is..."* | `120 Nonviolent help` -- the negotiated ending opens without the Speech check; a human under Speech 50 still cannot get there |
| TO23 | Toulouse, Lethos, `140 Explanation for the very dim`, as a Wielder | *"My order binds spirits into stones..."* | `141 a Wielder reads the mneme`; he denies the comparison; the three replies out land. Absent to non-Wielders |
| MO31 | Montaillou, accept the Inquisitor's witch task, find the weird woman, return to the Bishop | *"I have found the witch you seek..."* | The reply appears, the quest completes and pays XP. **It was gated on an empty canned object belonging to another NPC; if it never appeared before this release, that is the bug this fixed** |
| MO32 | Montaillou, accept the Inquisitor's mayor task, speak to the mayor, return to the Bishop | *"I have spoken to the Mayor - he is a heretic and an adulterer."* | Whether this reply appears answers whether an empty canned requirement fails open or closed -- it is still gated on one, deliberately, as the control case. Report which |
| TD1 | **A save that has never entered the Temple District.** Enter it from the Gate District | - | A named guard stands a few steps inside the gate; talking to him gives *"Greetings stranger. I hope your day in the Temple District is a pleasant one."* Leave the map and come back: *"Hello again citizen."* |
| TD2 | TD1, ask who is allowed inside | *"Who is allowed inside these walls?"* | The restriction speech, then *"What do you mean by tainted citizens?"* gives the pointed-teeth-and-cat-eyes explanation |
| TD3 | TD1 as a Feralkin, Sylvant or Demokin | *"You are looking at a tainted citizen standing on holy ground."* | `30 tainted`: he does not challenge or attack; he asks that an Inquisitor not hear of it. A human never sees the reply |
| TD4 | TD1, then cast a spell or strike a guard in the district | - | Pablo reacts exactly as the other Temple Guards do (spellcast detected, the damaged-guard relay); he must not be the only guard who ignores it |
| TD5 | TD1, walk past him repeatedly and leave the district and return | - | He never blocks passage, never demands a donation, and the outer gate guard's scene is unchanged |
| TO24 | **Fresh Toulouse.** Walk into the prisoner pen past Poimaino without the bluff or the bribe | - | *"Stop, you are entering the human pen. If you insist on proceeding I'll have the pleasure of squashing you."* over Poimaino, and then he and Mathuo turn on you as before. After the bluff or the bribe, crossing the line does neither |
| TO18a | TO18, if the Child Killer reply never appears even after killing a child | - | Then nothing awards that perk and the engine does not either; repoint the reply at `Goblin Slayer` or `Merchant Slayer`. **Vanilla checks Child Killer on five Gate District spawn points, so this also settles whether those eight vanilla checks are live** |
| CP16 | Fresh Calle Perdida, as a player who has defeated Relican | Walk the Cedric-gated content | Ten canned gates in the Calle pointed at a nonexistent expression until this release and were taking the Else; confirm the defeated-Relican branches now open |
| GD1 | Gate District, Farshad, as a Knight of Saladin (male and female) | Talk to him after joining | `3 Return Knight of Saladin Male` / `3 Retun Knight of Saladin Sister` -- the two "Welcome into the Order of Saladin" greetings. **Before this release his check pointed at a can that does not exist, so every player got the stranger's opening** |
| TD6 | Temple District, Lord Javier, before beginning the initiate quest | His initiate replies | The gate that reads "initiate quest NOT begun" now resolves; check the pre-quest and post-quest branches differ |
| TO25 | Toulouse, talk to Ephebos (the young titan beside Rhea) | Each of his four openings in turn | `10 the chain` / `11 no name yet` / `12 Tereo` / `40 the pen` / `41 like me` all land; the mercury reply is absent without the flask, and the *"Rhea caught you"* reply is absent until you have overheard Rhea's lecture |
| TO26 | TO25 carrying Titan Mercury, give it to Ephebos | *"I am carrying a flask of quicksilver..."* | `30 mercury`: he takes it, the flask leaves inventory, and he gives up Baktron and Klao. Mathuo and Poimaino can then **not** be given it |
| TO27 | Toulouse, the prisoner pen: talk to the man, the woman, and the child | Each reply in turn | The man on the bait and on running; the woman on her neighbour's voice at the fence and the deer that did not run; the child's count of when nobody is watching. **The child is a new placement -- check he is in the pen and not standing outside it** |
| TO28 | TO27 as a Feralkin, Sylvant or Demokin | The woman's and the child's extra replies | `64 the face` and `66 the child and the devil`; a human sees neither |
| TO29 | Toulouse, carrying a skin of wine, talk to an ogre | *"I have a skin of wine. What is it worth to you?"* | The wine leaves inventory, `51 wine` -> `52 what the ogre saw` -> `53 where`: the deer that walked on two legs, and the rocks in the southeast. Without wine the reply is absent |
| TO30 | Toulouse, walk into the cul-de-sac in the south-east | - | One balloon about churned ground; at PE 7+ a second line about deer slots with no stride. Fires once only |
| TO31 | Toulouse, Iapetus, `65 Forms` | *"Is there anything that can pin such a thing into one shape?"* | `67 the prophets`: a relic of Zarathustra strips a Daeva's shape. Then fight the Daeva **carrying the Amulet of the Prophet** and confirm its own `31 amulet speech` branch fires |
| TO32 | Toulouse, kill the titans or hand over the mneme, then watch the camp empty | - | Menoetius leaves with the rest. **Before this release his generator named him Rhea, so he stayed behind while one of the two Rheas vanished** |
| TO33 | Toulouse, attack any titan | - | Menoetius turns hostile with the rest of the tribe (the alarm relay could not reach him before) |
| TO34 | Toulouse, walk past Baktron and Klao at the north end until their argument plays, then talk to each | Their new replies | `02 the plot` / `03 patience` from Baktron, `02 patience is not obedience` from Klao. Before overhearing them, neither reply is offered |
| MO33 | **End Toulouse any of the three ways, then return to Montaillou** | Tell the mayor, Maury, and a gate knight | `941 the titans have left`, `270 the road is quiet`, `110 the titans have left`. **Before this release the cross-map flag had no part to land on, so none of the village could be told** |
| MO1 | Fresh Montaillou, walk in from the east | - | A knight stops you: *"You there! What business do you have in Montaillou?"*; once only |
| MO2 | MO1 as an Inquisitor / male Templar / female Templar / Knight of Saladin | The matching claim | *"Forgive me Inquisitor"* / *"Forgive me brother"* / *"Forgive me sister"* / *"A Knight of Saladin? ... then you are an ally of the Templars"*; each claim is offered only to that faction |
| MO3 | MO1 as anyone | *"I'm on an urgent mission to protect the relics of this region."* | The relic answer, no dead link |
| MO4 | MO1 | *"My business is my own."* -> *"Why is this town under investigation?"* | The heresy answer, then the goodbye; the reply never loops back on itself |
| MO5 | After MO1, click either knight | - | *"What can I help you with, stranger?"*, not *"Halt, and state your business"* |
| MO6 | Titan Village, after Rhea, Speech 50+ | Ask if it can end without killing -> *"Hear a proposal before you spend him."* | `120 Nonviolent help`; the press is absent below Speech 50 |
| MO7 | MO6, Outwit 8+ / under 8 | The proposal | `121 Nonviolent success` / `122 Nonviolent failure`; both then let you name your price as the killing route does |
| MO8 | Montaillou, Andre, Lethos quest accepted, Speech 50+ / Outwit 8+ | *"Go back to them and say it to their faces"* / *"Walk in under a truce"* | The success nodes, with no [REMOVED FROM GAME] in the text; below the skill, the written refusals, which still offer the fight |
| MO9 | MO8 success | - | Andre leaves Montaillou; the mneme quest reads *"allow Lucius to live"*; *Kill the Titans of Toulouse* completes; pacifist XP |
| MO10 | MO9, back to Lethos | *"Memnos is coming back to you."* | `502`; the reward paid; the titans pack up and leave Toulouse as they do for the crystal |
| MO11 | Montaillou, Andre, first meeting | *"I want to talk to you."* | `20 Introductory`, with the gatekeeper, the gullible line and his story |
| MO12 | Andre, a return visit, having seen the corpse | *"There is a gruesome corpse..."* | `02 corpse` -- the same answer, but the hearts, the accusations and Michel are still offered |
| MO13 | MO12 having heard both the mayor's story and Esclarmonde's | *"I spoke to a woman from Toulouse... and the mayor..."* | `800 Both lies`: he admits the lie and asks you to keep his secret |
| MO14 | Witch hut, after she restores Beatrice | Talk to her again | *"No chickens this time? Perhaps a weasel or stoat who is really the King of Persia..."*; the not-promised variant if you never promised |
| MO15 | Witch hut as a sworn Inquisitor, having promised | - | *"Greetings your holiness..."* rather than the plain return |
| MO16 | Witch hut, ask about the Cathars | *"And when the Inquisition has finished writing its book...?"* -> *"I must know what sort of *aid* you intend to give."* | Her answer about the allies, then the secret stash offer |
| MO17 | Witch hut after speaking to Nostradamus about her | *"The seer told me what you were, and what you did."* | `300 confront the weird woman 1`; the reply is absent before the seer |
| MO18 | Montaillou church, take the witch task or report the mayor | *"Is there anything else in this district that troubles the Inquisition?"* -> *"What is it, your grace?"* | The offer, then the barred cave with the aura of magic; both replies return to his hub |
| MO19 | Montaillou church as a Sylvant / Feralkin / Demokin, no faction | *"My blood is what it is. Is there nothing a tainted soul can do for the Church?"* | *"Well then tainted one, have you come to cleanse yourself of sin?"* and the offer of service |
| MO20 | Montaillou grove, approach the warden without watching the bear change | - | *"What are you doing here? I do not take kindly to trespassers in my grove."*; after watching the change, the *"What did you see?"* greeting instead |
| MO21 | Maury the shepherd, his questions hub | *"Is there anyone here I should be careful of?"* | The warning about Guillaume Belibaste |
| MO22 | Toulouse, Lethos, before Rhea | *"What is it you want of me, then?"* -> *"I will speak with Rhea."* | `60 Go speak to Rhea`; a second visit then opens *"Hello again"* rather than the first meeting again |
| MO23 | Montaillou square, the Relaxed Thug, as a friend of Juanita's guild / a Master Thief / a Thief | The matching reply | `80 guild`; he stands down, keeps his coins-speech, warns you off his patch; afterwards he greets you as a friend. Only one of the three replies is ever offered |
| MO24 | Arrive at Montaillou as a member of the Goblin Horde | *"I ride with the Horde of the Khan..."* | `100 horde`; the knight does not draw but says you will be watched; the reply is absent to anyone not of the Horde |
| MO25 | Montaillou church as a Necromancer, ask about the heresy | *"You have missed one, your grace..."* | `61 the ninety-ninth`; leaving ends it, *"Find them now, then"* starts the fight; the reply is absent without the title |
| MO26 | The Cathar toughs' challenge, as an Inquisitor / as a Wielder | *"I am the Inquisition, and I am standing in your tavern"* / *"the Church burns my kind first"* | Their own hostile node / their own welcome; neither reply shows to anyone else |
| MO27 | The inn's Inquisition agent, as an Inquisitor | *"Who are you reporting to, brother?"* | `36 brother`: he explains the meat test and tells you to stop drawing eyes |
| MO28 | Fabrisse as a Feralkin, Sylvant or Demokin | *"...a face like mine on your street"* | `25 tainted`; she does not step back; a human never sees the reply |
| MO29 | Aidan at Barter 40+ | *"...you are already charging war prices."* | The peace price, then the shop opens 20% cheaper; below Barter 40 the reply is absent |
| MO30 | Maury at PE 7+, asking about the Inquisition | *"You look at the church door every time you say the Bishop's name."* | `131 careful`, his voice dropped, then back to his questions hub |
| RN1 | Fresh Plains, any spirit-bearing race, walk to the rogue camp from the south-east | - | The spirit manifests ahead of you and says *"Beware, the dark inquisitors wield the power to cancel magic by touch..."* (voiced), fades; once; a Pureblood sees nothing |
| RN2 | Fresh Plains, fight the rogue camp | Kill them | As the last one or two fall: the summoning flare on the pentagram, *"<The men stop. The circle does not...>"*, a Terror rises and attacks; once |
| RN3 | Fresh Plains, kill Diego, tell the rogues | `30 join`, close the store | The flare, *"<The circle flares and holds what it called...>"*, a Terror that stands in the circle and does not attack |
| RN4 | RN3, then attack a rogue | - | The Terror joins the fight; no second rising when the rogues die |
| RN5 | Plains, no loan, trip the goons | *"Who sends you?"*; then Barter 40 / Outwit 7 / guild / Church / ST 10 threat / Speech 30 lie | Shylocke's name; 100 taken; let pass; stand down; stand down; the intimidation menu then *"K-keep your gold"*; *"A pauper"* -- each once, the leader silent after |
| RN6 | Plains, in debt, trip the goons | Barter 40 *"Shylocke's rate is six hundred"* | 600 taken; in Barcelona Shylocke offers no repayment and will lend again |
| RN7 | Plains, in debt, a Templar or Inquisitor | *"You'd put hands on a sworn brother..."* | *"...his ledger doesn't close for a cross"*; they let you pass; Shylocke still expects payment |
| RN8 | Plains, in debt, scare them off (any of the four) | Then Shylocke | No repayment offer; a new loan possible |
| RN9 | Plains, the goons, a character with Salesman / Eloquence / Educated / Thief / Master Thief / Brutish Hulk / Dark Majesty / Blademaster / Summoning | The perk line | The haggle without Barter 40; let pass; the 600; the purse back (Thief +0, Master Thief +50); the four intimidations into the stammer; each once |
| RN10 | Fresh Plains, walk to Mauldo's stall, then to the camp's east stake | - | *"<A stake cut into a rough cross...>"* once at each; at the camp a PE 7+ character reads the re-set ring instead |
| RN11 | Fresh Plains, a Wielder of Cedric's (no Necromancer), walk into the camp | - | *"...You are off the hidden street in Barcelona"*; the warning reply -> `21`; study/fight/leave as before |
| RN12 | Fresh Plains, a Dark Wielder (Necromancer) | *"I know what the circle is for..."* | `22 dark tribute`; accepting arms the Diego quest as before; *"Keep your circle. I have my own."* lets you walk |
| RN13 | Fresh Plains, a non-Wielder, and a Wielder with Diego in tow | - | The vanilla greeting and `50 Player Has Diego` respectively |
| RN14 | Plains, a sworn Inquisitor, talk to Diego | *"I am of the Order myself, Inquisitor."* | `21 brother`; "Tell me." reaches his own quest offer unchanged; a non-Inquisitor never sees the reply |
| RN15 | RN14, kill the rogues, return to Torquemada | *"There was a cult on the northern plains wearing our habit"* | `413`; 800 XP and 250 gold; the reply gone afterwards; never offered to a non-Inquisitor or before the quest completes |
| RN16 | Plains, after either rising, talk to Mauldo again | - | *"Something answered on the north road..."*; before the rising, the plain return greeting; the low-karma greeting and his shop unchanged |
| RN17 | Fresh ogre maps, kill Aka Manah | Walk back out through the Cave, the Sprawl and the Pass | Every ogre stands down, once, with *"<The ogre stops mid-swing...>"*; rock titans and wolves still attack; ogres spawning near you afterwards are passive |
| RN18 | RN17 by the Speech route instead (`160 tricked aka manah`) | - | The same stand-down; the XP and Alamut hook as before |
| RN19 | Fresh Pass, walk the road south to north | - | The dead ground, the titans' quarry and the cairn, once each; after the charm breaks the cairn reads its quiet version |
| RN20 | Fresh Abandoned Cave, walk west to the camp | Talk to Bernat | *"Hold! Hold, Guilhem, it is on two legs."* (0.99.53); who/news/shop all answer; Guilhem and Peire have their own barks; no wolves spawn on top of the camp; a second visit opens `3 return dialogue` |
| RN21 | RN20 carrying a potion | *"Your man is hurt. He can have one of my potions."* | Rewritten 0.99.53, see BC2: one potion is taken, Peire's bark changes to *"The arm holds. My thanks."*, no XP; the reply gone afterwards |
| RN22 | RN20 before beating Aka Manah | - | The "road south is open" reply is absent |
| RN23 | RN20 after the charm breaks | *"The road south is open."* | 400 gold, the Tome of Geomancy, 600 XP; Bernat, Guilhem and Peire and the camp props are gone; the cold-camp hover plays where they were |
| RN24 | Fresh Abandoned Cave, the camp | Walk to the bodies north-west of the fire; ask Bernat *"There are bodies in here."* | The hover once; his answer on every greeting; the fire is lit and his opening line matches it |
| RN25 | Ogre Conjurer Cave, fresh | *"What do you want with me?"* -> *"So, I have you to thank for all the Ogres in this cave?"* | `30` then `50 Ogre Spells`; *"Who is your master?"* reaches `170 Master`, not the Nueva Barcelona node |
| RN26 | As a tainted character | *"You have felt what I carry..."* -> *"Then let me walk out..."* | `80`, then `70`; he does not attack, you can leave the cave; a second visit opens `130`; the ogres are still hostile and Bernat is still stuck |
| RN27 | Speech 40+ | *"Your master has made terms with the Titans of Toulouse."* | `90`; *"Fair enough, and farewell"* makes him leave as the Speech route does -- XP, and the ogres stand down |
| RN28 | Speech under 40 | The same reply | `120`, and he attacks |
| RN29 | Flee the fight and come back without either outcome | - | The first greeting again, not *"Was my warning not sufficient?"* |

---

## Gate 3 - negative testing

The most important gate, and the easiest to skip.

| # | Check | Pass |
|---|---|---|
| N1 | Character B completes every scene above | Every vanilla solution still reachable |
| N2 | No new reply appears for a character who fails its gate | Confirmed per row in Gate 2 |
| N3 | No scene became *unsolvable* for a low-stat build | Confirmed |
| N4 | Nothing outside the goblin thread changed | Spot-check Barcelona quest givers, the Templar/Inquisition initiations |
| N5 | **The anti-goblin path still works through an edited file.** `GoblinKhan.DialogTree` carries Torquemada's `Slay the Goblin Khan` and Fixt edits it | Take the contract, kill the Khan, collect from Torquemada -- unchanged from vanilla |
| N6 | A **non-Horde** player hands the Khan the Everlasting | Quest completes and the shipped `Goblin Champion` perk is still granted. The rank guard fails silently; it must not swallow the perk |
| N7 | A **non-Horde** player brings Rakeb the woodcutter's eyes | Quest completes and the reward is paid as vanilla. No rank, no error |
| N8 | Kill Rakeb / the Khan **after** taking a rank from them | No script errors; the camp-hostility relay behaves normally |

---

## The buckler

0.91.0 builds an item out of art that had none. It is the first release in this run that changes what
a character can *do* rather than what they can see, so it carries more rows than the art fixes did.

**`BK3` is answered**: unarmed attacks crit in vanilla, so the buckler's +2 serves its own audience
as intended. Nothing in the files could have told us -- see the row for why.

| # | Where | Steps | Pass |
|---|---|---|---|
| BK1 | Any shield merchant: the Blacksmith, Alvaro at the Crossroads, Mauldo on the Plains, Pierre, Aidan, the Traveling Merchant | Look at the stock, revisiting if needed | A **Buckler** appears, at roughly one shield in four. If several merchants across a few visits never show one, the placement did not take |
| BK2 | Equip it | Read the character sheet | **+1 AC, +4 Unarmed, +2 Critical Chance.** No damage resistances at all -- that absence is deliberate, not a missing modifier |
| BK3 | ~~The row that decides it~~ **Answered, and not from the files.** Unarmed attacks crit; that is vanilla behaviour, confirmed by the maintainer from play | - | **Passed.** The buckler works as designed: an unarmed build gets damage from the +4 Unarmed and criticals from the +2, an armed build gets the crit alone. `Unarmed.InventoryItem` has no plugins at all, so this was never answerable from the resources -- which is a fact about the files, not about the game |
| BK4 | With it equipped, look at your character | Compare against a Small Shield | A **small round buckler**, visibly not the small shield's kite. Its mesh is 30% smaller than the small shield's. If it looks like a kite shield the `Buckler` mesh name did not resolve; if your arm is **empty**, it resolved to nothing, which is what a missing composite registry name does |
| BK5 | A magic buckler, **Better** grade | Equip it, and look at the inventory icon too | A **steel** buckler, in both places -- `BucklerBetter`, authored for this release because the game shipped two skins for three grades. If it shows the copper base in either place, the new art did not reach the build |
| BK5b | A magic buckler, **Special** grade | Equip it | The **gilded** buckler (`BucklerSpecial`). All three tiers should now read as a material ladder: copper, steel, gold |
| BK6 | Drop one on the ground | Look at it | It uses the **small shield's** ground sprite. Known and deliberate: no buckler ground art exists. Listed so it is not reported as a defect |
| BK7 | **The regression that matters.** Open chests and take shield drops away from merchants | Watch what shields appear | Only **Small, Medium and Large**. The buckler is merchant-only by design, so a buckler out of a chest means the `All Shields` can was modified and every drop site in the game is affected |
| BK8 | **Judgement, not pass/fail.** Play an unarmed character with and without it | Compare how fists feel | It should be a clear upgrade over an empty hand and still not tempt an armed build. If an armed character wants one, +2 crit is too much and should come down |

## The bracers

0.92.0 points one addition at art drawn for it. Same failure mode as 0.90.0's rows: **a wrong art
path renders blank, not wrong.**

| # | Where | Steps | Pass |
|---|---|---|---|
| BD1 | Obtain **Bracers of Defense** -- magic bracers from a drop, a chest or a merchant | Look at them in the inventory | Their **own** icon, not the plain bracer picture every other pair wears. A blank square means the path did not resolve |
| BD2 | Hold them beside any **other** magic bracers -- of Archery, of Fire Resistance | Compare | Only the Defense pair changed. The others still wear the plain bracer icon, correctly: no art was ever drawn for them |
| BD3 | **The regression.** Equip them | - | Unchanged. This release touches one `Inventory Window` field and nothing else -- no stat, no pool, no drop |

## The art that was already there

0.90.0 points five items at art the game shipped and never used. Every row is "look at it", because
the failure mode is specific and worth knowing: **a wrong art path renders blank, not wrong.** An
item showing an empty square has a path that does not resolve; an item showing the *old* art means
the edit did not reach the build.

Nothing here changes a stat, a script or a drop. The edits touch only `Basic`/`Better`/`Special` icon
fields and `On the ground`.

| # | Where | Steps | Pass |
|---|---|---|---|
| OA1 | **Nightshade Root**, from the hangover-cure chain | Hold it beside **Darkwood** in the inventory | They are **different icons**. Before this release both wore Darkwood's. If Nightshade Root is blank, `Quest Items/Rare Herb` did not resolve |
| OA2 | **Amulet of Dour Tidings** | Look at it in the inventory | Its own icon, not the green opal it shared with eight other amulets. A blank square means the `Images for RED file/` path did not resolve |
| OA3 | **Gauntlets of La Mancha** | Compare against an ordinary pair of Gauntlets | ~~A different, spiked icon.~~ **Replaced in 0.92.0 with art painted for it**: the same leather, gilded accents, and a small windmill on the back of each hand. If they look like the Gauntlets of Hellfire without the fire, the 0.90.0 icon is still in the build and the revert did not reach it; if they look like the plain pair, the painted icon did not |
| OA4 | A **Wielder Rod of Bone**, either version | **Drop it on the ground** | Its own sprite, not the generic wand. The inventory icon was already correct before this release, so the inventory tells you nothing here -- it has to be dropped |
| OA5 | A **Wielder Rod of Spirits**, either version | **Drop it on the ground** | Same, and distinct from the Rod of Bone's. Compare against `Scepter of the INQ Chambers`, which already had its own sprite |
| OA6 | **The regression.** Any of the five | Use it as you would have before | Unchanged. These edits touch art fields only -- no stat, script, drop or requirement moved. If a rod stopped casting or the amulet stopped granting its bonus, something went wrong that this release had no business touching |

## 0.93.0 - the Templar shields

Three shields, two repairs, five acts. The upgrades consume the previous shield, so the rows are
ordered: a failure early makes the later ones unreachable rather than failing on their own merits.

**Take a FRESH item from the playtest kit for every mesh row.** An item's model override is baked
into the save per instance, so a shield already sitting in a save keeps the mesh it was created
with. A tester reporting "unchanged" may simply be holding the old one.

| # | Where | Steps | Pass |
|---|---|---|---|
| TS1 | Playtest kit, *The Templar shields* | Take the **Spirit Templar Shield**, equip it | Something appears on your character. Before this release it rendered **nothing**. It should be the wooden crusader-cross shield, matching its own inventory icon -- *not* the gold Lion Shield, which was the first fix and was wrong |
| TS2 | Same | Take the **Helm of the Templars**, equip it | Same: it renders at all. It wears `Helmet1`, which is the icon it already had |
| TS3 | Same | Equip the helm **and** either Templar shield, and watch AC | **+4 AC** over wearing one of them. This is `Number of Templar Items == 2` in the AC attribute's own Expression. If AC does not move, the set counter is not seeing both |
| TS4 | Same | Take the **Holy Shield** and the **Lion Shield**, hold them up together | Same silhouette, steel instead of gold, red ringed cross, and the lion faintly visible beneath it. If the lion is invisible the ghost is too weak; if it competes with the cross it is too strong |
| TS5 | Same | Take the **Aegis**, compare against the Holy Shield | Gold cross where the Holy Shield's is red-outlined, brighter steel, and **two gold lions flanking the stem**. Check the inventory icon and the on-body model agree -- both carry lions |
| TS6 | **Act 4, `9 Burial Chamber`.** Carry the Lion Shield in | Free the knights: *"I wish to undo the curse laid upon Jehanne's soul..."* | The Lion Shield is **taken** and the Holy Shield given, with a combat-log line. The quest completes and its XP still arrives |
| TS7 | Same, **without** the Lion Shield | Make the same wish | Quest completes, XP arrives, **no shield**. The grant is gated on carrying it and must not fire empty-handed |
| TS8 | Same | Reach the wish via the clever route -- *"I've heard stories of your kind"* or *&lt;Read the wish itself.&gt;* -- then spend the true wish on the knights | Identical outcome to TS6. Both routes land on the same node |
| TS9 | Same | Wish **selfishly** instead: stronger, richer, smarter, or tell him to get lost | No shield, and no quest completion. Only the selfless wish frees them |
| TS10 | **Act 7, `02 Temple Initiate`.** Meet **Sir Roger Templeton** carrying the Holy Shield, as a Templar | Take the reply that shows him the shield | He speaks the relic line, and *"Then let it be seen raised."* takes the Holy Shield and gives the **Aegis**. He should then recruit normally, exactly as the ordinary Templar greeting does |
| TS11 | Same, **without** the Holy Shield, or as a non-Templar | Talk to him | The shield reply is **absent** and the conversation is unchanged in every other respect. Nothing fires |
| TS11b | **The cutscene check.** Finish that conversation through the relic branch | - | The scene ends and you regain control. The greeting runs inside a non-interactive sequence, and 0.9.0 soft-locked one for two years with a reply that did not exit properly. **If control is not returned, this release is broken and nothing else matters** |
| TS11c | Refuse Sir Roger at the greeting, then talk to him again | Take the shield reply on the **return** dialogue | Same result. The branch is on all four greeting nodes, so one refusal must not lose the shield |
| TS11d | Complete *Search for the Five Ways Crystals* as any faction | - | Your promotion fires exactly as in vanilla. **No shield appears there any more** -- that grant was removed, and the two maps it lived in are back to their previous state |
| TS12 | **Judgement, not pass/fail.** Equip the Aegis and let something hit you in melee | Watch its health | It should take a visible share back -- 15% -- without the fight becoming trivial. **This number is calibrated against `Dragon Scales` (10%, permanent) and `Backlash` (20-35%, temporary) and has never been measured in play.** If attackers melt, it is too high; if nothing is observable, the attribute may not be read for permanent item modifiers at all |
| TS13 | **The regression.** Play a non-Templar through the Crypt | Finish the act normally | Nothing about the Doomed Knights questline changed: same dialogue, same quest states, same XP. The only addition is one conditional action that does nothing without the Lion Shield |

## 0.95.0 - the hammer of heretics

**All of this needs a save that has never entered the Inquisition Chambers**, because the map's entity
list is frozen on first visit. The speech itself is a dialogue edit and works on any save, which is what
`HH1` proves. On an older save nothing else changes, so a fight that never comes is not a failure there.

| # | Where | Steps | Pass |
|---|---|---|---|
| HH1 | His chambers, **before** Montserrat. Admit to the taint and reply *"You are the one who will burn"* | Listen | The full 14 seconds, **voiced**, then jail. **You must not see "Perhaps some time in a cell"** |
| HH2 | Same | Hit him instead of talking | As before: the cell line, then jail. This is the regression on vanilla's behaviour |
| HH3 | Same | Cast a spell near him as a magic user | *"Magic use has been detected!"* and jail, unchanged |
| HH4 | **Before** Montserrat | Look at his replies | *"I have come to end you"* is **absent** at every greeting |
| HH5 | **After** Montserrat, any faction | Talk to him at each greeting you can reach | The reply is present, with a fight icon |
| HH6 | Same | Take it | The speech, then a fight. **He attacks you**, two guards arrive, and *"Arrogant fool! Guards! Restrain this heretic!"* plays. You must **never** be jailed. This is the row that proves the release |
| HH7 | Same | Hit him instead | The same fight with no speech |
| HH8 | Same, as a mage | Damage him with a spell | It lands. In vanilla `Spell Immunity` would have blocked it |
| HH9 | Hurt the pit guards first, then start the fight | Let the guards reach you | Still no jail. The chase poly fires on enemies and the fight has to disarm it |
| HH10 | Leave mid-fight and return | - | **Reversed in 0.96.0.** He and his guards are still hostile, and so is everyone in `HH46`. There must be no duplicate guards |
| HH11 | **Kill him as an Inquisitor** | Check perks and journal | **Dark Inquisitor** and **Enemy of the Inquisition**. `Create a Rod` and `Slay the Goblin Khan` fail if open |
| HH12 | **Kill him as anyone else** | Check perks | **Breaker of the Hammer** and **Enemy of the Inquisition**, and not Dark Inquisitor |
| HH13 | Leave and come back | - | He stays dead, and the Old Man cutscene does not play over the empty room |
| HH14 | Finish the game, HH11's character | Watch the slides | `900 order inquisition dark`, and not the `killer` slide |
| HH15 | Finish the game, HH12's character with no faction | Watch the slides | `900 order inquisition broken`, and **not** the no-allegiance slide. Then a Templar killer: broken **and** their own order's slide |
| HH16 | **Judgement.** Fight him at the level you reach him | Is 260 HP / AC 225 right? Does he feel like the head of the Inquisition, or a tall guard? | The stats are a starting number, and he carries no unique reward. Say what it wants |
| HH17 | No cult dealings at all, finish the game | Watch the slides | **No** cult slide, and the series carries on. This is the regression: a missing branch here would hang the ending |
| HH18 | Kill all five without ever meeting Diego, finish the game | - | `900 order cult ended`. If it is absent, the fifth-death write did not run |
| HH19 | Finish Diego's quest, report to Torquemada, finish the game | - | `900 order cult told` |
| HH20 | Destroy them **and** kill Torquemada | - | `900 order cult ended dead`, after his own slide |
| HH21 | Kill Diego for them, finish the game | - | `900 order cult served`, with Diego's `sold` slide in its usual place |
| HH22 | The same, and kill Torquemada | - | `900 order cult inherited` |
| HH23 | Kill Diego for them, collect, then kill all five | - | `ended`, **not** `served`. There is no cult left to prosper |
| HH24 | Templar, knights freed, no Aegis, finish the game | - | `900 order templar relic`, straight after the Templar slide |
| HH25 | Templar, take the Aegis from Sir Roger, finish the game | - | `900 order templar aegis`. Check the handover scene still exits through `10 accept` and gives you control back |
| HH26 | Templar who passed through the Crypt or killed Jehanne, finish the game | - | **No** shield slide, and the series carries on |
| HH27 | Non-Templar who freed the knights, finish the game | - | **No** shield slide. Jehanne's `released` slide is theirs |
| HH28 | Knight of Saladin, Shard route, riddles, finish the game | - | `900 order saladin shard scholar`, straight after the Saladin slide. Then combat instead: `shard dervish` |
| HH29 | Scimitar route, riddles, finish the game | - | `900 order saladin scimitar scholar`. Then combat instead: `scimitar dervish`, the burning blade |
| HH30 | Scimitar route, hand Amir the Shard unasked, finish the game | - | The `unasked` version, with the closing line about the coin. Also check the scene itself still ends normally |
| HH31 | Not a Knight of Saladin, finish the game | - | **No** slide here, and the series carries on |
| HH32 | Finish `Hunt down Relican` for Cedric, finish the game | - | `900 order relican hunted`, after the Wielder slide. Then cure Brambles too: `hunted cured` |
| HH33 | Refuse the ring, finish the game | - | `900 order relican refused`. The scene itself must still end normally, and it needs a save that has not yet refused |
| HH34 | Cure Brambles, no Cedric, any faction | - | `900 order relican cured` |
| HH35 | Use the ring and complete Relican's service, with Quinn joined and Leonardo agreed | - | `900 order relican dark joined joined`, straight after `900 order wielder ring` |
| HH36 | The same, Quinn killed and Leonardo refused | - | `dark killed refused` |
| HH37 | Use the ring and take no rank from Relican. Then, separately, do none of this | - | **No** Relican slide in either case, and the series carries on |
| HH38 | Kill the Khan **without** Torquemada's quest, on a save that has not entered the Warrens | Finish the game | `900 order goblins khan`. This is the row that proves the flag is in the right slot |
| HH39 | Kill the Khan for Torquemada, on an older save | Finish the game | The same slide, through the quest state |
| HH40 | Earn `Goblin Slayer`, Khan alive, then return the poems | Finish the game | `900 order goblins count poems` |
| HH41 | Bring Rakeb the eyes and kill Esteban for the patrol | Finish the game | `900 order goblins eyes esteban`, as one slide |
| HH42 | Do none of this, in any faction | Finish the game | Neither slide, and the series carries on. Then read the Khan's greeting: *Plumdjum* |
| HH43 | Give Fawkes the plans, decline the Duke, finish the game | - | `900 order england`, unchanged |
| HH44 | Lure the Duke to the gunpowder, finish the game | - | `900 order england duke`, with the keg line |
| HH45 | Kill Fawkes for the Duke of Medina, finish the game | - | `900 order spain`, and the England slide does not fire |
| HH46 | Start the fight with Torquemada and run, new game | Walk through the Foyer, the Temple, Gate and Port Districts, and the Forest Exterior | Named Inquisitors and guards attack on sight. **You are never arrested.** This is the row that proves the release |
| HH47 | Same, then Montaillou | The inn and the church | The Inquisitor Agent and Fournier attack. The siege is unchanged later |
| HH48 | **The regression.** Never fight him | Play Barcelona normally | Nobody is hostile, jail still works, and every district's arrival still does what it did. The relay is on all 74 spawn points |
| HH49 | Ran from Torquemada, in the Foyer | - | Raphael is **absent**, not an invincible enemy |
| HH50 | Kill Torquemada, reach Raphael as an Inquisitor | Take the deal | No gold taken. A short fade, he is gone, and the guards are calm |
| HH51 | Same, as an outsider with gold | Hand over your purse | **Your gold is exactly 0.** Try an odd amount, this is the only proof of the ladder |
| HH52 | After either deal | Temple District, then Montaillou | Neutral everywhere |
| HH53 | Refuse him | - | *"To the hellfire with you, heathen!"* He fights, guards join, and you are not jailed |
| HH54 | Run from that fight and return | - | Still hostile, and no deal is offered |
| HH55 | Kill him | Check perks | **Sede Vacante**. He stays dead, and the Inquisition stays hostile |
| HH56 | Finish the game, HH50's character | Watch the slides | `900 order inquisition dark`: Raphael in the chair |
| HH57 | Finish the game, HH51's, then an outsider who never reached him | - | `donated`, then `broken` |
| HH58 | Finish the game, HH55's, member and outsider. Then one who served the cult | - | `dark sede` and `broken sede`. The cult slide is `inherited` only here, and `contested` when Raphael lives |
| HH59 | Finish the slavers, by force and by talk, and be knighted by Javier | - | The Templar theme starts under *"I am proud to bestow upon you the title of Knight"* on every route, and the game's music returns normally afterwards |

## 0.99.68 - the crypt, played

From the user's 0.99.67 playthrough. BC: `build_crypt_captains_068.py` and `build_crypt_bonecaller_068.py`. HQ and KT: `build_crypt_tide_kills_068.py`.
RG: `build_relic_guard_hostile.py`. Map rows need a save that has not entered the Doomed Plateau.

| # | Where | Steps | Pass |
|---|---|---|---|
| BC1 | Necromancer, the Plateau | Swear, then click the Bonecaller again | Node 28; no second oath offered. **PASSED** (bot, 2026-12-19, `beforefloor2`): one oath, then a click gives node 28 with one reply; Sworn 1, Master 1, tide -3 |
| BC2 | Not a Necromancer | Swear (the bargain), click again | Node 28 |
| BC3 | Master, a fresh Plateau, under the truce | Click the Revenant Sergeant, then the Bonewright | Each one's challenge opens (about a second after the dead's lines), under the captain's own name. **PASSED** for the challenge (bot, 2026-12-19): the Sergeant's 4 replies and the Bonewright's 3, each under its own name |
| BC3a | Same | Bind a captain | Its own bound line (408 / 428) on every click after |
| BC3b | Same | Duel a captain to 25% | The kneel choice; cancel it and a click reopens it |
| BC3c | Same | Bind one, destroy the other, kill Jehanne and every knight | The "one of each" ending |
| BC4 | Any | Talk to the Bonecaller, meet the herald, hear the dead | Each shows its own name, never "The Crypt Captains". Bonecaller, Herald of the Bonecaller, Revenant Sergeant and Bonewright **PASSED** (bot screenshots, 2026-12-19); the dead's barks not seen |
| BC5 | `afterlance`, or any save sworn twice | *"I have come back."*, then leave | Sworn 1, Master 1, the tide 3 higher, and the standing line prints. **PASSED** (bot, 2026-12-19): 2 / 2 / -6 became 1 / 1 / -3. That first talk still names "The Crypt Captains" (the old tree), as expected |
| BC6 | Same, after BC5 | Click each captain | The challenge opens; dealing with both and with Jehanne dead breaks the line. The Sergeant's challenge **PASSED** on `afterlance` (bot); the Bonewright's click hit Fernand, so not seen there; the line break not played |
| BC9 | After the line breaks | Click the Bonecaller | `29 the line broken` |
| BC7 | Sworn | Strike and kill the Bonecaller | Sworn is 0 in the save |
| BC8 | **Regression.** Never sworn, under the truce | Click a captain | The dead's lines, as before |
| HQ1 | With companions fighting the dead | Cross the ring round the door | The herald comes within about 8 seconds. The herald came on the bot's walk west (2026-12-19); whether the companions were fighting is not known |
| HQ2 | Same | Keep hitting the dead yourself | The herald waits until 8 seconds in the oval; a companion's blows alone do not hold it |
| HQ3 | Sworn, or holding the writ | Stand 10 seconds in a herald oval | No herald |
| KT1 | Sworn | Wipe out one knight group | The tide moves 1 toward the dead, once, with the standing line |
| KT2 | Sworn | Kill Jehanne | The tide moves 2; `Fixt Jehanne Fallen` is 1 in the save |
| KT3 | Never sworn, or an oathbreaker | Wipe out a group, kill Jehanne | The tide does not move; `Fixt Jehanne Fallen` is still 1 |
| KT4 | Sworn (tide -3) | Kill more knights | The tide keeps falling below -3 (floor -10) and the line keeps printing |
| KT5 | The line slips (a corridor opened) | Then shut the other two and walk back on | Only the slip's own step; TI7's recovery still reaches +1 |
| KT6 | **Regression** | Rerun QF5, QF6 and TI7 | As before |
| RG1 | Sworn, the Burial Chamber | Walk in from the Ante Chamber | Only *"Out of my way, or I'll kill you twice."*. **PASSED** (bot, 2026-12-19, sworn): one reply, and the fight began |
| RG2 | Same | Click a guard again | Only the fight reply |
| RG3 | Never sworn, Jehanne killed | Enter the Burial Chamber | Only the fight reply |
| RG4 | The line broken | Enter | Only the fight reply |
| RG5 | Oathbreaker, Jehanne alive | Enter | All three replies; *"I mean no harm"* reaches the join offer |
| RG6 | **Regression.** Never sworn, Jehanne alive | Enter, *"I will leave. Goodbye."* | The talk ends peacefully, as in vanilla. **PASSED** for the replies (bot, 2026-12-19, truce accepted, never sworn): all three offered |
| RG7 | `afterlance` (sworn twice) | Enter | Only the fight reply |

## 0.99.67 - the crypt's bot QA fixes

`tools/build_crypt_qa66_fixes.py` (QF). Five defects from the 0.99.66 overnight bot pass. Needs a save that has not
entered the Doomed Plateau.

| # | Where | Steps | Pass |
|---|---|---|---|
| QF1 | `beforefloor2`, the Plateau | Swear, strike the Bonecaller, kill it, watch for 10 seconds | The dead fight each other as well as you and the knights: the combat log shows one of the dead hitting another. Fixes OB3 |
| QF2 | Same | Read the tide before and after the kill | One step only (-3 to -2), and *"The knights' line is giving ground."* once. Fixes OB2 |
| QF3 | Same, the instrument route | Kill Jehanne and every knight | *"The line breaks... The Deadcaller owes you nothing."*, 7,000 XP, no door line, and `Fixt Crypt Line Broken` is 4 in the save |
| QF4 | Same, the master route | Both captains dealt with, then kill Jehanne and every knight | One payout of 9,000 XP with the master's line; no *"The door is open..."* |
| QF5 | Sworn, the tide pushed back to +1 | Walk onto the Plateau | No *"Knights come up from the rear of the keep..."* and no reserve knights. Fixes TI10 |
| QF6 | **Regression.** Never sworn, the tide at +1 | Walk onto the Plateau | The hold line and the reserve knights, as before (TI9) |

### The Slave Pits captives, penned, and the buyer

`tools/build_slave_pits_buyer.py` (PY). **New game only**: every save holds the Slave Pits from the first minute.
Leave the pits, come back through `From Slave Pit Exterior`.

| # | Where | Steps | Pass |
|---|---|---|---|
| PY1 | The yard, by the slave wagon | Look | Five captives in a row between the wagon's cage and the fence north-east of it, none hidden by the cage or stuck in the fence. The buyer and his man stand at the pen's open end. **PASSED** on a new game (bot, 2026-12-17) |
| PY2 | Same | Click each captive | Each one's conversation opens. If one cannot be reached, note which spot |
| PY3 | Same | Click the buyer first | *"I know that face. The one the spirit came out of..."*, then *"Bring me something worth the walk..."*. Clicking again gives only the second line |
| PY4 | New game, sell before speaking to him | *"<Call the buyer over.>"* on a captive | His recognition line, *"<Go on.>"*, then his price; *"<Take the gold.>"* pays once, and the captive's last line ends *"The buyer's man takes the chain and leads him away."* **PASSED** in play (bot, 2026-12-17): the gold went 0 to 200, paid once |
| PY5 | After PY4 | Watch | About a second after the line closes the captive fades out and is gone; the buyer's man stays at his post. **PASSED** (bot, 2026-12-17): visible at 1.7 s, gone at 2.9 s, the man did not move |
| PY6 | Straight after PY5 | Sell another | The sale goes through at once: there is no wait between sales |
| PY7 | Barter 30 or more | Sell, choose *"<Haggle.>"* | His concession, then 950 / 250 / 95 instead of 750 / 200 / 75. Below Barter 30 the reply is not offered |
| PY8 | Same | Free the far goblin (the one deepest in the pen) | He fades out where he stands, like the others |
| PY9 | **The double payout.** Free a captive, then click them as they fade | - | No conversation opens, and no second payout |
| PY10 | Same | *"<Not today.>"* at his price | Nothing changes: no gold, no karma, the captive stays |
| PY11 | Kill a Sylvant, then a goblin, by the reply | - | *"<Kill him quickly, before the priests can have him.>"*; karma -25 and -10. Don Alfonso's kill is still -100 and his slide reads killed |
| PY12 | A character the Inquisition hunts | Come back to the pits | **The buyer is there**: gold is gold to him |

## 0.99.66 - the oathbreaker

`tools/build_crypt_oathbreaker.py` (OB). Swear to the Bonecaller, then strike it and kill it: the oath comes off, the
master and instrument roles close, the tide gets +1 back, and its dead go berserk. The garrison takes you back, but not as
a brother. Needs a save that has not entered the Doomed Plateau.

| # | Where | Steps | Pass |
|---|---|---|---|
| OB1 | `beforefloor2`, the Plateau | Swear (either route), then strike the Bonecaller | *"The truce is over. The dead turn towards you."*, as before |
| OB2 | Same | Kill it | *"The Deadcaller falls, and the oath falls with it..."*, then *"The knights' line stands..."* one step higher than before, and the journal's *Doomed Line* matches |
| OB3 | Same, just after OB2 | Watch the dead | They attack you and the knights. **The open question:** do they also fight each other? Note which. Dead that spawn later attack you and the knights only |
| OB4 | Same, bound captains first (the master route) | Kill the Bonecaller | The bound captains turn on you too |
| OB5 | After OB2 | Kill Jehanne and every knight | **No** *"The line breaks..."* line, no 4,000 or 2,000 XP |
| OB6 | After OB2 | Finish the game | **No** crypt slide |
| OB7 | After OB2 | Take the Lance in the Burial Chamber | No herald, no debt (as before, the Bonecaller is dead) |
| OB8 | After OB2 | Walk into the Ante or Burial Chamber | The dead there fight you: the oath is gone |
| OB9 | After OB2, at Retreat of Souls | Talk to a garrison knight | The join replies show again. Picking one gives *"You knelt to that thing, and then you cut it down..."*, and the journal advances as joining always did |
| OB10 | Same, a Templar | Look for *"I bring the order's word..."* | **Not offered.** They do not trust you with it |
| OB11 | **Regression.** Sworn, the knights kill the Bonecaller without you striking it | Watch | No oath-broken line. You stay sworn |
| OB12 | **Regression.** Never sworn | Kill the Bonecaller | As before: its ground is claimed, +1 tide, no oath-broken line |
| OB13 | **Regression.** A normal character at Retreat of Souls | Talk to a garrison knight | Node 40, *"Excellent. We can use more swords."*, as before |

## 0.99.65 - the tide, shown

`tools/build_crypt_tide.py` (TI). Every change to the crypt's war tide now says where the line stands, in the combat text
and in a new journal entry, *The Doomed Line*, under the crypt's quest. On the Plateau, a line that slipped and then
climbed back to +1 **recovers**, once: the dead behind it fall, relief knights come up, and a line prints.

The map rows need a save that has not entered the map in question (`beforefloor2` has not entered the Misc Crypts or the
Plateau only if it was made before them; check first). The dialogue rows reach any save.

| # | Where | Steps | Pass |
|---|---|---|---|
| TI1 | Misc Crypt 1 | Bar the rear door | The door's own line, then *"The knights' line stands forward of where it was."* (or where it was, if something else had pulled it down). The journal gains **The Doomed Line** under the crypt's quest |
| TI2 | Misc Crypt 3 or 4 | Open the protecting walls, or the three crypts | The room's line, then the standing for the new tide. The journal entry changes to match |
| TI3 | Any save | Ask the Garrison Camp commander *"How does the line stand today?"* | His answer agrees with the journal: forward, where it was, or giving ground |
| TI4 | The Plateau | Swear to the Bonecaller | *"The knights' line is giving ground."* after the oath, and the journal says so |
| TI5 | The Plateau, a Templar | Give the order's word at the door | The line holds, then the forward standing |
| TI6 | The Plateau, a captain cleared | Clear a captain's ground for the knights | *"...This ground is held."*, then the standing |
| TI7 | **The recovery.** A save that has not entered the Plateau | Open a corridor or two so the line slips, then shut the other two (bar and bolt) and walk back onto the Plateau | The slip first, as before. On returning at +1: *"Knights come back down the galleries behind the line..."*, the dead that came up behind it fall, three knight groups appear behind the line, and no *"Knights come up from the rear of the keep"* line alongside |
| TI8 | Same, after TI7 | Walk off the Plateau and back on | Nothing more: the recovery and the hold each fire once |
| TI9 | **Regression.** A save that has not entered the Plateau | Shut both corridors first, then walk onto the Plateau | The hold, as before, and no recovery line |
| TI10 | Sworn, then pushed back up to +1 (destroy both captains) | Walk back onto the Plateau | **No** recovery: the dead behind the line are the Bonecaller's, on your side |
| TI11 | Free the knights through the Efreeti | Open the journal | **The Doomed Line** is finished, and any later lever leaves it finished (no new standing line) |
| TI12 | Break the line (0.99.64, master or instrument) | Open the journal | **The Doomed Line** is finished |
| TI13 | A save that never touched the tide | Free the knights | No *Doomed Line* entry appears at all |

## 0.99.64 - the horde's master, and its instrument

`tools/build_crypt_master.py` (HO). A Necromancer who swears through *"I raise the dead too..."* masters the horde: the Revenant Sergeant and the Bonewright must each be talked down or beaten to their knees, then bound or destroyed. Anyone else who swears is the Bonecaller's instrument. Either way the line breaks when Jehanne and every knight on the Plateau are dead: 4,000 XP for the master (once both captains are dealt with), 2,000 for the instrument, and an end slide after the Templar ones. Map changes: a save that has not entered the Doomed Plateau, such as `beforefloor2`. The kit's *hard to kill* helps with HO10 and HO13.

Nothing here has been run yet. The bot can reach the Bonecaller but not the Sergeant, the Bonewright or Jehanne, so most rows are yours.

| # | Where | Steps | Pass |
|---|---|---|---|
| HO1 | `beforefloor2`, a Necromancer Wielder | Take the herald's truce, then *"I raise the dead too..."* and *"Then follow me."* | The Bonecaller's line names the Sergeant in the north and the Bonewright past the pillars, and the combat text says both must answer to you |
| HO2 | Same, after HO1 | Click the Revenant Sergeant | Its challenge opens, not one of the dead's lines. Charisma 9 or Speech 100 replies show only if you have them |
| HO3 | Same | Talk it down (if you can), then *"Hold your section..."* | It goes back to fighting the knights; clicking it again gives *"The section holds. Point, and we go."* |
| HO4 | Same, on a save from before HO3 | *"Then I will put you on your knees."* and fight it | Only the Sergeant turns on you: no *"You struck one of the dead..."*, and the dead around you stay on your side. It starts at full health |
| HO5 | Same, during HO4 | Bring it down to about a quarter of its health | It stops, your companions stop, and the kneel conversation opens on its own The Sergeant's kneel **PASSED** (bot, 2026-12-30, cyplay): it opened on its own; the Bonewright's not reached |
| HO6 | Same, at HO5 | If you find a way to leave the conversation without choosing, take it, then click the Sergeant | The kneel choice opens again |
| HO7 | Same, at HO5 | *"No. You end here."* | It stands and fights; killing it pays its XP like any kill |
| HO8 | Same | Click the Bonewright; with Tribal 80, *"Reach into the ground..."*; without it, fight it to its knees | The same as HO2 to HO5. Destroying it drops its risen, as before |
| HO9 | Same, both captains dealt with | Watch the combat text | *"Both captains answer to you now..."* prints once |
| HO10 | Same, after HO9 | Kill Jehanne (her *"Then we draw."*) and every knight left on the Plateau | *"The line breaks..."* prints, with the bound, mixed or by-force wording to match what you did, and 9,000 XP since 0.99.67 (QF4: the door's 5,000 folded in) |
| HO11 | Same as HO10, with a captain still undealt with | Kill Jehanne and every knight, then deal with the last captain | The line breaks when the captain is done, not before |
| HO12 | `beforefloor2`, not a Necromancer | Swear through the offer (*"Keep your orders..."* or the bargain), then click the Sergeant | *"You are the Deadcaller's, not ours..."* in a balloon, and no challenge |
| HO13 | Same as HO12 | Kill Jehanne and every knight | *"The line breaks... The Deadcaller owes you nothing."* and 2,000 XP. Taking the Lance still brings the herald for the debt |
| HO14 | Finish the game after HO10 or HO13 | Watch the end slides | One crypt slide after the Templar slides, with the Bonecaller standing on the stage: master, by force or instrument, matching your route |
| HO15 | **Regression.** `beforefloor2`, the herald's truce taken but not sworn | Click a captain | One of the dead's ordinary lines, as before |
| HO16 | **Regression.** Sworn as the master, not dueling | Strike one of the ordinary dead | The truce breaks as before |

## 0.99.63 - the companions keep the truce

`tools/build_truce_companions.py` (TN). The truce took the Enemy category off the dead, but a companion already fighting one kept it as their target, and their next hit after the 10 second grace broke the truce with your own *"You struck one of the dead..."* line. The truce's start now blanks every companion's target filter, which drops the kept target, and gives it back 2 seconds later unless they were told *Only fight back*. A map change: a save that has not entered the Doomed Plateau, such as `beforefloor2`.

Already run by the play bot (2026-12-12): the probe save `tprobe4` shows both companions with no target from 2 seconds after *"I will hear him."*, and the truce still holding 4 minutes later (before the fix, `tprobe` kept both on the same dead and the truce broke 20 to 40 seconds in). TN1 to TN3 are for you, because the bot cannot walk to the Bonewright or Jehanne's pillars.

| # | Where | Steps | Pass |
|---|---|---|---|
| TN1 | `beforefloor2` with Fang and Fernand, the dead fighting around you when the herald comes | *"I will hear him."*, then stand still for two minutes | Both companions stop fighting within a few seconds and the truce holds: no *"You struck one of the dead..."* |
| TN2 | Same | Walk to Jehanne's pillars, where the knights fight the dead, and to the Bonewright (TA4, TA5) | The truce still holds when you get there and your companions do not join the knights' fight |
| TN3 | **Regression.** Same, after TN1 | Strike one of the dead yourself | The truce breaks as before, and your companions fight the dead again |
| TN4 | **Regression.** Set Fang to *Only fight back* before the herald, then accept | Let something hit Fang after the truce breaks | Fang still holds fire until struck, then answers: the fix never touches the stance |
| TN5 | **Watch.** Sworn to the Bonecaller with Jehanne beside you | Swear | She leaves the party as before (the oath). Her target is cleared too if she was still your companion when the truce began, so note whether she goes back to fighting the dead afterwards |

## 0.99.62 - the dead's auras keep the truce

`tools/build_crypt_playtest_fixes.py` (TA). The Bonewright's fire and the succubi's acid were touch auras that burned the player whatever the truce said; each now checks the truce, the oath and the quiet hill first. These are can edits, so they reach only creatures spawned after install: a save that has not entered the Doomed Plateau, such as `beforefloor2`.

Already run by the play bot (2026-12-11), so no need to repeat: CK12 (`ck12dhit`), CK15 (`ck15bgone`) and CK24b (`ck24bhit`) pass. Still for you: CK8's click on an entrance knight, and the rows below. TA4 and TA5 are watch rows: the bot saw the truce break there and could not tell whether a player walking in would see the same.

| # | Where | Steps | Pass |
|---|---|---|---|
| TA1 | `beforefloor2`, the herald's truce accepted | Walk the middle corridor past Jehanne to the Bonewright and stand beside it for 20 seconds | No fire damage in the log and it does not fight you. Hover: *Bonewright* |
| TA2 | Same | Stand beside an *Arctic Succubus* or an *Ethereal Succubus* | No acid damage |
| TA3 | **Regression.** Same, then strike one of the dead to break the truce | Stand beside the Bonewright again | It burns, as before the truce |
| TA4 | **Watch.** Same as TA1 | Walk up to Jehanne's pillars, where the knights fight the dead, and stay in the fight a while | The truce holds and the dead there do not turn on you. The bot, teleported in, was hit by Zombies under the truce, and then the truce broke with no strike of its own, most likely a companion hitting back. If it happens, note who hit first and whether *"You struck one of the dead..."* printed |
| TA5 | **Watch.** Same as TA1, companions in the party | Arrive at the Bonewright | The truce still holds when you get there. The bot, teleported into the Bonewright's pack, found the truce broken on arrival |

## 0.99.61 - the undead side, played

`tools/build_crypt_playtest_fixes.py` (CK), from the 0.99.60 playtest on the undead side. The door knight, the knights' turn and the herald are map changes: a save that has not entered the Doomed Plateau, such as `beforefloor2`. The side crypts' oath reaches a Misc Crypt not yet entered. The Ganglers are a can edit: Ganglers spawned after install. The captains' corridors are a map change, and their new bodies (`tools/build_captain_models.py`, painted by `tools/paint_captain_skins.py`) reach a captain spawned after install. The door knight's lines are a tree change and reach every save. The herald's quiet moment (`tools/build_herald_quiet.py`) is a map change; the Bonecaller's and the herald's new lines (`tools/build_bonecaller_voice.py`) are a tree change and reach every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| CK1 | `beforefloor2`, sworn to the Bonecaller | Walk back to the arrival door, in through the west opening | Controls lock, the door knight walks out into your path and says *"Stop there. They have stopped pretending with you..."*; nothing else moves while he does Bot, 2026-12-19 (0.99.68), from the west: the challenge fired on entering ring 13 at 6257,4043, but the door knight stopped at his marker on the oval's inner edge, 546 away and off screen. Bot, 2026-12-20, with `build_door_camera_068.py`: the view goes to the knight's ground (fog cleared) and he is in frame, 562 from the player; afterwards the view stays there until scrolled. With `build_door_pan_back_068.py`: the view is back on the player 3 seconds after the conversation closes |
| CK2 | Same | *"I will go."* | *"Then go, and do not come back. If I see you at this line again, I will not ask."* The scene ends and you can move **PASSED** (bot, 2026-12-30, cyplay): the door stopped a sworn player; after *"I will go."* no alarm, and the dead let the player pass |
| CK3 | After CK2 | Walk back in | *"I told you not to come back. To arms!"* over him, and the door's knights and Jehanne take up arms |
| CK4 | Same as CK1 | *"Then I draw."* | *"To arms! The Deadcaller's servant is at the line!"*; the alarm goes up the line |
| CK5 | `beforefloor2`, the herald's truce accepted, not sworn | Walk back to the door | He walks out to meet you and opens *"Stand there. I watched you come up through that gallery..."* (the truce's challenge, no longer only on a click) |
| CK6 | Same as CK1 or CK5 | Leave his conversation with **Escape** | The scene ends and your controls return |
| CK7 | **Negative.** `beforefloor2`, never met the herald | Walk out of the door area and back | Nothing stops you; the knights greet you as before |
| CK8 | The Plateau, Jehanne | Choose combat in her conversation | Every knight on the Plateau turns on you, the entrance knights included; click one: you attack it, it does not talk |
| CK9 | Same | Attack and kill her without speaking to her | The knights turn on you as in CK8, the entrance knights included |
| CK10 | **Negative.** Jehanne in your party | Let the undead kill her | The knights do not turn on you |
| CK11 | Sworn, a Misc Crypt not yet entered (1, 2 or 4) | Go in | *"The dead here know whose word you carry. They let you pass."* They do not attack; click one and it answers |
| CK12 | After CK11 | Strike one of them | *"You struck one of the dead, and the dead here turn on you."* and they do |
| CK13 | `beforefloor2`, any way off the door | When the herald's offer opens, wait a full minute before answering | The herald stays where it stopped until you answer; it does not walk off mid-offer |
| CK14 | Under the truce or the oath | Walk up to a Disemboweled Gangler, one spawned after install | It does not burst on you |
| CK15 | After CK14 | Strike one of the dead, breaking the truce, then walk up to a Gangler | It bursts as before |
| CK16 | **Regression.** No truce, or outside the crypt | Walk up to a Gangler | It bursts, as it always did |
| CK17 | `beforefloor2`, the Plateau's north corridor | Walk the north arc | The Revenant Sergeant holds its middle: dark iron where the Revenants wear red, gold where they glow teal, a size larger. Hover: *Revenant Sergeant* |
| CK18 | Same, the middle corridor past Jehanne | Go past her pillars | The Bonewright stands just beyond: pale bone, purple eyes, larger than the large ghouls. Fight it: its risen come up round it, and its death drops them |
| CK19 | Same, the south corridor | Look for the Bonecaller | Unmoved, behind its dead a short walk from the door, as the herald says |
| NM1 | 0.99.69. A Necromancer Wielder, not sworn, under the truce | Talk to the Deadcaller | *"I raise the dead too. You will follow me."* carries a bone skull icon. Bot, 2026-12-20: shown |
| NM2 | After NM1 | Choose it | *"Many raise the dead. Few keep them. What do yours cost you?"*, with skull icons on the first two answers; the second needs Tribal 80. Bot: shown, three answers |
| NM3 | After NM2 | Each answer in turn (reload between) | The honest answer and the proof each have a line of their own and then the old mastery; *"Enough. Follow me."* goes straight to it. Bot: price and proof passed; Sworn 1, Master 1, tide -3 after |
| NM4 | **Negative.** Not a Necromancer, or below Tribal 80 | Same | No Necromancer reply at all; below Tribal 80, two answers, no proof |
| NM5 | A Necromancer at the trapped spirit, Joan, the Montaillou inquisitor, Rhea and Nostradamus | Reach each Necromancer reply | The skull icon, not Speech or Attribute; the reply works as before |
| NM6 | 0.99.69+. A Necromancer master, just sworn (tide -3), Charisma 9 or Speech 100 | Click the Revenant Sergeant | No Charisma or Speech reply; *"Hear me out."* -> *"Not while that line holds..."*, with the duel and *"I will be back."* |
| NM6a | **Negative.** 0.99.70+. As NM6, but Charisma below 9 and Speech below 100 | Click the Revenant Sergeant, at any tide | No *"Hear me out."*: only the duel and *"Not yet."*. Bot, 2026-12-21: Speech lowered, Charisma 10 showed it (3 replies); Charisma 6 too, only the duel and *"Not yet."* |
| NM7 | After NM6, the tide at -5 or lower (a knight group wiped, Jehanne's fall, or the Bonewright bound, twice over) | Click it again | The Charisma (Attribute icon) or Speech (Speech icon) reply is back and *"Hear me out."* is gone; it yields as before |
| NM8 | A Necromancer master with Tribal 80 | Click the Bonewright, take the skull reply | *"...half of what you carry, and none comes back for a while."* with *"Take it."*, the duel and *"Not yet."*. Nothing is taken yet |
| NM9 | After NM8, mana not full and not empty | *"Take it."*, then *"Raise them for me."* | *"Then I am yours..."* and the choice; no mana is taken on *"Take it."*. On the bind: the print *"The Bonewright raises with your mana..."*; current mana halved; mana does not regenerate for ten minutes, then does again (the save lists `The Bonewright's share` until then). Mana Capacity unchanged. Duelled and knelt instead (0.99.70+): *"Raise them for me."* costs nothing. Bot, 2026-12-21, talked down: mana 378.6 before, 196.0 after, still 196.0 a minute later; print shown; Mana Capacity unchanged; tide -4. Duel road not bot-run |
| NM10 | **Negative.** After NM8 | *"Not yet."*, then click it again | No mana is taken; the challenge opens again |
| NH1 | A Necromancer under the truce, both captains alive | Swear through *"I raise the dead too..."* by each of its three answers (reload between) | One *"...follow me."* reply each time, never two. The Deadcaller: *"...Two of my captains will not take you on my word: the Sergeant holds the north, the Bonewright the ground past her pillars. Make them answer to you. Then break the knights' line. They hold a door, and behind it is a spear that is mine."*; the combat text names both captains |
| NH2 | Same, but kill the Bonewright first | Swear | *"...The Bonewright is down. The Sergeant holds the north..."* and the print *"The horde is yours. The Sergeant in the north must answer to you..."*. Then bind or beat the Sergeant: *"Both captains answer to you now..."* once |
| NH3 | Same, but kill the Revenant Sergeant first | Swear | *"...The Sergeant is down. The Bonewright holds the ground past her pillars..."* and the Bonewright's task print |
| NH4 | Same, both captains killed first | Swear, then kill Jehanne and every knight | *"...My captains are down. Break the knights' line..."*, then *"The horde is yours, and no captain stands against it..."*, and never *"Both captains answer to you now"*. The line breaks with the by-force wording and one payout of 9,000 XP (QF4) |
| KR1 | **Rescue.** The QuickSave of 2026-12-27 (sworn master, alarm up, Jehanne dead, calm knights by her body) | Kill the five hostile `Knight Joan`, or bind or kill the Bonewright, so the tide moves | Right after *"The knights' line is giving ground."*, the calm knights by Jehanne's body turn on you; hovering one shows a red name and clicking attacks it |
| KR2 | A Plateau not yet entered (`beforefloor2`), sworn | *"Then I draw."* at the door, then walk to Jehanne | Every knight near her comes at you, the ones fighting the dead beside her included; none of them gives a balloon when clicked |
| KR3 | **Regression.** `beforefloor2`, never sworn, no alarm | Walk to Jehanne | Her intro scene plays as before, the knights fight the dead and talk when clicked |
| KR4 | The Sergeant, tide -5 or lower, Charisma 9 or Speech 100 | Take the Charisma or the Speech reply | *"The line has given ground since you swore. I felt it. Two hundred years, and it never has. Say what I am to be."* |
| CD1 | `beforefloor2`, never talked to the Deadcaller | Kill the Revenant Sergeant, then talk to the Deadcaller | *"My Sergeant is down. I felt it go. The hill has changed since you came."*, one reply *"It has."*, then his usual opening |
| CD2 | Same | Kill the Bonewright instead, or both | The Bonewright's line, or *"Both my captains are down. I felt each one go..."* |
| CD3 | **Regression.** Same, both captains alive | Talk to the Deadcaller | His usual opening, no reaction |
| CD4 | A Necromancer who killed a captain before swearing as master | Kill Jehanne and every knight | *"The line breaks. The horde goes through the door behind you."*, 9,000 XP; at the end, the slide *"...you took the Deadcaller's horde as its captains fell, and led the rest yourself..."* with the Deadcaller on the stage The slide **PASSED** (bot, 2026-12-29, Line Broken 5 set by order) |
| CD5 | **Regression.** A master who swore with both captains alive and killed both after ("No. You end here.") | Same | *"...You took the Deadcaller's army by force..."* and the by-force slide, as before |
| CY1 | An ending reached with the Deadcaller destroyed, not an Inquisitor, the line never broken, no wish | Watch the crypt slide | *"On the Doomed Plateau you destroyed the Deadcaller. Whatever he had been to the horde, nothing took his place..."* with the Lich on the stage, and no knights slide after it **PASSED** (bot, 2026-12-29, `beforefloor2` with the state set by order, then a jump to the epilogue stage): the destroyed slide, then the Inquisition step; no Templar slide |
| CY2 | Same, an Inquisitor | Same | *"...you destroyed the Deadcaller in the Holy Office's name..."* **PASSED** for the slide (bot, 2026-12-29, `beforefloor2` with the state set by order, then a jump to the epilogue stage). The rank was set on a save that never joined, so the next slide still says *"You owed the Holy Office nothing"*; a real Inquisitor's run is still to do |
| CY3 | The hill kept (*"Change one word. Keep."*), no wish for the knights | Same | *"...the Deadcaller kept his hill instead of taking a spear..."*, ending *"Nobody has told them to do anything else."* **PASSED** (bot, 2026-12-29, `beforefloor2` with the state set by order, then a jump to the epilogue stage) |
| CY4 | Same, then the Efreeti's wish freed the knights | Same | The kept slide ending *"...The Deadcaller kept it after that with nobody to keep it from."*; no separate knights slide **PASSED** (bot, 2026-12-29, `beforefloor2` with the state set by order, then a jump to the epilogue stage): the kept-and-freed slide, no Templar slide |
| CY5 | The Deadcaller freed as an ally (Raise Undead 80+, *"Then go to war."*), alive at the end | Same | *"...he took the hill's dead for his own. You raised the dead as well as he did, so he let you walk his hill..."*; the save has `Fixt Deadcaller Unbound` 1 **Reworked in 0.99.72** (he seizes the horde): earlier results were for the old turn, in git history **PASSED** (bot, 2027-01-01, `cynecro`) n5: freed by the skull reply (Raise Undead +50), Unbound 1, tide -1; still 1 at the epilogue stage; the crypt slide (the first for this character) *"...You raised the dead as well as he did, so he let you walk his hill..."*; the slide pass s07 matches |
| CY6 | Never sworn, the wish freed the knights, tide 1 or more / below 0 / 0 | Same, one ending each | A Templar on the stage, and *"...They went out from a line that was moving forward..."* / *"...a crypt you had made worse..."* / *"...nothing left to push against..."* **PASSED** (bot, 2026-12-29, `beforefloor2` with the state set by order, then a jump to the epilogue stage): all three variants, a Templar figure on each |
| CY7 | Never sworn, no wish, tide 1 or more (both doors barred, or a captain killed) | Same | A Templar on the stage, *"...the knights' line stood forward of where it had stood for two hundred years..."* **PASSED** (bot, 2026-12-29, `beforefloor2` with the state set by order, then a jump to the epilogue stage): a Templar figure, the held slide |
| CY8 | **Negative.** Never sworn, no wish, tide 0 or below, the Deadcaller alive and never kept or freed | Same | No crypt slide and no knights slide; the series goes straight on to the Inquisition step **PASSED** (bot, 2026-12-29, `beforefloor2` with the state set by order, then a jump to the epilogue stage): the Inquisition slide came first |
| CY9 | **Regression.** Each of the horde roads (Line Broken 1 to 5) | Same | Its slide as before, and no knights slide after it **PASSED** (bot, 2026-12-29, `beforefloor2` with the state set by order, then a jump to the epilogue stage) for Line Broken 1, 3, 4 and 5: each its own slide, no Templar slide |
| CY10 | The Deadcaller, Speech 110 or Divine 80, **Raise Undead 80+**, never sworn | *"And what does that make me?"* (skull icon), then *"Then go to war."* | Node 20: *"...every dead thing on this hill answers to mine..."*; `20c peer`: *"You raise the dead, and you raise them well..."*. No *"The truce is over"*: the truce holds (or starts, *"The dead let you pass."*). He and his dead fight only the knights, and the knights fight him; XP and the tide report once, the tide **down** 1; Unbound 1 **Reworked in 0.99.72** (he seizes the horde): earlier results were for the old turn, in git history **PASSED** (bot, 2026-12-31, `cyally`, from the truce, Raise Undead +100 and Speech +100 by order): node 20 showed the one reply with the skull; `20c peer`'s line, then *"Then go to war."*; he is `Scripted Custom 1,Undead`, targets `Scripted Custom 2`, talk click; Unbound 1, tide -1 from 0; XP 2000 and *"The knights' line is giving ground."* once; no fight in the 20 s after, no *"truce is over"* or *"So. You are the first."* in the log. The knights fighting him was not seen: none came near in the watch |
| CY11 | After CY10, once no fight is going on around him | Click him; then do it again | Each time only *"My hill now, and the door is next. Go where you like. My dead know you."* and *"<Leave him to it.>"*, which closes it; no second XP or tide report **Reworked in 0.99.72** (he seizes the horde): earlier results were for the old turn, in git history **Half seen** (bot, 2026-12-31, `cyally`): the first click showed the new line and *"<Leave him to it.>"* only; the run hit its time limit before the second click **PASSED** (bot, 2027-01-01, `cynecro`) n5: his click after the talk shows the one return reply |
| CY12 | After CY10, a save that had not entered the Plateau before the install | Leave the Plateau by any door with him alive, then come back | He is gone; `Fixt Deadcaller left` is up. At an ending, the unbound slide: *"...He was gone from the hill by the time anyone looked again, and nobody saw which way..."* |
| CY13 | After CY10, kill him yourself, then reach an ending | Same | *"...you destroyed the Deadcaller..."* (or the Holy Office version); the save has `Fixt Bonecaller Destroyed` **Half seen** (bot, 2026-12-30, cyplay2): killed by the party, `Fixt Bonecaller Destroyed` set, tide 2; the slide was not reached in this run. cyslides showed the destroyed slide for this state **PASSED** (bot, 2026-12-30, `cyendings`): flags Destroyed 1 and Unbound 1, tide 2; the crypt slide is *"On the Doomed Plateau you destroyed the Deadcaller. Whatever he had been to the horde..."*, so the destroyed slide wins over unbound |
| CY14 | After CY10 | Hit him once | *"So. You are the first."* over him; *"The truce is over. The dead turn towards you."*; he fights you and the knights; a second hit shows nothing new; Unbound 2 **Reworked in 0.99.72** (he seizes the horde): earlier results were for the old turn, in git history **PASSED** (bot, 2027-01-01, `cynecro`) n14: from the ally, the first blow took Unbound to 2; the second changed nothing; still 2 at the stage |
| CY15 | After CY14, he survives, reach an ending | Watch the crypt slide | *"...He judged you worth keeping, and then you struck him..."*; Unbound 2 **Reworked in 0.99.72** (he seizes the horde): earlier results were for the old turn, in git history **PASSED** (bot, 2027-01-01, `cynecro`) n14: the crypt slide *"...He judged you worth keeping, and then you struck him..."*; s09 matches |
| CY16 | *"Then go to war."*, then hit him at once, within a second | Click him after two seconds | A fight click, not *"Go, guest..."* |
| CY17 | The Deadcaller, any character, Inquisitor included | Open him and pick *"<Leave him to his hill.>"* | The conversation closes, no fight; clicking him again reopens the opening **PASSED** (bot, 2026-12-30, cyplay): the leave reply last, nothing after it, the truce still up |
| CY18 | After CY17, never sworn | Walk to the knights' line | *"You walked past him without a word, and the dead remember it."*, the truce lapses, as before **Not seen** (bot, 2026-12-30, cyplay2): truce still up, no lapse line. The bot jumped to Jehanne's generator, 438 units inside the 650 lapse oval, so it never crossed the oval's edge; walk in from the Deadcaller's side **PASSED** with a walk in (bot, 2026-12-30, `cylapse`): `cyleave` (truce up, never sworn) moved to `Joan NIS Player bottom`, outside both ovals, then walked north toward Jehanne; the line printed, the truce dropped, the lapse relay fired, the player 166 inside the oval |
| CY19 | Speech below 110, Divine below 80 | *"What are you?"*, *"Because you were told to."*, then *"Then keep your chain."* | The conversation closes, no fight **PASSED** for the close (bot, 2026-12-30, cyplay): no reply after *"Then keep your chain."*, the truce still up. The character had Speech 110 or more, so the low-Speech half is untested |
| CY20 | A master, one captain bound and one put down (Line Broken 2) | Watch the crypt slide | *"...One of its captains knelt to you and stood again; the other you put down..."* **PASSED** (bot, 2026-12-29, `beforefloor2` with the state set by order, then a jump to the epilogue stage) |
| CY21 | Destroyed (not an Inquisitor), Inquisitor destroyed, and freed (*"Then go to war."*), each with the wish made for the knights | Same, one ending each | *"...destroyed the Deadcaller and spent your one wish on the knights..."* / *"...in the Holy Office's name, and spent your one wish..."* / *"...Then you spent your one wish on the knights, and they went out from a door he never got through..."* (0.99.72; the old text was *"...left him the hill to fight for alone..."*); no separate knights slide **PASSED** (bot, 2026-12-29, `beforefloor2` with the state set by order, then a jump to the epilogue stage): all three, each with its own freed wording |
| CY22 | The Garrison Camp's count keeper, tide 1 or more reached only by the order's word or a captain's death (no doors barred) | Ask about the line | *"...The line stands a little forward of where it has always stood..."*; no corridors named **PASSED** (bot, 2026-12-30, cyplay2): *"Better than yesterday... The line stands a little forward..."*, no corridors |
| CY23 | Same, tide -1 or less from the oath alone | Same | *"Worse. The line stands behind where it has stood for two hundred years..."*; no galleries named **PASSED** (bot, 2026-12-30, cyplay2): *"Worse. The line stands behind..."*, no galleries |
| CY24 | Swear the oath (instrument, not a Necromancer) | Read *"Owe?..."*, then break the line | Node 21 names the line, Jehanne and the spear; the line break prints *"The line breaks, and the dead go through the door. The Deadcaller will come for the spear."* (`build_bargain_print_072.py`). **FAILED** (bot, 2026-12-30, `cybargain`) before that builder: node 21's text passed, but the line break printed *"...The Deadcaller owes you nothing."*: the first fix went into a branch no current road reaches **PASSED** (bot, 2026-12-30, cyplay2) after the builder: the new print, `Line Broken` 4 |
| CY25 | An Inquisitor at the Deadcaller | *"The Holy Office has a writ..."* | *"A church court. Your court judged the woman who held this hill once, at Rouen..."* **PASSED** (bot, 2026-12-30, cyplay), the rank set by order |
| CY26 | The Efreeti, Speech 80 to 94, Intelligence 6 or more | Read his greeting's wishes, then ask *"What are you?"* | The goodwill wish (*"I've heard stories of your kind..."*) in both lists |
| CY27 | The Efreeti, Charisma 1 | Ask *"What are you?"* | No *"I wish I was stronger."*, in the greeting or after **Cannot be tested on beforefloor2** (bot, 2026-12-30): the wish showed, but this character's Charisma range is 2 to 10 and the gate enforces it, so lowering it reads 2, which is above 1. Needs a character whose Charisma can reach 1 |
| CY28 | The Deadcaller, freed (Speech 70, Divine 60 or Raise Undead 50 since 0.99.73), **Raise Undead below 80**, never sworn | *"And what does that make me?"* (no icon), then *"Then come and try."* | `20d no use`: *"You freed me, and you raise the dead like an apprentice..."* (0.99.73; it said *"you cannot raise a corpse"*); *"The truce is over. The dead turn towards you."*; he and his dead attack you and the knights; **no** *"So. You are the first."*; XP and the tide report once, the tide down 1; Unbound 3 **PASSED** (bot, 2026-12-31, `cybetray`, from the truce, Raise Undead 0, Speech +100 by order): node 20 showed one reply, no skull; `20d no use`'s line; after *"Then come and try."* he hit the player (16 slashing a blow) and the horde mobbed the party; he is `Enemy,Scripted Custom 1,Undead`, targets `Player,Scripted Custom 2`, fight click; Unbound 3, tide -1 from 0; no *"So. You are the first."* in the log or the 30 frames. The truce-over print was not found: the save's log had wrapped |
| CY29 | After CY28, he survives, reach an ending | Watch the crypt slide | *"...You raised the dead like an apprentice, when you raised them at all, so he had no use for you..."* (0.99.73); Unbound 3 **PASSED (slide)** (bot, 2027-01-01, `cynecro`) the slide pass s20 (Unbound 3) shows *"...You raised the dead like an apprentice, when you raised them at all..."*. In play (n29, own Raise Undead 50 to 79) node 20 had no skull and *"Then come and try."* set Unbound 3, but the companions killed him before the ending, so the stage showed the destroyed slide, correctly (s21, Unbound 3 with Destroyed, matches). A betrayer who survives in play is not yet shown |
| CY30 | After CY10 or CY28, a save that had not entered the Plateau before the install | Let the knights kill him, no blow from your side | At an ending: *"...He did not keep them long. He went for the knights' door himself, and the knights were there."*; Unbound 11 or 13; no `Fixt Bonecaller Destroyed` |
| CY31 | After CY10, the wish spent on the knights, he survives | Reach an ending | *"...Then you spent your one wish on the knights, and they went out from a door he never got through..."* |
| CY32 | After CY10, a save that had not entered the Plateau before the install | Walk to the knights' line | No *"You walked past him without a word..."*; the truce holds |
| CY33 | Divine 60 (80 before 0.99.73), Raise Undead below 80 | *"It is a knot, not a chain..."*, then node 20's reply | Only the no-icon reply shows, and it leads to `20d no use` |
| CY34 | Sworn (master or instrument), the Deadcaller alive | Click him; then *"What are you?"* | Node 1 shows none of *"Something rides behind my eyes..."*, *"I have unpicked bindings..."*, *"Who gave your order?..."*, *"You want something. Say it."*; node 5 has no *"Because you were told to."*. He cannot be freed once you are sworn **Added in 0.99.73**  **Not reachable on the bargain road** (bot, 2027-01-01, `cy73`): sworn through the bargain from the truce (tide -3, Sworn 1), his click opens only *"You again. The line still stands, and my dead are waiting on you. Go and break it."* with *"I am going."*; node 1 never opens, so the new gates are a backstop there. The master's click is not yet checked |
| CY35 | A Wielder, not a Necromancer, who kept the order (*"Then keep it well."*) | Click him again, then *"What are you?"* | No road back into `10 bound`: the 4,000 XP for the rewritten order shows once in the log, never twice, and the bargain is not offered **Added in 0.99.73** |
| CY36 | Speech 70, Raise Undead 80, never sworn | *"Who gave your order?"* (needs Speech 80) or *"What are you?"* / *"Because you were told to."*, then *"The hand is gone..."* | The Speech reply shows at 70 (it needed 110); node 20's skull reply leads to `20c peer` **Added in 0.99.73**  **PASSED** (bot, 2027-01-01, `cy73`, from the truce, Speech +70 and Raise Undead +100 by order): `10 bound` showed *"The hand is gone..."* and the skull reply *"I know this binding..."*; node 20 the skull reply only; after *"Then go to war."* Unbound 1, tide -1, he is `Scripted Custom 1,Undead`, targets `Scripted Custom 2`, talk click. The test character's Speech passes 80 unaided, so this does not pin the gate at 70 |
| CY37 | Divine 60, Speech below 70 | Reach `10 bound` | *"It is a knot, not a chain..."* shows (it needed 80) **Added in 0.99.73** |
| CY38 | Raise Undead 50 to 79, Speech below 70, Divine below 60 | Reach `10 bound`, then *"I know this binding..."* (skull) | Node 20, then `20d no use`: *"You freed me, and you raise the dead like an apprentice, when you raise them at all..."* **Added in 0.99.73**  **PASSED** (bot, 2027-01-01, `cy73b`, from the truce, no order: the character's own Raise Undead, 50 to 79): `10 bound` showed the skull reply *"I know this binding..."*; node 20 one reply, no skull; `20d no use`: *"You freed me, and you raise the dead like an apprentice, when you raise them at all. I have no use for that..."*; after *"Then come and try."* Unbound 3, tide -1. An earlier try with +50 reached 80 and got the ally reply |
| CY39 | **Regression.** Speech 69, Divine 59, Raise Undead 49 | Reach `10 bound` | No freeing reply: only the bargain (if it shows), the keep (Wielder), the fight and *"Then keep your chain."* **Added in 0.99.73** |
| CY40 | After CY10, a save that had not entered the Plateau before the install | Hit one of his dead, not him | *"You struck one of the dead..."*, then *"So. You are the first."* over him; he and his dead attack you and the knights; Unbound 2; at an ending the struck slide **Added in 0.99.73** |
| CY41 | The order kept, a save that had not entered the Plateau before the install | Hit one of the dead, then reach an ending | `Fixt The Quiet Broken` 1; the slide *"...The hill went quiet, then woke again, and his dead came for you..."*; a later wish for the knights does not give *"4 freed in peace"* **Added in 0.99.73** |
| CY42 | Jehanne killed on the Plateau while not your companion, her curse learned or not | Reach an ending | *"Jehanne d'Arc fell on the Doomed Plateau..."* (or, after the wish, *"...Your wish freed her knights after her..."*), never *"She went on standing..."* or *"She thanked you..."* **Added in 0.99.73** |
| CY43 | Sworn, the line never broken (a knight left alive), no wish, the Deadcaller alive | Reach an ending | *"On the Doomed Plateau you gave the Deadcaller your oath, and the knights' line still held when you left the hill..."*; before 0.99.73 there was no crypt slide **Added in 0.99.73** |
| CY44 | CY28 (betrayed) or CY14 (struck), the wish spent on the knights | Reach an ending | The slide carries *"You also spent your one wish on the knights, and they went out from a door he never got through."* **Added in 0.99.73** |
| CY45 | The Garrison's knight at the fire | *"How does the line stand today?"* at tide 1 or more, then at tide 0 | Tide 1+: *"What moved it?"* leads to *"Something out on the plateau gave..."*. Tide 0: *"Then why hold at all?"* leads to *"Because the Lance is behind us..."* **Added in 0.99.73** |
| CY46 | Jehanne fallen | The Garrison: both knights; tide -1 or lower *"It was me."* | No *"Where is Jehanne?"*, no *"That may be me."*; *"It was me."* leads to the line without *"Go and look at Jehanne..."* **Added in 0.99.73** |
| CY47 | A female Templar; a Knight of Saladin | Jehanne's Templar reply; the Efreeti's Saladin reply | *"I cannot give you the Lance."* with no *"brother"*; *"One of the order that rubbed my lamp."*; the wall knight says *"...wait for whoever comes with the order."* and the reply is *"That may be me."* **Added in 0.99.73** |
| CY48 | Under the truce: freed as his ally; sworn as master | Click his dead | Ally: *"Not us. We answer to him."* or *"Go on. Walk where he lets you."*; master: *"He knows you now. Walk."*, *"The door. He wants the door."*, never *"You promised him the door."* **Added in 0.99.73** |
| CY49 | The herald's call; the offer refused | Hear his call, then *"No."* at `15 the offer` | *"...I have an offer, and you will want to hear it."*; *"Then walk it among them."*. Clicking him again may reopen the offer: that is allowed now **Added in 0.99.73** |
| CY50 | `20 stands down` or `20c peer` open, Raise Undead 80+, a burn on him or a companion's spell landing while it is open | Let the blow land, then *"Then go to war."* | *"The truce is over..."* and he stays hostile: no *"The dead let you pass."*, his dead are not passive; Unbound 2, tide -1 once; at an ending the struck slide **Added in 0.99.74** **PASSED** (bot, 2027-01-01, `cynecro`) n50: a blow armed 150 s before the click landed mid-talk (node 20c opened at 183 s), then *"Then go to war."*: Unbound 2, tide -1, he is `Enemy` and targets the player, no *"let you pass"* or *"So. You are the first."* |
| CY51 | **Regression.** CY10 with no blow | *"Then go to war."* | As CY10: truce held, Unbound 1, his click the new line **Added in 0.99.74**  **PASSED** (bot, 2027-01-01, `cy74`, from the truce, Raise Undead +50): the skull reply at node 20, then *"Then go to war."*; Unbound 1, tide -1, he is `Scripted Custom 1,Undead`, targets `Scripted Custom 2`, talk click; no *"truce is over"* or *"So. You are the first."* in the log; his click one reply |
| CY52 | A save that had not entered the Plateau before the install, never talked to him, the knights reach him (a breach or a forward tide) and kill him with no help from your side | Reach an ending | `Fixt Deadcaller Cut Down` 1, no `Fixt Bonecaller Destroyed`; the slide *"On the Doomed Plateau the knights cut the Deadcaller down themselves..."* (or its wish version), no *"you destroyed the Deadcaller"*, and no knights slide after it **Added in 0.99.74**  **PASSED** (bot, 2027-01-01, `cy74b`, fresh Plateau from `beforefloor2`, never talked to him): the kit's `cy truce knights` order started the truce, put the player beside him and spawned four *Undead Templar 2 Super* on him; they killed him in about 60 s. `Fixt Deadcaller Cut Down` 1, no `Fixt Bonecaller Destroyed`, tide +1; the combat log has no blow on him from the player's side. (An earlier try with the kit's kill set Destroyed: the kit's pain counts as the player's, which is CY53's half.) |
| CY53 | **Regression.** Same, but you or a companion hit him at least once before the knights finish him; and a kill by your own hand | Reach an ending | `Fixt Bonecaller Destroyed` 1 and the destroyed slide, as before **Added in 0.99.74** |
| CK20 | Same | Clear a captain, walk away, come back | Knights hold the ground where it stood, as before, at its new place |
| CK21 | **Regression.** The Plateau | Look at the large ghouls, the Revenants and the herald | They wear their own colours and size, unchanged |
| CK22 | `beforefloor2`, companions in the party | Fight the dead by the door, and keep fighting while you cross a herald's ground | No herald comes while you or a companion are still hitting the dead |
| CK23 | After CK22 | Stop fighting and stand still, or step back from the fight | Within about four seconds the herald steps out and the offer opens |
| CK24 | After CK23 | *"I will hear him."*, then watch for ten seconds | *"The dead let you pass."* and the truce holds: no *"You struck one of the dead..."*, your companions stand down |
| CK24b | After CK24, after the first ten seconds | Have a companion attack one of the dead, or strike one yourself | *"You struck one of the dead..."* and the truce ends: only the first ten seconds forgive a companion's blow, and never your own |
| CK25 | **Regression.** `beforefloor2`, no fight | Walk straight out of the door's area | The herald's offer opens as before, with no extra wait you would notice |
| CK26 | The Bonecaller, any save | Talk to it | No stage directions, short lines: *"A living guest. How rare..."*. The Speech checks show the Speech icon; the General Divine Skills checks show the Attribute icon |
| CK27 | The herald, any save | Read its offer | *"My master would speak with you..."*, no stage direction; the replies are as before |

## 0.99.60 - what the walk found

`tools/build_walk_findings.py` (WK) edits trees only, so it reaches every save. The dialogue walk checks (`tools/qa_walk.py`) found all six; the rows below are what a person still has to see.

| # | Where | Steps | Pass |
|---|---|---|---|
| WK1 | The English Shrine, Sir Roger | Ask about the Queen and her druids | *"The Queen keeps druids, Lionheart. She has taken them in, and what they bring her she does not ask twice about. My Order came to this shrine..."* The clause is said once, not twice |
| WK2 | Montserrat, Sir Tomas de Vilanova's journal | Read its first entry | *"The abbot met us at the gate and gave us the outer hall, beside the abbey's own knights. Twelve of us, and his brothers within."* No stray *"., and"* |
| WK3 | La Calle Perdida, a Dark Wielder carrying the lifeless Sceptre, the Sceptre quest started | Relican's return dialogue: *"I have the Sceptre, but it is a dead thing..."*, then answer the Herbalist task | The Sceptre XP is paid **once**, when you answer the Herbalist task, not also at the turn-in |
| WK4 | Same, carrying the spirited Sceptre | *"I have recovered the Sceptre of Bone."*, then the Herbalist task | Paid once, at the Herbalist task |
| WK5 | Lord Javier, a Templar killer, or Esteban's killer who took the goblin contract | Open his refusal, leave it with **Escape** instead of *"Then I will go."*, then talk to him again | The refusal is not offered again, and the journal shows every open Templar initiation quest failed |
| WK6 | The Port District, Cortes, the arm not yet finished | Talk to him | *"Not yet, I'll let you know when it's complete."* is offered. With the finished arm in hand, only *"Yes, I have the arm."* |
| WK7 | Montaillou, the mayor's blackmail (MY8) | *"Keep your magic. Pay me, or the Bishop hears this story before supper."* | He pays, and the conversation goes straight on to where Beatrice is (`100 Task 7`), with no blank row to click |

## 0.99.59 - a herald on every road

`tools/build_herald_exits.py` (HX) is a map change: it reaches a save that has not entered the Doomed Plateau, such as `beforefloor2`. The tree reaches every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| HX1 | `beforefloor2`, arrive on the Doomed Plateau from Retreat of Souls | Answer the knight's challenge peacefully, then walk west toward the knights' line | A cutscene starts within a few steps of leaving the door area: *"One of the dead steps out of the horde and comes towards you, an empty hand raised."* prints, everything else stops, the camera follows a Herald of the Bonecaller as it walks up and stops in front of you, and its conversation opens: *"The knights have had their say. Now hear ours..."* |
| HX2 | Same, reloaded | Walk away from the door north instead, then on another reload south | The same cutscene and offer each time |
| HX3 | **Negative.** Same, with companions and summons out and the dead fighting | Watch the cutscene | Nothing moves but the herald; nobody, you included, takes damage while it plays |
| HX4 | Same | *"I will hear him."* | Control and the camera come back to you; *"The dead let you pass."*; the herald stays put, and the Bonecaller can be walked to unharmed |
| HX5 | Same, reloaded | *"No. Get out of my way."* | Control comes back; *"Then you will meet him the other way."*, and the herald fights you |
| HX6 | Same, reloaded | Press Escape to close the herald's conversation | Control and the camera come back at once and no gears are left spinning. Note whether the refusal played (the herald fights) or the herald just stands |
| HX7 | Same, a Templar | *"I am a Knight of the Temple. Tell your master no."* | Control comes back, and the refusal plays as in HX5 |
| HX8 | **Negative.** Same, after any answer | Walk to Misc Crypt 4, Misc Crypt 3 and the Ante Chamber gate | No second herald or cutscene |
| HX9 | **Negative.** `beforefloor2`, an Inquisitor | Condemn the hill at the knight's challenge, then leave the door area | No herald and no cutscene, at the door or at any exit |
| HX10 | **Negative.** Same as HX1 | Let the herald reach you | Its conversation opens once, not twice, even if it arrives near the 12 second mark |
| HX11 | **The walk.** Same as HX1 | Watch where the herald stops | In front of you, about a body's length off. If it stalls on the way, the conversation still opens within 12 seconds of the cutscene starting; note where it stood |
| HX12 | The old circle. A save already on the plateau that never met the herald (the 0.99.58 QuickSave) | Walk from the arrival door straight toward the Bonecaller | 0.99.14's herald still appears there with its old line and no cutscene; the new rings and exits are not in this save |
| HX13 | **Negative.** `beforefloor2`, each way off the door: west along the knights, north, and south toward the Bonecaller | Leave the door area | The cutscene starts only once you are clear of the door's knights, and the herald comes from the dead's side: it never spawns among the knights or walks through them to reach you. Going toward the Bonecaller, the offer is the cutscene's, not 0.99.14's plain herald |
| HX14 | **Negative.** Same as HX1 | When the offer opens, wait a full minute before answering | The scene holds: nothing moves and nothing hits you or your companions while the offer is on screen, and the dead stay still until you answer |

`tools/build_leader_reach.py` (LW, issue #17) is a map change: it reaches a Woodcutter Forest, Lake, Plains, Barcelona Coast or Ravine Cave West not yet visited.

| # | Where | Steps | Pass |
|---|---|---|---|
| LW1 | Woodcutter Forest, not yet visited | Find a band's Goblin War Leader and stand back with the archers' range between you | He runs up to you before he hits; no melee hit lands while he stands beside the archers |
| LW2 | **Negative.** Same | Watch the band before the fight | The leader still holds the band's ground with it, as before |
| LW3 | Ravine Cave West, not yet visited, a fight with the mine | Turn the post hostile and stand off from the Mine Foreman | He closes to melee before he hits |
| LW4 | **Regression.** A visited Woodcutter Forest (a save from before) | Fight a war leader | Unchanged: the save keeps his old reach, as the issue notes |

`tools/build_jehanne_voice.py` (JV) is a tree change: it reaches every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| JV1 | Jehanne, as a Templar, an Inquisitor, a Knight of Saladin, and in node 10 | Take each faction's claim, then the next reply | Every line she says is short, plain and devout, in the register of her vanilla lines (*"Step no further, monster!"*). No stage directions, no *"corpse holding a door"*, and she never says *"Pious Child"* before you have proved you spoke to her Council |
| JV2 | Jehanne, a member of the Goblin Horde | Read the Horde reply | *"I claim nothing for a church. I ride with the Horde of the Khan, but the Lance is my own business."* Nothing says the Khan sent you |
| JV3 | Jehanne, a Wielder **without** the Necromancer title | Read the claims | Vanilla's *"I have been charged to retrieve the Bleeding Lance before evil can claim it."* is offered; *"I come for Lord Relican"* is not |
| JV4 | Jehanne, a Dark Wielder (Wielder **with** the Necromancer title) | Read the claims, then choose the Relican reply | *"I come for Lord Relican. The Lance belongs to the Dark Wielders now."* is offered and vanilla's Wielder claim is not; she answers *"You invade this sanctum..."* and then calls you a servant of the necromancers |
| JV5 | **Negative.** Jehanne, no Wielder rank | Read the claims | Neither Wielder reply appears |

## 0.99.58 - a path of their own

`tools/build_companion_progression.py` (PG) changes cans, a tree and variables: it reaches every save the next time a companion joins or his orders are opened. The plans are the reviewed page (roles, rates, join levels, perk paths).

| # | Where | Steps | Pass |
|---|---|---|---|
| PG1 | The 0.99.57 QuickSave on the Doomed Plateau (level 19, Fang and Fernand) | Open Fang's orders | The log lists six perks for each of them, levels 3 to 18 in order: for Fang *Tough Hide*, *Gain Endurance*, *"Fang learns Thickening Hide. He is no longer a cub you could carry."*, *Retribution*, *Lifegiver*, *Damage Resistance*; for Fernand *Dodger*, *Retribution*, *"Fernand learns Sea Legs. ..."*, *More Criticals*, *Gain Agility*, *Dodger*. Each is followed by the game's own *Received ... Perk* |
| PG2 | Same, then quicksave | - | **From the save:** Fang's one-handed skill 130 (96 plus 2 a level for his 17 old levels), Fernand's 131 (83 plus 3 for 16); `Fixt Progress Fang` and `Fixt Progress Distressed Sailor` 19, both `Fixt Perk Level` 18 |
| PG3 | Same | Fight a Charred Terror and read the log | Fang and Fernand each land hits on a Super Charred Terror, roughly one swing in three; on a Tough one, most swings. Before this, Fang 2 of 7 and Fernand 0 of 5 |
| PG4 | **Negative.** Same | Open Fang's orders again, and Fernand's | Nothing more is learned or granted; the skill values from PG2 do not change |
| PG5 | Same | Gain a level | Each companion shows his growth balloon once, with the new numbers (Fang *+10 health, +8 armor, +5 fighting skill*, Fernand *+8, +6, +6*). At level 21, *"Fang learns Maul. He has learned to go for the throat."* and *"Fernand learns Boarding Cutlass. ..."* |
| PG6 | An earlier save, before the War Golem joins, at level 13 or higher | Recruit him | He arrives caught up: his perks from level 3 up to yours appear in the log at once (*Lightning Rod*, *Tough Hide*, *"The War Golem learns Grounded Plates. ..."*, ...), and he grows from his join level (12), not from level 1 |
| PG7 | **Negative.** Any save after PG1 | Open your own perk screen at a level-up | None of the companion perks (*Sea Legs*, *Maul*, *Grounded Plates* and the rest) is offered to you |
| PG8 | **Negative.** Same | Gain a level | No balloon carries the old *+9 health, +8 armor, +3 fighting skill*, and no companion grows twice in one level-up (the old watches are gone) |
| PG9 | **Negative.** A save before Ernesto joins | Recruit him, then gain a level | He grows once, by his new numbers (*+8 health, +6 armor, +6 fighting skill*), and his perks start; his old watch is not added again |

## 0.99.57 - behind the line

`tools/build_camp_stair_move.py`, `tools/build_camp_dressing.py` and `tools/build_camp_patrol.py` (CM) are map edits: only a Crypt Entrance and a camp not yet entered (`beforemontaillou` or any save before the Crypt).

`tools/build_garrison_openers.py` (GK) edits `UndeadTemplar` (every save) and three maps: only a Retreat of Souls, camp or Doomed Plateau not yet entered (`beforecrypt`).

| # | Where | Steps | Pass |
|---|---|---|---|
| CM1 | Arrive at the Crypt Entrance from the world map | Walk straight to the crypt door and click it | You enter `2 Retreat of Souls Entry` (once the seal is open), never the garrison's camp; no stairwell stands by the door |
| CM2 | Same | Walk to the west of the plateau | A stairwell stands there; you can walk up to it, it shows the green enter-area cursor like every other exit, its hover reads *"Down to the garrison's camp"*, and clicking it takes you to the camp |
| CM3 | Same | Hover the crypt door | It reads *"Into the crypt"* |
| CM4 | In the camp | Use its exit | You come back out beside the western stairwell, on open ground, not in a wall |
| CM5 | In the camp | Look around | No coffin, and nothing wakes when you click about; crates and barrels in the corners, bedrolls by the fire where the knight sits, old bones about; you can walk freely between the fire, the sentry and the exit |
| CM6 | In the camp | Find the chest | It stands where the coffin was, out in the open; you can walk to it and open it. Nothing is left behind the wall pieces in the east |
| CM7 | In the camp | Watch for a while | Two more ghostly Templars walk about, one in the middle by where you arrive and one on the east side by the second fire; they wander and stop, and never leave the camp's floor (`tools/build_camp_patrol.py`) |
| CM8 | Same | Hover each walking Templar, then click him | Hover shows one of the knights' lines (*"We are ever vigilant."* and the like) over him; clicking opens no conversation |
| CM9 | Same | Hit a walking Templar | He turns on you, as the other camp knights do |
| GK1 | `beforecrypt`, no oath given yet | Click the knight of the forward post, just inside Retreat of Souls | *"Halt there. Something comes down from the door on its own two feet..."*, not *"Another monster seeking to capture the holy relic?"*; the same four replies follow |
| GK2 | Same | Protect the relic, swear in, take the Jehanne quest; click him again | *"Still walking? Good. Jehanne is below, on the plateau..."* with one reply, *I am going.* No challenge, no second quest offer |
| GK3 | Same, then the camp | Click the camp sentry | *"You have your orders. Rest by the fire if you must..."*, not the challenge |
| GK4 | `beforecrypt`, camp first | Click the camp sentry before meeting the forward post | *"No one comes to this camp who was not carried here. What are you?"*; swear in there, and the forward post then greets you with GK2's line |
| GK5 | Sworn at either knight | Arrive on the Doomed Plateau | The arrival speaks *"Word came down the line of you. Jehanne is ahead, where the fighting is thickest."*; after *I will find her.* the plateau knights bark and stay on your side |
| GK6 | **Negative.** Never sworn (refused or skipped both early knights) | Arrive on the Doomed Plateau | The vanilla challenge, *"Another monster seeking to capture the holy relic?"*, exactly as before |
| GK7 | `beforecrypt` | At the forward post choose *I'll pry the relic from your cold, dead hands*; separately, at the camp | The forward-post knight attacks with *"Heretic, this will be your tomb."*; at the camp all five knights turn, the sentry with that line. Before this both replies did nothing |
| GK8 | An Inquisitor, at the camp | Choose the writ of the Holy Office | The camp turns on you; on reaching the plateau its knights and the Lady are hostile, as if the writ had been read there |
| GK9 | A Templar, at the camp or the forward post | Give the order's word, then go on to the plateau | The three reserve knights stand in front of the line when you arrive (before this, giving the word anywhere but the plateau lost them for good) |

## 0.99.56 - on your side

`tools/build_hamlet_guard_companions.py` (MG) is a hamlet map edit: only a Montaillou hamlet not yet entered (`beforemontaillou`).

| # | Where | Steps | Pass |
|---|---|---|---|
| MG1 | The War Golem in the party, take the hostile route with Fournier in the church, then walk out | Let the golem fight the Montaillou guards | He stays in the party: no "A companion has left your party" for him, and nobody attacks him |
| MG2 | Same, with Fang and Fernand | Let each of them hit a Montaillou guard | Both stay in the party and on your side |
| MG3 | Same | Attack a guard yourself | The guards still turn on you, and the reserves still come |

## 0.99.55 - all at once

`tools/build_death_race_guards.py` (DR) and `tools/build_pain_ally_can.py` (DA) are map edits: only a hamlet not yet entered. validate.py's `death-race` (`tools/check_death_race.py`) holds both guards.

| # | Where | Steps | Pass |
|---|---|---|---|
| DR1 | A Montaillou hamlet not yet entered (`beforemontaillou`), Maury under attack | Kill all five Vodyanoi at once (a wand or an area spell), then talk to him | His thanks plays once; afterwards he shows a talk cursor and gives his return greeting, without a reload |
| DR2 | Same, the Vodyanoi killed one at a time | Talk to him after | As before: thanks once, then his return greeting |
| DR3 | The burned hamlet not yet entered, the attackers near the portal | Kill them all at once | The knight walks to the portal once and says *"Come"* once, not stacked |
| DA1 | `beforemontaillou`, the Daeva of Pain fighting beside you (PD3 or PD7) | Watch his health bar as the true form hits him | It goes down; he can die, and then PF2 holds (no farewell) |
| DA2 | Barcelona's Inquisition Pit, the jailed demon | Attack it | As before (its can is untouched) |

## 0.99.54 - the debt is paid

`tools/build_pain_debt.py`. The shapeshifter's trees reach every save; the hamlet's checkers only a hamlet not yet entered; the Pit3 relays only a Pit3 not yet entered.

`tools/build_shapeshifter_farewell.py` (UD) is a hamlet map edit: only a hamlet not yet entered.

| # | Where | Steps | Pass |
|---|---|---|---|
| PD1 | Speech 95+, carrying neither relic, the shapeshifter in Montaillou | *"What are you?"* | `3 hungry` offers only *"You will not survive this battle, fiend."*; no *"I detect fear in your voice..."* |
| PD2 | PD1 carrying the Amulet or the Ring | Same | The Speech reply is offered and leads to `2000 using speech` |
| PD3 | Faust lured to the Daeva of Pain in Barcelona (`A Hell of An Offer` complete), no relic, a save from before Montaillou (`beforemontaillou`) | Fight the shapeshifter through its clones | When form 3 or 4 dies the clones stop, the bound true form comes up, and the Daeva of Pain arrives at the cave mouth (280,260), trades the three barbs and fights with you; the true form dies and stays dead |
| PD4 | PD3, but the conversation is cancelled or the fight started without a reply | - | Note what happens: the checker is created only by a reply that starts the fight |
| PD5 | A new game: break the crosses yourself, then reach the hamlet | Walk to where your spirit warns you something is ahead | The Daeva of Pain sits on the wall at (1377,1058) and talks (`1 the warning`), as DV9a |
| PD6 | A new game on the Faust route | Same place | Nobody on the wall; the fight goes as PD3 |
| PD7 | Faust route, carrying the Amulet (or the Ring), `beforemontaillou` | Walk into the hamlet's north-west corner and start the fight from any reply | The relic scene, then the Daeva of Pain arrives at the cave mouth, the three barbs play on him and the true form with neither moving or attacking until they end (about 13 s), and then both fight; the true form dies and stays dead |
| PD8 | PD7, then talk again or pick another fight reply | - | No second Daeva of Pain and no second barbs |
| PD9 | Crosses broken yourself, or the demon killed, carrying a relic | Start the fight | No Daeva of Pain: the relic fight as vanilla |
| PD10 | PD3 or PD7 | Watch the cave mouth (280,260) as he arrives | A summoning flash with its sound, and he appears in it a moment later, not out of nothing |
| UD1 | A hamlet not yet entered (`beforemontaillou`) | Kill the shapeshifter's true form | It dies without a word: no *"...an excellent and unusual aperitif. Adieu."* (`tools/build_shapeshifter_farewell.py`) |
| UD2 | Same, carrying a relic, Speech 110 | Talk it down to `2000 using speech 3`, *"we will wait another day"* | Then *"I would enjoy nothing more than staying to play with you longer... Adieu."* over it as it leaves |
| PF1 | PD3 or PD7, the Daeva of Pain alive at the end | Kill the true form | About a second later, over him: *"She is done wearing a mask. My debt to you is paid. Pray we do not meet again."*, in the log too; five seconds on, the summoning flash plays on him and he fades out and is gone (`tools/build_pain_farewell.py`) |
| PF2 | PD3 or PD7, the Daeva of Pain killed before the true form | Kill the true form | No line, no flash |
| PF3 | The crosses route, him seated on the wall (PD5) | Kill the true form | He says nothing and stays on the wall |

## 0.99.53 - what it costs

`tools/build_bernat_camp.py`. Bernat's tree reaches every save; Peire's position only an Abandoned Cave not yet entered.

`tools/build_montaillou_karma.py` (MY) is dialogue only, so every save; Maury must confide after install.

| # | Where | Steps | Pass |
|---|---|---|---|
| BC1 | Fresh Abandoned Cave, the camp | Look at Peire, then talk to him | He stands clear of the stalagmites, north of the fire (2175,605), and can be clicked; *"Wolf. Second week. The arm is no use to me like this."* |
| BC2 | Bernat, carrying a Healing potion and an older non-healing potion | *"Your man is hurt. He can have one of my potions."* | The OLDEST potion stack loses one (by design: the engine takes the first potion, docs/after-1.0.md); `30`: *"...That was decent of you, messire..."*; no XP; all three heal replies gone after |
| BC3 | Bernat, Divine skill 50+, no potions | *"Let me see the arm. I can mend it."* | A healing effect on Peire; `30`; no item taken, no XP; at Divine 49 the reply is absent |
| BC4 | Bernat, carrying a potion | *"I have a potion. It will cost you two hundred gold."* | One potion taken, +200 gold, karma -50; `31`: *"Two hundred. For one flask..."*; 31's replies work as 30's; Peire healed |
| BC5 | Bernat's greeting, thanks and road line | Read them | No `<...>` stage directions; the thanks no longer offers stock at cost; the road still pays 400 gold, the Tome and 600 XP, the only XP in the camp |
| BC6 | Guilhem | Click him | *"Not me, friend. Bernat pays me to watch that tunnel, and he does the talking. Go on."* |
| OT1 | Kill ogres until one drops an Ogre Tusk (1 in 3, `tools/build_ogre_tusk_ground.py`) | Look at it on the ground, then pick it up | A small ivory tusk with a dark root, not brown fur; the talisman's own ground model is unchanged. Tusks dropped before the install keep the troll hide |
| NC1 | The Necromancer title, Summoning 80 | Raise, then cast again as soon as the button lights | The second raise is possible **15 s** after the first, not 30 (`tools/build_necromancer_dead.py`, `COOLDOWN`); ND2-ND6 now read 15 s |
| FO1 | A character who has not entered the Mountain Pass, Ogre Sprawl or Ogre Cave, Aka Manah beaten or talked away | Walk up to an ogre and click it | A talk cursor, not attack; one of ten lines over that ogre (*"Head quiet now."* ... *"Ogre go home now. Long walk."*), a different one on later clicks (`tools/build_freed_ogre_talk.py`) |
| FO2 | FO1 | Force attack an ogre | He fights back; other ogres stay calm; on leaving and re-entering the map he is calm and talks again |
| FO3 | FO1, kill an ogre | - | XP as before; the Ogre Tusk still drops 1 in 3 |
| FO4 | FO1, an ogre spawning after the charm is broken (Sprawl or Cave generators) | Click it | Talks, as FO1 |
| MY1 | Save Maury from the Vodyanoi, check karma on the character sheet | *"What little coin you have..."*, then *"Just give me the gold and spare me the sob story."* | +1 gold, karma -50, his hostile greeting after (`tools/build_montaillou_karma.py`) |
| MY2 | Fournier's witch task taken, the hut found | Report the witch, check karma before and after | Karma -50 and the quest completes with its XP; no reply can charge it a second time |
| MY3 | Fournier's mayor task taken, the mayor heard | Report the mayor | Karma -50 once, quest and XP as before; taking the task alone costs nothing |
| MY4 | Not having heard Maury confide | Fournier's audience | No reply naming the shepherd |
| MY5 | Maury, *"Sounds like a wise doctrine."* (or, PE 7+, *"You look at the church door..."*), then Fournier | *"The shepherd, Pierre Maury..."* | `41 Fixt maury`; 250 XP, karma -100; the reply is gone afterwards on every hub (Inquisitor, Templar, tainted and plain openings) |
| MY6 | MY5, walk out to the hamlet | Look for Maury, click his son Henri | Maury is gone; Henri says *"They took my father to the church. He only ever talked about sheep."* as a balloon, every click |
| MY7 | Never name Maury | Talk to Maury and Henri after Fournier | Unchanged: Maury's hub, Henri's *"Merci! Merci..."* |
| MY8 | The mayor's Beatrice story to `90 Task 6`, check gold and karma | *"Keep your magic. Pay me, or the Bishop hears this story before supper."* | `91 Fixt blackmail`, +300 gold, karma -75, then `100 Task 7` and the quest starts; the reply never appears again |
| MY9 | MY8, then free Beatrice | Report to the mayor | His reward and shop as usual |
| MY10 | Nostradamus has named Na Roqua as Druj, confront her to `300 confront the weird woman 3` | *"Your flock thinks you a saint..."* | `300 Fixt druj blackmailed`; one miscellaneous magic item at your feet, karma -75; on return the hostile greeting, with no apology reply and no shop |
| MY11 | MY10, then the burned hamlet | Talk to her | No shop reply on `06 Return Destroyed Montaillou`; the twin and the nightshade root still work |
| MY12 | MY10 before the shapeshifter is dealt with | - | Her daeva advice is gone with her goodwill; the Amulet of the Prophet (Jafar/Amir, hamlet and Titan Village containers) still kills it for good |

## 0.99.52 - what holds

`tools/build_flags_record.py`. Flags record from now on, in every save; a flag for an event already behind a save stays unset.

| # | Where | Steps | Pass |
|---|---|---|---|
| FR1 | Leonardo's workshop, gears quest completed, on a save that already said the ring line | *"Your ring is on the shaft..."*, then talk to him again | The line is gone. QuickSave: `Fixt DaVinci Inspected=1` under Game Scripting Variables (`tools/build_flags_record.py`) |
| FR2 | Kill Shylocke, then meet his goons on the Plains in the robbery case | Ask who sends them | They speak of him dead (`233`), and the save has `Fixt Shylocke Dead=1` |
| FR3 | Goblin Warrens, meet the Khan | Then the Crossroads patrol leader | The save has `Met the Goblin Khan=1`, and the leader's lines for it are offered |
| FR4 | A new game, earning Goblin Chum | Do a second goblin service | Goblin Blooded is granted; the save has `Fixt Goblin Ladder This Game=1`. A save that already held a goblin title before 0.99.52 stays at it, by decision |
| FR5 | Esteban killed (any route) | Check the save, then ask Javier to join the Templars | `Esteban Dead=1`; Javier refuses |
| FR6 | Each of Sahar's road question, Relican's Montserrat line, Javier's refusal, Machiavelli's Montaillou pay, the vault guard fight | Trigger it, then return | Said or paid once; the save has its flag at 1 |

## 0.99.51 - in his own voice

`tools/build_davinci_relican_voice.py`. Every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| LV1 | Leonardo, a Dark Wielder on Relican's errand | *"I come carrying another man's words..."* | *"Relican! <He sets his tools down, slowly.> Ah. I know the name..."*: warm, no sermon |
| LV2 | Same | Any of the three arguments (the pockets, what you have learned, the well) | *"...We knew, and we did nothing, because doing anything would have cost us something..."*; it reads as an answer to each |
| LV3 | Same, a fresh try | *"Relican is offering you power..."* | His refusal ends *"Turn back while you still can, my friend. My door stays open."*, so your report to Relican (*"...he asked me to turn back"*) is true |

## 0.99.50 - said once

`tools/build_davinci_inspect_once.py`. Every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| LS1 | Leonardo's workshop, the gears quest completed | *"Your ring is on the shaft. I leaned on it, as instructed."* | *"Ah! You seated it yourself? Bravisimo!..."* |
| LS2 | After LS1 | Talk to him again, both from the door and on return | The ring reply is not offered again |
| LS3 | A save with the ring line still offered | Say it, then leave his answer with Escape instead of *"Then find your spirit, Signor Leo."* | Talk again: the ring reply is gone. Before 0.99.51 only that closing reply marked it said |

## 0.99.49 - what the save remembered

Found by the Gate 2 audit (`docs/qa-gate2-save-audit.md`) and the guards' XP question. Dialogue rows: every save. XP rows: guards and knights spawned after installing.

| # | Where | Steps | Pass |
|---|---|---|---|
| BQ1 | Montaillou, Brother Michel, Advice, after questioning the assassin at Montserrat | Look at the replies | *"I know who attacked Montserrat. Assassins, out of the East..."* is offered and *"Do you know who attacked Montserrat..."* is not; it leads to `141 out of the east` (`tools/build_michel_restore.py`) |
| BQ2 | Same, sent north by Sahar with her ring | *"I did not fight my way out of Montserrat. Their captain sent me north with this."* | *"<He does not touch it.> A snake eating its tail..."* |
| EK1 | Kill Esteban for the goblin patrol, collect the pay | Check the save afterwards | `Esteban Dead` is set (`tools/build_patrol_payout_order.py`) |
| EK2 | A save that killed Esteban for the patrol before this, without `Esteban Dead` (the maintainer's) | Ask Lord Javier to join the Templars | He refuses (*"Sir Esteban is dead."*), as for any Esteban killer (`tools/build_templar_killer_evidence.py`) |
| EK3 | Never touched the contract, Esteban alive | Javier's initiation | Offered as normal |
| XP1 | Kill an Inquisition guard (Chambers or Foyer) | The combat log | 85 XP, not 18 (`tools/build_guard_xp.py`) |
| XP2 | Kill a Cathedral knight | The combat log | 180 XP, not 36 |

## 0.99.48 - only the Holy Office

`tools/build_inquisition_quiet.py`, after Raphael's fight. UV1-UV5: town maps and the Inquisition's house not entered since installing. UV6: every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| UV1 | Refuse Raphael and get away alive, then the Temple and Gate Districts | Walk the streets | Inquisitors attack on sight. **Cathedral knights, city guards, citizens and vendors do not** |
| UV2 | Same | The Inquisition Forest Exterior | Its two Inquisition guards stay out of it |
| UV3 | Kill Raphael, then the streets | Walk them | Inquisitors stand down: nobody attacks |
| UV4 | UV3, then the Chambers and the Foyer | Go in | Their guards and Inquisitors are still hostile |
| UV5 | Take Raphael's deal instead | Anywhere, the Chambers included | Everyone neutral |
| UV6 | A save whose town maps were entered before this, Raphael killed after installing it | Walk the streets | Calm, the old maps included |
| UV7 | Refuse Raphael and get away alive, then Montaillou's inn and church, and Bishop Diego on the Plains | Visit them | Fournier, the inn's agent and Diego are not hostile: Barcelona's quarrel stays in Barcelona |
| UV8 | Take Raphael's deal | Check your perks, then visit the Chambers and the Foyer | **No** Sede Vacante or Inquisitor-killer title; the Chambers and Foyer are neutral |

`tools/build_troll_enrique_dead.py`. Every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| TE1 | Take *Speak for the Trolls*, then kill Enrique (thieves' route, or the Beggar Master quest) | Back to the troll chief | *"Enrique Garcia is dead..."* is offered; his answer, and the quest completes with its XP |
| TE2 | Kill Enrique first, then meet the chief | Ask about the bodies (`130 the man above`) | *"I can go up..."* is gone; the Enrique claim is offered and resolves it on the spot |
| TE3 | Cure Enrique instead | The chief | The errand as before: *"I can go up. Let me say it for you."*, and Enrique can lift the price |
| TE4 | Take *Speak for the Trolls*, then turn the beggars hostile without killing Enrique | Back to the troll chief | No *"Enrique Garcia is dead..."* reply: he is alive |

## 0.99.47 - the play's the thing

`tools/build_epilogue_stage.py`, rebuilt. Every save that has not reached the ending.

| # | Where | Steps | Pass |
|---|---|---|---|
| UQ15 | UQ6 again, on 0.99.47: UQ5's character, who killed Torquemada and got out unseen | Finish the game | `900 order inquisition unwitnessed` plays **on the epilogue stage**. On 0.99.46 UQ6 fails: the slide was in the end-game series but the stage, which is what plays, was never rebuilt |

`tools/build_shakespeare_slide.py`, `docs/companion-endings.md`. His replies reach every save, but only from the next Crossroads conversation with him; a save that already answered him gets no slide.

| # | Where | Steps | Pass |
|---|---|---|---|
| PL1 | The Crossroads, after the Muse quest, Shakespeare not crossed | Hear his Richard II pitch, answer *"I'm pleased and flattered, William..."*, then finish the game | `900 friend shakespeare` plays (*"...went home to London with his muse..."*), with his figure on the stage |
| PL2 | Same | Answer *"This place is too dangerous for you. Return to Barcelona."*, then finish the game | He still fades out of the Crossroads as before, and `900 friend shakespeare home` plays (*"You sent William Shakespeare back to Barcelona..."*) |
| PL3 | A character who extorted him for Shylocke first | Meet him at the Crossroads, try to encourage him, finish the game | He refuses to talk, as in 0.83.5, and only `900 friend shakespeare resents` plays |
| PL4 | A character who never met him at the Crossroads and never crossed him | Finish the game | No Shakespeare slide, and the epilogue moves straight on to the next |

`tools/quest_reach.py`, `tools/build_quest_repairs.py`, `docs/quest-reach.md`. QR1-QR4: every save, with the quest still open. QR5: a Darkwood Cave not entered since installing, because the Darkwood lying there is frozen into the save.

| # | Where | Steps | Pass |
|---|---|---|---|
| QR1 | A Wielder initiate sent to Galileo by Cedric, in the Inquisition | Talk to the Prisoner Wielder | *"I'm looking for Galileo."* is offered. It never appeared in vanilla |
| QR2 | Same, at Galileo | Carry on talking before he explains how a spirit is got, then after | *"Cedric told me to seek you out to obtain a spirit for my wand."* is offered mid-conversation until he has explained, and is gone after: vanilla retires it then (the Inquisition Pit deactivates `Galileo Talked about how get Spirit already`). *Reworded 0.99.60: it read "is still offered" after he explains, which vanilla never intended.* |
| QR3 | A Knight of Saladin with *Travel to Montserrat* from Jafar | Reach Brother Montgomerie at Montserrat (or take Sahar's ring) | The quest shows **completed**, and the Temple District siege does not later fail it |
| QR4 | Any other faction | Do the same | No *Travel to Montserrat* entry appears |
| QR5 | Darkwood Cave | Enter, then pick up the Darkwood | *Obtain Darkwood from the Wilderness* completes, and the rod quest still advances |

## 0.99.46 - a fever

`tools/build_necromancer_dead.py`. Every save holding the Necromancer title.

| # | Where | Steps | Pass |
|---|---|---|---|
| ND1 | `QuickSave` (Summoning 80, the Necromancer title), any fight | Cast Raise Undead | A **Greater Skeleton** rises, not a zombie |
| ND2 | Same, the skeleton standing | Try to cast again at once, then after 15 s | Greyed out at first; after **15 s** it casts and a **Zombie** rises beside the skeleton. Both fight for you |
| ND3 | Same, both standing, 15 s after the last raise | Cast again | *"Your dead already stand with you."*, nothing rises, and the spell is locked for another 15 s |
| ND4 | Same | Let the skeleton die within 15 s of a raise, then cast | Still locked until 15 s after that raise (a death does not skip the wait); then a skeleton again, not a second zombie |
| ND5 | Same, both standing | Watch mana | It drains twice as fast as with one; when it runs out, they are released |
| ND6 | Summoning 100 or more | Cast three times, 15 s apart | A Soul Reaver, then a skeleton, then a zombie |
| ND7 | Two or three raised, with Fang and Fernand | Walk across a map edge, fight, order the party | Everyone follows and fights; note anything odd about several summons at once |
| ND8 | Cast Undead Energy with your dead standing | - | Each of them takes the buff |
| ND9 | Mountain Pass, a Rock Titan pack | Raise the skeleton and fight | The skeleton lands hits on a titan, some of the time |
| ND10 | A character **without** the title | Cast Raise Undead twice | Vanilla: one undead at Summoning minus 49, and the spell locks until it dies |
| ND11 | Raise Undead's description, with and without the title | Read it | The new last sentence about the Necromancer title |

`tools/build_torquemada_one.py`. TZ1-TZ3: an Inquisition Chambers not entered since installing. TZ4-TZ5: every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| TZ1 | Visit Torquemada before Montserrat, leave without going near him, finish Montserrat, come back | Walk to his chambers | **One** Torquemada |
| TZ2 | Same | *"I have come to end you, Torquemada..."* | He and his guards fight; no jail |
| TZ3 | Before Montserrat, enter and leave several times | Walk to his chambers each time | One Torquemada every time, the invulnerable one |
| TZ4 | `QuickSave`, two Torquemadas in the chambers | Talk to either, *"I have come to end you, Torquemada..."* | Both vanish, **one** returns within a few seconds, and he and his guards fight. No jail |
| TZ5 | After TZ4, leave the chambers and come back | Walk to his chambers | Still one Torquemada |

`tools/build_inquisition_quiet.py`. UQ1-UQ8, UQ10: a Chambers, Foyer and town maps not entered since installing. UQ9: every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| UQ1 | A new game, past Montserrat, in Torquemada's chambers | Challenge him | He has an **attack cursor** and you can hit him; his guards, the guards outside and the jailor and Tithe Inquisitor all fight |
| UQ2 | During or after UQ1 | Go up to the foyer | The foyer guards are **neutral**. Raphael comes to you and speaks first: *"I can guess from the noise below what has happened, child..."*, then on Continue the deal (*"A fever took the Grand Inquisitor..."*, or the member line) |
| UQ3 | UQ2 | Take the deal | Everyone neutral, the chambers included on a later visit |
| UQ4 | UQ2, a fresh try | Refuse | Raphael and the guards fight; from then on every Inquisitor is hostile |
| UQ5 | After UQ1, sneaking, high Sneak | Slip past Raphael into the Temple District, then come back | Raphael does not confront you; he is the ordinary Raphael; the chambers are neutral again |
| UQ6 | UQ5, finish the game | The ending | *"...For once the record was all anyone had..."* (`unwitnessed`) |
| UQ7 | Leave the chambers by the Forest Exterior after killing him, never entering the foyer | Come back later | As UQ5 |
| UQ8 | After UQ1, low Sneak | Walk into the foyer | Raphael spots you and confronts you; leaving afterwards does not count as a getaway |
| UQ9 | Click Raphael instead of letting him spot you | - | The same conversation opens |
| UQ10 | Before Montserrat | Visit the chambers and foyer | Nothing changed: Raphael is the ordinary one and nobody confronts you |
| UQ11 | A save that started Torquemada's fight before this (`aftertorquemada`) | Walk into the foyer | Raphael spots you and **talks**, rather than fighting; the deal clears the hostility everywhere. The guards stay hostile until then |
| UQ12 | Refuse Raphael's deal (any save) | Click him | An **attack cursor**: you can hit him, and his guards fight |
| UQ13 | Refuse Raphael (any save), then later re-enter the foyer | Watch his four guards | They come at you **and attack**, with an attack cursor; they do not stop short and stand there |
| UQ14 | Any Inquisition guard turning on you: the foyer's armed four, Torquemada's chamber guards | Listen as they charge | Their own battle cries (*"For the Holy Office!"*, *"Confess, or die!"* and the like), about two charges in three; never Ernesto's (*"For Spain!"*, *"For my fair maiden Dulcena"*) |

## 0.99.45 - no dead ends

`tools/build_link_rot.py`, `docs/link-rot.md`. Every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| LR1 | Fish Monger, Port District: ask about fish, then *"Goodbye."*; and *"Goodbye."* from other questions | - | both say *"Farewell. Come again if I ever get some fish."* and end |
| LR2 | Fabrisse, Montaillou: *"I should go now."* at the start and on return | - | *"Au revoir!"* and the conversation ends |
| LR3 | Shakespeare, the love thread to 5: *"A poem? For me?"* | - | the sonnet begins (*"My mistress' eyes..."*) |
| LR4 | Marco Polo, after Jameson: *"Sorry, I don't have the time."* | - | *"Then live your life to the fullest..."* plays and he leaves, and the bridge still reaches the enchanter |
| LR5 | The Conspirator: *"Not right now, thanks."*, and *"No thank you, I don't drink."* on return | - | *"Until our paths cross again. Adios."*, no quest failure |
| LR6 | Cortes, the arm unfinished: *"Not yet..."* | - | *"Until the next time."* |
| LR7 | The Viola Organista, tuned: *"Examine the keys."*; *"What is your name?"* on return | - | the seven-key menu, and the melody works from it; his name |
| LR8 | Raymundo, as a tainted character with Barter 35: *"This town is full of merchants..."* at the bigotry line | - | *"I suppose you are right..."*, and the shop opens. Without Barter 35 the reply is not offered |
| LR9 | Inquisitor at the Port: *"I'm leaving."* from several nodes | - | the conversation ends |
| LR10 | Iapetus at Toulouse: any goodbye | - | the conversation ends, and no quest is given |
| LR11 | The Surrey vendor, siege: *"Nevermind. Goodbye."* | - | the conversation ends with no fight |
| LR12 | The Rogue Inquisitor: *"moving along"* as a friend, then as a stranger | - | a friend is let go; a stranger is attacked; neither hangs |

`tools/build_sibling_repairs.py`, `docs/sibling-replies.md`. Every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| TW1 | Shakespeare, on the second return line, with Shylocke persuaded: *"I convinced Shylocke to extend your debt."* | - | the quest completes and XP is paid the first time you say it |
| TW2 | Rhea at Toulouse, from *"Might makes right"*: *"Your philosophy sickens me."* | - | karma rises, as it does from her morality line |
| TW3 | The Demon, after *"a hell of a deal"*: *"You are a foul demon..."* | - | he answers the insult; the conversation does not just close |
| TW4 | The Bounty Hunter, after asking about Linripper: *"How many goblins have you killed so far?"* | - | he gives the count |
| TW5 | The Blacksmith, from *"what more"*: *"I've been told you can forge a Lion Shield."* | - | *Forge a Lion Shield* appears in the journal |
| TW6 | Guard Tomas, from *Other Questions*: report the goblins killed, the murder, and the spies | - | karma rises for each, as from his opening menu |
| TW7 | The Mayor of Montaillou, first time on Toulouse, ask only *"Is Montaillou in danger?"*; then talk to Esclarmonde | - | she offers the reply that marks Titan Village on the world map (it checks `Spoke to mayor about Toulouse`) |
| TW8 | The Weird Woman, after the shell game: *"You have the look of a witch..."* | - | *Find the Witch for the Inquisitor* advances |
| TW9 | The Conspirator, on return: take the ale; on another save take the bile; on a third refuse rudely | - | the ale or bile is given, and he remembers the drink or the insult |
| TW10 | The Fish Monger, holding the vodyanoi skull, from his name line: *"I have a vodyanoi skull to sell you."* | - | his shop opens |
| TW11 | The Spirit Council, at the wish's ending: *"I will see what I can do."* | - | the doomed knights' quest advances |
| TW12 | Lord Javier, first meeting, 1000 gold or more: donate | - | his faction warning plays first; accepting takes **1000** gold, not 2000; *"I need more time"* takes nothing |
| TW13 | The Viola Organista, tuned, on return: *"Goodbye."* | - | the organ hums and the conversation ends |

## 0.99.44 - aimed

`tools/build_wand_projectiles.py`. Every save, wands already carried included.

| # | Where | Steps | Pass |
|---|---|---|---|
| WJ1 | A Lightning wand, Wand Charges in the pack | Cast at an enemy | **A bolt is drawn** and strikes the enemy; the enemy takes the electrical damage, you take none; one charge gone, *"The wand discharges."* |
| WJ2 | A Spikes wand | Cast at an enemy | The spike flies and hits it: cold damage and the slow on the enemy, not you |
| WJ3 | A Poison Touch wand | Cast at an enemy | A poison spike flies to it; the enemy is poisoned over time, **you are not** |
| WJ4 | Fireball, Ice Storm, Insect Plague and Fire Circle wands | Cast at a group some distance away | The effect lands **where you aimed**, not round you, and hurts the enemies there |
| WJ5 | Any of WJ1-WJ4 with **no** charges | Cast | *"The wand has no charges left"*; the projectile may still be drawn, but it does no damage |
| WJ6 | One charge left | Cast twice as fast as the game allows | The first hits; the second does nothing |
| WJ7 | A Poison Ring wand | Cast | Unchanged: the ring round you |
| WJ8 | The real spells (Lightning Bolt, Fireball and so on) cast from your own skill | Cast | Unchanged |

`tools/build_venom_sac_ground.py`. Sacs dropped from now on.

| # | Where | Steps | Pass |
|---|---|---|---|
| VS1 | Kill a Snakebreed Venom until a sac drops | Look at it on the ground | **Green**, the Woodsman's Liver's shape |
| VS2 | Drop a Woodsman's Liver | Look at it on the ground | Still red |

## 0.99.43 - a dead man's ledger

`tools/build_shylocke_dead_debt.py`. SK1-SK2: every save. SK3-SK6: Shylocke killed after this, in a shop not yet entered.

| # | Where | Steps | Pass |
|---|---|---|---|
| SK1 | The Plains, a save that borrowed from Shylocke and killed him (`QuickSave`) | Reach the goons' ambush | The shakedown offers *"Shylocke is dead. I killed him myself."* |
| SK2 | Same | Take it | *"<The leader looks at the others...>"*; no fight, no gold taken, and after it the goons only grunt when clicked |
| SK7 | `QuickSave`, the ambush already sprung | Click the goon leader | *"You are back..."* also offers the claim, with SK2's result |
| SK3 | A new game: borrow, then kill Shylocke | Reach the Plains ambush | **No shakedown**: the plain robbery (*"Quickly! Give me 250 gold, or die!"*) |
| SK4 | Same | *"Who sends you?"*, *"Two hundred and fifty..."*, the guild reply, the eloquence reply | His death in every answer: *"Nobody, now..."*, *"There's nobody left to count it"*, *"tell her we were civil about it"*, and *"...that you work the road like common thieves"* |
| SK5 | Shylocke alive, never met or debt repaid | The robbery | The old lines, naming him alive. No dead-Shylocke reply anywhere |
| SK6 | Shylocke alive, owing him | The shakedown | No claim reply unless you hold Merchant Slayer from another merchant |

## 0.99.42 - the master comes

`tools/build_relican_summoned.py`. Every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| RB1 | La Calle Perdida, past the Montserrat task (`QuickSave`, whose Relican click is silent) | Click an undead guard, *"Summon your master. I would speak with Lord Relican."* | The guard's talk closes; Relican **walks** to you and stops in front of you; `5 Return Dialogue` opens when he arrives |
| RB2 | Same | Take the Montserrat report and the journal (NW4, NW5) | Both work from the summoned dialogue |
| RB3 | Same, a lackey (`How may I serve you, master?`) | The same reply | The same |
| RB4 | Same | Summon him from far across the street, or from behind a wall | If he has not arrived in 15 s the dialogue opens anyway, **once**, and he goes back to his own business |
| RB5 | After RB1 | Summon him again | He comes again and the dialogue opens again, once |
| RB6 | Before the Montserrat task | A guard's greeting | No summon reply; click Relican as usual |
| RB7 | An endgame map with these guards (`END GAME Calle Perdida`, the siege) | A guard's greeting | No summon reply |

`tools/build_diego_veteran.py`. Every save that has not had the fight.

| # | Where | Steps | Pass |
|---|---|---|---|
| DG1 | The Plains, *Eliminate Bishop Diego* taken from the Dark Inquisitors | *"The Dark Inquisitors have asked me to kill you..."* | He fights, and takes several times the hits he used to (100 HP, 150 AC); his Smite hits harder |
| DG2 | Helped instead, then recruited | Check his stats in the party | Unchanged: 35 HP base and his usual growth |

`tools/build_horde_champion_greets.py`. Wilderness maps not yet entered.

| # | Where | Steps | Pass |
|---|---|---|---|
| HG1 | The Plains as the Khan's Champion | Walk past the goblins, **shamans included** | None attacks |
| HG2 | Same | Hover a goblin, then click it | The cursor is **talk**; one of the three Champion lines shows over it |
| HG3 | Same | Click a shaman | *"The frogs croaked that you would come this way, Champion."* |
| HG4 | The Lake as the Champion | The shaman by the lake, left side | As HG1 and HG3 |
| HG5 | Not the Champion | Any band goblin or shaman | They fight, with the attack cursor, as before. With the Khan slain, the shamans attack slower too |

## 0.99.41 - the road north

`tools/build_ravine_mine_turns.py`. MT1-MT6: a `Ravine Cave West` not yet entered. MT7: every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| MT1 | Ravine Cave West from Scar Ravine, no goblin standing | Walk to Nurg at the mouth | The mouth archers hold fire; hovering Nurg shows **talk**, and clicking opens *"Far enough..."* |
| MT2 | Same | Take the fight (`70 combat`) | Nurg and every mine goblin attack, the deep posts included |
| MT3 | Same, a fresh visit | Hit one mouth archer instead | As MT2: the whole mine turns; hovering Nurg shows attack |
| MT4 | Arrive by the crystal teleport from the east cave, no standing | Fight the deep posts, then walk to the mouth | The mouth pack and Nurg are **already hostile** (the report's case). Hit a deep guard far from the mouth first, so this also tests whether the turn reaches goblins away from you |
| MT5 | First visit as a Chum, Blooded or Champion | Walk the whole mine, both ends | No goblin attacks; Nurg talks, and *"I wear the Khan's mark..."* still opens the mine |
| MT6 | Same, after MT5 | Hit any mine goblin | The whole mine turns |
| MT7 | Any save, Nurg's challenge | *"Then your people can decide."* | The fight reply now fires the shared turn before its combat orders |

`tools/build_sahar_road_north.py`. Every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| NW1 | Montserrat Level 2, Sahar's offer, any patron | *"<Take the ring.>"* | The world map shows the **Plains**; the patron's Montserrat quest completes and 2,500 XP is paid once. Talk to her again: no *"Which road north?"* |
| NW2 | A save past the ring (`buggednomontaillou`), back at Sahar with the ring | *"Which road north?"* | *"<She points with her chin...>"*; Plains enabled; the open Montserrat quest (here *seek out the Crown of Thorns*) completes with 2,500 XP. Talk to her again: the reply is gone |
| NW3 | After NW1 or NW2 | Travel to the Plains, walk through the Mountain Pass | Montaillou appears on the world map |
| NW4 | `buggednomontaillou`, Relican in Calle Perdida | *"Montserrat is lost..."* | His reply, then back to his greeting; the Plains is enabled. The reply does not show again |
| NW5 | Same, the journal carried | *"I took Sir Tomas de Vilanova's journal..."* | *"<He opens it...>"*; *Sir Tomas's Journal* completes, the book is gone, 500 XP |
| NW6 | Kill route, a Dark Wielder | Relican's greeting | No Montserrat report (Montgomerie gave it); the journal reply still shows while it is carried |
| NW7 | Peaceful route, Cedric, Raphael, Amir or Javier | Take the Montaillou reply | The Plains is enabled if it was not already |
| NW8 | Peaceful route, a Templar, Javier | Report Montserrat | *"...I see you wear the assassin's ring. I cannot say I approve..."*; the quest still completes as before, and the journal scene is unchanged |

`tools/build_montserrat_speakers_approach.py`. A Grove Exterior or Level 2 not yet entered.

| # | Where | Steps | Pass |
|---|---|---|---|
| MW1 | Montserrat Grove, up the road to the abbey gate | Walk into the gate area | The sentry appears and **walks** toward you; *"Far enough..."* opens when he stops, with him on screen and near |
| MW2 | Same, a fresh visit | Come at the gate from the other side (the abbey door) | He walks toward that side instead |
| MW3 | Montserrat Level 2, the sanctum, from Level 1 | Walk in | Sahar spawns, walks toward you, and *"1 too late"* opens when she stops |
| MW4 | Same, a fresh visit | Come in from the Grove's back door (east) | She walks toward the east side |
| MW5 | Either scene | Walk along the line between two quarters; and once, stand still the moment the speaker appears | The scene runs once, not twice. If the speaker is blocked, the dialogue still opens within about 5 seconds, once |
| MW6 | Sahar's first words | Walk in (MW3), then on a fresh visit click her instead of walking into the sanctum | Walking in: *"<She comes down off the reliquary's step to meet you...>"*. Clicked: vanilla's *"<She does not rise from the reliquary's step...>"* |
| MW7 | Delivered as a prisoner (the escort route) | Arrive at Sahar | The escort's own arrival plays; the quarters stay off and nothing fires a second time |

## 0.99.40 - whose cave it is

`tools/build_butu_heir_talks.py`. BH1-BH2: a `Ravine Cave East` not yet entered after Montserrat (the playtester's Autosave). BH3: every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| BH1 | Ravine Cave East after Montserrat, Hrargrub at the far end | Hover him | The cursor is talk, not attack; clicking opens *"1 the heir challenges you"* (`BU5`) |
| BH2 | Same | Take any route to `90 the book` and choose the book | The conversation runs as `BU13`-`BU15` describe |
| BH3 | Same | Pick the fight (`70 combat`) | He and the red goblins attack; hovering him now shows attack, and he can be hit and killed |

`tools/build_ravine_cave_arrival.py`. A `Ravine Cave East` not yet entered.

| # | Where | Steps | Pass |
|---|---|---|---|
| CA1 | Ravine Cave East, first entry **after** Montserrat, from Scar Ravine | Walk in and look around the entrance | Only red Butu goblins; **no Khan's goblin ever appears**, so nothing swaps out in view. Note if any red ones pop in after the screen is up |
| CA2 | Same, entering from the goblin hut side | As CA1 | As CA1: the hut entrance decides too |
| CA3 | First entry **before** Montserrat, no goblin standing | Walk in | The Khan's goblins, posts and the three arguers are there and attack, as `BU1` |
| CA4 | First entry before Montserrat as a Chum, Blooded or Champion | Walk the cave | The Khan's goblins do **not** attack; the argument still plays |
| CA5 | Same, after CA4 | Hit one goblin | The whole cave turns hostile, including goblins that spawn later |
| CA6 | CA3 or CA4, then reach Montserrat and come back | Enter | The cave is Butu's at arrival (`BU2`), the Khan's goblins gone |

`tools/build_butu_warriors_watch.py`. RW1-RW4: a `Ravine Cave East` not yet entered after Montserrat. RW5: every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| RW1 | Ravine Cave East after Montserrat | Walk from the entrance to Hrargrub without attacking | No red goblin attacks; you reach him and he talks (`BH1`) |
| RW2 | Same | Hover and click a red goblin | Talk cursor; one of four lines over him, e.g. *"The heir is at the back. Walk slowly, smooth thing."* |
| RW3 | Same | Hit one red goblin | The whole tribe and Hrargrub turn hostile; hovering any of them shows attack |
| RW4 | Same, a fresh visit | Talk to Hrargrub and choose the fight | As RW3: the tribe joins him |
| RW5 | Same, a fresh visit | Hand him the book (`BU15`) and walk the cave | The red goblins stay peaceful (`BU17`) |

`tools/build_butu_heir_rewrite.py`. Every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| HB1 | Ravine Cave East, Hrargrub, as the Khan's Champion | *"I am the Khan's Champion."*, then *"I will take it off."* | *"Know what that costs before you say it twice..."* names the traitor title, the Khan and Grumdjum; nothing has changed yet (`savecheck.py save latest`: Goblin Champion still held) |
| HB2 | Same | *"I take off his mark. (You lose the Champion title and become a Goblin Traitor.)"* | *"Good. <Red bows lower around you.>..."* then the book; the save now holds Goblin Traitor, and the Khan's Champion replies in the Warrens are gone |
| HB3 | Same, a fresh visit | *"Then I keep it."* / *"Let me think on it."* | The fight, or he lets you walk out; no perk change |
| HB4 | Same, after HB2 | Settle the book | Completes as `BU15`; no second Traitor message or error |
| HB5 | Any route | Read every line | Plain goblin voice, one stage direction at most, the Khan always *Plumdjum*; the opening is a claimant's, not a complaint |

## 0.99.39 - the order remembers

`tools/build_templar_killer_refused.py`. Trees and the new variable: every save. OR1: Esteban spawned after install (a Crossroads not yet entered).

| # | Where | Steps | Pass |
|---|---|---|---|
| OR1 | Crossroads, a new character | Kill Guard Esteban yourself, no contract | Character sheet shows the **Enemy of the Knights Templar** title |
| OR2 | Crossroads, goblin patrol leader | Take the contract, kill Esteban, *"He does not breathe..."* | Paid 450 as before; the title is granted |
| OR3 | Cathedral, Javier, after OR2 (or a save like the playtester's: contract taken, Esteban dead) | Talk to him, with or without the initiation started | *"Sir Esteban is dead."* is offered; no joining, donating or *"I have completed..."* reply appears |
| OR4 | Same | Take it | *"Spare me your words. The goblins at the crossroads boast..."*, then *"Then I will go."* ends it; every open Knights Templar Initiation quest shows failed (`savecheck.py save latest`: `Fixt Templar Order Refused` = 1) |
| OR5 | Same, after OR4 | Talk to him again | Neither refusal reply returns; no initiation reply; the cathedral and Templar questions still work |
| OR6 | Cathedral, Javier, a character who killed a Port District Templar and never took the contract | Talk to him | *"I would like to become an initiate."* opens *"You? The names of the brothers you cut down..."*; same exit as OR4 |
| OR7 | Armory, Sir Auric, a character from OR3 or OR6 | Ask about the order; return with Benito dealt with | No *"How can I become a knight?"*, no initiation task, no sewer or Benito turn-in |
| OR8 | Cathedral, Javier, a character with neither the title nor the contract | Walk the initiation from Auric's sponsorship to the knighting | Unchanged: every vanilla reply, and 0.10.3's *"Sir Esteban is dead."* if he died some other way |
| OR9 | A knighted character who then kills a Templar | Talk to Javier | No refusal reply; the Montserrat relic replies still show |

## 0.99.38 - each in their own way

`tools/build_jameson_compelled.py`. Jameson's lines: every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| JP1 | Ether plane, Jameson, with Relican's Necromancer title | Reach *"*If* I was properly motivated"* | *"I did not come to ask, ghost. The dead answer to me now. Raise the bridge."* is offered above the insult |
| JP2 | Same | Beg first, then look at the answers | The same reply is offered after *"Oh, be silent!"* |
| JP3 | Same | Take it, then *"Good. Now be silent."* | *"<The spirit jerks, as if on a chain.>..."*; the bridge piece moves as on the shame route; Karma drops by 50 (`savecheck.py save latest` before and after) |
| JP4 | Same, after JP3 | Talk to him again | `160` cannot be reached again: once the bridge is up, vanilla hides every *"There must be a way out"* that leads there, so the compel reply cannot be paid twice. *Reworded 0.99.60: it asked you to reach `160`, which cannot be done.* |
| JP5 | Ether plane, without the title | JP1 and JP2 | No compel reply; the vanilla answers only |

`tools/build_wasp_queen_name.py`. A `2 Montserrat/4 Animal Cave` not yet entered.

| # | Where | Steps | Pass |
|---|---|---|---|
| WQ1 | Grove, the wasp nest's deep west chamber | Hover and click the Queen; hit her | Quick status and the combat log say **Wasp Queen**, not Cursed Wasp |

`tools/build_display_name_leftovers.py`. NL1-NL2: a `Ravine Cave East` not yet entered. NL3: any sac dropped after install.

| # | Where | Steps | Pass |
|---|---|---|---|
| NL1 | Ravine Cave East, Butu's warbands | Hover a band's leader; hit him | **Butu War Leader**, not Goblin Striker |
| NL2 | Same, Hrargrub | Hover and talk to him | **Hrargrub** in quick status and the conversation |
| NL3 | Anywhere Snakebreed Vipers are | Kill vipers until one drops a Venom Sac | It lies on the ground as the Woodsman Liver, not the Lava Troll Hide; picked up, its inventory picture is unchanged |

`tools/build_companion_power_growth.py`. Every save: a new game arms it when a companion joins, an existing one when you open any companion's orders.

| # | Where | Steps | Pass |
|---|---|---|---|
| CW1 | Existing save, a companion in the party | Open the companion's orders once, then save | `savecheck.py save latest` shows `Fixt Companion Power Watch=1` |
| CW2 | Same, after CW1 | Gain a level | The usual growth balloon, and the combat log adds *"<Your companions grow more dangerous, each in their own way.>"* once, not once per companion |
| CW3 | Same, any melee companion | Note their hits on one enemy type in the combat log, gain several levels, note again | Hits are about 5% larger per level (10% for Lost Knight and Joan). **The floor every signature sits on**: if hits do not grow, damage percent does not reach companions |
| CW4 | Fang or Ernesto | Watch a fight before and after several levels | Visibly faster swings |
| CW5 | Goblin Girl or Grumdjum | Hit a non-undead, non-snake enemy after a few levels | Poison damage appears in their hits in the combat log |
| CW6 | Fernand, Cervantes or the Knight of Saladin | Several levels in, a long fight | More critical hits than before, with bigger numbers. The weakest lever per point: if crits stay rare, raise `CriticalChance` in the can |
| CW7 | Lost Knight | Hurt him, then let him fight | His health climbs as he lands blows |
| CW8 | Grace | Let enemies hit her | Her attackers take damage back |
| CW9 | Joan of Arc | Let enemies hit her several levels in | Her attackers sometimes burn (fire damage in the log); more often as levels pass |
| CW10 | The War Golem, Diego, Darsh | Several levels | The Golem's shock and Smite's shock (Diego) or fire (Darsh) part grows faster than the rest |
| CW11 | Ernesto | Several levels, same enemy | He misses less. His hit roll is two-handed, which his old growth never raised |
| CW12 | New game | Recruit any companion and gain a level, without opening the orders | CW2's log line appears: the join script armed it |
| CW13 | Any companion, a few levels after CW1 | *"How are you holding up?"* | After the usual lines, theirs only: *"Weapon damage: N%."* and their signature (*"Attack speed"*, *"Poison on each blow"*, *"Critical strikes"*, *"Life drain"*, *"Returns N% of physical damage"*, *"Burns attackers"* / *"Burn damage"*, or *"Fire power"* / *"Shock power"*). The numbers climb with each level. Before any growth: none of these lines (`build_companion_report_signature.py`) |

## 0.99.37 - promises the spirits were made

`tools/build_pedro_drops_lever.py`. A character who has not yet entered La Calle Perdida.

| # | Where | Steps | Pass |
|---|---|---|---|
| PV1 | La Calle Perdida | Do not ask Pedro for the lever. Activate Relican's ring, then kill Pedro | A small lever (`Rod Switch working Calle Top Island`) lies by his body. Use it on the northern island's switch: the rock moves into a bridge and the Lost Soul's island can be reached |
| PV2 | Same, Inquisition route | Bring the Inquisition in instead, without the lever, then kill Pedro | As PV1 |
| PV3 | Same | Try the switch, ask Pedro for the lever (*"Have you found a small lever around here?"*) and take it. Then kill him | He drops no second lever |
| PV4 | Same | Attack Pedro before ever talking to him, and kill him | He drops the lever |

`tools/build_goblin_standing_by_title.py`. Goblin standing follows the title perks. Cans and the Khan's tree: every save. The Warrens greeting (GW2): a Warrens not yet entered.

| # | Where | Steps | Pass |
|---|---|---|---|
| GW1 | Goblin Warrens, the reported quicksave | Load it (Goblin Champion title, a Wielder). Talk to the Khan | *"Great Khan, I would serve the Horde again. What does the war need?"* is offered and leads to the Esteban task (*"...beginning with that fool Guard Esteban"*) |
| GW2 | Goblin Warrens, new game | Bring the Khan the Everlasting as your first goblin service, then talk to him again | The journal shows Goblin Champion and the combat log the Champion bonuses (Sneak +30, Poison Resistance +35). His greeting is *"...The Everlasting is mine because you brought it to me..."*, and the Horde-again reply is offered |
| GW3 | Any goblin service | Swear to the Wielders (or Templars, Inquisition, Saladin) first, then do a goblin service | You keep your order (the journal and Cedric/Javier/Raphael/Amir treat you as before) and gain the goblin title. No goblin stat package is applied |
| GW4 | Same, unaffiliated | Do two goblin services without joining any order | Chum, then Blooded, each with its bonuses; the log withdraws Chum's package as Blooded's lands |
| GW5 | Goblin camp, a Champion | Side with Butu's heir | You become a Goblin Traitor (Fallen Champion if unaffiliated, title only if sworn). The goblin camp no longer greets you as a friend, and the Khan does not appear at Alamut |
| GW6 | Alamut, Desert Sprawl | A Goblin Champion sworn to an order, the Khan alive, not Butu's side | Rumjun Khan is there and offers to come with you (*"Hello, Goblin morsel..."*). Without the Champion title he is not |
| GW7 | Ending | GW6's character finishes the game | The order's own epilogue slide plays, not the Horde's |

`tools/build_vault_guard_fought.py`. The door man's spawn: a thieves' den not yet entered. Skulker and the door man's lines: every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| VG1 | Thieves' den, with companions, not a Thief Friend | Walk up to the vault door man | Your companions do not attack him. He talks (*"Halt! This area is off limits to outsiders."*) |
| VG2 | Same | Slip past him (Sneak 35), take the strongbox, bring it to Skulker | Skulker pays 500 (the quiet offer) |
| VG3 | Same | Hit him once (force attack), then talk to him | Only *"Then I am no outsider..."* and *"My mistake..."* are offered. Your companions now fight him |
| VG4 | Same | Talk past him, then let a companion hit him before you reach the vault; take the box to Skulker | Skulker pays 400, not 500 |
| VG5 | Same | Pick the fight reply instead | He and the den fight as before; Skulker pays 400 |

`tools/build_relican_sceptre_at_ask.py`. Relican's lines, the journal and the Crude Sceptre: every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| RX1 | La Calle Perdida, a Dark Wielder initiate | Carry the lifeless Sceptre (from DaVinci's secret chamber) when Relican first asks for it | *"I have the Sceptre, but it is a dead thing..."* is offered right there. He answers *"Empty. Amontep's darkwood..."* and names the enchanter under the well |
| RX2 | Same | Choose *"Do it yourself, then."* | His crude bind (*"Empty? Then it is fortunate you brought it to a necromancer..."*), your Sceptre becomes the **Crude Sceptre of Bone** (+1, not +2, to each Thought and Tribal discipline on the sheet when equipped), Karma drops by 25, Create a Rod of Bone completes, and he moves on to the Herbalist. The scepter XP is paid once, when you answer him |
| RX3 | Same | Choose *"I will take it to the enchanter."* instead | The conversation ends with the Sceptre still lifeless. The journal entry now says a mad enchanter beneath the well could bind it, or Relican will. The ether plane's binding (MR rows, EB rows) and Relican's return-dialogue bind both still work |
| RX4 | Same | Ask *"Tell me more about this Sceptre."* first, carrying the lifeless one | The same *"dead thing"* reply is offered on the lore node, with the same two choices |
| RX5 | Same | Carry the spirited Sceptre when he asks | *"I already have the Sceptre"* completes Create a Rod of Bone in the journal; the XP is paid once, at the Herbalist task |
| RX6 | Same | Carry no Sceptre | *"I will find the Sceptre."* as before |
| RX7 | Same | Take the quest with the lifeless Sceptre, leave, and choose Relican's return-dialogue *"dead thing"* reply | As RX2: the Crude Sceptre, -25 Karma, the quest completes |
| RX8 | Ether plane | Have the Enchanter bind it instead (the pact, MR rows) and hand it to Relican | The full **Sceptre of Bone** (+2 to each discipline), no Karma from the bind itself; *"I have recovered the Sceptre of Bone."* completes the quest |

`tools/build_enchanter_pact_offers.py`. The Enchanter's lines: every save. All rows need the Dark Wielder initiation started.

| # | Where | Steps | Pass |
|---|---|---|---|
| EO1 | Ether plane, the Enchanter | The bargain (Barter 35): reach *"I shall let you live..."* | *"My word was true, and I can do better than words..."* is offered beside *"Very well. Goodbye."*. It leads to the pact; he stays peaceful whichever you answer at *"Name this necromancer..."* |
| EO2 | Same | The crystal argument (no skill): reach *"I shall grant you your life to test your theory..."* | The same pact reply is offered. Take it and refuse at *"Name this necromancer"*: you still have the Amulet of the Trapped Spirit |
| EO3 | Same | The lie (Speech 35, then 45): reach *"What can be done?!"* | A third answer, *"There is one who could put you out of their reach..."*, leads straight to *"Relican. The name is younger than this prison..."* and the pact. He does not kill himself, and is peaceful afterwards |
| EO4 | Same, after EO1-EO3 | Finish the pact | The MR rows' consequences (Karma, Marco, the boots, Jameson for a Templar) and the Ring, as from his second conversation |
| EO5 | Same, not a Dark Wielder initiate | EO1-EO3's moments | No pact reply anywhere; the vanilla answers only |

`tools/build_machiavelli_pays_once.py`. The payment: every save. The return greeting (MV3): a Montaillou inn not yet entered.

| # | Where | Steps | Pass |
|---|---|---|---|
| MV1 | Montaillou inn, Machiavelli saved in Barcelona | Talk to him | *"I am a man of my word..."*, 500 gold, then his warning about the Old Man |
| MV2 | Same | Talk to him again, several times | No more gold |
| MV3 | Same, new game | Talk to him after MV1 | *"You again. I pay my debts once..."*. The ring and Montserrat replies are still offered when they apply |

`tools/build_djinn_crystal_after_pass.py`. The Dream Djinni's plane: a dream not yet entered.

| # | Where | Steps | Pass |
|---|---|---|---|
| KC1 | Dream plane | Pass the physical trial (all four waves), then leave through the yellow crystal | You wake in the Gate District. Amir treats you as a Favored One (*"Favored one"* greeting and his Montserrat replies), not as someone to retake the trial |
| KC2 | Same | Pass the riddle trial, then leave through the crystal | As KC1 |
| KC3 | Same | Use the crystal mid-fight, before winning | A failure, as before: Amir offers the retake |
| KC4 | Same | Fail once (KC3), retake, win the fight, leave by the crystal | As KC1: the earlier failure is cleared |

`tools/build_ether_plane_reckoning.py`. The ether plane under La Calle Perdida: a plane not yet entered (Marco's greeting, Jameson's whisper). The Enchanter's, Marco's and the boots' lines reach every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| MR1 | Ether plane | Get Jameson and Marco to build the bridge, refuse Marco's boots, then spare the Enchanter (the crystal argument: *"I have come to tell you how you can escape this place."*). Go back to Marco | He opens with *"I felt you cross my bridge, traveler..."*. Answer *"He has suffered enough here..."* and his usual conversation follows, boots offer included. Talk again: his normal greeting |
| MR2 | Same, wearing his boots | Take the boots first, then spare the Enchanter | As the conversation closes the boots say *"He lives, then. Well..."*. Nothing else changes |
| MR3 | Same, a Dark Wielder initiate, boots in the pack (not worn) | Spare him, talk to him again and make the pact (*"He will have your service..."*) | The boots say *"No. I will walk a thousand leagues with you..."*. Marco Polo's Boots are gone and a pair of **Walking Boots** is in your pack (no bonuses, *"Ordinary walking boots, well travelled and empty..."*). Karma down 50 |
| MR4 | Same as MR3, **boots worn** | Make the pact | **The row the swap is about.** Either the worn boots are replaced by Walking Boots, or they stay on and **no** Walking Boots appear. Never both pairs. Report which: if they stay, the swap needs the perk fallback |
| MR5 | Same, no boots taken | Make the pact, then go to Marco | He opens with *"You gave him a master..."*; the only answer is *"Then stay here with him."*, and every later click gives the same. No favour, no boots |
| MR6 | Same, a Templar | Make the pact, then walk to the exit crystal | A whisper: *"<A voice, barely there.> So. I gave up my voice for that bridge..."*, once |
| MR7 | Same, not a Templar | As MR6 | No whisper |
| MR8 | Same, after MR3 | Walk to a map where Marco would comment (the Mountain Pass, Alamut, Montaillou) | Silence: the Walking Boots are not his |

## 0.99.36 - the summit's question

`tools/build_summit_saladin_first.py`. A character who has not yet been to the Cathedral.

| # | Where | Steps | Pass |
|---|---|---|---|
| SS1 | Temple District, then Gate District | Be knighted by Lord Javier. Then pass the Dream Djinni's trial, either test, and accept Amir's invitation (*"Of course, I will accompany you."*) | The Cathedral scene runs Javier's welcome to **Amir and the Knights of Saladin** (*"Amir, we are honored..."*), continues to Amir's lines and ends, and control returns. It does not stop after Javier's first line |
| SS2 | Same | After SS1, check the journal and talk to Amir | The Saladin route continues (Travel to Montserrat) |
| SS3 | Cathedral, Templar only | A Templar who never did the Djinni's trial: take Javier's route to the Cathedral | The Templar summit plays as before |
| SS4 | Cathedral, Saladin only | A Saladin initiate with no other faction: accept Amir's invitation | The Saladin summit plays as before (0.80.1's `SA` rows) |

## 0.99.35 - the Bonecaller's swing

`tools/build_attack_clips.py`. Creatures spawned after install: a map already entered keeps its Bonecaller.

| # | Where | Steps | Pass |
|---|---|---|---|
| AC1 | Doomed Plateau, a map not yet entered | Fight the Bonecaller in melee range | It swings (two different swings over a few attacks). No **GRANNY MODEL** image at any point **FAILED** (bot, 2026-12-30, cyplay2 CY12/CY14 frames): after the turn he shows **GRANNY MODEL** for as long as he fights, from the first frame after node 20 until he dies. The turned save holds him in a `CTemporaryTaskAI` waiting for `CPlayAnimationAction finished`, `Cur Sequence=Spellcast`, his own attack AI parked inside it. Probe (`ggprobe`, same day): that save loaded and watched 60 s with him 70 units from the player shows no placeholder, so the parked task is not it; parked, he never swings. Lead: `Sequence Name=OneHandedSwing` relies on a prefix match across an underscore that no vanilla file uses (vanilla's `Attack` reaches `Attack01`, and `OneHandedSwing_01` is the only underscore clip in the game); an exact clip name (`Attack01`, Vodyanoi Cave Super) is proven  **PASSED** after the fix (bot, 2026-12-30, `cyswing`): weapon `OneHandedSwing_01`, fresh spawn, same strike watch, 0 of 75 frames with the placeholder while he fought and raised |
| AC2 | Same | Let it hit you | Its swings deal damage; the combat log shows its hits |
| AC3 | Same, Tough and Super tiers (higher party mojo) | As AC1 | As AC1 |
| AC4 | Nostradamus, the Hujark General | Turn him hostile and stand next to him | He plays a casting gesture when he attacks, never the **GRANNY MODEL** image. Note whether his blows deal damage (unknown before testing) |

## 0.99.34 - with thanks

`tools/build_credits.py`. Every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| CZ1 | Main menu | Open the credits, or finish the game | After Interplay's team, a **Lionheart Fixt** section: *Restoration, Implementation and Design*, Eric Heitmuller (EricHype); then *Bug Reports and Playtesting* with ten names; then a thanks to Litmanen |
| CZ2 | Same | Watch to the end | The third-party logos (Bink, Pixomatic, Granny, zlib, Alienware) and the closing Lionheart logo and copyright still follow. Nothing of the original credits is missing |
| CZ3 | Same | Read the headers | Formatted like the original roles: header and role lines underlined, names centred |

## 0.99.33 - the playtester's list

### The Priestess has a body (issue #15)

`tools/build_priestess_model.py`, art from `tools/paint_priestess_skins.py`. A model, so it reaches every save, but only
creatures spawned after install use it. The Priestess model was the base Terror, copied, with no spell-casting clip.

| # | Where | Steps | Pass |
|---|---|---|---|
| PZ1 | English Shrine, `05 Exalted Chambers` (or `06`-`10`), any Priestess tier | Look at her | A woman in a navy robe with a gold yoke, a gold front panel and copper belts, under a navy hood edged in gold. **Not a Terror** |
| PZ2 | Same | Let her cast, several times | She plays a casting animation every time. **No "GRANNY MODEL" placeholder, no crash.** This is the row the fix exists for |
| PZ3 | Same | Fight her to death, and let her be hit along the way | Hit and death animations play. She does not freeze in a T-pose |
| PZ4 | **Regression**, Barcelona, any street with townswomen, after PZ1 in the same session | Look at the townswomen | They still wear their own clothes. The copy is named `Priestess` in its manifest's `Body` slot and its `Short Name`, so nothing should tie the two; if a townswoman shows the navy robe, report it |
| PZ5 | `05 Exalted Chambers`, the Druid Master | Look at her | **Unchanged**: she has always used the male Priest model, and this does not touch her |

### Isabella stays away once she has confessed (issue #15)

`tools/build_isabella_confessed.py`. Reaches a save that has not yet entered `01 Outside Shrine`.

| # | Where | Steps | Pass |
|---|---|---|---|
| IC1 | Port District, the Morales murder solved | Get Isabella to confess (Speech 40, *"against England"*), then reach `01 Outside Shrine` | **She is not there.** No ambush at the entrance before Sir Roger Templeton |
| IC2 | Same character | Tell the ghost of Morales, then reach the Shrine | Still absent. The quest completing does not bring her back |
| IC3 | **Regression**, report her to the Duke instead | Reach the Shrine | Absent, as before |
| IC4 | **Regression**, keep her secret | Reach the Shrine | She is there and friendly (*"First you spared me in Barcelona..."*), and can join |
| IC5 | **Regression**, take her bribe, or never solve the murder | Reach the Shrine | She is there and hostile (*"I will settle the score with you"*), as before. Only the arrest routes changed |

### A peaceful Enchanter lets you leave (issue #15)

`tools/build_ether_exit.py`. Reaches a save that has not yet entered `TrappedEtherPlane`.

| # | Where | Steps | Pass |
|---|---|---|---|
| EP1 | The trapped ether plane, the Enchanter met | Win the contest (*"Very well. I shall see if I can open the portal..."*) | The crystal's sound plays as he calms. Click the `Teleporter Crystal`: it takes you out |
| EP2 | Same | Barter with him instead (`45 Barter 3`) | Same: the crystal works |
| EP3 | Same | Make the Fixt pact for Relican | Same: the crystal works, and the pact still holds (he is not hostile) |
| EP4 | **Regression**, same | Kill him instead | The crystal works, as before. No doubled sound or second teleporter |
| EP5 | **Regression**, Marco's route | Take Marco's portal out before meeting the Enchanter | Works as before |

### Relican asks about Leonardo once (issue #15)

`tools/build_relican_davinci_gates.py`. A tree, so every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| RV1 | La Calle Perdida, a Dark Wielder who has started Relican's tasks | Ask *"What of Leonardo...?"*, then *"I will go to him."* | The quest starts. Talk to Relican again: **the Leonardo question is gone** |
| RV2 | Same, after turning Leonardo (he gives his word) | Report *"Leonardo will not stand against you..."* | The quest completes and pays XP, once. Talk again: the report reply is gone, and the Leonardo question has not come back |
| RV3 | Same, Leonardo refuses instead | Report *"Leonardo refused you..."* | The quest completes, once. Talk again: neither reply is offered |
| RV4 | **Regression**, never asked about Leonardo | Talk to Relican | The Leonardo question is offered |

### Relican still talks after Montserrat (issue #15)

`tools/build_relican_after_montserrat.py`. The click reaches only a game that has not yet reached La Calle Perdida
(Relican is a spawned creature); the Church gate reaches every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| RM1 | La Calle Perdida, a **new game**, the Dark Wielder tasks done up to Montserrat | Click Relican | *"Greetings, dark brother. What do you seek?"* opens. Before this release the click did nothing |
| RM2 | Same | Pick *"Tell me more about the tasks."* | The tasks recap still works |
| RM3 | Same, with Leonardo turned or refused but not yet reported | Click Relican | The Leonardo report is offered and pays once (`RV2`/`RV3`) |
| RM4 | Same | Look for *"Let us talk about the events that transpired in the Church."* | **Not offered**, once its quest is complete. If it appears and pays XP again, report it |
| RM5 | **Regression**, before Montserrat | Click Relican, and again after talking once | First click: his opening; later clicks: the return dialogue, as before |

### Relican is in one place after the takeover (issue #15)

`tools/build_relican_one_place.py`. The ring route reaches a game that has not yet entered La Calle Perdida; the tree
route reaches every save, the next time the player says Goodbye to Relican or asks about his tasks.

| # | Where | Steps | Pass |
|---|---|---|---|
| RO1 | A **new game**, the ring used in La Calle Perdida | Travel to Slave Pit Exterior | **No Relican there.** He is only in La Calle Perdida |
| RO2 | A save **already past** the ring, Relican still at the Slave Pit | Talk to Relican in La Calle Perdida, end with *"Goodbye."*, then travel to Slave Pit Exterior | He is gone from the Slave Pit |
| RO3 | Same as RO2, a fresh copy | Ask *"Tell me more about the tasks."* instead, then go | Gone as well |
| RO4 | **Regression**, double-cross Relican (refuse the ring) | Return to Slave Pit Exterior | He is there and attacks (*"You have betrayed the wrong person!"*), as before |
| RO5 | **Regression**, after RO1 or RO2 | Carry on the Dark Wielder tasks in La Calle Perdida | Relican there still talks and gives tasks |

### Montserrat's assassins pay XP (issue #15)

`tools/build_montserrat_assassin_xp.py`. A can edit: reaches assassins spawned after install.

| # | Where | Steps | Pass |
|---|---|---|---|
| AX1 | Montserrat, any assassin of the invasion | Kill one, and read the combat log | **152 XP.** Before this release, nothing |
| AX2 | Same | Kill a Tough and a Super | 152 each, the same as the base tier, as vanilla families do |
| AX3 | **Regression**, the Wounded Assassin in the hall | Kill him instead of sparing him | **No XP**, deliberately |
| AX4 | **Regression**, the snakebreed in the same fights | Kill some | 111 or 152, unchanged |

### Allied Hujark are talked to, not fought (issue #15)

`tools/build_hujark_allies.py`. Reaches act 5 maps not yet entered.

| # | Where | Steps | Pass |
|---|---|---|---|
| HA1 | Act 5, sided with the Hujark | Hover over and click a Hujark warrior | A **talk** cursor, and he shouts a battle cry (*"Death to the Druid invaders!"*, *"Nostradamus, we shall save you!"*...). He is not attacked |
| HA2 | Same, a fight with the English nearby | Cast an area spell (Fire Circle, Ice Ring) over Hujark and English together | **The row that decides this release.** The English are hit; the Hujark are not. If the Hujark still take damage, report it: area spells are not filtering on `Enemy` |
| HA3 | Same, with companions | Watch a fight | Your companions fight the English and leave the Hujark alone |
| HA4 | Same | Force attack (K) one Hujark | He fights back, and passage is revoked: on later maps the Hujark spawn hostile, and the ones already standing can be clicked to attack again |
| HA5 | Huko's safe conduct (bought), not allied | Click a Hujark | The same talk cursor and battle cry: safe conduct stands them down too |
| HA6 | **Regression**, no deal with the Hujark | Click one | He fights, as before |
| HA7 | Allied, a map with Hujark acolytes | Watch the log | The ward message may still show. It only matters while they are hostile |

### Calmed snakebreed can be force-attacked, and then all turn (issue #15)

`tools/build_snakebreed_truce.py`. Reaches Montserrat maps not yet entered.

| # | Where | Steps | Pass |
|---|---|---|---|
| SX1 | Montserrat, a route that calms the snakebreed (Grove, Druid Council 1 or 2) | Hover over and click a calmed one | A **talk** cursor and the same *"sentry passive"* line as before. He is not attacked |
| SX2 | Same | Force attack (K) one | **Every snakebreed on that map turns hostile** and comes for you, not only the one hit. Before this, K did nothing |
| SX3 | Same, after SX2 | Click any of them | An ordinary attack, as with any enemy |
| SX4 | Druid Council 2, Sahar's word given | Force attack one | `truce broken` as before, **with** its karma penalty: you broke your word |
| SX5 | Druid Council 2 or 1, calmed **without** a word given | Force attack one | All turn, and **no** karma change (`KM5`) |
| SX6 | **Regression**, the Grove gate parley | Attack a snakebreed during the sentry's parley | `sentry draws` as before: the garrison comes back and the gate packs spawn (`TR1`) |
| SX7 | **Regression**, `4 Undercroft` | Play through the cellar | Unchanged. One field was respelled to vanilla's `Categories to add`, and the creature it touches now really gains its category, if it did not before |

### The Hujark war is half as crowded (issue #15)

`tools/build_hujark_war_thinning.py`. Reaches act 5 maps not yet entered. 38 of the 99 English twins stay off.

| # | Where | Steps | Pass |
|---|---|---|---|
| HT1 | Act 5, sided with the Hujark, `02 Clan of the Hand A` | Walk the map | Some Hujark camps are fighting English soldiers; others have **no English at all** and the Hujark simply stand guard. Roughly every other camp |
| HT2 | Same, the caves (`07`-`09`) | Listen | Noticeably quieter than before. **Judge it**: if it is still a wall of screaming, say so |
| HT3 | Same | Fight through to the seer | The act still plays as a war: there are English to fight on every map but the seer's room |
| HT4 | **Regression**, `05 Nostrodomus Demesne` | Reach the seer on the Hujark route | His scene plays as before; the room's English twin is untouched |
| HT5 | **Regression**, side with the English, or with nobody | Play act 5 | Unchanged: the twins never spawn on those routes |

### An imported goblin title climbs no further (issue #15)

`tools/build_goblin_rank_guard.py`. A can edit, so every save, the next time a goblin service completes. Adds a 131st
derived attribute, `Fixt Goblin Ladder This Game`, not exported.

| # | Where | Steps | Pass |
|---|---|---|---|
| GZ1 | A **new** character | Serve the goblins through all three ranks | Chum, then Blooded, then Champion, each once, as before |
| GZ2 | Export GZ1's character as a **Chum** (or higher) and start a new game with it | Note the perk sheet and stats, then complete a goblin service | **No new rank, no second Goblin Chum perk**, and the stats do not rise. The title and bonuses carried in are kept |
| GZ3 | Same imported character | Join Butus's line (the traitor route) | No Goblin Traitor perk is granted in this game |
| GZ4 | **Regression**, a new character on the traitor route | Join Butus's line at each rank | The traitor perk and faction as before |
| GZ5 | **The export facts.** Export a Chum and re-import, before any service | Read the character sheet | Note whether poison resistance and carry weight came across, and whether a goblin faction is shown. Record it in `engine-notes.md`: it settles what export keeps |

## 0.99.32 - momma's pie

`tools/build_goblin_girl_pie.py`. A tree, so every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| PI1 | Goblin Warrens, the woodcutter dead, his liver carried, the Goblin Girl met | Talk to her, give her the liver | After *"Don't leave town, I'll be right back!"* the conversation closes and the screen fades to black for about two seconds. It fades back up and she opens *"Here, I baked you a pie..."* on her own, with no click |
| PI2 | Same | Take the pie, by either the plain reply or the PE/Outwit one | The pie is in your inventory, once |
| PI3 | Same, after PI2, turning down her follow offer | Click her again, and once more after leaving the map and coming back | Both times *"You came back! Did you eat the pie yet?..."*, never *"How many innocents did you kill?..."* |
| PI4 | Same | Pick *"Right behind me, then."* in that greeting | She joins the party |
| PI5 | A save that already had the pie before this release, the Goblin Girl not following | Click her | *"How many innocents..."* once more. Its first reply is *"I have your pie already, remember?"*, and *"I pulverized him..."* is gone. That reply leads to the after-pie greeting, and the next click opens that greeting directly |
| PI6 | **Regression**, the woodcutter dead and no liver given | Click her | *"How many innocents..."* with the liver reply, the pulverized excuse and the rejection, as before. No *"I have your pie already"* |
| PI7 | **Regression**, after PI3 | Provoke the goblins into a fight | She can still be attacked with force attack |

## 0.99.31 - the last snake counts

`tools/build_mach_snakebreed.py`. Reaches a House of Ilk not yet entered.

| # | Where | Steps | Pass |
|---|---|---|---|
| MK1 | House of Ilk, Machiavelli's quest accepted, the ambush sprung | Kill the leader (the tough one nearest the door) **first**, then the other three | When the last one falls, Machiavelli's click opens *"Thank you for saving me, you have certainly earned your payment."* (`200`), not *"Help me! Stop these assassins!"*, and the reward and quest completion follow |
| MK2 | Same, a fresh try | Kill the leader **last** | The same: `200`, reward, quest complete |
| MK3 | Same | Click Machiavelli while one snakebreed still lives | *"Help me! Stop these assassins!"* as before. The quest does not complete early |
| MK4 | **Regression** | Let Machiavelli die in the fight | The quest fails as before, and no reward is paid |

## 0.99.30 - the questions stay

`tools/build_renaldo_return.py`. A tree, so every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| SY1 | Inquisition Pit3, Renaldo in the stocks, his brother's quest active | Talk, leave at once, talk again | The return line *"I beg you...Help me leave this place!"* offers the quest reply **and** Eastern Knights, Who are you, Why are you locked up, the ribs, and Goodbye |
| SY2 | Same, holding the potion | Return conversation | *"Your brother sent me to free you."* is there and still frees him |
| SY3 | Same, before meeting the brother | Return conversation | *"I'm still looking for your brother..."* is there, as before |
| SY4 | **Regression** | Press Escape in the return conversation | The same reply it picked before this change |

## 0.99.29 - the shaman's boon

`tools/build_faust_cam.py` (DC, an Inquisition Pit3 not yet entered), `tools/build_rakeb_shop.py` (RK, every save).

| # | Where | Steps | Pass |
|---|---|---|---|
| DC1 | Inquisition Pit3, Faust freed from his cell and sent to the Daeva of Pain | Watch the scene | The view settles above where it used to. The Daeva's *"What a fool! Power corrupts..."* is readable from its **first line**, top edge on screen |
| DC2 | Same scene | Watch Faust's line before it | *"I have done as you requested..."* and Faust himself are still on screen |
| DC3 | **Regression** | Let the scene finish | The Daeva teleports away and the camera returns to the party as before |
| RK1 | Goblin Warrens, eyes quest done with the Barter reply | Talk to Rakeb again, any later visit | *"We hope the items have served you well..."* now offers *"I would like to buy some items."*, and it opens the shop |
| RK2 | The first time the shop opens after install | Look at the stock | About a second's pause, then **magic** stock: potions, scrolls, rings or amulets or wands, a few weapons and armour. No plain Battle Axe |
| RK3 | Close and reopen at once | Compare | The same items, not a fresh roll |
| RK4 | Eyes turned in **without** Barter (125 gold) | Talk to him again | No buy reply, as vanilla: the shop is the Barter reward |
| RK5 | An existing save that already bought from him | Reopen | The new stock replaces the old on first open |

## 0.99.28 - the champion goes home

`tools/build_ernesto_slide.py`, then `tools/build_epilogue_stage.py`. The slides and the stage reach any save that has not
reached the end; Ernesto's death is recorded from his next join or rejoin, or in a Lake not yet entered.

| # | Where | Steps | Pass |
|---|---|---|---|
| ER1 | Finish the game with Ernesto alive, having travelled with him | Watch the end slides | After Fang's slot, Ernesto stands on the stage and *"Ernesto went home to Barcelona, as he had always meant to..."* plays |
| ER2 | Ernesto died in your party | Finish the game | *"Ernesto died in a bout he had never been told was real..."* instead |
| ER3 | Never freed him, or freed him and sent him home | Finish the game | No Ernesto slide, and the series runs straight on to the next one |
| ER4 | An existing save with Ernesto in the party | Dismiss and re-invite him, let him die, finish | ER2's slide, not ER1's |
| ER5 | **Regression** | Finish with Fang and the Golem | Their slides and figures are unchanged, and the series reaches the credits |

## 0.99.27 - Felipe fights back

`tools/build_woodcutter_fixes.py` (`build_lie`), `tools/build_gate_greeting.py` (`build_darsh`). Both dialogue, so every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| FK9 | Felipe, after striking or handing over his daughter, Speech 40 or more | *"I searched the forest and found nothing. I am sorry. <Lie>"* | *"<His shoulders drop.> Then she is gone. Thank you for looking. Few strangers would have."* Next visit he greets you as a friend, and the Darkwood is still on offer |
| FK10 | The same, Speech under 40 | The same lie | *"<He looks at you a long time.> You are lying. It is all over you..."*; next visit is the angry greeting, as FK1 |
| FK11 | **Regression**: the confession | *"I am the reason she did not come home."* | Still `31 she never came home`, as FK1 |
| FK12 | Woodcutter Forest **not entered yet**, level 8-10 with companions, on Rakeb's eyes quest | Fight Felipe | A real fight: about 150 HP and armor 140, so it takes several rounds, and his axe lands for 5-12. He can still be beaten without dying |
| FK13 | The same, a level 5 character alone | Fight Felipe | Hard but survivable with potions; if it is not, his numbers are too high |
| FK14 | FK9-FK11 | Read his answers | Neither node 31 nor 34 mentions the cave; both end with *"Begone..."* |
| GG4 | Mongol Camp, welcomed, Darsh quest active | At the gate greeting, *"I have come to find Inquisitor Darsh."* | *"<The guard shrugs.> The priest? He sits in our pens. The shaman Rakeb set his price..."*. The camp does **not** turn hostile, and later crossings are silent |
| GG5 | **Regression**: a new character, at the first challenge | *"I have come to find Inquisitor Darsh."* from the challenge | Still *"you may join him...In our slave pens!"* and the fight, as vanilla |

## 0.99.26 - the killing blow is yours

`tools/build_woodcutter_fixes.py`. Felipe's dialogue and Rakeb's turn-in reach every save. The eyes-and-liver grant is in
`Woodcutter Forest`, so FK5 needs a save that has **not entered Woodcutter Forest yet**; FK8 needs one that has not entered
the Goblin Warrens.

| # | Where | Steps | Pass |
|---|---|---|---|
| FK1 | Felipe, after striking or handing over his daughter at Scar Ravine | *"I am the reason she did not come home."*, leave, talk again | *"What do you want? What do you think I have to say to *you*?"*, and the only replies are *"<Leave him alone.>"* and, if Rakeb's quest is on, the eyes-and-liver one. No *"Hello again, friend"* |
| FK2 | The same, with the lie | *"I searched the forest and found nothing."*, leave, talk again | As FK1 |
| FK3 | FK1 | *"<Leave him alone.>"* | *"<He turns his back on you and goes on with his work.>"*, and the conversation ends |
| FK4 | **Regression**: Felipe, daughter never harmed | Be rude (*"Nothing. I'll be going now."*), talk again | The angry greeting still offers *"I didn't mean to offend you, who are you?"* and *"What's wrong?"*, and both still work |
| FK5 | Woodcutter Forest not yet entered, on Rakeb's eyes quest | Let a companion land the killing blow on Felipe | The log shows the eyes and the liver added to **your** inventory, and Darkwood drops as before |
| FK6 | A save where a companion already took them (the 0.99.25 report save) | Talk to Rakeb | *"One of my companions carries his eyes and liver."* is offered; it leads to *"We sensed that you have that which we desire."*, the reward, and the quest completes in the log |
| FK7 | Holding the eyes and liver yourself, devil fish done | Talk to Rakeb | *"I have the woodsman's eyes and liver."* is the first reply, not three nodes into the job pitch. The companion reply is **not** offered |
| FK8 | Goblin Warrens not yet entered, devil fish done, holding the eyes | Talk to Rakeb | He opens with his return greeting and the turn-in, not *"I knew you would return. I have a job for you."* |

**Kill rewards go to you.** `tools/build_killer_grants.py`. Maps only, so each row needs that map **not entered yet**,
or a new game.

| # | Where | Steps | Pass |
|---|---|---|---|
| KG1 | Titan Village | Let a companion land the killing blow on a Titan | The log shows his stone heart added to **your** inventory |
| KG2 | Troll Pit, with the peace broken | Let a companion kill the troll chief | The Lava Troll Hide is in your inventory, and Quinn takes it |
| KG3 | Mongol Camp, on *Slay the Goblins for the Savage Heart* | Let companions take most of the kills | Their kills count: the quest advances after 12 goblins whoever killed them, and Goblin Slayer lands on you |
| KG4 | Goblin Warrens, on the same quest | As KG3 | As KG3 |
| KG5 | A merchant, in a map not entered (e.g. Weng Choi's shop) | Let a companion kill him | **You** get Merchant Slayer |
| KG6 | Woodcutter Forest | Let a companion kill Felipe | -50 karma lands on you |
| KG7 | **Regression**: any of the above | Land the killing blow yourself | Exactly as before: one item, one title, one count |

**Ernesto joins the companion system.** `tools/build_ernesto_companion.py`. Every save, from his next join or rejoin.

| # | Where | Steps | Pass |
|---|---|---|---|
| EC1 | Free Ernesto on the Lake and take him along | Level up | ~~A balloon over him: *"<Ernesto salutes the sky with his blade.> Another bout, another lesson! Spain will hear of this! <+9 health, +8 armor, +3 fighting skill>"*, and his health and armor go up~~ **Superseded by PG9 in 0.99.58: Ernesto now grows *+8, +6, +6*** |
| EC2 | EC1 | Level up again | One balloon and one set of gains per level, not two |
| EC3 | An existing save with Ernesto already in the party | Dismiss him, ask him back (*"Sure, come with me."*), level up | As EC1 |
| EC4 | Ernesto in a fight | Let him take damage | His name reads *Ernesto (Injured)*, then *(Badly Injured)*, then *(Near Death)*, and goes back to *Ernesto* as he heals |
| EC5 | **Regression** | Level up with Fang or Cervantes along | Their balloons and gains are unchanged |

**The camp gate greets you once.** `tools/build_gate_greeting.py`. Every save.

| # | Where | Steps | Pass |
|---|---|---|---|
| GG1 | Mongol Camp, already let through the gate | Walk to the Warrens and back | *"Greetings goblin friend. What do you want?"* at most once; choose *"Nothing today."* and every later crossing, both ways, is silent |
| GG2 | The same, Speech 40 | Choose *"I have come to seek an audience with your great leader."* | The Khan line plays, and later crossings are silent |
| GG3 | **Regression**: a new character at the gate | Walk up to the camp | The vanilla challenge (*"Conversation Start Gob 1"*) still plays the first time, and its replies still let you through or start the fight |

## 0.99.25 - the guild runner

`tools/build_guild_runner.py`. In `01 Sewer Main Entrance`, so it needs a save that has **not entered the sewers yet**, or a
new game.

| # | Where | Steps | Pass |
|---|---|---|---|
| GX1 | Main sewer, before taking any job from Juanita | Enter from the Port District, then from the Temple District | No runner at either entrance |
| GX2 | After Juanita gives you *Help the Thieves Destroy the Beggars Guild* | Enter from the Port District | A **Guild Runner** stands just beside where you arrive, on open floor, not in a wall. He talks, he does not fight |
| GX3 | The same, from the Temple District | - | A second runner beside that arrival point |
| GX4 | Talk to either, with 5 gold or more | *"Take me to Juanita."* | 5 gold gone, and you arrive in the Thieves' Congregation within sight of Juanita, with your companions. Nothing in the den reacts to how you arrived |
| GX5 | With under 5 gold | Talk to him | Only *"I do not have five gold."* (*"Then you walk, like everyone else."*) and *"Not now."* |
| GX6 | Refuse Juanita (*"I'll not kill for you again"*), then enter again | - | The runners are gone |
| GX7 | **Regression** | Enter from the Port District | It still autosaves on arrival. From the Temple District, the entrance thief and beggar battle still starts as before |

## 0.99.24 - the trolls talk like trolls

`tools/build_troll_voice.py`. The troll text reaches every save; the chest change reaches a Troll Pit not yet entered, and
new games.

| # | Where | Steps | Pass |
|---|---|---|---|
| TT1 | Sewers, the entrance troll | Ask about the lost boy | One short answer in the drones' grammar: *"Small one. Yes. Is in the deep. Not my rock to give. You talk to chief..."* It still says where the chief is and that his people will not touch you |
| TT2 | The Troll Pit, the chief | Walk every branch: the boy, the ore, the field, Enrique, the bell | Every line short, plain, and his. Every fact still there: the 200 price, iron in daylight from the same man, Enrique's name, the rite. No line runs past two or three sentences |
| TT3 | The old chief's field | Look, count, and the three looks | Short narration of what you see. *"Thirteen."* and the wererats-and-thieves inference still there |
| TT4 | **The reported bug.** The ore chest, peace held, not paid, first visit to the pit | Open it | It **does not open**. The chief says *"Not yours. You pay first."* over his head, and stays where he is. Nobody turns hostile |
| TT5 | The same | Open it again | The chief, still standing where he was, speaks: *"That is ours. I told you."* One reply, a fight icon. Then the trolls attack. He never vanishes and no other troll appears in his place |
| TT6 | After paying (`102 word carried`) | Open the chest | It opens, as before. No warning |
| TT7 | **Regression.** Fought in, no peace | Open the chest | A plain chest, as before |
| TT8 | **Regression.** Peace held, walk onto the old chief's field after desecrating it | - | The desecration scene still plays there, in the new short text |
| TT9 | Sewers entrance troll, the wererats finished by **any** of the three routes (cured, beggar master killed, guild destroyed with the thieves) | *"The wererats are finished. The beggars' guild is done."* | He makes the connection himself (*"Wererats gone? They take Trolls. In the dark."*), sends you to the chief, and the peace holds. **No hide.** The reply now shows without Quinn's errand too |
| TT10 | The chief, Quinn's hide errand open, wererats finished, Enrique **not** spoken to | *"...I am asking you for one."* | `134 the hide owed`: he treats it as a heavy thing, then gives one Lava Troll Hide. Only one hide reply shows at a time; with Speak for the Trolls done it is the old `133` |
| TT11 | The chief, Tomas still held, **no** Slayer of Innocents | *"Keep him. Nobody up there will miss one beggar boy..."* | `135`: contempt, then **150 gold**, karma **-75**. Afterwards the chief's *"I am looking for a human child"* reply is gone |
| TT12 | After TT11, Marisol | Talk to her | A new answer, *"He is dead. The trolls had him."*: she runs, and **Find the Lost Boy Tomas fails**. *"Yes, I found him"* does not show |
| TT13 | After TT11, the smith | His ore runner talk | *"Send Tomas"* does not appear: it needs the quest found or done |
| TT14 | **With Slayer of Innocents** (the title, from harming a child) | The boy, Speech 45+ | The plea gets `137`: *"You say child. You. The rock tells us of your misdeeds."* and the price, never `98`. Naming the price still works |
| TT15 | The same | The silence deal | `136`: *"The rock tells us of your misdeeds. I wondered if you would ask."* Same coin and karma as TT11 |
| TT16 | **Negative.** Without the title | The boy | The plea and the deal behave as TT11 and the original `98`; neither `136` nor `137` can appear |
| TT17 | **The double-cross**, a Troll Pit not yet entered | TT11, then search out and open Tomas's chamber (`secret door1`) | The rescue plays exactly as before: the camera, *"Finally!"*, he walks out. As control returns, the chief says *"Coin, and the small one. Both."* and every troll attacks. The 150 gold stays, and so does the -75 karma |
| TT18 | After TT17, Marisol | Talk to her | *"Yes, I found him down there."* and the quest completes. *"He is dead"* is **not** offered |
| TT19 | **Negative.** Pay the 200 or talk him down, then open the chamber | - | The rescue, and no troll reaction. Only a sold silence makes freeing him theft |

## 0.99.23 - the war leader has to die first, and goblins die saying so

`tools/build_goblin_leader_death.py`. Only maps a character has **not entered yet** carry the fix; a visited map keeps the
old watcher in the save. Use a new game, or a character who has not been to the map named.

| # | Where | Steps | Pass |
|---|---|---|---|
| WL1 | **The reported bug.** Lake, Plains or Barcelona Coast, first visit | Walk in and wait a minute, far from any goblins | **No** "Their war leader is dead" line. Before, a band out of sight had no leader yet and the timer called him dead |
| WL2 | The same map | Find a band with a Goblin War Leader and kill him | The line appears **once, when he dies**. His band **breaks off at once**: they stop attacking and your companions stop chasing them. About **6 seconds** later they come back at you, moving and swinging slower |
| WL3 | Woodcutter Forest, first visit | WL2 there | The same. This map's leader death also fires vanilla's `monster counter` relay, which stays first in his death script |
| WL4 | **Regression.** Any WL2 leader | Kill him | XP and drops as before. They live in his own death effect, which the generator does not replace |
| WL5 | A band whose leader is still alive | Kill some of the others first | No line, no slowdown. Only his death triggers it |
| WL6 | **The Khan's Champion**, any WL map | Kill a war leader anyway (force attack) | The line and the slowdown, but the band **stays** standing aside after 6 seconds. The rally skips the Champion, so it never undoes the stand-aside |
| WL7 | After WL2, save | `savecheck dump`, find a surviving goblin of that band | `Derived Character Attributes/Speed/Base Animation Speed Multiplier=-0.25` in its permanent modifiers. The modifier names the band, which the exe resolves to every goblin of it (`0x41f150`) |
| KX1 | **Khan slain**, then a WL map not yet entered | Walk in, wait, then walk to the **farthest** band | *"Without their Khan, the goblins here fight with less heart."* on arrival, and that far band moves and swings slower when you reach it. Before, only goblins spawned in the first three seconds were slowed |
| KX2 | After KX1, save | `savecheck dump`, find a goblin from that far band | `Base Animation Speed Multiplier=-0.2` in its permanent modifiers |
| KX3 | **The Khan's Champion**, a WL map not yet entered | Walk to the farthest band | They stand aside as you arrive, like the near ones. Before, a band out of range at arrival fought you |
| KX4 | **Neither**: the Khan alive, not his Champion | Any WL map | No line on arrival, goblins at normal speed and hostile |
| KX5 | **Regression**, Woodcutter Forest | Kill a band goblin, then its war leader | Vanilla's `monster counter` death script still runs on both (it now shares the generator's `After Action` with the Khan check), and WL2 still happens |
| DX1 | Any goblin fight | Kill several goblins, watching each as it falls | When one shouts on the killing blow it is a **death line**: *"Not... the pot..."*, *"Tell Grum he gets my share."* and the like. Never a fighting line like *"Khan! Khan, it is winning!"* as it dies |
| DX2 | The same | Hit goblins without killing them | The hurt barks as before, at the same rate, about one hit in six |
| DX3 | The same | Watch where a death line appears | Over the body, a moment after the blow. It waits 0.1 seconds so the check reads the goblin after the hit |
| DX4 | **Regression**, a war leader | Hit him, then kill him | His hurt barks and the WL2 break-off both still happen. His bark bank sits beside the Goblin Cave Post charge in the same hook, which is untouched |
| DX5 | Cortes or Cervantes in the party | Let him fall in a fight | If he speaks as he dies, it is a dying line (*"All that gold... and I never spent it."*, *"Squire... finish the chapter for me."*), never *"I need assistance!"* |
| DX6 | Sewers thieves, English soldiers, trolls, Snakebreed | Kill a dozen of one family | About a third of them say a dying line as they fall, in their own voice: *"Should have stayed in the alley..."*, *"For... England..."*, *"Rock... takes me back."*, *"Cold... ssso cold..."* |
| DX7 | The same | Kill one just after it barks on a swing | The swing line may still be fading over the body, and a death line, if one comes, sits **above** it, not on top of it |
| DX8 | **Regression**: a thief, a soldier captain, the Lava Troll Boss | Hit each | The thief still drops caltrops on the first hit, the captain still reaches for a draught under 40%, and hitting the boss still breaks the troll peace. Each of those hooks now shares its slot with the death check |

## 0.99.22 - the auras say what they are

`Acid Touch`, `Cold Zone` and `Lava Burn` describe themselves as an aura, and Deepest Winter gains its interval. An item's description is assembled when it is
generated and saved with it, so **only items made after install** show the new text.

| # | Where | Steps | Pass |
|---|---|---|---|
| AZ1 | **PASSED** (pre-release, Woodcutter Forest) | Hold a wand with Acid Touch near enemies without attacking | Acid-only hits of 2 to 7 roughly every 2 seconds, on every enemy in reach. Seen: 5, 2, 6, 6 on wasps, one tick catching two, and a kill |
| AZ2 | Any random wand drop, or the Bounty Hunter Camp reward | Read the description of a wand or amulet with one of the three auras | *"Creates an aura that deals 2-7 acid damage to nearby enemies every 2 seconds."*, or cold, or fire. Nothing about melee range |
| AZ3 | **Negative.** A wand or amulet picked up **before** this release | Read its description | Still the old "within melee range" text. Expected: the text was fixed into the item when it was made |
| AZ4 | Hold an aura item near a companion and a neutral townsperson | Wait | Neither is hurt. The aura has `Trigger if Enemy=1` and `Trigger if Player=0` |
| AZ5 | Armor with **Deepest Winter**, generated after install | Read its description | *"A magical aura of frost emanates from this armor, dealing N-M cold damage to nearby enemies every 6 seconds."*, with real numbers in place of N and M, not `%i[min]` |

## 0.99.21 - companions say what they are

Both halves reach an existing save. The report is a reply in `Generic Companion Dialog` calling four cans, and the
level-up line is the balloon text the already-armed growth watcher names by reference.

| # | Where | Steps | Pass |
|---|---|---|---|
| CX1 | Any companion | Order menu, *How are you holding up?* | Exact numbers, no ranges: the hurt line, `Health at full strength: N.`, `Armor class: N.`, the best-weapon line, `Fighting skill: N.` Five lines |
| CX2 | Fernand, before and after one level-up | CX1, level up, CX1 again | Health **+9**, armor **+8**, fighting skill **+3**. Health rises **+14** on the level his one-handed skill reaches 50, because the HP formula itself adds 5 at 50 (and again at 100, 150...). Fernand is at 47 in the current saves, so his next level is that one |
| CX3 | The same level-up | Watch Fernand when the level arrives | ~~His balloon reads *"A sailor learns or a sailor drowns. I have been learning. <+9 health, +8 armor, +3 fighting skill>"*, and the same line is in the combat log afterwards~~ **Superseded by PG5 in 0.99.58: Fernand now grows *+8, +6, +6*, and PG8 checks the old numbers are gone** |
| CX4 | **A save from before this release**, with a companion along | Level up | CX3's line with the gains on the end. The watcher armed long ago is saved inline in the save, but the balloon it shows loads from data.dat, so the new text must appear anyway |
| CX5 | Bishop Diego or Darsh | CX1 | ~~A sixth line, `Celestial Smite: N.`, and after a level-up it is 3 higher. Their balloon says `+3 Celestial Smite`, not fighting skill~~ **Superseded by 0.99.58 (PG5, PG8): the growth was rewritten and their balloon now reads a different Celestial Smite step. The sixth line, `Celestial Smite: N.`, is still worth checking, at the new rate** |
| CX6 | **Negative.** Any companion other than Diego or Darsh | CX1 | No `Celestial Smite` line at all, not `Celestial Smite: 0.` |
| CX7 | Two different companions in a row | CX1 on each | Each report describes the companion clicked. The lookups run in cans, and `$Trigger` must still be the clicked companion there (the exe forwards the reply's context into a canned action, 0x4f8160) |
| CX8 | Grace, Joan, Sir Roger, the Knight of Saladin, Grumdjum | Level up with one along | ~~Their balloon ends `<+5 health, +3 armor, +1 fighting skill>`. A companion who fights at range may show no change in `Fighting skill`, because the grant is one-handed skill and the report shows the best of three~~ **Superseded by 0.99.58 (PG5, PG8): each companion's growth was rewritten, so these five no longer share one line; check their balloons against the 0.99.58 plans** |

## 0.99.20 - caltrops at ankle height

| # | Where | Steps | Pass |
|---|---|---|---|
| CL1 | Any thief or assassin fight (the Sewers thieves are the earliest) | Hit one so it drops caltrops | A low cluster of four short iron points nearby, well below knee height. **Not** a needle as tall as a person |
| CL2 | The same | Look at where the cluster sits | On the ground, not floating or sunk into the floor |
| CL5 | Hit several thieves in turn, in melee | Watch where each patch lands | Somewhere around the thief, within a couple of paces, and **not** every time exactly under it. Never inside a wall or off the walkable floor |
| CL3 | The same | Stand on it | It still hurts on the 1.25 second tick and disappears after it lands a hit, as before, and the combat log says *"You stepped on some caltrops."* once for that hit |
| CL4 | Any Crypt or Alamut floor trap | Spring one | The real spike trap is unchanged: the tall needle still shoots up |


| # | Where | Steps | Pass |
|---|---|---|---|
| FS1 | Port District, a new game | Recruit Fernand and walk (do not run) around the district with him | He keeps pace at a walk, about as well as Grace does, and only falls back on sharp turns or crowds |
| FS2 | A save where Fernand is already following, from before this release | Tell him to hold a spot, then *"Walk with me again, Fernand."* | From then on he keeps pace as in FS1. Before rejoining he still lags, which is expected |
| FS3 | The same save | Dismiss and rejoin him three or four more times, then walk | His pace is the same as after the first rejoin, **not faster each time** -- the bonus is granted once |

## 0.99.17 - the version on the title screen

| # | Where | Steps | Pass |
|---|---|---|---|
| TV1 | The title screen | Watch it cycle through all its paintings | "Fixt" and the installed version in the lower right of every one, readable on each |
| TV2 | The same, the painting with the menu on the right and low (Background 05) | Look at the lower right | The stamp sits below the last button, not under it |

## 0.99.16 - the tank shows its state

| # | Where | Steps | Pass |
|---|---|---|---|
| GT1 | DaVinci's secret chamber | Walk up to the tank before fitting the gear | Vanilla's description |
| GT2 | The same | Fit the gear at the tank, step away, walk back | The seated-ring description, not vanilla's. Works in a save that had already been in the chamber |
| GT3 | The same, after DaVinci has the spirit gem | Walk up to the tank | "Something inside the hull is awake... DaVinci has finished it." |

## 0.99.15 - the oath pays

| # | Where | Steps | Pass |
|---|---|---|---|
| WF25 | The Plateau, a save that has not entered it | Kill a knight and read the log; hover several | 187 XP a knight; at Act 4 strength they are the Super tier, noticeably harder than before |
| WF26 | The Plateau, sworn | Kill Jehanne | "The door is open. Your side of the Bonecaller's bargain is kept." and 5,000 XP; the pillar door opens |
| WF27 | The Burial Chamber, sworn, Speech 110 | Put off the debt with the lie | 2,500 XP |
| WF28 | The door, a Templar | Be recruited, then give the order's word; talk to a knight again | +1 tide, the reserve comes up at once; the reply is gone the second time. The herald offers a Templar refusal; sworn, Jehanne answers "I wear the same cross" with "You wear the cross, and you sold it to the dead. Draw!" |
| WF29 | The Bonecaller, a Wielder with the Necromancer title, Karma 600 or more | "You will follow me" | It takes the new hand; the oath's effects follow; in the Burial Chamber, taking the Lance calls no debt |
| WF30 | The Bonecaller, a Wielder without the title | At the binding, change take to keep | 4,000 XP; the dead and the knights stop fighting; clicks answer with the new order; striking one starts the war again; Jehanne opens with her sword down |
| WF31 | The same, then the Ante Chamber, the Burial Chamber and the Efreeti | Walk in, click the dead, then free the knights | "The word has come down ahead of you" prints in each chamber and the dead keep; the Efreeti gives the peace line, not the tide's |
| WF32 | The door, an Inquisitor | Condemn the hill | The alarm; the Bonecaller offers no bargain and fights; with Jehanne and it both dead, 4,000 XP |
| WF33 | The Efreeti, a Knight of Saladin | Ask for the wish your elder should have made | Pick a stat; the knights are freed and the stat rises |

## 0.99.14 - the war you can see

All rows but WF7's refusals need a save that has not entered the Doomed Plateau (the kit's "Travel The Deathwatch" jump with a fresh character).

| # | Where | Steps | Pass |
|---|---|---|---|
| WF1 | The Doomed Plateau, from Retreat of Souls | Walk west past the knights fighting at the door | "One of the dead steps out of the horde..." prints, and the Herald of the Bonecaller comes up and its conversation opens by itself, asking whether you will come |
| WF2 | The same | Accept, and walk among the dead to the Bonecaller | "The dead let you pass" prints; no undead attacks you or your companions, and your companions do not attack them. Note any that do, by hover name |
| WF3 | The same, during the truce | Strike one of the dead | "You struck one of the dead..." prints and the horde turns on you |
| WF4 | Near the Bonecaller | Walk up to it | It calls you over in a balloon, does not attack you, and a click opens its conversation rather than a fight |
| WF5 | Its conversation | Choose "You said something that is not a sword. Name it." | It makes its offer; with Karma under 600 you can accept it |
| WF6 | The same, Speech 110 or Divine 80 | Release it | "The truce is over" prints; the horde turns on it and on you, and it fights them |
| WF7 | The same, Karma under 600 | Swear to it, then walk the rest of the map; later talk to the knights in Retreat of Souls or the Garrison Camp | The dead leave you alone for the rest of the map; no knight offers the "Are you a Knight?" recruitment; the Efreeti later says the knights were freed into a ruin |
| WF8 | The herald | Refuse it | It turns and fights; the Bonecaller still holds its fire and can be talked to |
| WF9 | Misc Crypt 1 or 2 before the Plateau | Bar the rear door or bolt the stone door, then walk onto the Plateau | "Knights come up from the rear of the keep..." prints, and three more knights stand forward of the line |
| WF10 | Misc Crypt 3 or 4, entered from the Plateau | Open the walls or the crypts, so the tide is below zero, and walk back onto the Plateau | "The dead from the opened crypts..." prints; two knights of the line fall at once and new dead come up behind it |
| WF11 | The middle of the Plateau, about x 3000 | Watch the line without fighting for a minute | Knights and undead fight each other. Note how fast the line wears down |
| WF12 | Jehanne's fight scene | Play it through | It completes as before |
| WF14 | During the truce | Click several of the dead, before and after swearing to the Bonecaller | Each answers in a balloon and none attacks; before swearing they send you to him, after it they tell you to keep your word. After the truce ends, a click attacks again |
| WF15 | The door, during the truce | Watch the door as you accept the herald, then click the knight at the door | He shouts "The dead are letting it walk!"; the click opens his challenge, not his usual line |
| WF16 | His challenge | Try each answer (reload between) | Speech 100 lie and "I will go" leave him wary but peaceful; the other two set the door's knights, Joan and her line on you; the pillar door still opens when Joan falls |
| WF17 | The tide below zero by swearing only, no crypt or wall opened | Walk through a tide trigger after swearing | The slip line credits the Bonecaller, not opened galleries; with a gallery opened and no oath, it names the galleries |
| WF18 | During the truce, without having answered the Bonecaller | Walk up to the knights' line | "You walked past him without a word..." prints and the dead turn on you. Sworn, nothing happens |
| WF19 | The Burial Chamber, sworn, a save that has not entered it | Take the Lance, with the Bonecaller still alive on the Plateau | "Something has followed you down" prints; the herald comes and asks for the spear. Speech 110 lie: it lets you go. Refuse: it and three groups of dead come for you |
| WF20 | The Bonecaller | Read its Speech reply | "Two hundred years of the same order" |
| WF21 | The Plateau, sworn | Go to Jehanne, before and after meeting her | She opens with "Stand back! You reek of the necromancer" and offers only to draw or to let you go; drawing starts her fight, and the pillar door opens when she falls |
| WF22 | The Plateau, Jehanne a companion | Swear to the Bonecaller | She leaves the party and turns on you with her vanilla line |
| WF23 | The Ante Chamber and the Burial Chamber, sworn, saves that have not entered them | Enter, click the dead, then strike one | "The dead here know whose word you carry" prints; they leave you alone and answer a click; striking one turns that map's dead on you. In the Burial Chamber, refusing the debt does the same |
| WF24 | The Plateau, not sworn | Kill the Bonewright, then walk away from where it stood; repeat for the Sergeant | "Knights come up behind you..." prints and two knights stand on the spot. With the tide at zero before, the line now holds on the same walk |
| WF13 | The Revenant Sergeant, truce not taken | Watch it, then bring it below two thirds yourself | It fights the knights and ignores you, then whistles and comes for you; below a third it fights only you |

## 0.99.13 - what the Plateau playtest found

| # | Where | Steps | Pass |
|---|---|---|---|
| JC1 | The Doomed Plateau, before meeting the Spirit Council | Talk to Jehanne through every branch | No reply says you have spoken to her Council; after meeting the Council, those replies appear |
| BW1 | The Doomed Plateau, a save that has not entered it | Hover the captain that raises the dead, and read the log as you fight it | It is named Bonewright, on hover and in the log; its opening line names no standard |
| BW2 | The same | Let it raise a few, then kill it | The risen fall with it at once, and the line says so |
| BW3 | Retreat of Souls | Meet the Lance's guardian | It is still the Second Guardian, unchanged |
| RS1 | The Doomed Plateau, a save that has not entered it | Find the Revenant Sergeant | It reads Revenant Sergeant on hover and in the log; other Revenants still read Revenant. On 0.99.13 it attacks you from the start: it could not reach a knight. 0.99.14 fixes that (WF13) |
| RS2 | The same | Bring it below two thirds of its health yourself | The whistle line, and undead that were idle nearby come for you, besides the escort that appears. Note if they go for the knights instead |
| HW3 | Caverns of Nostradamus, a map not yet entered | Read the ward line, then kill the Acolytes but leave a Hujark Shaman alive | The line names shamans and acolytes; the ward holds until the last caster of either kind falls |

## 0.99.12 - the probe: archers who hold, and a sentry

| # | Where | Steps | Pass |
|---|---|---|---|
| AL1 | Temple Initiate, first visit (kit: "Take me to Sir Roger") | Walk the route toward the Stone Chamber exit and fight the archers by it | They stand where they are and shoot, while the swordsmen close; they do not walk into the melee |
| AL2 | The same | Retreat well out of their bow range | They follow you, then stop and shoot again once in range |
| DW1 | Doomed Plateau, first visit (kit: "The Doomed Plateau") | Walk west along the path until a skeleton named Deathwatch sees you | The log prints "The Deathwatch raises the alarm!", and within a few seconds a few undead arrive from the north that had not been fighting |
| DW2 | The same, new attempt | Kill the Deathwatch before it notices you (from behind, or sneaking) | No alarm line; the northern undead stay where they are |
| DW3 | The same | Approach it head-on in the open | It does not see you until you are well on screen |
| DW4 | The same, after an alarm | Find and talk to the Bonecaller | It still talks; the alarm did not pull it into the fight |
| HM1 | Any merchant or loot with magic helmets | Find a Helmet of the Watch, read it, wear it | It says it does not reduce sight; with it on, the clear area around you is as large as with no helmet |
| HM2 | The same | Wear a Helmet of Farsight | The clear area is visibly larger than with no helmet at all |

## 0.99.11 - falling back

| # | Where | Steps | Pass |
|---|---|---|---|
| FB1 | Temple Initiate, Stone Chamber or Antechamber, or a Barcelona siege after its druids appear, first visit | Wound an English soldier below a third of his health while a druid lives | He shouts and runs toward the druids, not fighting back while he runs, then returns healed |
| FB2 | The same | Chase and hit him as he runs | He keeps running; he can be killed on the way |
| FB3 | The same, with the room's druids dead | Wound a soldier badly | He does not run; he fights on |
| FB4 | The same | Watch every soldier who ran | Every one comes back and fights again; none stands idle by a post. Report any that does, with the map |

## 0.99.10 - what the re-score found

| # | Where | Steps | Pass |
|---|---|---|---|
| BF1 | Gate or Temple District Siege, first visit | Fight until a druid priest appears, kill every one | The soldiers keep fighting until the last druid falls, then stand down and wake. Arriving alone does NOT stand them down |
| BF2 | Temple Initiate, Stone Chamber, Antechamber | Walk the main route | You meet a druid post on the route in each map; killing both of a room's druids stands its soldiers down |
| BF3 | The same | Watch the stood-down men | None of them is a Priest wearing a soldier's waking line |
| BF4 | Exalted Chambers, Secret Chamber, Inner Sanctum | Fight the priestesses | At a low level no Super priestess appears; at a high level no base one |
| BF5 | Alamut, the Knight of Saladin | Ask about the tribute and the tent | No sentence repeats |
| BF6 | Final Encounter, as a Saladin high-level | Take the standing-order reply to the Old Man | It says "every year since", not "eighty" |
| BF7 | Desert Sprawl, through the goblin gate | Click Rumjun Khan, choose "accompany me" | He talks rather than fights; after the reply he attacks the desert's enemies and not you |
| BF8 | Slave Pits, then any act 8 map | Bring an Assassin Master below half health | No whistle line in the Slave Pits; in act 8, sometimes the line and two dogs |

## 0.99.9 - the brood dies with the caller

| # | Where | Steps | Pass |
|---|---|---|---|
| SB1 | Grove Exterior or Druid Council Level 1, a save that has not entered it | Fight a Snakebreed Summoner | It casts, says a summoning line, and snakebreed appear beside it. They vanish on their own about a minute later |
| SB2 | The same | Kill the Summoner while its brood lives | The log says the brood unravels, and every summoned snakebreed on the map is gone. Ordinary snakebreed are not |
| SB3 | The same, peaceful route | Take Sahar's ring or the parley while a brood is out | The summoned snakebreed stand down with the rest |

## 0.99.8 - the raid has a leader

| # | Where | Steps | Pass |
|---|---|---|---|
| HR1 | Hamlet Burned, first visit | Walk toward the middle of the village | A Druid War-Priest speaks to you before the fight. "Then I will cut them loose myself" starts it |
| HR2 | The same | Kill the War-Priest | The log says his hold breaks. Every English soldier on the map stands down, says a dazed line about France, and can be talked to. Hit one: only his band turns |
| HR3 | The same, Speech 75 | Take the parley reply | He vanishes in a flash and the soldiers stand down as in HR2. He does not come back |
| HR4 | The same, Tribal 75 and at least 20 mana | Take the wrest reply, walk away, wait, come back | Your mana is gone, the band around him stands down. Coming back after 20 seconds, he speaks again ("Back again"), and each cast frees one more band, four in all |
| HR5 | The same, a Cathar friend of the Weird Woman | Ask her to call the bears off | The bears stop hunting you, including those later fights bring. Without the promise the reply is absent |
| HR6 | The same | Reach the fight4 or fight6 squad, kill its priest | That squad's soldiers stand down. A squad whose priest has not spawned yet does not stand down early |

## 0.99.7 - the war leaders

| # | Where | Steps | Pass |
|---|---|---|---|
| GL1 | Lake, Plains, Woodcutter Forest or Barcelona Coast, first visit | Find a band with a hat goblin named Goblin War Leader, kill him | The log says the goblins around him lose heart, and his band attacks visibly slower. Other bands are unchanged |
| GL2 | The same, as the Khan's Champion | Walk in | The bands and their war leaders keep their distance |

## 0.99.6 - the hall stands down

| # | Where | Steps | Pass |
|---|---|---|---|
| MS1 | Montserrat peaceful route, a save that has not entered Druid Council Level 1 | Take Sahar's ring, then walk back through Level 1 and the Grove | No snakebreed or assassin attacks you, including the group in the hall and its runner; the wounded assassin still talks |

## 0.99.5 - the sieges are held too

| # | Where | Steps | Pass |
|---|---|---|---|
| SG1 | Gate District Siege, on a save that has not entered it | Kill every druid priest on the map | Within seconds the English soldiers stop fighting, each says a waking line ("This is Spain. Why am I in Spain?"), and clicking one talks |
| SG2 | The same, after the stand-down | Force attack one soldier | Every English soldier on the map turns hostile again |
| SG3 | Temple District Siege | Repeat SG1 and SG2, and check the siege still plays to its end | Same results, and nothing in the siege waits forever on English deaths |

## 0.99.4 - the acolytes' ward

| # | Where | Steps | Pass |
|---|---|---|---|
| HW1 | Clan of the Hand or Skull, first visit, fighting the Hujark | Arrive | The log says the acolytes are chanting a ward over their warriors. Warriors are harder to hit while acolytes live |
| HW2 | The same | Kill every acolyte on the map | The log says the ward breaks, and within seconds the warriors are as easy to hit as before |
| HW3 | The same, on the Hujark alliance or safe conduct | Walk through | Nothing changes: the warriors are not hostile, and no English invader is warded on any route |

## 0.99.3 - what you did follows you

| # | Where | Steps | Pass |
|---|---|---|---|
| CO1 | Crossroads to England, having broken the standard, on a save that has not walked the road | Walk it | Two archer groups do not attack. Clicking one gives a deserter line. Without the standard broken they fight as before |
| CO2 | Lake, Plains, Woodcutter Forest or Barcelona Coast, first visit, Khan killed | Fight a band | The log says they fight with less heart, and they attack visibly slower |
| CO3 | The same, as Goblin Champion | Walk in | The log says they keep their distance, and the bands do not attack. Quest goblins (Grumdjum, the guard at the girl) are unchanged |

## 0.99.2 - showing, not telling

| # | Where | Steps | Pass |
|---|---|---|---|
| HN1 | 02 Temple Initiate, first visit, on a save that has not entered it | Open the journal | Under the druid quest, "The Spellbound Soldiers" says they fight as though spellbound. It tells you nothing to do. With Sir Roger along he says something has hold of them |
| HN2 | Any act with the English draught soldiers | Bring one under 40% health | `<Reaches for a potion>` appears over him as he starts his fidget |
| HN3 | 05 Acid Wash | Walk the channel without the search skill, then with it | No valve line without it. With it, the line plays as the valve is revealed |

## 0.99.0 - Alamut

**Needs a save that has not entered act 8** for the map changes; the ending changes reach any save that has not finished the game.

| # | Where | Steps | Pass |
|---|---|---|---|
| AT1 | Any good ending | Press Escape on each Nostradamus line after the battle | The ending carries on exactly as clicking would, and reaches the stage. Nothing stalls |
| AT2 | A dark ending (Calle Perdida) | Finish it | After Nostradamus the game goes to the stage, plays the slides this character earned, then the credits. Before this the dark endings showed no slide |
| AT3 | The Demesne, before either ending | Press Escape on Nostradamus | The scene continues to the right ending map |
| AT4 | Act 8, Goblin Champion, having killed the Khan before Persia | Enter Desert Sprawl | The Khan does not appear. Likewise Grumdjum, if he died earlier. A save that killed them before this release still shows them |
| AT5 | Dismiss Grumdjum, then click him | - | He says "Are you ready to continue our quest - to put the Old Man to rest?" aloud before the rejoin conversation |
| AT6 | Final Encounter | Let the Old Man escape | The escape plays through: camera, spirits, then the ending. Nothing stops at his disappearance |
| AT7 | The Maw's Assassin Master, the Elemental Spirit, DaVinci's evil lines, Galileo's survival line, the Old Man's Inquisition scene | Hear them | Each speaks aloud where it was silent |
| AT8 | 05 Acid Wash | Lure an assassin into the channel as a sluice fires | The acid hurts him too. A companion standing in it is hurt as well |
| AT9 | 05 Acid Wash, near the entrance | Search for secrets (a good trap and secret skill) | A hidden valve is revealed; using it shuts both sluices and opens the spiked gates, as the far switch does. Without the skill it stays hidden |
| AT10 | 04 to 07 | Bring several Assassin Masters under half health | About half whistle up two guard dogs, with a log line; none does it twice |
| AT11 | 01, 02 | Look at the packs | Roughly one pack in four is Sand Spirits instead of beasts |
| AT12 | 05 and 07 with the Knight of Saladin and Grumdjum | Enter each the first time | Each says one line, the knight first; neither repeats |
| AT13 | Act 8 with the Knight of Saladin from Exalted | Walk 03 to 07 | Only one Knight of Saladin. If two appear, report it with a save |

## 0.99.0 - the English Shrine

**Needs a save that has not entered act 7** (the kit jump to the English Shrine works on a fresh character). Spawns are fixed on a map's first visit.

| # | Where | Steps | Pass |
|---|---|---|---|
| SH1 | 05 Exalted Chambers | Talk to the Druid Master | She is voiced: her lines play aloud. Before this she was silent |
| SH2 | 10 Inner Sanctum | Pull the three stones in any order | Each opens what it opens, then a separate line counts down: two left, one left, the last of them. Not "Two stones left" three times |
| SH3 | 02, Sir Roger, Servant of the Queen perk | Reach "The Queen keeps druids" and answer "That changes nothing. Stand aside." | The scene ends and you can move; he can be spoken to again. Before this you were stuck |
| SH4 | 02 at Sneak 25 | Take the second passage, go on to 05, then come back the vanilla way | One payment of the passage XP and balloon, on the way in only |
| SH5 | 02, 03, 04 | Look at the enemies | Some are druids in robes casting spells, not soldiers standing still until struck. None stands idle while his friends fight |
| SH6 | Any act 7 map | Bring a druid under half health | The log says she calls a wolf, a wolf appears beside her with a summoning flash, and she does it once only |
| SH7 | 02, 03 or 04 | Kill every druid on the map, leave the soldiers | Within a few seconds every soldier on that map stops fighting and says one dazed line; clicking one talks. A map with druids alive keeps fighting |
| SH8 | The same, after the stand-down | Force attack one soldier | Every soldier on that map turns hostile again, not just the one; the first hit stops your attack and one more click carries on. No Karma lost |
| SH9 | Crossroads to England | - | Three of the archer pairs are druids |
| SH10 | 03, 04, 05 with Roger and Grace | Enter each map the first time | Each says one line, Roger first. Neither says it twice, and with one of them absent the other still speaks |
| SH11 | Finish the shrine four ways: talk her down; spoil the ambush and kill her; kill her; walk on with her alive | Reach England to Alamut with Roger, then the ending | Roger says the line for that outcome, and the ending shows the matching Shrine slide with the Druid Master on the stage, before the companions |

## 0.99.0 - the epilogue stage

| # | Where | Steps | Pass |
|---|---|---|---|
| ES20 | Finish the game, or `Ending tests` then `As I am` | - | After Javier the screen goes black and the stage opens with no visible pan. No crash on the teleport |
| ES21 | The same | Read through | Every slide this character earned plays, in order, with the right figure centre-stage and none left over from the slide before. Slides with no figure (the pits, the Savage Heart, the woodcutter, no allegiance) play on the empty stage |
| ES22 | The same, having talked Ahriman into death | - | The Templar slide is the one that says the order was never sworn to him: the flag survived the teleport |
| ES23 | The same | Press Escape on a slide | It advances to the next slide, and the credits still roll at the end |
| ES24 | With companions alive | - | Nobody you travelled with wanders into frame, and every figure stands still, including the golem and Fang |

## 0.98.1 - where the four roads met

| # | Where | Steps | Pass |
|---|---|---|---|
| XS22 | Crossroads Siege, on a save that has not entered it | Walk the road to the junction | The stand is at the junction just west of the catapult rocks, whole, and nothing is drawn over it. You can walk up to it from the road and click it. The description fires as you approach |
| XS23 | The same, with Jehanne or the golem, and soldiers still alive around you | Take that route | They reach the base of the stand before they die. If frozen men block them, the 12 second timer still ends the scene |

## 0.98.0 - the standard at the crossroads

**All of it needs a save that has not entered `Crossroads Siege`.** `XS6` and `XS7` also need that companion with you, and
nothing has proved a companion survives the act 5 portal, so **note if Joan or the golem is missing when you arrive.**

| # | Where | Steps | Pass |
|---|---|---|---|
| XS1 | Crossroads Siege, walk to the centre, north of the line through the map | - | You **see** the standard, upright, and it reads as a standard. If it lies flat or looks wrong, the mesh needs changing |
| XS2 | Click it, with none of the routes | - | The description and only *<Leave it.>* |
| XS3 | Thought 150 | *<Obliterate it.>* and click on | Fire, lightning, ice, shake. **All mana gone, about half your health.** The standard vanishes and a burn mark stands in its place |
| XS3a | The same | Compare your mana before and after | It is **zero**. 0.98.0's first draft took nothing, because a take larger than the pool fails |
| XS4 | **The row this exists for.** After any route | Stand among the soldiers | **Every English soldier stops attacking** and you can walk through. Stay among them for a minute, near bowmen and near melee men: barks keep coming from individual soldiers on screen, *"This is Spain..."*, and they keep coming as you walk Druids, golems and wolves still attack. If soldiers keep swinging, the names or the pacify failed |
| XS5 | Divine 150, Tribal 150, and ST 10 with EN 8 | Each in turn | Each with its own text and effects. Brute force takes about two thirds of your health and no mana |
| XS6 | Joan with you | *<Look to Jehanne.>*, *Do it.* | She **walks to the standard** before the light takes her, her body stays there, the soldiers wake, and the ending shows `900 friend joan standard`. **Refusing keeps her** and the standard stands |
| XS6a | **The cutscene.** XS6 or XS7, in the thick of the fight | - | **Nothing moves but the one walking, and you take no damage.** The camera follows them to the standard and holds on the body, then returns to you with your controls back. **If you are left unable to move, that is the bug this row exists for** |
| XS7 | War Golem with you | *<Order the golem to destroy it.>* | It **walks to the standard**, then explodes, and the ending shows `900 friend golem standard` |
| XS8 | **Wounded.** At 60% health, and again below 25%, any route | - | You survive it, and **nothing hits you during the scene**. Controls come back afterwards |
| XS9 | **Judgement.** A mage at the Siege | What is your level, and your school total? | Is 150 a main school rather than a hybrid? |
| XS10 | **The regression.** Finish the game without breaking it | - | No `900 order standard` slide, and Joan's and the golem's usual slides |
| XS11 | **The price.** After any route | Attack one woken soldier in melee, then one with a bow or spell | He alone fights back in **both** cases. The rest stand. **Karma falls by 50 per kill.** XP and the drop still arrive |
| XS12 | XS11, then finish the game | - | `900 order standard blood`, not the plain slide |
| XS13 | Sewers stash at low Sneak; break an ogre charm with ogres in view | - | *"Oi! Hands off..."* appears over the stash. The charm line comes from one ogre, which may be off screen, so note whether it reads as silent |
| XS15 | **Fresh spawns.** Fight a Royal Guardsman, a Sergeant, a Bowman and a War Golem down past half | - | Each ability prints a line in the log naming the enemy and what it did, once per enemy, and no English bark mentions a shield |
| XS16 | **Draught, undisturbed.** Hit a Royal Guardsman, English Captain, English Lieutenant and English Bowmaster to under 40% health, then stop damaging that man for three seconds | - | Each logs *"reaches for a healing draught"*, stands fidgeting and does not attack or move, then logs *"drinks a healing draught"* with visibly more health and the Divine Strength effect, and goes back to fighting. A bowman's fidget is sped up, not cut off |
| XS17 | **Draught, spilled.** Same four, but land any hit inside those three seconds | - | About 40% of hits log *"is struck and spills the draught"*: health does **not** rise, and he attacks again at once rather than finishing the fidget. The rest log *"takes the blow and keeps drinking"* and he still heals at the end unless a later hit spills it. Bring him under 40% again: he never reaches for another |
| XS18 | **Killing blow.** Take one from above 40% to dead in a single hit, and kill another mid-fidget | - | The first plays his death and stays down with no *"reaches for"* line; the second stays dead with no heal or effect afterwards |
| XS21 | **Waking.** Stand among soldiers and break the standard | - | Within about three seconds of the scene ending, every man in view says a bewildered line once, not all in the same instant, with none of them in the log. After that it settles to the occasional line |
| XS20 | **The stand.** Find it at the crossroads before breaking it | - | A dark twisted druid lamp-stand, whole and fully visible with nothing drawn over it, and the opening text calls it a lamp-stand. The charm effect pulses at its lamps every four to six seconds, silently, and stops the moment it breaks. After it falls the burn scar sits under where its base was, and sacrifices walk to its base |
| XS19 | **Talking to them.** After the standard breaks, hover and click several English soldiers. Then force attack one | - | The cursor shows talk, not attack, on a man you have not hit. The player walks up and he says one of the eight waking lines over his own head. Force attack still works. A soldier you have damaged fights back. Your attack stops after that first hit, and one more click on him then attacks continuously as normal, without stopping at each swing |
| XS14 | **Save and reload.** Save just after the break, reload, leave the map and return | - | Soldiers stay stood down. If barks stop after a reload that is minor; note it. Karma and the slide flag survive |

## 0.97.4 - the ending can finish

**Use a spare save.** Playtest Kit, Merchant Lope or Jafar, travel, *The end of the game*. This is the only release whose
fix has never been seen working before this, so `EF1` stands in for `ES1` and `OE1`, which were never played. `EF1` passed in play on the kit warp: no crash, two slides, credits.

| # | Who | Steps | Pass |
|---|---|---|---|
| EF1 | **The row this exists for.** A character in no faction with no companions | Take the kit's ending warp and click through | **The game does not crash**, some slides play, and **the credits roll**. A freeze or a crash to desktop means the recursion or the advance is still wrong |
| EF2 | A character who has had companions | The same | Companion slides appear **after** the order slides, and the credits come last. This has never once played |
| EF3 | Any | Press Escape on a slide | The next slide comes up and the credits still roll |
| EF4 | A character with no slide for several steps in a row | Watch the gaps | No visible hang: empty steps pass in a blink. If there is a long blank pause, tell me how long |
| EF5 | **Judgement.** A full character | Read the whole ending | Does it drag? Up to about 30 slides can now play |
| EF6 | Ally with Huko and reach the seer | - | *"Thank you! Now quickly come with me."* now appears over the shaman |

## 0.97.3 - the war in the caves

**All of it needs a save that has not entered act 5**, because a map's entity list is frozen on first visit.

| # | Where | Steps | Pass |
|---|---|---|---|
| HJ1 | `01 Heart Entrance`, reach Huko without fighting if you can | *"I have come to help the Prophet."* | The Hujark **standing around you** stop attacking at once. This row proves the retarget. If they keep swinging, the names or the spawn timing are wrong |
| HJ2 | HJ1, walk on to `02`, `03` and `04` | - | No Hujark attacks you. `03 Tourniquet of Pain` is the map that failed most |
| HJ3 | **The war.** HJ2, stand back on 02 or 03 | Watch | English and Hujark fight each other without you |
| HJ4 | Hit an allied Hujark | - | He turns on you, as before. Note whether the rest do |
| HJ5 | **The seer.** Ally, reach `05`, kill the Assassin and the English guard only | - | You can talk to Nostradamus **without touching the shaman or the Hujark guard** |
| HJ6 | **Safe conduct**, Speech 75 | Walk the whole act | Same as HJ1, HJ2 and HJ5 |
| HJ7 | **The regression.** Ignore Huko, or fight him | Walk the act | Hujark attack as always. No English appear |
| HJ8 | **Judgement.** Compare a full walk on the ally route with the ignore route | - | The ally route should now feel like choosing a side. Note if the two armies leave too little to do, or too much |

## 0.97.2 - the pen at Toulouse (issue #9)

**All of it needs a save that has not entered Toulouse**, because a map's entity list is frozen on first visit.

| # | Where | Steps | Pass |
|---|---|---|---|
| FP1 | Talk Lethos into leaving with Thierry alive | Watch the fade | The titans go. **The prisoners and Thierry are still in the pen afterwards**, and nobody attacks |
| FP2 | FP1, click a villager man or woman | - | *"The ogres have gone, and nobody will say why..."*, not the old downcast line. The child says *"Is it over?..."* |
| FP3 | FP1, click Thierry | *"The titans have gone. All of them. You are free to go."*, then *"Then go..."* | *"Follow me, brothers!"*, then he **and all three villagers walk** out along the path. If they stand still, the AI Done did not land |
| FP4 | FP3, follow them | Wait 30 seconds | They disappear at the end of the path and do not stand there forever. Clicking one mid-walk does nothing |
| FP5 | FP3, go to Montaillou | - | Thierry is at the north of the hamlet, once. Esclarmonde thanks you. His reward works |
| FP6 | **Walk away.** FP1, leave Toulouse without talking to him, go to Montaillou, come back | - | Thierry is in Montaillou, and the pen is empty on your return. **He must not be in both** |
| FP7 | **Thierry dead.** Kill him or let him die, then FP1 | Click a villager man or woman | *"Thierry is dead..."*, then *"You are free to go."* Everyone walks. No balloon, and Esclarmonde still offers the dead-husband reply. The child never offers this |
| FP8 | **The regression.** Any other ending: free them through Thierry, kill the titans, or Memnos | - | Exactly as before. `TD3`-`TD4` still pass, and no villager uses the new lines |

## 0.97.1 - everything DaVinci recorded

**`DL3` needs a save that has never entered the workshop, and `DL5` a save that has never walked through the portcullis.** The
others are dialogue and reach existing saves.

| # | Where | Steps | Pass |
|---|---|---|---|
| DL1 | Montaillou, first talk to DaVinci | Take *"A pity you survived the crash."* | His usual *"It pains me to see a dark nature..."*, as vanilla |
| DL2 | Talk again, *"What are you doing here?"*, then *"Why are you checking on my progress?"*, then *"And what makes you think..."* | - | You **hear** *"I have suffered quite enough of your insolence..."*, and afterwards he resumes his muttering at the flying machine. Only one copy of the reply shows |
| DL3 | Workshop, press a coloured button on the steam engine three times, and a fourth | Watch DaVinci | First press only hisses. Second: *"No! Not that button!"* Third and fourth: fire, 25 damage, and **you hear** *"Don't touch that button again!"* |
| DL4 | **The regression.** A polite character in Montaillou | Ask for his help once, never insult him | *"Youth today..."* is the only route to any rebuke, and `320 general surly response 3` cannot appear on the first one |
| DL5 | New game, wait for Guard Tomas to open the gate, then walk through | Listen | *"Come, let's explore this grand city!"* over DaVinci as he follows you in, once only, then *"Now what did I need from the market again?"* when he arrives. **Judgement:** does it overlap his portcullis line or the market line? Rushing the gate may clip the portcullis line |
| DL6 | Secret chamber, hand him the rotary gear | *"Your rotary gear. Your engine cut it."* | You **hear** *"Ah! There! It is complete."*, then with no click the silent `902` text. The gear leaves your inventory and the quest completes once |

## 0.97.0 - caltrops, and captives in the yard

**`SP5`-`SP12` need a save that has not left the Slave Pits**, because the opening map's entity list is frozen on
first visit. `SP1`-`SP4` need enemies spawned after install.

| # | Where | Steps | Pass |
|---|---|---|---|
| SP1 | Any `Theif`, `Sewer Theif` or `Assasin`, melee | Hit one until it drops a patch | You **see** spikes on the ground. If you see nothing, the model or `Cur Sequence` is wrong |
| SP2 | Same | Stand on the patch | A hit about a second later, with the Spike Hit effect, and the patch is gone |
| SP3 | Same | Step off before the tick | No damage, and the patch stays armed |
| SP4 | **The regression.** Slave Pits, wound the slavers | - | No caltrops from any `Thug`. They are not guild thieves, and 0.97.0 briefly gave them the drop |
| SP4a | Montserrat grove, then an Assassin Master in the Assassins' caves | Wound one | One patch, once each, as `SP1`. A spellcaster that never closes to melee should still drop one when hurt |
| SP5 | Leave the pits, come back through the exterior | Walk to the yard | Five captives and the buyer stand there, idle, and none of them fights |
| SP6 | Same, goblins | Look at them | They animate as goblins, not frozen or in a T-pose |
| SP7 | Don Alfonso | **Free** | His thanks, 300 gold, +50 karma, he disappears. **Karma must not also fall by 100**: this row proves the `Gone` guard |
| SP8 | Reload, Don Alfonso | **Sell** | His line, 750 gold, -75 karma, he disappears |
| SP9 | Reload, Don Alfonso | **Kill** | He dies at once and karma falls by 100, once |
| SP10 | Reload, a Sylvant | Attack with a weapon rather than the reply | If the game lets you, the kill costs 125 karma. Note if it will not let you target them |
| SP11 | After any choice | Leave and come back twice | Nobody who was freed, sold or killed returns, and nobody is doubled. This row proves `Placed` |
| SP12 | Finish the game after SP7, SP8 and SP9 in turn | Watch the slides | Exactly one `900 order pits` slide, matching the choice, none if you never decided. With `Fixt Inquisition Hostile` set, no buyer and no Sell reply |

## 0.94.0 - four lines that were one wire away, and monks under the cathedral

Three rows want a specific setup. **`LE7` and `LE9` need a save that has never entered the Blacksmith
map, and `LE10` needs Michel not yet spawned**, because a map's entity list is frozen on first visit and
a can edit reaches only creatures spawned after install. `LE1`-`LE6` work on any save.

| # | Where | Steps | Pass |
|---|---|---|---|
| LE1 | Montaillou, DaVinci, the gem is with the Inquisitor | Reply *"I could try to speak with the Inquisition about the gem."* | You **hear** *"Ah, I would owe you a great debt..."* and the conversation ends. It must not be his goodbye. Fails with goodbye: the retarget did not ship |
| LE2 | Same, via *"I could not, in good conscience, oppose the Inquisition"* | Take the same reply from `320 no to inquisition` | Same line. The reply appears in two places and both were moved |
| LE3 | Same, after LE1 | Talk to him again | He is still there and still talkable, and the gem quest is unchanged. `10 Goodbye` used to run here, so this is the row that proves it did nothing he needed |
| LE4 | DaVinci, holding the Spirit Transfer Gem | Hand it over, either reply | You **hear** *"You've returned with a feisty spirit!"*, then 3001's silent text follows with no click on a blank reply |
| LE5 | Same | Finish the scene, count your gold | **1000** gold, once. If you see 1400, 340's payout survived |
| LE6 | Demonic spirit, karma 800 or below. The dragon warning, and the druid finale | Take any of the three exits | *"Lead the way, O Dark One."* and **you get control back**: the node has to end the spirit's scene. Then repeat above 800: unchanged, and exactly **one** copy of each exit is offered |
| LE7 | **Fresh save.** Attack Eduardo | Get jailed, escape, walk back into the shop | About two seconds in: *"Perhaps now you will think twice about attacking me..."*, voiced, over **his** head. Judge the delay. If he is not standing yet there is no line, and `Delay=2` needs raising |
| LE8 | Same | Leave and come back | Silence. It plays once |
| LE9 | **The regression.** Fresh save, never attack him | Enter the shop, buy something, leave, return | No line, customers as normal, greeting unchanged. The spawn point is shared with both of his setup relays |
| LE10 | **Fresh spawn.** Kill Andre, then attack Michel | - | *"By God you are a fiend that doesn't deserve life!"* |
| LE11 | Attack Michel with Andre alive | - | *"Brothers! Help me!"* as always |
| LE12 | **Judgement.** Read the Demonic split beside vanilla | Does *"Dark One"* land at 800, or does it want a lower bar? | Karma 1000 is neutral and 0 is the worst there is, so 800 is a moderately bad character. Each of the three exits carries the number twice, in `tools/build_loose_ends.py` |
| LE13 | Barcelona Cathedral, walk down into the crypt | Stand there a full 2:18 | The monks fade in as the cathedral's ambience fades out, and the loop point is not jarring. **Note whether this save had already entered the crypt.** If an old save keeps the cathedral loop and a fresh one chants, the mix is frozen into the save and the release notes must say so |
| LE14 | Same | Go back upstairs, then fight the spirits in the crypt if you have not | Upstairs is the cathedral's own ambience again, so the chant has not followed you. Note what plays in the fight: it should be whatever played before, because Medium and Full were left alone |

## The twenty-one meshes, and the pools that deliver them

0.89.0 wires magic weapons to the Better and Special meshes the game shipped and never used. Two
halves, and they carry very different risk.

The **meshes** are the low-risk half: all 21 were looked at in the hand through the Playtest Kit before
any of this was written, and three defects found there are fixed in this release. `WM2` through `WM8`
re-confirm them in their real setting rather than on a probe item.

The **pools** are the half to be careful with. Melee additions are now copied per base weapon and
reached through a per-base group that nests a shared one. If that tree is wrong, magic melee weapons
stop rolling enchantments at all -- a far worse outcome than the cosmetic gap being closed. `WM1` is
first for that reason, and it is a row that can fail while every mesh row passes.

**`WM1` is passed**, and from the save rather than from a look: `magicweapons.sav` names five per-base addition copies rolled across five base weapons, with `Slow Factor` arriving from a different copy on each of three of them. `WM5` passed in the same session. `WM8` passed too, with `BowBetter` at the right size on a rolled bow, and `Crossbow of Luck` rolled as a `Special` and requested `CrossBowSpecial` correctly -- so the grade mechanism works end to end. **`WM7` and `WM9` are the rows no one has walked.** `WM3`, `WM4` and `WM6` still want a look, `WM3` and `WM4` because no Special has yet rolled from a per-base *melee* pool and a kit grant cannot stand in for one.

| # | Where | Steps | Pass |
|---|---|---|---|
| WM1 | **The row that matters.** Any magic melee weapon, from a drop or a merchant | Read its name and tooltip | It has an **enchantment name and a working effect** -- *Long Sword of Snakebiting*, not a bare *Long Sword*. If magic melee weapons have stopped rolling enchantments, the per-base group tree is broken and nothing else in this release matters |
| WM2 | A **Better** magic long sword, equipped | Compare against a plain one in hand | The blade is visibly a different, fancier mesh. Both at the same size: the family shares `Render Scaling=0.55`, so the variant reads about 12% longer and no more |
| WM3 | A **Special** magic long sword, equipped | Compare against plain and Better | A third distinct mesh, not a repeat of either |
| WM4 | A **Special** magic scimitar, on a **male** character | Equip it and look at the blade | It **appears**, and the blade hangs **down**. Both halves are fixes: the mesh was absent from the male registry so it rendered nothing, and the art itself was rotated. If it appears blade-up the rotation axis is wrong; if it does not appear, the registry patch did not take |
| WM5 | A **Better** magic war hammer, on a **male** character | Equip it | It appears. This is the second registry entry, and unlike the scimitar its art needed no rotation |
| WM6 | A **Great Mace**, magic or not | Look at it in hand | It is **the size it has always been**. An early build of this release shrank it 11% on a pattern match and that was reverted, so a Great Mace that looks smaller than you remember means the revert did not reach the build. A magic one still rolls enchantments but shows no mesh change, because no Great variant art exists |
| WM7 | A **Better or Special** magic **Composite** Long Bow | Compare against a plain Composite Long Bow | Same mesh, `BowSpecial`. The Composite's own base art is the best bow in the game, so its copies name `BowSpecial` at both tiers rather than downgrading it to `BowBetter`. **The grade is the whole row.** A Composite carrying a Basic addition such as `of Dodging` has already been held in play and looked right, but Basic additions name no mesh, so that proves only that the Composite's pool delivers. Confirm the enchantment is Better or Special before reading anything into the model |
| WM8 | A **Better** magic **plain** Long Bow | Compare against a plain Long Bow | A different mesh at **the same size**. It rendered 1.8x oversize before the scaling fix, so an obviously huge bow means the `MODEL.TXT` edit did not reach the build |
| WM9 | **The regression.** Load a save from 0.88.2 or earlier that holds a magic melee weapon | Look at it | It still has its enchantment and its effect. The 29 original additions were deliberately kept and repointed rather than deleted, because saves reference them by path -- if an old magic weapon has lost its enchantment, that decision failed |
| WM10 | **Judgement, not pass/fail.** Collect magic weapons over a stretch of play | Watch the variety of enchantments | It should feel unchanged. Each base weapon's pool is asserted to keep vanilla's 3/20/6 shape with nothing double-weighted, so any felt change in variety is worth reporting as a surprise |

## Gate 4 - regression and stability

| # | Check | Pass |
|---|---|---|
| S1 | Save and reload after gaining Goblin Chum | Rank and bonuses survive |
| S2 | The other mods in the tools repo still work when enabled alongside | No conflict on any shared file |
| S3 | No conversation crashes or shows "the executable or data file has become corrupted" | Clean |
| S4 | Leaving and re-entering Goblin Warrens on the same save | Girl and Guards persist |
| S5 | Killing the Girl / the Guards | No script errors; camp hostility behaves normally |

---

## Known gaps in 0.1.0 - not bugs, do not report

- **Talking to Esteban about the local dangers arms the Crossroads goblin encounter, with
  no quest required. That is vanilla.** The path `30 Dangers` -> `500 goblins` ->
  `500 goblin continued` fires `Relay Name=goblin encounter` unconditionally (unless
  `Corner Goblins Dead`), and there is no quest gate anywhere along it. Fixt's only change
  to that file is a one-line repair to a dangling `Goodbye` target. Confirmed by testing
  in 0.1.0-rc1. **0.1.1 changes this**: the patrol now spawns neutral and the encounter is
  a conversation, so the X-cases below replace this behaviour. Attacking them still starts
  the vanilla fight.
- **`River Dryad Take Goblinkill quest Grumjun NOT dead High Outwit.can` is read by no
  conversation in the game.** Fixt repairs it alongside its twin for consistency, but
  nothing references it, so no test can observe the change. Do not hunt for it in play.
- ~~**The `Midlevel` / `Highlevel` / `NOT` gates are referenced nowhere yet.**~~ Stale as of
  0.2. `Midlevel` is read by the Goblin Patrol Leader and the goblin jailor, `Highlevel` by
  the Khan and the villagers. `NOT` is still referenced nowhere.
- The goblin and Torquemada quests still do not fail each other, and harvesting the
  woodcutter's eyes still moves no karma; neither is scheduled yet.
- **The captive child on Scar Ravine works, and needs nothing.** Investigated in 0.2 and
  cleared on three counts, recorded so nobody re-opens it. (1) `60 Boy freaks` looks
  orphaned in `Goblin guarding Woodcutter daughter.DialogTree`, but it is a stray duplicate
  -- the map correctly plays the child's own copy from `Woodcutterson.DialogTree`, and the
  balloon exchange runs. (2) The rescue pays off: `Woodcutter Forest.zax` selects
  three ways, and `daughter saved` reaches `6 saved daughter` and its reward. (3) The
  Woodcutter's `90 Player return A-1` through `160 Player Return G` are **superseded, not
  cut** -- `2 Return Dialogue angry` (11 replies) and `3 Return Dialogue happy` (10) are
  the consolidated greetings that absorbed that whole series through reply-level gates.
  What is genuinely unused there: three aggro barks (`100 dinner`, `100 take our meal`,
  `100 take brain`). Wiring `100 take our meal` would need a captive-death trigger on a map
  the mod does not own, for one line.
- **The Darsh jailor scene works too** -- see the 0.2 jailor section. Vanilla wires it end
  to end; only the rank reply is Fixt's.
- **Every goblin conversation with player replies is now touched.** `GoblinCrier`,
  `GoblinLt`, `Goblin Hut Ritual Sayings` and `Goblin Shaman` remain vanilla: they are
  balloon banks with no player replies at all, and are correctly left alone.
- **`GoblinGuards` is an overheard exchange**, not a branching conversation. Four nodes,
  no player replies -- that is how it shipped.

---

## Triage - symptom to likely cause

| Symptom | Look here first |
|---|---|
| A gated reply never appears, on any build | The `Requirement=` name did not resolve. **This is the release's top known risk**: `Outwit 7+`, `Schmooze 7+` and `Tribal 80+` were re-authored into `Requirements/Attributes/` because no shipped DialogTree references their original folders. Reasoned from precedent, not proven. |
| A gated reply appears for *everyone* | The requirement resolved to nothing and defaulted open -- same root cause as above |
| An NPC is missing entirely | Save staleness first (L1.1), then the generator's `Position X/Y`. Bad positions fail as silently as a bad spawner class |
| NPC present but not talkable | `Interaction Type` should be `GetCloseThenTalk`; check the `CDisplayDialogTreeAction` node ID matches a real node |
| Conversation opens then immediately errors | "executable or data file has become corrupted" almost always means a malformed DialogTree -- check the wrapper and brace balance |
| Faction bonuses never granted | `CAssignFactionToCharacterAction` on Hrubjub's completion reply. Field names are `Faction To Assign` and `Character To assign` -- the lower-case `a` is authentic and must not be "fixed" |
| Change does not appear at all despite a clean build | The loose `data\` mirror (A0.11). Re-run `build`, which syncs it |
| Prices identical in both Hub'blub stores | The gated reply is opening `Hubglubs Store` rather than `Hubglubs Chum Store` |

---

## Sign-off

A release stops being a candidate when Gates 0-4 are green and the two characters have
both completed Gate 2. Record the result here per release.

| Release | Gate 0 | Gate 1 | Gate 2 (A) | Gate 2 (B) | Gate 3 | Gate 4 | Signed off |
|---|---|---|---|---|---|---|---|
| 0.1.0-rc1 | PASS (automated) | - | - | - | - | - | **not yet** |
| 0.1.4 | PASS (automated) | PASS | PASS | - | - | - | **published as full** |
| 0.2.0 | PASS (automated) | - | partial | - | - | - | **published as full** |
| 0.2.1 | PASS (automated) | - | - | - | - | - | **published as full** |
| 0.3.0 | PASS (automated) | PASS | partial | - | - | - | **published as full** |
| 0.4.0 | PASS (automated) | - | - | - | - | - | **published as full, entirely unplayed** |
| 0.4.1 | PASS (automated) | - | partial | - | - | - | **published as repair** |
| 0.5.0 | PASS (automated) | - | - | - | - | - | **superseded, crashes on entering the vault** |
| 0.5.1 | PASS (automated) | - | - | - | - | - | **published as repair, unplayed** |
| 0.6.0 | PASS (automated) | PASS | partial | - | - | - | **published; played only as far as the Juan rescue** |
| 0.7.0 | PASS (automated) | - | - | - | - | - | **published, entirely unplayed** |
| 0.8.0 | PASS (automated) | - | - | - | - | - | **published, entirely unplayed** |
| 0.8.1 | PASS (automated) | - | - | - | - | - | **published as repair; fixes three played defects, itself unplayed** |
| 0.8.2 | PASS (automated) | - | - | - | - | - | **published as repair; five played Quinn defects, itself unplayed** |
| 0.8.3 | PASS (automated) | - | - | - | - | - | **published as repair; Amir's fix played on the reporting save** |
| 0.8.4 | PASS (automated) | - | - | - | - | - | **published as repair; the fifteenth sale itself not yet played** |
| 0.9.0 | PASS (automated) | PASS | partial | - | - | - | **published; Na Roqua chain and Machiavelli's refused branch played and passing, the rest unplayed** |
| 0.9.1 | PASS (automated) | - | - | - | - | - | **published, entirely unplayed** |
| 0.9.2 | PASS (automated) | PASS | PASS | - | - | - | **published as repair; every piece played on a fresh Port District** |
| 0.9.3 | PASS (automated) | PASS | PASS | - | - | - | **published as repair; the perk proven from the combat log, the goblin's answers played** |
| 0.9.4 | PASS (automated) | PASS | PASS | - | - | - | **published as hotfix; the crash reproduced from the screenshot, every repair played** |
| 0.10.0 | PASS (automated) | PASS | partial | - | - | - | **published; Grove, wounded assassin, Sahar's approach and the journal played on one run, the rest unplayed** |
| 0.10.1 | PASS (automated) | - | - | - | - | - | **published; the stash barks built and unplayed (MS27-MS29)** |
| 0.10.2 | PASS (automated) | - | - | - | - | - | **published; the jailor's lesson and the sprung bark built and unplayed (MS30-MS32)** |
| 0.10.3 | PASS (automated) | - | - | - | - | - | **published; Esteban's line, the two returns-after-attack and the extra guard built and unplayed (MS33-MS35)** |
| 0.11.0 | PASS (automated) | PASS | partial | - | - | - | **published; the gate, the undercroft's five exits, the escort, the hall's stand-down and the Wasp Queen played (PM1-PM14, PM24); Sahar's prisoner talk, the ring and the rout unplayed (PM15-PM23)** |
| 0.12.0 | PASS (automated) | PASS | - | - | - | - | **published, entirely unplayed (CP1-CP15); repairs go to 0.12.1** |
| 0.13.0 | PASS (automated) | PASS | - | - | - | - | **published, entirely unplayed (RN1-RN29); repairs go to 0.13.1** |
| 0.14.0 | PASS (automated) | PASS | - | - | - | - | **published, entirely unplayed (MO1-MO30); repairs go to 0.14.1** |
| 0.15.0 | PASS (automated) | PASS | - | - | - | - | **published, entirely unplayed (TO1-TO34, TD1-TD6, MO31-MO33, CP16, GD1); repairs go to 0.15.1** |
| 0.16.0 | PASS (automated) | PASS | - | - | - | - | **published, entirely unplayed (CR1-CR58); carries 0.15.1's Saladin Favored fix; repairs go to 0.16.1** |
| 0.17.0 | PASS (automated) | PASS | - | - | - | - | **published, entirely unplayed (NO1-NO96); repairs go to 0.17.1. NO1 and NO81 are the two rows that prove the release** |

0.2.0 was published as a full release on the maintainer's call, not because the gates were
green. Of its five items only the Goblin Girl's follow has been played; the Khan's
campaign, the report-back, the jailor's rank route and the Grumdjum fix are verified in the
built archive and unplayed. Gate 0 catches a broken reference, never a gate that resolves
wrongly, which is the failure mode this release carries most of.

Character B has never walked any release. That is the outstanding hole in the whole
project, not a 0.2.0 problem.

**Four consecutive releases are now unplayed, and the debt compounds.** 0.6.0 stops at the Juan
rescue; 0.7.0, 0.8.0 and 0.9.0 have never been launched. 0.7.0 changed a late-game promotion for
every faction combination and 0.9.0 edits two maps in Act 3, so the untested surface is no longer
confined to the features each release names. Gate 0 has caught real defects throughout -- a brace
on the wrong line, a missing structural blank line, two map parts that lost their indentation --
but it has never once caught a check that resolves *wrongly*, which is the failure mode all four
of these releases carry.

**0.6.0, 0.7.0 and 0.8.0 have no Gate 2 cases in this document.** That is a gap, not a claim that
they need none: their features are described in `docs/releases.md` and were never translated into
cases here. 0.9.0 is the first release since 0.5 to get a section.
