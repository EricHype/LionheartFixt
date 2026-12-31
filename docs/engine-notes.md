# Engine notes - what the game actually does, and what this project keeps getting wrong about it

Facts about the engine that cost a release to learn, and the method rules that came out of the same
mistakes. This exists so the next release does not re-derive them, and so a claim here can be
**checked** rather than trusted: every number below is counted against `data.dat.vanilla.bak`.

Most of these were paid for in public. The right-hand column of the last table names the release
that found each one, and several of those releases exist only because the one before them was
wrong.

---

## Contents

- [How content is reached](#how-content-is-reached)
- [The save, and what reaches it](#the-save-and-what-reaches-it)
- [Shapes that crash](#shapes-that-crash)
- [Characters and their behaviour](#characters-and-their-behaviour)
- [Skills, spells and the skill window](#skills-spells-and-the-skill-window)
- [Wands](#wands)
- [Items, additions, and what a number is worth](#items-additions-and-what-a-number-is-worth)
- [Equipment slots, and the one the game never filled](#equipment-slots-and-the-one-the-game-never-filled)
- [Method rules](#method-rules)
- [What each lesson cost](#what-each-lesson-cost)
- [Dormant engine features](dormant-engine.md) -- a separate page: the 105 classes vanilla never uses, which work, and which crash

---

## How content is reached

**A node's shape tells you how it was meant to be delivered.** Three signatures, and reading them
correctly is the difference between restoring a scene and inventing one:

| the node has | it is | fire it with |
|---|---|---|
| replies | a conversation | `CDisplayDialogTreeAction`, from a map or a specifier |
| no replies at all | a balloon | `CDisplayDialogBalloonAction` |
| blank reply text, no target node, `CSendAIDoneMessage` | a **cutscene** a map was supposed to show | a relay, after whatever beat it belongs to |

So "this node has no replies" is not evidence that anything is unfinished: `1100 Found Mana` has
none either and is fired, as a balloon, from `First Mana Pickup Spirit Call.can`. And
`500 davinci gives a gift to help you get started male` had the cutscene signature, which named its
host before any map was searched.

**"No reply points at this node" is not "unused".** A map or a can can open a node directly, and 325
vanilla balloon firings land on recorded nodes (counted for 0.56.0). Grep the `.zax` files for the `(tree, node)` pair
before calling anything orphaned.

**A tree's own root can name the trigger that was never built.** `DaVinciBarcelona`'s
`Default Canceled Node Action` activates `detect player for davinci gift` -- an entity that exists
in **no map in the game**. A name that only a dialogue tree mentions is cut wiring, and nothing in
the project's gates crosses that boundary.

**Node references resolve under three different rules.** A map or can naming a node matches it
**byte for byte**, and a mismatch is a hard crash on map entry -- `800 general attack ` ships with
a trailing space. A reply's `Go to node ID=` is trimmed and case-folded. Voiceover resolves as
`<TreeName> VOs/<Node ID>.ogg`, trimmed.

**A reply added inside a cutscene inherits that cutscene's duty to end it.** The Montserrat
send-off runs inside `CBeginNonInteractiveSequenceAction` with `Disable Player Controls=1`, and
exactly one reply in Lord Javier's tree fires the relay that ends it. 0.9.0 added a fourth option
that reached a node whose own exit did not, and the result was a soft lock that shipped for a year.
Before adding a reply, ask what opened the node it sits on.

**Experience from a dialogue tree needs a named marker entity in the current map.**
`CGiveExperiencePointsToAllPlayersAction` takes `Get XP Frome=<marker>` plus `Experience Points To
Add=1`; the marker carries the real amount. Of 430 awards in trees, **0** use `$Trigger` with a
literal, and `$Trigger` resolves only inside cans. A save that predates the marker can never be
paid, because a room's entity list is frozen on first visit.

**A conversation must silence the speaker's balloon loop first.** The engine plays one voice line at
a time, so a repeating `CDisplayDialogBalloonAction` keyed to an NPC cuts off any conversation that NPC
is given. Vanilla's answer is a `CDeactivateAction` on the balloon host, fired immediately before the
`CDisplayDialogTreeAction`, and it uses it at **both** of its own DaVinci conversations in the Gate
District. 0.58.1's gift scene was the third and the only one that did not, so his idle commentary talked
over 25 seconds of recorded line. Counted across every shipped map, **65** balloon hosts can fire more
than once and all 65 are vanilla's -- this project has added none, which is why the gift was the only
case. The deactivation is permanent in vanilla too: nothing ever re-activates `davinci banter relay`.

**Item counts are expressible, by repetition.** `CActionCheckForInventoryItem` has no count field in
any of its **653** uses across vanilla's `.can`, `.zax` and `.dialogtree` files; N checks AND'd with N removes really does require N, confirmed in play with
Quinn's wasp stingers.

**A removal takes the first matching stack, and a potion is only `Potion`.** `CActionRemoveInventoryItem` runs
`0x00493ed0`, which asks `0x0042a7c0` for the item: a walk of the inventory array from the start, returning the first
entry whose `+0x78` (the saved `Origonal Item`) equals the requested resource. Every potion is base `Inventory
Items/Potion` plus an addition, and the addition is never compared, so asking for a potion takes one from the oldest
potion stack, whatever it holds: Bernat's errand took a Potion of Master Thievery (0.99.52, from play). Counting by
repetition counts potions of every kind, nothing reorders an inventory, and no loop can find a healing one. Only an item
with its own `.InventoryItem` file (Fernand's Draught) can be asked for exactly. The fix after 1.0 is in
`docs/after-1.0.md`, "Healing potions a script can ask for".

---

### Relays cross maps, but only deliberately

A `CTriggerRelayAction` fires an entity **in the current map**. To reach another one, wrap it:

    COtherMapAction { Action=CTriggerRelayAction { Relay Name=... }, Other Map Name=2 Montserrat/01 Grove Exterior }

Sahar's ring reply uses this to stand the garrison down in the Grove and on Level 1 while the
player is on Level 2. A relay fired *without* the wrapper, whose receiver lives in another map,
does nothing and reports nothing -- which is what "`garrison routs` is dangling" looked like
before the wrapper was spotted two lines above it.

### Choosing between versions of a scene: the forcing object

When several routes lead to the same cutscene, the game does not work out where you came from. It
reads a **forcing object**: an inert `CEntityBase` sitting in the destination map with `Active=0`,
which the route switches on before it sends you. `Church Interior`'s `Choose NIS Player` tests
four of them -- `if dark wielder`, `if wielder`, `if inquisition`, `if templar` -- and only then
falls back to guessing from the player's faction.

Routes set theirs from wherever they happen to be, through `COtherMapAction` when that is another
map. **A route that sets nothing falls through to the faction guess**, which is how the Knights of
Saladin summit played the Inquisition cutscene for every Inquisition character who took it
(issue #14). The retail game ships that summit with no branch selecting it at all.

If you add a route, add its forcing object, test it ahead of the faction fallbacks, and clear it
when the scene ends -- none of the four shipped ones do, so all four can in principle capture a
later arrival at a `Trigger Only Once=1` relay.

### Two requirement fields, and they are not interchangeable

A dialogue reply can carry both, and 366 vanilla replies do, so they AND. But they hold different
things:

| field | holds | vanilla uses |
|---|---|---|
| `Requirement=` | the path of a named requirement can | 10,892 |
| `Custom Requirement=` | an inline expression tree (`CAND`, `CIsGreaterThan`, `CActionExpression`...) | `CAND` alone appears 394 times |

Putting an expression in `Requirement=` is wrong -- only 23 odd vanilla cases do it -- and
`validate.py` reports it as an unresolved requirement, which is how 0.80.0's first draft was
caught before shipping.

### Requirement references never contain a slash

All **1,568** requirement references in vanilla dialogue are bare basenames, even for cans that
live in subfolders: `Speech moreequal 40`, not `Skills/Speech/Speech moreequal 40`; `CH 7+`, not
`Attributes/CH 7+`. Zero use a path. `validate.py` reports the qualified form as an unresolved
requirement, which is the only reason 0.82.0 did not ship with six dead gates.

Check a basename is unique before relying on it -- all the skill, attribute and derived-attribute
cans are, but the Requirements tree also holds hundreds of bespoke per-NPC cans.

### An icon on a reply is a signal, so a wrong one gives the scene away

**57.1% of vanilla's 10,915 replies carry no `Icon` line at all**, so unmarked is the ordinary
case and an icon means something. The ones that exist, by use: `Exit Icon` 2,245, `Quest Icon`
1,189, `Fight Icon` 700, `Speach Skill Icon` 319, `Barter Skill Icon` 129, `Attribute Icon` 100.

The failure mode is subtle and it is not the obvious one. 0.82.0's first draft marked no failing
reply with a Fight Icon -- but it left `Quest Icon` on the safe reply and `Speach Skill Icon` on
the fatal one, so the quest icon marked the right answer, and at a node with two replies that is
a solved puzzle. **Where a choice is meant to be a judgement, every reply in it must carry the
same icon, or none.** Test it as a property: for each node, group replies by icon and check that
no icon maps to exactly one outcome.

## The save, and what reaches it

**A map's entity list is written into the save the first time the player enters, and restored from
there forever after.** Dialogue is not: it is read fresh at conversation time.

That asymmetry decides where a fix can live:

| the fix is | reaches an existing save | notes |
|---|---|---|
| a new level part | **no** | the player needs a character that has not entered that map |
| an edit to an existing part | **no** | same snapshot |
| a character template (`.can`) | **no** | read when the entity is created |
| anything in a dialogue tree | **yes** | including actions on a reply that name existing entities |

So a repair that must reach a live save has to be expressed as actions on a reply, naming entities
that already exist. Three releases this run used that route: DaVinci re-activated from his own
dialogue, and the Crossroads horse pacified, voiced and de-fanged through Alvaro's shop replies.

**Reading a save.** A `.sav` is brace-grammar text, but every visited map sits in a
`Current Temp File=TempFile` block as `Length=N bytes`, a `#### BEGIN TEMPORARY FILE ####` marker,
three little-endian uint32s and then a **zlib stream**. Decompressed, each blob is `.zax`-shaped. A
plain search of the file finds none of it: searching a quicksave for "Fernand" and "sailor" returned
zero while both sat in the Port District blob.

**A save keeps what an action removed, marked.** `CRemoveAIAction` does not take the AI out at once: it sets `Marked For Deletion=1`, and the entity drops it when it next updates. A creature far from the player may not update before the save, so its list still holds the removed entries. Measured 2026-12-10 after the Jehanne fight: the knights beside the player had one specifier, the fight one; the six entrance knights, off-screen, still listed the talk one and an earlier fight one, both marked, ahead of the live fight one. Read as live they looked like a click would still talk. **When reading a save, skip any AI with `Marked For Deletion=1`.** Whether a click skips a marked first specifier is not traced.

---

### Carrying a fact across acts without a journal entry

Quests work -- vanilla gates later-act dialogue on earlier-act quests five times, including
`BrotherMichel.DialogTree` in act 3 on an act 2 quest -- but all 326 shipped quest states carry
journal text, so a quest is the wrong vehicle for something the player should not read about.

The alternative is a **player-scoped scripting variable**:
`Derived Character Attributes/Game Scripting Variables/<name>.DerivedCharacterAttribute`. The game
ships 28, four of them NPC-death flags -- `Relican Dead`, `Herbalist Dead`, `Woodcutter Dead`,
`River Dryad Dead`. `Relican Dead`'s own description reads *"0 Means he is not dead. 1 Means he is
dead."* They live on the player, so they cross acts exactly as hit points do, and
`Display In Attributes Window=0` keeps them off the sheet.

Write one with `CAddCharacterModifierToCharacterAction` holding a
`CCharacterModifierDerivedAttribute` of `CConstant` 1. Read one in a `Custom Requirement=` with
`CIsGreaterThan` over a `CVariableDerivedCharacterAttribute`.

**The trap is `$Instigator`.** In a dialogue reply it is the player, so a plain write works. In a
**death script it is the killer**, so a companion's kill puts the write, item or title on the companion.
Measured in a 0.99.25 save: Ernesto killed the woodcutter, the eyes and liver given to bare
`$instigator` were in Ernesto's inventory, and `Woodcutter Dead`, written in the same script inside
`CForEachPlayerAction`, was on the player. Vanilla's second write of `Relican Dead`, in
`Slave Pit Exterior.zax`, wraps it the same way. Copy that whenever the write happens anywhere but a
conversation. lhcheck's `killer-grants` (A0.20) fails a death script that gives, records or reads on
`$Instigator` outside one; 0.99.26 wrapped the 72 sites it found (`tools/build_killer_grants.py`, `tools/build_woodcutter_fixes.py`).

**The second trap is `Modification is permanent=1` with `Allow Accumulation=0`: that write is never
recorded.** Measured in the maintainer's QuickSave of 2026-11-28: none of the ten flags Fixt wrote that
way was present, among them ones certainly fired (`Met the Goblin Khan`, `Fixt Shylocke Dead`, `Esteban
Dead`, and `Fixt DaVinci Inspected` after its line was chosen three times on 0.99.51). Every other
combination records. Permanent with accumulation (`Fixt Relican Came=4`, vanilla's `Vodyanoi Skulls
Sold=38`) climbs on every write. Not permanent and not accumulating (`Fixt Inquisition Hostile=1`,
`Fixt Raphael Dead=1`) records, stays at 1 however often it fires, and persists. Write a once-only flag
that way. `set_var` and four other builder helpers wrote the dead form from 0.10.3 on. 0.99.52 flipped
the 18 sites (`tools/build_flags_record.py`), and validate.py's `flag-records` check refuses the form.

## Shapes that crash

Four ways to produce a file that loads in every tool here and kills the engine. All four are now
checked by `tools/validate.py`.

| shape | what happens | checked by |
|---|---|---|
| a class value led by whitespace (`Then=<tabs>CClass`) | map refuses to load | `WS_CLASS` in `check_resource` |
| a map or can naming a node that does not match byte for byte | hard crash on map entry | `check_map_node_refs` |
| an `Array` whose `Item Count` disagrees with its contents | silent truncation | `check_array_counts` |
| **a field with an empty value followed by a `{` block** | *"Found unexpected '{' while parsing class ..."* on load | **A0.17**, `ORPHAN_BLOCK` |

The last one shipped in 0.60.5 and crashed the Crossroads. It came from blanking a class name and
leaving the block that class owned: `Attack AI=` and then a brace. A vanilla empty field, as in
`Barcelona Boy.can`, is `Attack AI=` followed straight by the next field.

**Why it got through, which is the part worth keeping.** `resource_format` attaches an orphan block
to the preceding key as an unnamed object and **round-trips the file byte for byte**, so it passed
"canonical engine formatting", `validate.py` was green, the delta build verified every file
reconstructs, and the release zip was checked four ways. A round-trip proves the parser agrees with
itself. It proves nothing about the engine.

---

## Characters and their behaviour

**`CSkeletonAI` is a bundle, not a behaviour.** It holds the patrol, the targeting, the pursuit and
the attack in one activity, and **`Valid Targets` lives inside it**, nested in the
`Target Type=CEntityBehaviorStateSetClosestTarget` block beside `Max Distance=550` and
`Vision Cone=360`. Swapping the bundle therefore moves four things when you mean to move one: in
0.60.5 a fresh copy handed a pacified horse its targeting back, and it spent 0.60.6 following people
around with no attack to finish with.

Edit the fields instead:

| to | set | vanilla uses |
|---|---|---|
| stop it fighting, keep it moving | `Attack AI=` empty | 47, e.g. `Barcelona Boy.can` |
| stop it seeing anyone | `Valid Targets=` empty | 972 |
| stop it being a target for companions | `CRemoveCategoryAction{Categories To Remove=Enemy}` | shipped in two maps |
| stop it behaving at all | `CRemoveAIAction{AI=CSkeletonAI}` | 35 |

**An animal with no interaction specifier is just a target**, because the default click on a
creature is an attack. Beatrice's chickens are the shipped answer: a `GetCloseThenTrigger` specifier
over a `CRandomAction` of balloons. Having a specifier is what takes the click away from the swing.

**Check a creature's can before placing it.** `Monster Cans/Animals/Horse.can` is built on
`Races/Enemies/Animals/Wolf Gray` with `Valid Targets=Player,Player Friend`, `Category=Animal,Enemy`
and `Attack AI=CNormalAttackAI`, and the horse model ships `Idle`, `Walk`, `Death` and nothing else.
Placed as it stands it charges the player and then asks for an attack animation that does not exist,
which drops the engine back to another model. An unused creature is usually unused for a reason
visible in those four fields.

**The name the combat log prints is `User Assigned Name` on the can.** `Display Name` is `unnamed`
on every character in the game. Jafar's can says `Amir`, Joan's says `Jehanne d'Arc`, Cortez's says
`Cortes`. Fernand's said `Sailor` for nine releases after he was given a race, a tree and an
introduction, because none of those is the field the engine reads. There is no shipped way to rename
an NPC in play: all six vanilla uses of `CSetCharacterDisplayNameAction` target `$instigator`.

**Deactivated is not deleted.** `CDeactivateAction` parks a spawned character; it can be activated
again, faded back to opacity 1 and handed a fresh specifier with `CAddAIAction`. Vanilla does
exactly this to the Mayor in `01 Hamlet Exterior.zax`. Before writing a later scene for a character,
check whether something tears them down first -- DaVinci's chamber copy is removed for good by the
Goodbye reply of the conversation that hands out his quest.

**An inactive generator is a template, and the clone is what spawns.** `Grand Inquisitor generator`
in `Inquisition Chambers2.zax` is `Active=0` and no `CActivateAction` anywhere in the game names it,
which reads as dead content and is not. A relay called `RESET MAP for Invulnerable Grand Inquisitor`
clones the part onto its own position, the clone generates the character, and the clone is then
deleted. Every arrival point in the map fires that relay, `Jail Start` included, so the character is
rebuilt fresh on each entry and is always non-hostile and always present. **134** `CCloneAction`s in
the shipped game clone a part onto itself this way, across the 9 maps that carry a `RESET MAP` relay
-- `Church Interior`, both Inquisition maps, `Calle Perdida`, `Knights Templar`,
`DaVinci Workshop interior`, `Blacksmith map`, `Crossroads` and `06 Witch Interior`. Lord Javier
reaches the Cathedral the same way.

So **`Active=0` with no activator is not evidence that a generator never fires**: look for
`Source Name=` and `New Location=` before concluding anything about who is in a room.
`tools/deadparts.py` already counts a clone as naming a part, which is why it has never reported
these. This one was caught one query short of being written up as "the Grand Inquisitor cannot be
met in his own chambers".

**`$Instigator` means different things in different places.** In a generator's `After Action` it is
the entity just spawned. In a dialogue reply it is the **player**. In a relay fired from a reply it
resolves to nothing at all, and so does `$trigger` -- use a literal entity name there, as about
ninety vanilla `CDisplayDialogTreeAction`s do.

---

### A spawn's name, and why lists of them go stale

A generator's `New Name=` is what its spawns are called. **Left blank, the spawn takes its can's
`User Assigned Name`** -- not the can's filename. A script that names creatures by filename
matches nothing, silently; that is what left eleven of the Montserrat handler's references dead.
Resolve a generator's name through the can before writing any list of targets, and prefer the
list an existing action in the same map already uses, which is authoritative for that fight.

### Making one character buff others

`CAddCharacterModifierToCharacterAction`'s `Character to modify=` takes a **plain name**, not only
the player: vanilla names `Khan`, `Quinn`, `Joan of Arc`, and the group names `Summoned Monster`
and `Summoned Undead`. The Monster Summoning spell is the worked example, buffing everything
called `Summoned Monster` with HP and the three offensive damage percentages at once.

Set `Allow Accumulation=0` on each modifier or re-application stacks -- the bug the Sceptre of
Bone shipped with. `CRemoveCharacterModifierFromCharacterAction` takes the identical modifier
array back off, and has exactly **one** shipped use, in `Test Maps/James.zax`, so treat removal as
the unproven half of any design that depends on it.

### There is one attack brain, and the repertoire lives beside it

`CNormalAttackAI` is used 1,461 times and is the only attack AI vanilla's data uses, so a monster's
character cannot come from swapping it. The engine has others, but `CStandStillAttackAI` is the only working one,
`CStandGroundAttackAI` is an alias of this class, and `CChargeAttackAI` and `CStrafeAttackAI` are abstract and crash the
game if named: see [Dormant engine features](dormant-engine.md). Standing ground is this class with
`Minimum Attack Distance=Do not move while attacking` (the label for 0, as 202 vanilla cans write it). It comes from the `Shoot Completed` slot, which fires
after each swing: 1,365 monsters leave it empty and simply hit things, 74 put a `CRandomAction`
there, and **the branch count is the rate denominator**. The Snakebreed Summoner's three branches
are melee, melee, gated summon; `Shaman Greater Super` has six, each a `CActionSelectSkill` over
three offensive spells; `Wargolem Deactivated` has eight.

Summon branches are commonly gated on a named object -- `snakebreed summoning enabled` -- which is
created in only four maps, so the same can fights differently depending on where it spawned.

### Stopping a character so it will talk

A character cloned from a roaming monster keeps its `Patrol AI` and will wander off mid-sentence.
Do not blank it: `CSetPatrolAIAction` ships with an empty `Patrol AI` **0 times in 279 uses**, and
only 3 of 693 cans ship an empty one.

The game has a purpose-built answer. `Resources/Common AIs/Stop During Dialog.can` is a shared
`CCannedObject` holding a `CHandleMessageAI` that catches `CStopToTalkMessage`, assigns a
temporary `CIdleAI`, and restores the `CSkeletonAI` on `CDoneTalkingMessage`. Attach it with one
line in a generator's `Canned AIs to Add`:

    Canned AI=Common AIs/Stop During Dialog

Ten shipped maps use it, eight instances in Crossroads alone. The character keeps its patrol and
its combat AI, and restores itself, so there is nothing to undo.

### A generator's destroyed script replaces the can's

A `CSetDestroyedScriptActionAction` in a generator's `After Action` **overrides** whatever the
can's `Destroyed Script Action` holds, so a death script written in the can never runs. Check the
generator first. And an interaction specifier added to `$Instigator` *inside* a destroyed script
can only ever reach a corpse -- vanilla does install specifiers from death scripts 4 times in 336,
but every one names a different object (a chest, two doors, a map), never the dying entity.
`validate.py` A0.18 gates the self-targeting case.

### A corpse has its own click, and a name broadcast strips it

At death the engine gives every corpse a specifier of type `GetCloseThenFightWhenDead`, described in its own data
as "allows dead entities to still be interactable. (for spells on the dead)", `X Radius=30`. 1,255 of 1,260 corpses
in one save carry it; Absorb Spirit aims through it. A corpse keeps its spawn name, its `CAIInventory`, its profile and
any `CHandleMessageAI`. Nothing in a name broadcast skips the dead: the resolver (`0x41e8e0`) knows `$touching`,
`$trigger`, `$instigator`, `$target(...)`, `$caster`, `$instigatorcaster`, `$triggercaster` and `Name#1-#5` ranges, and
the plain lookup (`0x62bc00`) returns every part of that name with no alive test. No action renames a creature (198
action classes; only `CSetCharacterDisplayNameAction`). So a `CRemoveAIAction` of `CAIInteractionSpecifier` on a shared
name takes the corpse click away. The fix is at the click: check `Corpse` on `$trigger` and put the corpse click back
(`tools/build_crypt_corpse_click_068.py`). A balloon node runs no action (trees have reply actions only), so a dialogue
file cannot repair a corpse already broken in a save.

**`CTeleportAction` moves the player only.** Vanilla uses it 6 times, every one on `$Instigator` (the player) to a map
and location. Pointed at a creature (`Who To Switch=Bonecaller Herald`, `New Location=Player1`, same map), the bot's
next save had no `Player1` in the layer and the screen went black. To put a creature somewhere, spawn it there.

**A scripted walk (`CAssignTemporaryTaskAction` + `CGoToAI`) is reliable only short and straight.** Bot, 0.99.68, the
Plateau's door knight (an Undead Templar) in a paused scene: to a placed marker 260 away on a line no wall crosses, he
arrives; to a `CCloneAction` copy of that marker on the same spot, he arrives too, so a copy works as a destination.
To a copy made on the player 420 to 1,100 away round corners, with or without an `Offset`, he never moves, and the
`Done action` fires at once. With `Sequence=Run` he never moves even to the marker he walks to (Jehanne's skeletons do
run). The same scene started from a kit order did not move him at all, so test walks in the scene that will run them.
The herald's 0.99.59 walk (430 units, from a shared spawn) failed the same way. Choose destinations by a clear
straight line from where the walker stands, and keep a fallback that opens the conversation regardless.

## Skills, spells and the skill window

**A branch needs a real `Maximum Value` or its spells are not drawn at all.** Of 92 vanilla skills, `Maximum Value` is 300 eighty times, 5700 eleven times and 100 once, and `Amount To Increase Value By With Each Upgrade` is 1 eighty-six times; **neither field is ever 0**. A branch built with a maximum of 0, to make it unspendable, renders itself and nothing under it. All 21 vanilla branches are `Normal` at `-300/300` with upgrade 1. A negative spell value is no obstacle: a branch reading 1 still draws its spells at -23, -48 and -88.

**`Value Differential` is the row a spell is drawn in, not only a gate.** Every spell in a vanilla
branch carries `Sort Priority=0` and a differential from one ladder -- **0, 24, 49, 74, 89, 109** --
and within a branch those values are always distinct. Protective is Aid 0, Physical Aura 24, Holy Fire
49, Mana Shield 89; Fortitude is Healing 0, Purify Body 24, Resist Elements 49, Divine Assistance 74,
Greater Resistance 109. Give two spells in one branch the same differential and they take the same
slot; give them a value off the ladder and the window draws nothing at all. `Sort Priority` does no
work.

**The skill tree is entirely data-driven, and `Skills/!None` is its root.** `!None` is its own parent;
the five categories carry `Parent Skill=Skills/!None` with `Sort Priority` 1, 2, 10, 11, 12; and no
resource anywhere enumerates them, so a new category is just a skill parented to `!None`. Nothing
reads `!None`'s own value: its ~800 references are `Selected Skill`, `Skill To Select When Shoot
Sequence Ends` and six `Parent Skill`, so its `Sum of childrens values` is consumed by nothing.

**The tree is strictly category, branch, spell.** Every root child is a non-spell `Normal` point skill
carrying four or five spells, and **no root anywhere has a castable spell as a direct child**. A path
like `Skills/Magic Divine/Defensive/Healing` is decorative: that spell's parent is
`Skills/Magic Divine/Fortitude`. Only `Parent Skill` builds the tree.

**The window shows the stored value; a cast evaluates the derived one.** A character whose save held
450 for a spell at `Value Differential=300` under a branch reading 1 saw 450 on the screen and was
refused with `Skill has 0 value`, because the cast used `parent - differential`.

**A branch's `Maximum Value` bounds the stored value, not the total.** Every branch bonus in the game
is `Allow Accumulation=1` and adds on top: `Divine Protective` +15, `Torquemada Divine Boon` +7,
`Domination` +15, `Tribal Protective` +15, The Mage +4, and the `of the Mage` armour line +1 a piece.
A branch capped at 300 can reach about 334, so `parent - 300` is not a safe way to hold a derived skill
at or below zero. A parent pinned with `Minimum Value` and `Maximum Value` both 0 is, because nothing
can modify what nothing references.

**`Initial Value=` empty is not zero**, and eleven vanilla skills have it: the six category roots and
the five `Fake Wand Spells`. Whatever it produced was frozen into the eight
`Preexisting Characters/*.Character.txt` files as **450**, eleven entries each, and a character made
from one carries it forever. No change to a `.Skill` can reach a value a character file already bakes.

**`CInventoryAdditionsNamedExpressionExpression` reads nothing when no addition is bound.** It broke
three separate things in one release: a `skilllevel` pin cached garbage through `CCacheFirstResult`,
fifteen spell effect numbers came back zero so a healing wand healed nothing, and a wand's
`Maximum Charges` read zero so the wand was spent before its first cast. Put a spell's numbers in its
own `Expressions` array and read them with `CSkillsNamedExpressionExpression`: the split across 92
vanilla skills is **52 files using the skill's own against 3 using the addition's**, and all three are
wand spells that never ran.

---

## Wands

Every wand in the game is `Inventory Items/Wand` plus an addition carrying
`CPlugInBehaviorWand`. A night of testing established the following, and the table at the end is
what was actually tried, in order, so none of it needs repeating.

**Vanilla never drops a wand.** `All Wands.can` has zero referrers, so no chest, monster or
merchant ever rolls one, and wands appear only in two test maps. Fixt reaches them by wiring
`All Wands` into `All Misc Items except Potions`.

**A wand plugin is initialised only for an addition drawn through the item's addition group.** An
addition named directly in a can is attached but left uninitialised, so `CPlugInBehaviorWand`
believes it has no charges and disables its spell: in group it cast 3 times out of 3, out of group
0 out of 2. Group membership is also what lets the generator stack a second addition onto the item,
so a wand cannot have both a working plugin and a guaranteed single spell. The way out is to drop
the plugin: a pin makes the spell castable, a separate charge item limits it, and a `CIfAction` in
the payload refuses an empty one.

**A wand only works if the item generator made it.** `CActionGiveStandardInventoryItem` gives the item and its addition, but the wand comes out with no usable charges and the first cast fails `Skill Is Disabled`. Of its 374 vanilla uses the 60 that pass an `Addition to add` are potions, arrows, cloaks and flat damage bonuses, none with a stateful plugin. Wands reach a player through `CGenerateInventoryItemAction` (2035 uses), which runs a `Wand <name>.can` generator and drops the item on the ground; through that route the same wand casts normally. All 15 vanilla wands also carry `Charges Remaining Is Valid=0` and `Charges Remaining=0`, leaving the plugin to work the count out itself.

**A wand's charge count does not persist, so it cannot count down.** `Charges Remaining` is read
back from the addition definition rather than kept on the item: pre-load it with
`Charges Remaining Is Valid=1` and the wand casts for ever, leave it at vanilla's 0 and the spell is
disabled before the first cast. Nothing in between is reachable. All 15 vanilla wands carry 0, and
`All Wands.can` has no referrers, so no shipped chest, monster or merchant ever rolls one.

**A stacked item keeps no per-item plugin state.** Adding
`CInventoryItemPlugInBehaviorMergeMultipleInstances` to a wand turns it into a stack, and the wand
plugin then reports no charges however the count is set, because stacked items are fungible.
`MultipleInstances/Current Count` itself is live and persistent, which is how arrows and potions
work, and `Infinite.InventoryAddition` shows an addition can set it; it just cannot share an item
with a wand.

**Only the first wand addition on an item works, and nothing in vanilla stops a second.** The generator stacks additions from a group while the budget lasts, so a wand can arrive as `Wand of Lockpicking, Revelation and Lesser Healing, Spikes`, or with the same addition twice, and casting any spell but the first fails. `Additions Cannot Be Combined With` is the field for it, used by 22 of 286 additions and always pairwise, and it is `Item Count=0` on all 15 vanilla wands.

**An item in no addition group cannot be given an addition.** All 109 of vanilla's specific item
cans carry `Inventory Addition Group=Inventory/!None`, which is what makes a named weapon carry
exactly the properties its author gave it, and it is the only reliable way to stop the generator
adding magic. `Additions Cannot Be Combined With` is honoured somewhere, the engine logging
*"but could not because it is not allowed to be combined with"*, but not for a can's guaranteed
addition, and all 22 vanilla uses of it are armour, amulets and bracers. A complete item also has
no `Expressions` array, so a `%i[]` token in its description resolves to nothing and the numbers
have to be written out.

**A launcher delivers its effect around the gate, not through it.** `CXRPGPlugInBehaviorLauncher`
fires on every cast and its `After Launch Action` runs whatever it holds, so a charge check in the
spell's payload cannot reach it. Rigor Mortis shipped from 0.74.0 to 0.87.1 with a launcher whose
`After Launch Action` carried the same five-second freeze and the same
`Base Animation Speed Multiplier` as its gated payload, across 76 lines with no charge check in
them, launching `Inventory Items/!None` so there was no projectile to notice. It therefore froze
twice on a successful cast and froze at all with no charges. **An audit that asks whether the payload
is gated will pass it**; the question is whether anything else can deliver the same effect, and on a
wand the answer is to drop the launcher and let the payload do the work.

**A skill's icon is `Cache/Resources/<Image>.frm16`, and `Image=` looks like every other reference.**
Of 92 vanilla skills, 85 point `Image=` at a `Skills/...` path, six at `!None` and one at a
`Temporary Modifier HUD Icons/...` path. Nothing lives under `Resources/Skills/` but the `.Skill`
files themselves and some `.txt`, so a resolver that looks there finds nothing and reports every
icon in the game as missing.

The trap is that `Image=Skills/Magic Thought/Offensive/Fireball` is indistinguishable, by shape, from
the expression reads that a spell copy must repoint at itself. 0.88.1 repointed all of them and left
eight copies naming an icon under `Fake Wand Spells`, where no art exists at all. Fireball alone
survived because its icon path spells it `FireBall`, which a case-sensitive replacement missed --
so a case bug saved one file and hid the pattern in the other eight. **When repointing a copy's
self-references, exclude `Image=`, `Skill to modify=`, `Spell=` and `Parent Skill=`:** those four
name a real skill on purpose.

**A projectile reads the real player skill, not the caster's.** `Fire Ball Projectile` takes its
damage from `CSkillsNamedExpressionExpression` against `Skills/Magic Thought/Offensive/Fireball`
whoever threw it. That is coherent in vanilla, where a wand grants the real spell and pins the real
skill to the level the wand casts at, which is what `skilllevel` means on all twelve engine wands:
5 for a Minor, 25 for a Major. It means a copy of a spell cannot keep its launcher and be correct,
because the projectile would still read a skill the wand no longer pins. Repoint the copy's own
expressions at the copy and pin it to `differential + level`, and vanilla's tuning is reproduced
rather than approximated, because those expressions scale off the value of the skill they live on.

**`Value Differential` must be distinct within a branch, not globally, and a branch holds five.**
Across all 92 vanilla skills the only differentials ever used are **0, 24, 49, 74, 89 and 109**, and
**no vanilla branch holds more than five spells** -- ten hold exactly five, three hold four. Row 0
rests at castable and is no use to a wand spell, so a wand branch has five rows and holds five.
Fifteen wand spells therefore need three branches, which is why `Charged Elements` and
`Charged Afflictions` exist beside `Charged Spells`. A new branch is just a `Normal` skill at
-300/300 parented to `Skills/Wand`, and it needs its own `Image=`, or the window draws two headers
that look identical.

0.88.1 shipped `Charged Spells` holding six with the sixth at **134**, which is off the ladder and
past a size nothing in the game reaches. It drew, which is why no check caught it; 0.88.2 moved that
spell to a free row in another branch. **Drawing is not precedent.** The vanilla `Barter` branch is
the other warning here: it holds five spells all at differential **0**, stacked in one row, and all
five are the wand spells that never worked.

**Two wands grant two spells each.** Fire and Ice and The Mage carry **two** `CPlugInBehaviorWand`
blocks, not one: Fireball with Ice Storm, and Lightning Bolt with Fear. Counting wand plugins per
file rather than per wand is what kept this hidden, and removing "the" plugin from each halves the
item silently. A pin can lift two wand spells at once, so both wands offer both.

**A wand is not a weapon, so nothing can strike with one.** `Inventory Items/Wand` sits in
`Character Slot Types/Weapon` and needs one hand, but carries only a model override and two sound
hooks. Of the 19 items in that slot, 16 carry `CPlugInBehaviorAttack` and 13 `CPlugInBehaviorDamage`,
the three bows carrying `CXRPGPlugInBehaviorLauncher` instead; the Wand, the Rod and Unarmed carry
none of them. So a wand defines no attack, the player cannot swing it, and
`CPlugInBehaviorStrikeAction` on a wand addition is dead code however correct it looks. 0.87.0 put
one on Poisonous Touch and one on Rigor Mortis, and wrote both descriptions around a strike that
cannot happen; 0.87.1 removed them. A wand effect has exactly one delivery route, the spell's
payload.

**`Additional <type> Damage` is declared and granted by nothing.** Across all 7109 text resources
`Additional Poison Damage Minimum` and `Maximum` are named four times: twice as their own
`Short Name` and `Long Name`, and twice by the one file that grants them, which was mine. No vanilla
item, addition, skill, perk or creature grants them, and the fire, cold and electrical equivalents
are granted by nothing either. Whether the engine reads any of them is therefore untested, so an
effect built on one is an effect built on a guess. Poison that must land on a target belongs in a
`CActionDoDamage` carrying `CXRPGDamageOverTime` on `$Trigger` in a **projectile's hit action**.

**In a spell's launch action `$Trigger` is the caster.** This paragraph used to say nine vanilla
spells damage `$Trigger` from a launch action. They do, but only inside an oval trigger AI that the
launch action attaches to `$Trigger`, and each of them describes that oval as centred on the caster:
`Lightning Chain`, `Electrical Burst` and `Exorcise` all say "within a radius of ... the caster". No
vanilla spell reaches a chosen target or spot without a projectile: of the 58 vanilla skills with a
launch action, every targeted one carries `CXRPGPlugInBehaviorLauncher`, and in the projectile's
`Hit Action` `$Trigger` is whatever it hit and `$Instigator` the shooter. 0.88.0 took that note at
its word, dropped the launchers from the wand spells and damaged `$Trigger` from the launch action,
so Lightning Bolt, Spike and Poison Touch struck their wielder, with no bolt drawn, and the four
area wands burst round the wielder instead of the targeted area (0.99.44, `build_wand_projectiles.py`).
A wand that must spend a charge gates the projectile's hit actions instead of dropping the launcher.

**A damage-over-time's `Damage Amount` is the total, and it ticks every five seconds.** Snakebite
states the convention in its own description -- "%i[poisonbonus] points of damage every 5 seconds for
20 seconds" -- against `Damage Amount = poisonbonus x 4` and `Duration = 20`. So the amount is
per-tick multiplied by duration/5, and a long duration divides a fixed amount into nothing:
Poisonous Touch shipped 1-4 total over 120 seconds, which is 24 ticks of under a sixth of a point.
For scale, Snakebite is Rare and gives 1 to 6 a tick by item value, 4 to 24 in all, free and for ever.

**`Origonal Item` is stamped by the engine, not read from the file.** An item created from
`Specific Item Cans/Misc Items/Wand of Revelation` carries that path in the save whatever its file
says, so `CActionRemoveInventoryItem` has to name the path an item was actually created from.

**`Display and Cast Requirements` cannot ask about a character.** All 6 vanilla users hold a
constant comparison, `CIsEqualTo{0, 1}`. An inventory check placed there evaluates false, because
nothing binds `$Instigator` in the skill window, and the spell stops casting altogether. Conditions
that need a character belong in the spell's payload, where `CIfAction{If=CActionCheckForInventoryItem}`
is vanilla's own shape.

**A spell cast is neither a strike nor a launch.** `CPlugInBehaviorUseAmmo` on a wand never fires,
whichever of its four thresholds is set, so an item plugin cannot meter a spell. What can is the
spell's own payload: `CActionRemoveInventoryItem` inside a `CPlugInBehaviorLaunchAction` runs on
every cast and takes **one unit off a stack**, which is how a charge item gets spent.

**What was tried, and what each attempt proved.**

| attempt | result |
|---|---|
| `CActionGiveStandardInventoryItem`, charges read through the addition's named expression | no charges |
| the same, with `Maximum Charges=CConstant 15` | no charges, so the route is the problem, not the expression |
| `CInventoryItemGeneratorMiscellaneousMagic`, `Charges Remaining Is Valid=1` | **17 casts, never depleted** |
| the same with `Is Valid=0`, vanilla's value | disabled before the first cast |
| two different additions on one item | only the first spell casts |
| the same addition twice | neither casts |
| `Additions Cannot Be Combined With` across all 18 | did not bind; the generator stacked anyway |
| item level tuned so the budget cannot afford a second addition | undercut anyway |
| the 18 additions taken out of `Wand Additions` | **stacking solved**, one wand spell per wand |
| the whole wand rebuilt as a complete `.InventoryItem` | no charges, and `Origonal Item` is overwritten |
| `MergeMultipleInstances` plus `UseAmmo` on the Weapon slot | the count moved, 20 to 19, but a stack cannot hold a wand plugin |
| `UseAmmo` on the wand, charges in a separate stack | the spell casts and the effect lands, but the count never moves |
| `CActionRemoveInventoryItem` inside the spell's payload | **the route that can meter a cast** |
| the same, gated by `Display and Cast Requirements` on an inventory check | the spell stopped casting at all; that field cannot see a character |
| the charge check moved into the payload as a `CIfAction` | **the working system: a charge spent per cast, an empty wand does nothing** |

A wand's limit therefore lives outside the wand: a stackable charge item, removed by the
spell's own payload, with a `CIfAction` in that payload refusing the effect when none is held.
(An earlier draft of this line said `Display and Cast Requirements` does the refusing. It cannot --
the table's second-to-last row is the test that proved it, and 0.87.1 re-ran the same experiment
from scratch because the summary line disagreed with the table above it.)

The working configuration is therefore: addition in the `Wand Additions` group, generated by a
`Wand <name>.can`, `Charges Remaining Is Valid=1` with a pre-loaded count. It casts reliably and
**without limit**, because nothing decrements.
---

## Items, additions, and what a number is worth

**Generated item values differ by slot, and the melee figure cannot be reused.** An addition's bonus
is interpolated from the finished item's gold value, so a band topping above what its slot reaches
is a ceiling nobody is paid. Measured from the baked instances in 71 saves, counting only generated
items that carry at least one addition:

| slot | count | median | 90th pct | dearest seen |
|---|---|---|---|---|
| Melee weapons | 912 | 255 | 1,890 | 7,790 |
| Armour | 243 | 85 | 2,400 | 10,025 |
| Bows | 145 | 300 | 2,100 | 4,565 |
| Shields | 114 | 475 | 3,345 | 9,010 |
| Helmets | 42 | 2,000 | 5,275 | 12,008 |
| Necklaces | 31 | 500 | 2,206 | 2,400 |
| Belts | 30 | 85 | 2,093 | 2,093 |
| Rings | 24 | 1,565 | 2,000 | 6,402 |
| Gauntlets | 23 | 953 | 12,995 | 12,995 |
| Bracers | 20 | 520 | 3,715 | 3,715 |

**The small samples are a caveat, not a cap.** Belts, rings, gauntlets and bracers have 20 to 31
instances each, so their maxima are *not observed* rather than proven unreachable; melee's 912 and
armour's 243 carry real weight. Widen a band modestly rather than treating a thin slot's observed
maximum as a hard ceiling.

**A value band is inert if the file never reads `CInventoryAdditionAmmountExpression`.** `Feral
Power` has a band of 6000/6000/6000 and amounts of 0/0/0 and reads the amount zero times, so moving
its band changes nothing at all. Check for that read before costing a ceiling fix, the same way
0.75.3 checks for `Inventory/!None` before costing an amount fix.

**An addition's bonus is interpolated from the finished item's gold value.** The three
`Minimum/Inbetween/Maximum Value` pairs map to `Minimum/Inbetween/Maximum Addition Ammount`
piecewise-linearly, and `CInventoryAdditionAmmountExpression` reads the result. This had been
assumed for several releases and was never recorded or checked. It is confirmed from saves, where an
instance is baked in with its expressions resolved: a **War Hammer of Carnage** at `Value=7790` has
`Extra Damage` resolved to **8** against the model's 8.02, and **Bolts of Carnage** at `Value=2`
resolved to **1**, with the generated tooltip reading *"+1 Piercing Damage"*.

**In a save the resolved amount is the `Value=` field of the
`CInventoryAdditionsNamedExpressionExpression` that reads it**, not a field called `Addition
Ammount`. A probe looking for the latter finds nothing and looks like an absence of data.

**What values items actually have.** From 71 saves, every generated item carrying at least one
addition -- 4,525 of them, 908 melee weapons:

| | item Value |
|---|---|
| minimum | 2 |
| median | 255 |
| 90th percentile | 1,986 |
| dearest melee weapon | 7,790 |
| dearest item of any kind | 12,995 |

**So a value band topping above about 8,000 is unreachable.** `Carnage` runs to 23,000 and never
pays its stated 15; `Firebrand`, `Shocker` and `of Pestilence` ran to 10,000 and never paid theirs
either. Before balancing anything that reads an item's value, check the band against this table.
Base melee weapons that accept additions top out at **400** gold on their own and an addition's own
`Value=` is `CConstant 0`, so the thousands come from the engine's own pricing of the finished item,
not from either part alone.

**Resistance is graded for some damage types and binary for others, and the distinction decides
how a suffix should be priced.** Measured by spawn across the shipped maps, not by race:

| type | full damage | partial | immune | vulnerable |
|---|---|---|---|---|
| Disease | 63% | **0%** | **37%** | 0% |
| Poison | 58% | 2% | **40%** | 0% |
| Fire | 64% | 32% | 2% | 3% |
| Cold | 46% | 48% | 2% | 3% |
| Electrical | 67% | 27% | 3% | 3% |
| Acid | 99% | 0% | 1% | 0% |
| Slashing | 91% | 9% | 0% | 0% |
| Piercing | 66% | 34% | 0% | 0% |
| Crushing | 93% | 4% | 0% | 3% |

**Disease and poison are switches, not dials.** Nothing partially resists disease, and 99.8% of a
disease hit lands on any non-immune target. A suffix in one of those two types is therefore a
*conditional* weapon with a blind spot, not a weak one, and pricing it against a bestiary-wide
average describes no enemy that exists. Fire, cold and electrical are genuinely graded and the
average is the right tool for them.

The immune groups are coherent rather than scattered, which is what makes the conditional reading
fair: disease immunity is Undead (4,334 spawns), English Enemies (629), Animals (563) and the
Sewers (248).

**A race count is not a spawn count, and the median of a race count can mislead about kind as well
as degree.** "Disease is resisted by 168 of 422 races at a median of 100" was read twice as heavy
partial resistance, and it meant total immunity on a bit over a third of what the game actually
spawns.

**A damage-over-time's `Damage Amount` is the TOTAL, not a per-tick figure.** `CXRPGDamageOverTime`
carries exactly three fields -- `Damage Type`, `Damage Amount` and `Duration` -- and the amount is
usually a `CMultiply` that bakes the tick count in. `Snakebite` is `poisonbonus x 4` over a duration
of 20, and its description says "every 5 seconds for 20 seconds", so the 4 is the tick count and
`poisonbonus` is the per-tick value. `Gas Cloud` is `poisonbonus x 2` over a duration that is itself
an expression. Do not read a per-swing figure off the description or off the amount alone.

**The game prices a damage-over-time at roughly a fifth of instant damage, and it has a scale for
it.** Three shared canned expressions define the tiers, and every monster poison and disease in the
game resolves through them -- 77 monster cans and 15 enemy items:

| tier | total | duration | per second |
|---|---|---|---|
| Weak poison / disease | 6 | 30s | 0.20 |
| Medium | 24 | 60s | 0.40 |
| Strong | 54 | 90s | 0.60 |

The weapon suffixes sit in the same band: `Venom` 0.35 in vanilla, `Double Biting` 0.90,
`Snakebiting` 1.20. So the whole design space is **0.20 to 1.20 damage a second**, nine independent
points, against instant suffixes paying 11 to 13.5 on every swing. **Before setting any
over-time number, compare it against this table and not against an instant suffix.** 0.78.0 did the
latter, concluded the two poisons were underpaid five times over, and shipped them at 5.4 a second
before being reverted in 0.78.1.

`CXRPGDamageOverTime` appears in **111** resources: 77 monster cans, 15 enemy items, 10 character
templates, 6 inventory additions, 2 spell projectiles and a skill. A count taken over
`.InventoryAddition` and `.InventoryItem` alone gives 23 and misses the precedent entirely.
**`Double Biting` is one of them** despite dealing Acid; `Ripping` is not, and deals instant
slashing. Check the node type, not the damage type.

**Healing, in hit points a second.** `HealingRate = 1 + EN/10 + Level/5`, and the engine multiplies
it by **0.1** to get hit points a second -- the constant at 0x6b9e30. Hit points themselves are `15
+ 2*EN + (EN/3 + 3) * (Level - 1 + <canned>)`. So natural regeneration is small and the pool grows
faster than the rate does:

| level | EN | HP | HealingRate | HP a second |
|---|---|---|---|---|
| 5 | 6 | 47 | 2.60 | 0.260 |
| 10 | 7 | 77 | 3.70 | 0.370 |
| 20 | 8 | 139 | 5.80 | 0.580 |
| 30 | 10 | 219 | 8.00 | 0.800 |

That is the baseline any healing effect has to be judged against, and it is why a flat heal looks
generous early and thin later. Balance a regeneration effect against the rate at the level it is
worn, never at level 1.

**A damage-triggered action fires on EVERY damage event, and they accumulate.**
`CAITriggerWhenDamaged`'s handler is twelve lines at 0x004b7820: if an action is configured, run it.
There is **no fired-flag, no cooldown and no re-arm check**, so each hit schedules its own copy.
`Wound Constriction` is the only file in the game that uses it -- a 4 second delay then a heal -- so
in sustained combat its delayed heals stack and it returns roughly 2.6 times the natural rate when
the wearer is hit every two seconds.

**This is the opposite of a damage-over-time, which is worth holding together.** The over-time apply
path searches the target's pending list for an entry of the same damage type and **overwrites** it;
the damage trigger has no such check and simply fires again. So re-application makes a poison no
stronger and a triggered heal twice as strong. Do not assume one from the other.

**A pending damage-over-time is runtime-only and is not saved.** The character field
`Damage Application Period`, and the `Damages=Array` beside it that holds the pending entries,
appear in `.can` templates but **zero times across all 71 save files**. So an effect in flight
is lost on save and reload, and a save can never be used to inspect one -- which is worth
knowing before searching for it, twice, as happened here. It also means an effect survives the
attacker's death within a session: the entry sits on the target and names nobody.
**The combat log reports a damage-over-time being applied but never what it does.** The save's
own `CGameEventLog` prints `<attacker> infected <defender> (Poison Infection)` on the hit, and
`hit <defender> for 15 (Poison Infection, 15 Slashing Damage)` when a swing carries one, but
the 5-second applications that follow print nothing at all. In a 150-entry log from a fight
with two poison weapons, the only poison lines were the six applications, and every
`INFLICTED` figure belonged to an enemy hitting the player. **A kill by a later application
shows as experience gained with no "kills" line** -- that is the only trace it leaves. So any
test of over-time damage has to read the target's health bar, and needs a target with enough
hit points to survive it: wolves have 18 to 22 and die to a single 27 application.
**A re-applied damage-over-time REFRESHES, it does not stack.** Settled in the binary rather than
inferred: `FUN_004439d0` is the apply path, reached from the damage pipeline, and it walks the
`CDamageCoordinator` damage array type-checking each element against `CXRPGDamageOverTime` through
`FUN_00497f10`. A character holds its pending effects as a dynamic array of pointers, base at
`this+0x110`, count at `this+0x114`, capacity at `this+0x118`. On apply it **scans that array for
an existing entry of the same damage type**; if it finds one it reuses it, and only allocates a new
entry when no entry of that type exists. So there is **at most one pending entry per damage type**.

At the reuse label the incoming total simply **overwrites** the entry -- `entry[3]` becomes the
per-tick amount and `entry[4]` the tick count, computed from the incoming total. The remaining
damage of the previous application is **discarded**. The old and new amounts are added together
only when their signs differ, which is the healing-over-time case, not two poisons.

The cancel path, `FUN_00443cb0` reached from `CActionCancelPendingDamageOverTime`, scans the whole
array backwards and removes every entry matching the type, compacting with a memmove and
decrementing the count. That full scan reads like evidence of stacking and is not -- it is generic
code, correct because several *types* can be pending at once. Reading it that way was the first
wrong turn here.

**What it costs in balance terms.** A damage-over-time delivers its total once per duration no
matter how often it is re-applied, so its real throughput is total/duration: Snakebiting's 24 over
20 seconds is about **1.2 a second**, against an instant suffix's 11 to 13.5 on every swing, about
**6 a second** at half a swing a second. The two damage-over-time suffixes -- `Snakebiting`
and `Venom` -- are therefore underpaid against the instant ones by roughly a factor of
five, and any per-swing figure quoted for them, including those in 0.77.3's release notes,
overstates them by the number of swings that land inside one duration.

**Raising a band's ceiling without raising its amount is a nerf.** The band is interpolated, so
stretching the top flattens everything below it. Tested on the four Rare damage suffixes: moving
their value ceilings to 23,000 cut the payoff by up to 32% across the range items really occupy.

**A `CExpressionScale` whose input range is a band has to move its output with it.** Several of
these additions compute the low end of their damage roll as a scale from the amount band onto a
small range. Moving only the Input Maximum widens the domain and **lowers** the interpolated floor:
about 1.3% on a 255 gold weapon. Move the Output Maximum in step.

**A modifier's `Modification Amount` is live, and so is the subtraction when the item comes
off.** It is not computed once at equip. A `CIfExpression` amount on a worn item's modifier
tracks the condition continuously -- put the cloak on first and the belt second and the bonus
still appears -- and when the item is removed the engine subtracts **the amount it evaluates to
at that moment**, not the amount it added.

**So an item modifier that reads a flag must not also move that flag.** The Thief set's first
build had the Cloak of the Thief raise `Number of Thief Items` and read it in the same breath. On
unequip the engine dropped the cloak's own contribution first, then subtracted three conditionals
recomputed at a counter that was no longer 2: it had added 15 Find Traps and it subtracted 0.
Equip and unequip repeatedly and the skill climbs without limit. It leaked Evasion and Stealth
too, +4 each a cycle, invisibly, because the cloak's unconditional +4s were sitting on top of
them. The working shape is that **one piece raises a flag and the other reads it** -- the belt
raises `Is Wearing Belt of the Thief`, the cloak only reads -- which makes every transition
symmetric.

**A derived attribute reading the same flag cannot leak, which is why vanilla's own sets look
different.** `Number of Templar Items` is read by the `(AC) Armor Class` attribute's own
`Expression`, and `Number of Trapped Spirit Items` by `Mana Capacity Magic Enhancer`'s. An
Expression recomputes the whole value from scratch every time, so there is no stored addition to
reverse and nothing to get wrong. Prefer that host when the bonus lands on a derived attribute.
A **skill** has no such Expression -- only `Initial Value` and named expressions -- so a set bonus
on a skill has to go through an item modifier, and then the raise-and-read split is not a style
choice but the thing that makes it correct.

---

## Equipment slots, and the one the game never filled

**The slot set is data, and the engine enumerates it.** Thirteen `CharacterSlotType` resources
plus `!None`, and every item names one by path in `Slot Used In`. The engine builds arrays sized
to that count: `CPlugInBehaviorXRPGCharacterCompositeGrannyModelOverride` writes `Override Models`
and `Override Names` as maps with **one key per slot type**, in filename order, on **81** vanilla
items. Keys are paths rather than indices, so an added slot type gains a key the old files lack
instead of shifting anything in the resources.

**`Number Of Slots` is honoured, and the slots it makes are undifferentiated.** Finger is 2,
HotKey is 10, the other twelve are 1. Setting `Body` to 2 does not produce "one armour slot and one
cape slot"; it produces "any two body items". Two cloaks fit, and equipping the second cloak evicted
the *armour* rather than the first cloak.

**`Sub Slot Used In` is inert.** Vanilla writes it **817** times and the value is `0` in every
single one. Setting a cloak to 1 against six armours at 0 changed nothing at all, which is the
difference between a field the shipped game never used and a field the engine never implemented.

**An item's `Requirements` gate equipping, and they also judge the item already worn, which makes
them useless for exclusivity.** `BastardSword` requires `OneHandedMelee` 50 and the window has a
`Cannot Equip Item Background` for the failure, so the gate is real. But a guard built as "raise a
flag while worn, refuse while the flag is raised" fails on the armour that raised it: the worn Full
Plate went red, **and a red item cannot be clicked, so it could not be taken off.** The constraint
is violated by the very state it is meant to permit, and no threshold fixes that -- `< 2` admits a
second item and traps both.

**The paper doll is a fixed layout, and that is cosmetic rather than fatal.** `Body` at 2 still drew
one square. But `Magic Item Background`, `Equiped Item Background` and `Cannot Equip Item
Background` are per-item cells in the *list*, so a slot with no square still equips, unequips,
reports that it is worn, and applies its modifiers. **Do not conclude from a missing square that a
slot is unusable** -- that claim was made here and was wrong.

**The save's equipment array is positional.** The player carries `Equipment Slots` as **14**
`CInventoryItemSlotArray` entries in slot-type filename order, identified only by an `Object ID`
that is a runtime pointer, with each inner `Item Count` equal to that slot type's `Number Of Slots`
(Finger 2, HotKey 10, the rest 1). So **adding** a slot type shifts every index after it and
misaligns existing saves -- a `Cloak.CharacterSlotType` would sort between `Bolt` and `Finger` and
move indices 5 through 13. **Changing an existing slot's count** leaves the array's shape alone but
is still baked, so an old save keeps the count it was written with.

**A save bakes `Slot Used In` per item instance**: 360 in one save, 876 `Body` instances across 73.
A slot change in the resources therefore reaches items created after the install and not items
already in a save. Measured before worrying about it: across all 73 saves on this machine there is
exactly **one** baked cloak, so the legacy cost was one item, and its failure mode is "behaves as it
did before" rather than breakage.

**`Shield.CharacterSlotType` is an allocated slot the shipped game never filled.** It has one slot,
is selectable, sits at index 11 of every save's array, and is named by **zero** items -- all three
shields use `Hand`. And a shield is pure data: `Hand` slot, resistance and AC modifiers, its model
hung on the `Arm` key with its `Shield` key set to `!None`. There is no blocking or parry behaviour
keyed to the slot, so the name is the only thing shield-like about it. That makes it the place to
put a new one-deep equipment slot, at the cost of three one-line edits and no save migration, where
widening `Body` cost three probe builds and produced a trap.

**The large-shield mesh filenames are crossed, and the registry names are the ones to
trust.** The directory `Shield Lrg Better` holds a texture called `ShieldLrg.tga`, and the
directory `Shield Lrg` holds `ShieldLrgBetter.tga`. Decoding all four large-shield skins and
comparing them against the three icons settles it: **`Shield Lrg Better` is the wooden shield
with four crusader crosses** and matches the `Shield Large Better` icon, `Shield Lrg` is the
plain planked one matching `Shield Large`, and `Shield Lrg Special` is the ornate gold one
matching `Shield Large Best`. A fourth mesh, `ShieldLarge/ShieldLarge`, is plain planks and is
**not in either composite's registry at all**, so nothing can wear it.

**Match a new item's on-body mesh to the icon it wears, not to its ground sprite.** The Spirit
Templar Shield borrows `LionShield_PU` ground art but carries the `Shield Large Better` icon.
Reasoning from the ground sprite put a gold lion on the character while the inventory window
showed a crusader-cross shield, and the player looks at the icon. The ground sprite stays
mismatched because that mismatch is vanilla's own.

**A `Zero To One` attribute really is zero-to-one, and the `100` beside it is the divisor.**
`Physical Damage Percentage Given To Attacker Zero To One` is written by `Dragon Scales` as
`CDivide(<"percentagechange" = 10>, CConstant 100)` and by the `Backlash` skill as
`CDivide(<"percent" = 20..35>, CConstant 100)`. Both are correct and both yield fractions:
0.10 permanent on armour, 0.20-0.35 as a temporary spell. The same shape holds for
`Elemental Deflector Percentage` and `Mana Shield Percentage`, which also divide.

**The trap is a scanner that reports the last `Constant Value` in a modifier block.** Doing
that here reads the divisor as the amount and concludes vanilla ships a 10000% reflect. It
does not. Across every write to a `Zero To One` attribute in the game -- five attributes,
eight writes -- **not one passes a bare value above 1**; they either divide by 100 or pass a
fraction directly (`Vampirism` 0.1, `Backstab` 0.5). When a modifier's amount is a
`CDivide` or a named expression, read the expression, not the nearest constant.
**Addition-group membership is declared by the addition, not by the group.** A
`.AdditionGroup.txt` lists only the *other groups it nests*; each `.InventoryAddition` names
its own group in `Inventory Addition Group=`. So a group file reading `Item Count=0` means
"nests no sub-groups", **not** "has no members" -- `Shield LARGE Additions` is `Item Count=0`
and has twelve. Reading the group files alone produced the flatly wrong conclusion that no
shield or armour in the game can be enchanted. Walk it as a graph instead:
`item --Inventory Addition Group--> group --nests--> group <--membership-- addition`.
`tools/unreachable_additions.py` does this; across 552 additions **nothing is unreachable**,
and 81 sit on `Inventory/!None` by design.

**What is inert is the other direction: six items point at pools with no members at all.**
`BattleAxeGreat`, `MaceGreat` and `TwoHandedSwordGreat` name `Weapons/Great Melee Additions`,
`Wand` and `Rod` name `Items/Specific Item/Wand Additions`, and `Shakespeare's Promise Ring`
names `Inventory/!Unknown`. All six can therefore never be magic.

**Calibrate a new effect against the reachable user, not the shipped constant.** Backlash's
`percent` starts at 20, steps by 15, and is capped by `Output Max` at **35**, so the game's
live reflect is 0.20-0.35 *as a temporary spell*. A permanent item effect belongs below a
temporary ceiling. The same shape of question applies to `Elemental Deflector Percentage` and
`Mana Shield Percentage`, both also `Zero To One` and both also carrying bare 100s.

**And search additions and skills, not just items and perks.** An earlier pass here concluded
`Elemental Deflector` and `Mana Shield` were "used by nothing" because it globbed only
`.InventoryItem`, `.Perk` and `.Spell`. Both are used -- by an `.InventoryAddition` and a
`.Skill` respectively. See [[one_query_is_not_proof_of_absence]] in spirit: the file-type
filter is part of the query.

**An item's model override is baked into the save per instance.** Changing `Override Names` in
the resources reaches items created *after* the install and not one already sitting in a save:
the instance carries its own full override block. So a mesh fix has to be tested on a freshly
granted item, and a tester reporting "unchanged" may simply be holding the old instance.

---

## Textures, and repainting one

Character textures live inside the `.gr2` in Granny's **BinkTC0** format (`Encoding=3`), a wavelet
compressor. Every one of the game's 923 model textures uses it; not one is raw, though the runtime
names `Raw texture format` as encoding 1.

**You do not need an encoder, and one is now wrapped.** `granny2.dll` exports the builder side of
the texture API. `binktc0_encode.py` in LionheartModTools does the call sequence, declares the
`granny_texture` struct and verifies it before dereferencing anything in it, and
`.claude/skills/retexturing-a-model/` has the whole pipeline. **It only works under a 32-bit
interpreter**: `granny2.dll` is 32-bit and a 64-bit python raises `WinError 193` on load, which is
not obvious from the error. The decorated argument byte counts match the SDK signatures:

    _GrannyBeginBinkTexture@16   (Width, Height, MIPLevelCount, Flags)
    _GrannyEncodeImage@24        (Builder, Width, Height, Stride, MIPLevels, RGBA)
    _GrannyEndTexture@4          -> granny_texture *

Feed it **RGBA8888**. Three-byte RGB produces a payload nearly twice the size and decodes at the
wrong hue, even though the texture's own `Layout` reports `BytesPerPixel=3`. The `Flags` argument
made no difference to output size across ten values.

Expect the re-encoded payload to be larger than the one it replaces, because you are
re-compressing an image that has already been through the codec once. **How much larger varies
widely**: 67,816 bytes against 13,404 on one 256x256, but 16,580 against 13,304 on another, a factor
of 5 versus a factor of 1.25. The earlier note here generalised "several times larger" from the
first observation alone. Budget for growth; do not read a small increase as a sign something went
wrong.

**Splicing it in.** Read `Textures > Images > MIPLevels > Pixels` with `gr2_format.py`. `Pixels`
is a reference-to-array: a `u32` count at the element's offset, and a pointer immediately after it
recorded in that sector's fixup table at `offset + 4`. In the meshes seen so far the pixels live
in their own sector, already `compression_type=0`, holding nothing else and no pointers. Where that
holds -- **assert it, do not assume it** -- the payload can simply **replace** the sector's contents
outright, `dst_offset` stays 0 and only the count changes. Where it does not, **append** instead,
leaving the old bytes as slack and any other texture's pointer into it untouched, and change two
things: the count, and the fixup's `dst_offset`. `Pointer` is a frozen dataclass, so replace the table entry rather than mutating it.
`gltf_to_gr2.repack` writes the file, flipping touched sectors to uncompressed.

**What not to bother with.** `GrannyWriteDataTreeToFile` would let the library re-serialise the
whole tree and sidestep the splice entirely. All 48 combinations of argument order and of the two
readings of the `GrannyFileInfoType` data export fault, and they fault writing the file back
*unmodified*, so the signature is wrong rather than the data. `@16` rules out the five-argument
form in later SDKs. Unsolved.

**Round-trip through the decoder as well.** A correct encode comes back with a mean absolute
error around 0.07 and a maximum of about 2 out of 255. Then decode the texture out of the *written*
file, and again out of the built `data.dat`: the encode, the splice and the packaging are three
different failure surfaces and each fails quietly in its own way.

**Verify by reloading, not by inspecting.** Read the written file back with the runtime and check
the `granny_file_info` counts -- textures, materials, skeletons, vertex datas, topologies, meshes,
models -- as well as the colour. A file that loads with no skeleton is worse than no file. Ignore
`crc32`: the repacker writes 0, and `GrannyFileCRCIsValid` returns false for the shipped meshes
too.

**The hue remapper is not an alternative.** `Hue Remap Textures=1` in a `MODEL.TXT` plus a
`CHueRemapHolder` on the can does nothing for a monster, confirmed with the model's own fork
proven live by a render-scale probe. All 54 models that set the flag are player characters.

**A copied creature model must be renamed in two places.** A character manifest
(`Cache/Models/Characters/...mdl16`) names its mesh twice: the mesh path, and a
`Character Slot Types/Body` slot giving the mesh by its **file leaf**. All 190 character manifests
agree on that, case aside; `Short Name` in the `MODEL.TXT` is `undefined` in most of them. So a mesh
copied under a new file name needs the Body slot changed to the new leaf; left alone, the slot
names a file that is not there, and by analogy with the composites' "absent name renders nothing"
the creature would draw no body (inferred, never run in game, because the rename went in first). The enemy editor's preview reads only the mesh
path, so it looks right either way. Give the copy its own `Short Name` too. Both strings are
`u32`-length-prefixed, as the composite registry's are. `tools/build_priestess_model.py` does all
three, and **when a payload shares its sector with other textures** (all six of a townswoman's
do), it appends the payload to that sector and repoints the fixup, as the retexturing notes allow.

**A weapon's sequence is a prefix of a clip name, and a model's clip names are its own.** A
`CPlugInBehaviorPlaySequence{Sequence Name=X}` plays the clips whose `Short Name` starts with X (`Attack` plays
`Attack01`/`Attack02`; `AttackOneHanded` plays `AttackOneHanded01`/`02`). A name that matches no clip draws the
"GRANNY MODEL" placeholder for every swing, and since the strike is a `Strike Current Target` trigger inside the clip,
the swing probably lands nothing. Clip names are not standard: the `Boss Lich` model, unused in vanilla, names its
swings `OneHandedSwing_01`/`_02`, and `ShamanGreater` has no melee clip at all. Before putting a creature on a model,
read the model's clip list. `tools/build_attack_clips.py` fixed the four cans that got this wrong.

**Corrected 2026-12-30: the match does not cross an underscore.** `OneHandedSwing` did not reach `OneHandedSwing_01`/`_02`:
the bot watched the Deadcaller show the placeholder for as long as he fought, and naming `OneHandedSwing_01` exactly
cleared it (0 of 75 frames, same watch). The rule the evidence supports is a trailing-digits group (`Attack` for
`Attack01`), not a free prefix; the exact clip name always works (`Attack01` on Vodyanoi Cave Super's weapon). The
Boss Lich's are the only underscore-numbered clips in the game. Not settled in the decompiler.

## Critical hits apply to unarmed attacks

`CriticalChance` is `Luck` plus, **only when a bow or crossbow is equipped**, a component scaled from
the `Ranged` skill (50..300 mapped to 1..10) and a `Perception` band (0..4, stepping at 8, 10, 11 and
12). Luck is added unconditionally, so the attribute is live for melee and unarmed characters and a
flat modifier from an item stacks on top whatever is held -- `Blade of Berserker` and
`Sacred Scimitar` grant crit chance and are not broken, as a first reading of that gate suggests.

**Unarmed attacks do crit**, which matters because it cannot be derived from the resources:
`Unarmed.InventoryItem` carries **no plugins at all**, so unarmed damage and its critical path are
entirely engine-side. Confirmed by the maintainer from vanilla play, not from a file.

The practical consequence for balance: a melee or unarmed character's *entire* crit chance is their
Luck, roughly 5 to 10, since the Perception bands top out at 12. So a flat `+5` from an item roughly
**doubles** it. Lionheart Fixt 0.91.0's buckler grants `+2` for that reason.

## Method rules

**A number measured against the wrong precedent is as wrong as a form without one.** The rule above
catches an invented *shape*; this one catches an invented *value*. 0.78.0 compared the two poison
suffixes against instant weapon suffixes, found them paying a fifth as much a second, and raised
them four and a half times. The game has its own damage-over-time scale -- three shared canned
expressions at 0.20, 0.40 and 0.60 damage a second that every monster poison resolves through, with
the weapon suffixes between 0.35 and 1.20 -- so nine data points were available the whole time and
the release shipped outside all of them. Before setting a number, find the family the thing belongs
to and price it against that.

**Waiting for a file to appear is not waiting for a job to finish, and a green log is not a deployed
build.** An `until [ -f "$zip" ]` loop fired the moment the dist build created the archive, while it
was still being written; the install read a half-written zip, died with `BadZipFile`, and the
playtest kit then rebuilt `data.dat` over the *previous* release. The combined log still ended
"Built data.dat with 2 mod(s) enabled", which reads as success, and the game was left running the
old version with kit items cut for the new one. Wait on the process, not the path, and confirm a
deploy by reading the installed `mod.json` version and the bytes in `data.dat` -- never the
installer's own output.

**Reverting a whole configuration hides which part mattered.** Chasing a build that had worked, this
release restored every difference at once and put a solved defect back, then spent another round
rediscovering it. Revert the change that is implicated, not the ones that merely changed alongside it.

**No vanilla precedent means the form is wrong.** Checked three times this run, each time after
shipping the unprecedented version: `$Trigger` plus a literal for experience (0 of 430 tree awards),
a reply firing `CDisplayDialogTreeAction` directly (0 uses; relays have 661), and an attack removed
by deleting a class name (the engine wanted the block gone too). Count the shipped uses of the exact
shape before building on it, and prefer a 35-use action to a 1-use flag from a test map.

**Measure against the right baseline.** For a file this mod already ships, the comparison is `HEAD`,
not vanilla: `Crossroads Vendor.dialogtree` differs from vanilla by Fixt's own earlier work, and
asserting against vanilla fails for the wrong reason.

**Count what the format counts.** A `.DialogTree` is flat, so an action's `Node ID=` starts at
column 0 exactly like a node header: count the dashed separators instead. `AIs to Add=Array` matches
inside `Canned AIs to Add=Array`: anchor on the line start. `After Action=` appears on every
balloon: match the one whose value is a class. A block cut with `balanced()` ends **on** its closing
brace and carries no line ending: splice an explicit CRLF after it.

**Read a restored line beside four of the character's shipped ones.** Nothing in the gates reads for
voice, so a paragraph in the wrong register passes everything. Vanilla's DaVinci is short, warm and
exclamatory -- *"There! It is complete."*, *"Bravisimo!"*, *"Grazie!"* -- and three sentences is a
long speech for him; three reactions written for him ran to eight and had to be cut by half in
0.57.10.

**Fix both halves when the save matters.** The generator or template for every future spawn, and a
dialogue route for the character who already has the broken version.

**Counting records is not measuring effect.** 0.77.0 justified a damage change with "a third is lost to resistance", taken from the number of races carrying a resistance: 164 of 422 for cold at a median of 40. Weighted by the **15,683** creature spawns the shipped maps actually place, cold lands at **81%** and fire and electrical at **88%**, because the heavy resisters are rare spawns. The claim was wrong by about a factor of two and it reached the release notes, the changelog, the README and the mod description before being caught. Weight a bestiary statistic by spawn count, and bound it against the records that fail to resolve.

**A census is only as good as the field name.** A race stores a resistance as a `CPresetDerivedCharacterAttribute` whose number is in **`Value To Preset=`** -- not `Value=`, `Amount=` or `Preset Value=`, all three of which were tried and all three of which returned nothing while looking like a finding. And a damage type is written `Damage Type=Damage Types/Acid`, **with a space in it**, so capturing it as one run of non-space characters yields the word "Damage" for every suffix in the game and a type column built that way says nothing at all. 0.77.0 built two tables on both mistakes before the numbers were checked against a raw block. Print one raw record before trusting any count drawn from a pattern.

**Play finds what static checks cannot.** This run shipped six defects that every gate passed, three
of them ours: a soft lock from 0.9.0, a horse built on a wolf, and a crash. Each was reported in one
sentence by someone playing, and each took under an hour to find once reported.

---

### An unkillable NPC is several locks

AC 1000 / HP 10000 is the visible one. Torquemada also carried resistances at 100, `Category=Spell
Immunity`, blank `Valid Targets`, a `GoToCombat` handler, a damaged script, a `Spellcast` oval and a
chase poly, and any one left in place stops the fight with no error. To make such a character fightable,
spawn a separate can from a separate generator and leave the original alone, then switch on the map's
reset relay. `tools/build_torquemada.py` is the worked example.

### A reply can outlive its node

71 replies in the current build name a node that does not exist, and the conversation simply ends. It is
how `GrandInquisitor / 120 combat` went missing: the recording matched no node, and the reply pointing at
that name was never compared with it. A recording with no node is worth searching for as a reply target.

### Audio is referenced from binary

Spell and creature sounds are named inside `.mdl16` model caches, so a search of text fields reports
them as unused: 457 files where the true figure is 130, and 46 of those look like engine-built names.
**Search bytes across every entry and the exe** before calling a sound orphaned, which is what
`tools/orphan_audio.py` does. Music and ambient tracks are the exception, named in full in maps and
trees by `CMixInSongAndPlayAmbientTrackAction`.

### Two requirement cans do not make a complement

Splitting one reply on a threshold must leave exactly one copy on offer, or a cutscene exit vanishes.
`Karma equalless 800` and `Karma moreequal 800` overlap at 800, and the cans step by 50, so the next
one up leaves a gap. Use the can on one side and an inline comparison on the other, the shape
`Nostradamus.DialogTree` ships.

## What each lesson cost

| lesson | found by | release |
|---|---|---|
| Experience needs a named marker in the map | the award paid nobody | 0.57.4 -> 0.57.5 |
| A proximity conversation can hold a destructive reply | one dismissive click lost the quest item | 0.57.6 |
| The quest ends where the machine is, not where the man is | "it feels like a pretty simple quest" | 0.57.7 |
| Deactivated is not deleted | "he leaves and I don't think he ever returns" | 0.57.9 |
| Nothing reads for voice | "aren't right tonally for leonardo and it's too long" | 0.57.10 |
| A tree's root can name a trigger nobody built | the gift fired over its own goodbye | 0.58.1 |
| A reply-less node is a balloon | the undead warning had no replies and three recordings | 0.59.0 |
| `.dialogtree` can be lowercase | a `*.DialogTree` search said the tree did not exist | 0.60.0 |
| A new reply inherits the cutscene's exit | issue #7, a soft lock from 0.9.0 | 0.60.1 |
| An unused creature is unused for a reason | "it seems to be hostile ... granny model" | 0.60.2 |
| `User Assigned Name` is what the log prints | "still called sailor in the log" | 0.60.3 |
| A creature needs a specifier or the click is a swing | "the default interaction is to fight it" | 0.60.4 |
| Blank the field, do not remove the activity | "I'd prefer the wandering without the fighting" | 0.60.5 |
| An orphan block crashes the engine and passes every gate | a screenshot of the crash | 0.60.6 |
| `CSkeletonAI` is a bundle, and `Valid Targets` is inside it | "it sees and follows me around the map" | 0.60.7 |

## Following a moving character with the camera

`CAIAttractCamera` is on a fixed marker in all 125 vanilla uses, but it reads its owner's position every tick (`0x4ab080`), so added to a character with `CAddAIAction` it is a follow camera. Keep `Disable Self When Camera Arrives=0`: on arrival it deactivates the owner, which is harmless on a marker and not on a person. Remove it with `CRemoveAIAction` when the scene ends. **Nothing brings the view back afterwards.** The camera never follows the player (it moves only by edge scrolling, `playbot.centre_on_player`), so when an attractor lets go the view stays where it was. Bot, 0.99.68: after the Plateau's door scene the view stayed on the knight's spot, both with a follow camera removed on the reply and with vanilla's self-disabling marker, after 13 seconds and after a click that walked the player off screen. Do not read that as a stuck camera. `CCameraTrakerAI` is the player's own tracker, which the attractor switches off each tick, and no data file names it. With `Pause Characters=1` only a `NonInteractiveSequence Actor` moves.

**Arrival needs a reachable centre.** The attract camera (`FUN_0061bdb0`) steers the view's top-left toward the
target minus half the screen. It counts as arrived within 10 px, and only then fires `Camera Arrived Action`, which
60 of the 125 vanilla attractors use to chain their scene. The view never scrolls past a map edge, so a marker closer
to an edge than half the screen never arrives. At 800×600 only one marker is that close, and no scene waits on it. At
wider resolutions there are many more (47 at 1920×1080), which is the leading theory for widescreen breaking cutscenes
(`after-1.0.md`, Widescreen). For Fixt at 800×600, keep a new camera marker at least 400 px from the map's sides and
300 px from its top and bottom.

## Three actions that fail in silence

`Name of Position` on a balloon takes exactly one match and draws nothing on two (`0x41ef10`), while `Target Name` broadcasts. `CTakeManaFromCharacterAction` takes nothing when the amount exceeds the pool (`0x48be00`): use `CExpressionManaRemaining`. A relay fires inline and a series advances only after its step returns, so a step firing its own relay recurses (`0x56ffc0`, `0x422c00`), and an If returns false from Else (`0x58fe40`). `check_series_flow.py` catches the last.

## A spawn may have no name at all

Name lists compare an entity's `Name` (`0x62bc00`, through `0x5b9b40`) and skip an empty one. A generator with a blank `New Name` over a can with a blank `Name` spawns exactly that, and `User Assigned Name` is never read. Anything here or in `releases.md` before 0.98.0 saying blank spawns carry their can's display name is wrong. `check_series_flow.names()` fails on it. A generator mixing bow and melee cans cannot be split by name.

## Making a creature stop and do something

`CAssignTemporaryTaskAction` pauses the AI named in `Original AI Type` for a `CPlaySequenceOnceAI`, whose `Speed To Play` (set `Cur Speed To Play` too) scales the clip and whose `Stop Action` runs at the end and must send `CSendAIDoneMessage` to release him. It works from a can with `$Trigger`, and the Stop Action dies with the creature, which a `CDelayAction` does not. `CPlayAnimationAction` with `AI To Interrupt` builds the same task (`0x5761d0`) but has no speed field and refuses if a task is already running. A sequence the model lacks is a silent no-op (`0x5406f0`). Clip lengths are `Duration` in the `.ANIMATION.GR2`. The `.mdl16` lists every sequence, so read all of it: a keyword filter hid Fidget, Run and GetUp from me.

## Playing an animation between attacks, or on sight

A creature plays an unused clip (the wolves' `Howl`, which no wolf calls) from a `CPlayAnimationAction` with `AI To Interrupt=CSkeletonAI`, in one of two places. **Between attacks:** as a branch of the `Shoot Completed` `CRandomAction`, as the Swordsman Dual casts. A creature with no skills must not be padded with `CActionSelectSkill`: a `CDelayAction` with a blank `Next Action` is the inert branch (vanilla's Titan Village has one). **On sight:** as the `Action` of a `CSkeletonTransition` into `Attack`.

The second is safe only because of the order of a state change. `0x473b00` ends the old state's AI, starts the new one's, then runs the matching transitions last (`0x473e70`), marking each done unless its `Trigger` is `Every Time`. The animation swaps `CSkeletonAI` out while it plays, and on return the AI starts over (`0x4721e0` sets state 5, then 0), spots the target and re-enters `Attack`. `Once Per New Target` therefore plays once; **`Every Time` would roar, restart, re-enter Attack and roar again, and the creature would never fight.** Put the transition first: the action refuses while a `CTemporaryTaskAI` runs on the creature, and 108 vanilla cans add a temporary AI in their first transition into Attack.

A transition list counts with `Array Count`, not `Item Count`.

Proven 2026-12-27 with the Mod Tools' test wolf: howling after 1 in 3 bites, it kept attacking; set to howl on sight, it howled once as it noticed the player, then fought.

## How far the player can see

There is no vision stat. The player sees as far as the fog of war is pushed back, and creatures in the fog fade out
(`CAISetOpacityBasedOnVisibility`, on every monster can). The push is a `CAIPushFogOfWar` set up in
`Resurrect player.can`, on the same flattened oval as everything else (`YX Ratio=0.712766`):

    radius = 380 - 25 x Wearing a Helmet + (Perception <= 4: 0; 5 to 12: 10 x (Perception - 4); above 12: 80)

So a player sees 355 to 460 across and about 0.71 of that up and down, which sits at the edge of an 800x600 screen.
`Shamans Eye` pushes it further. `Wearing a Helmet` is set to 1 by the one helmet item in the game ("+3 AC, slightly
reduces sight distance") and has **no minimum**, so an addition can push it below 0 to give sight back: 0.99.12's
`of the Watch` (to 0) and `of Farsight` (to -4, +100 from 0.99.13).

Detection runs the other way on the enemy's own numbers: `Max Distance` (550 almost everywhere) inside its `Vision Cone`
(360 on 1,317 placements, 90 on 145), and while you sneak inside a cone, the Sneak skill is the percentage chance to stay
unseen for each window of seconds the engine's help text describes. Perception raises Sneak. So a stock creature always
sees you before you see it, by 90 to 195 units: an enemy you are meant to spot first must see less than 355.

## A click reads the first specifier

A click uses the first `CAIInteractionSpecifier` on the entity (`0x46b0f0`, through the entity vtable at `+0x120`). Every monster can already carries `GetCloseThenTriggerAndFight` (all 49 English cans), so a `CAddAIAction` adds a second one that nothing ever reads. Remove first, then add, as vanilla does for its customers, and when he turns hostile again put the fight specifier back, because a creature with none cannot be clicked at all. `GetCloseThenTalk` has `Fight When Attack Is Forced=1`, so force attack still works on him.

**What decides whether an entity offers a cursor at all** (traced 2026-11-30 for Maury, who showed none). The hover picker `0x46ab90` gathers entities under the cursor with flags at `+0x1c` requiring `0x820000` and excluding `0x1010000`. The entity flag bits, from the reader at `0x5412b0`: `Visible` 0x20000, `Collideable` 0x40000, `Tries To Collide` 0x80000, `Stationary` 0x200000, `Active` 0x800000; the two excluded bits sit with `Is Temporarily Excluded` and `Is Marked For Deletion`. So an entity must be **Visible and Active**. Then `0x46b0f0`:

- the specifier's `+0xcc` (`0x446220`) refuses when bytes `+0x10` and `+0x11` are both set (trigger-once and triggered);
- a non-`Enemy` entity (the `Enemy` category bit is `DAT_007d9614`, set at `0x5b0880`) is refused when its entity vtable `+0x12c` (`0x5d9600`, the field at `+0x14`, its current target) is non-null, **unless** the specifier's `Allow Interact If Has Target` (`+0x38`, default 1) is set;
- `0x46b2c0` matches the specifier type's interaction filter against the player's weapon; an empty filter passes.

`Visible` is not static: `0x5392d0` keeps four opacity channels and clears `Visible` whenever any one is 0, so `CFadeToOpacityAction` to 0 and `CAISetOpacityBasedOnVisibility` (line of sight) both remove a character from the hover. A save records `Visible=0` for any such NPC out of sight when saved (Henri, the Con Man), so a save taken away from a character proves nothing about his cursor.

## A death script can run many times at once

Each creature's death runs its own death script, and deaths in one tick appear to run them one after another with the world already showing every one of them dead (inferred from Maury below, whose symptom only this explains; not traced in the engine). A relay that many deaths fire and that acts only when "none is alive" therefore runs once per death when an area spell or a wand kills them together, not once on the last. Maury's `Give Shepherd his dialog tree` ran five times for five Vodyanoi: five removals of his talk specifier, five stacked temporary tasks, an AI tangled in memory that the save writes out clean, so a reload cured it. Guard such a relay so it acts once: `Trigger Only Once=1` on its `CRelayAI`, deactivate it as it acts, or check a marker it sets. `tools/check_death_race.py` surveys the game for the pattern and validate.py's `death-race` fails on a new one; it found 11 on 2026-11-30, and the two that did harm on a repeat (Maury's and the burned hamlet's knight) are guarded by `tools/build_death_race_guards.py`.

## No script can print a number

`CPrintCombatTextAction`'s execute (`0x586c40`) hands a pointer to its own `Text to print` straight to the combat log writer (`0x584c40` -> `0x585a80` -> `0x585eb0` -> `0x586080`), which word-wraps it to the dialog font, splits it on newlines and keeps the last 60 lines. `Emphasize` only picks the log category (`Event`, or 5 when emphasized). The `%s[Name]` strings the combat log uses (`%s[Attacker] hit %s[Defender] for %s[Damage]`, `%s[ItemName] added to inventory`) are formatter objects built at startup (`0x493350` for the item one) whose values the engine's C++ fills in; nothing in a script action's path calls one, so a placeholder in script text prints as typed. To show a value, write every value out as its own line and pick one with comparisons, as `tools/build_companion_report.py` does.

## A canned action keeps its caller's context

`CUseCannedActionAction`'s execute (`0x4f8160`) loads the can once, caches it on the action (`+0xc`), and calls the canned action's own execute (vtable `+0x74`, through `0x41e6b0`) with the same four context arguments it received. So `$Trigger` and `$Instigator` inside a can mean whatever they meant where `CUseCannedActionAction` ran: in a reply of `Generic Companion Dialog`, the companion clicked and the player.


## Quick Status bars cannot show allegiance

Asked after 0.99.30, from play: *"with the quick status on i can't tell which life bars are friendly and which are enemy in a crowded melee"*. The bar is drawn in code from a per-character record, `CClientRenderHoverEffectAndHealthBar`, whose fields are registered at `0x515ff0`: Display Name `+0x8`, Health Percent `+0xc`, WasAttackedByPlayerOrIsPlayerFriend `+0x10`, IsSelf `+0x11`, HealthBarOffset `+0x18`, Draw Highlight `+0x1c`, IsEnemy `+0x1d`, IsPlayerOrFriend `+0x1e`.

- **Filled from Category alone.** `0x446770` sets IsEnemy from the `Enemy` category bit and IsPlayerOrFriend from `Player` or `Player Friend` (masks built at `0x5b0880`). `0x43fe00` sets `+0x10` from those same bits OR `Debug/Was Damaged By Player`, which the damage handler (`0x536c00`) turns on when a Player or Player Friend lands a hit and nothing turns off. No team number, race field or interface file is read.
- **The bar ignores allegiance.** `0x5169c0` draws only when Quick Status is on, the character is not you, `+0x10` is set and health is known. Its fill runs red (225,2,25) at 0% through yellow (245,253,0) at 75% to green (18,189,0) at 100%, inside a fixed dark-blue frame (16,70,112), 52 by 6 pixels. It never reads `+0x1d` or `+0x1e`, and it draws solid rectangles with no texture.
- **Only the hover name shows it.** `0x5164b0` draws the name red (194,80,80) for Enemy, tested first, green (82,192,144) for Player or Player Friend, and khaki (172,172,106) for anyone else. It shows only while hovering.
- **So data controls two things.** Whether a bar appears before a fight (friends always, everyone else only once your side has hit them), and the name colour. The bar colours and size are immediates in the exe, and telling friend from enemy bars apart needs a patch there: a branch on `+0x1e` in `0x5169c0`, or the frame colour near `0x516bd0`.
- **What data can add instead.** A marker on the character, not the bar. `CGenericParticleSystemAI` added with `CAddAIAction` and launched from a bone (`CGrannyBoneParticleStartPositionType`, `Bip01 Head`) follows a moving character. Vanilla does this for imbued Sylvant player heads (`Player Data/Canned Actions For Imbued Head Types`, `Particles/SylvantGreen`) and carries particle AIs on the Disedira, the Mana Reaver and the Invulnerable Chicken Companion. The particle models shipped are the four Sylvant colours, three tracers in two sizes, Dragon Fire and two monster shot trails.
- **Companions already count as friends.** In the reporter's QuickSave, Fang, Ernesto (`Trapped Conquistador`) and Cervantes all carry `Category=Companion,Player Friend`, so their names hover green and their bars show before any fight. The category is not the gap; the bar's colour is.
- **The options are in `after-1.0.md`.** A health-coloured marker on each companion, balloons and an alert on the health watch's crossings, and an opt-in exe patch for the bar.

## A perk can be given to anyone

`CGiveCharacterPerkAction` has no player test, so a companion can take a real perk. Its per-target worker (`0x50e4c0`, vtable slot `+0x84` of `0x6c8a48`) fetches the target's character profile, returns if there is none, checks the entity type, and calls `0x50dd50`, which appends the perk to that profile's perk list and calls the perk's own apply (vtable `+0x78`) on that character. What that means in practice:

- **Ranks are not enforced.** The action passes 0 as the last argument, and only a 1 runs the "already at max rank" check, so granting a perk again stacks its effect. A script that gives perks has to keep to the ranks itself.
- **The log line names no one.** Each grant prints `Received %s[PerkName] Perk`, the player's own wording, once per grant. Print who learned it first.
- **New perk files work and stay off the perk screen** when they live in `Perks/!NPC or Event Given Perks` or `Perks/!Event Title Perks`, as Fixt's own did for many releases before `tools/build_companion_progression.py` added 45 companion perks there.
- **Mojo is the character's level.** `Derived Character Attributes/Mojo` is `CVariableCharacterLevel`, so a generator group's `Max Party Mojo` is a player level: the Doomed Plateau's Super tier starts above 18 and some of its groups are Super at every level (inferred from the attribute; the engine's own party calculation was not traced).

## Open: Fang turned hostile in the crypt

Seen once on 0.99.56 and never again in later play. Near an exploding Festering Undead in the crypt, Fang turned hostile: the cursor over him became an attack cursor and the other companions attacked him. The player was far away and not clicking, and the recording shows no "left the party" line. Unreproduced, so nothing is fixed.

- **Two engine routes switch a companion's click specifier to a fight type:** go-to-combat (`0x447c40`), which also sends him a `GoToCombat` message, and a bare release (`0x5e77a0`), which sends none. Which one ran is not known.
- **Not fixed by guesswork.** A guard that restores his companion status would hide the cause and could fight a legitimate departure.
- **To capture it:** the playtest kit's turn probe (LionheartModTools `mods/playtest-kit/build_turn_probe.py`, the "[TEST KIT] Watch companions for turning hostile." reply on any companion's menu). Arm it, reload the save from just before the fight, replay it. It prints whether he was sent into combat, became an `Enemy`, or lost both `Companion` and `Player Friend`, and the save records it in `Fixt Probe GoToCombat`, `Fixt Probe Enemy` and `Fixt Probe Left` on Player1.
