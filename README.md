# Lionheart Fixt

> **Enjoying Fixt?** It is free and always will be. If you would like to say thanks, you can
> [buy me a coffee](https://buymeacoffee.com/erichype112).

A cumulative restoration-and-repair mod for *Lionheart: Legacy of the Crusader*, named
after Fallout Fixt and following the same discipline: one mod, one install, and every
release visible in all three registers - **fix**, **restore**, **extend**.

Lionheart shipped as a strong RPG for one act and a combat corridor for seven. That is
measurable rather than merely felt: Barcelona holds 88 quests and the Crypt holds one,
while combat density rises 35x. Fixt repairs what is broken, restores what was cut, and
writes new content only where the game plainly ran out - working from the shipped archive
rather than from opinion.

**This repository is the mod.** Its root is the mod package: `mod.json`, `files/`, and the
documents that explain every decision in it. Releases are on the
[releases page](https://github.com/EricHype/LionheartFixt/releases).

## Installing

**[Download the latest release](https://github.com/EricHype/LionheartFixt/releases/latest)**
-- currently [0.99.74](https://github.com/EricHype/LionheartFixt/releases/tag/v0.99.74).

Unzip it, then double-click **`Mod Manager.bat`**. The button names the mod; click it and
wait a few seconds.

Nothing else is needed -- no Python, no separate mod manager, no vanilla backup to make
first. The manager finds a GOG, Steam or retail install by itself, and `Uninstall` puts
everything back exactly as it was.

**Start a new game afterwards.** A save records a map's contents the first time it enters
and restores that recording rather than re-reading it, so characters this mod places will
not appear on an existing save. Dialogue changes *do* appear, which makes it worse rather
than better: half the mod seems to work.

Unzip somewhere with a **short path**. A few resource paths run to ~110 characters, and a
deep folder pushes them past Windows' 260-character limit, where the extractor drops files
without reporting it -- the install then fails for a reason that looks nothing like the
cause.

Building from a checkout instead, with [the tools](https://github.com/EricHype/LionheartModTools):

```
python modmanager.py install <path to this repo> "<game folder>"
python modmanager.py uninstall lionheart-fixt "<game folder>"
```

## What is in it

Every release is cumulative; the latest zip contains all of them. Each one is written up in
full -- the survey that found it, the reads behind every decision, what was left alone and
why -- in [`docs/releases.md`](docs/releases.md).

The most recent releases:

| Release | Where | What |
|---|---|---|
| **0.99.74** | who killed the Deadcaller | A blow during his ally reply makes him the struck ally instead of restarting the truce, and a Deadcaller the knights kill on their own is no longer credited to you: it has its own end slide. |
| **0.99.73** | the crypt, reviewed | Freeing the Deadcaller is a series of checks with one high one, a settled Deadcaller stays settled, his ally cannot strike his dead for free, and the crypt's lines and end slides are true in every state. |
| **0.99.72** | the Deadcaller takes the horde | Freed, the Deadcaller takes the horde and judges you by Raise Undead, every road through the crypt has an end slide, and every reply gated on a skill shows its check. |
| **0.99.71** | the trials, reviewed | "Hear me out." shows only to a master who can talk the Sergeant down, beating the Bonewright binds it free, and the Bonewright names its price before you agree. |
| **0.99.70** | the captains' trials | The captains want a deed or a price before they kneel, their replies carry skill-check icons, the Deadcaller's proof no longer claims a thing that never happens, and no "--" is left in game text. |
| **0.99.69** | the craft | A Necromancer's talk with the Deadcaller tests your craft before you take its horde, and every Necromancer reply in the game carries a new skull icon. |
| **0.99.68** | the crypt, played | One oath, captains who answer the master, a herald that appears beside you, the knights stop a sworn player from any side with the camera on the door knight, kills move the tide, and the Bonecaller is now the Deadcaller. |
| **0.99.67** | the Slave Pits captives | The captives stand penned beside the slave wagon, a buyer names his price and can be haggled, a freed or sold captive fades out, and five crypt fixes from the bot's pass. |
| **0.99.66** | the horde's master | A Necromancer who swears masters the horde, anyone else is its instrument, the war tide shows in the combat text and the journal, and killing the Bonecaller after swearing breaks the oath. |
| **0.99.62** | the dead's auras keep the truce | The Bonewright's fire and the succubi's acid no longer burn you while the dead keep the truce or the oath; once it breaks, they burn as before. |
| **0.99.61** | the undead side, played | The door knight steps into your path when you come back under the truce or sworn, every knight turns when you fight Jehanne, the herald waits for a quiet moment, the captains each hold a corridor in bodies of their own, and the Bonecaller speaks like a lich. |
| **0.99.60** | what the walk found | Six defects found by checking QA rows against the dialogue files: Sir Roger's and Sir Tomas's broken lines, the Sceptre XP paid twice, Javier's refusal skipped by Escape, Cortes's reply-less question and the mayor's blackmail continuation. |
| **0.99.59** | a herald on every road | The Bonecaller's offer meets every way off the Doomed Plateau's arrival, goblin war leaders fight at their own reach, and Jehanne speaks as herself. |
| **0.99.58** | a path of their own | Each companion grows by his own plan, learns perks (three of them his own) and catches up to your level when he joins. |
| **0.99.57** | behind the line | The camp's stair no longer catches players on the way to the crypt, the camp is furnished, and the garrison's knights each greet you once, as themselves. |
| **0.99.56** | on your side | A companion who hits a Montaillou guard no longer leaves the party and turns hostile. |
| **0.99.55** | all at once | Maury keeps his talk cursor when the Vodyanoi die together, and so does the burned hamlet's knight; a gate for the pattern; the Daeva of Pain can be hurt. |
| **0.99.54** | the debt is paid | The Daeva of Pain's debt reaches Montaillou, with or without a relic, and he says it is paid; no phantom relic; the shapeshifter's escape line no longer plays on its death. |
| **0.99.53** | what it costs | Bernat's camp fixed, with a Divine and an evil way to treat Peire; the Ogre Tusk looks like a tusk; Raise Undead 15 s; the freed ogres talk; Montaillou's informing and two new blackmails cost karma. |
| **0.99.52** | what holds | Ten scripting flags that never recorded now do; the goblin ladder climbs again in new games. |
| **0.99.51** | in his own voice | Leonardo answers Relican's errand in his own voice, and the ring line is said once for real. |
| **0.99.50** | said once | Leonardo hears about his ring once, and Gate 2's stale QA rows are rewritten to the current game. |
| **0.99.49** | what the save remembered | Gate 2 marked against a real save; Brother Michel's lost replies restored; Esteban's killers known to the Templars; guards and knights pay fair XP. |
| **0.99.48** | only the Holy Office | After Raphael's fight only Inquisitors turn, only in Barcelona, and his death stands the streets down; the troll chief can be told Enrique is dead. |
| **0.99.47** | the play's the thing | The Inquisition's unwitnessed ending slide plays, Shakespeare's play gets an ending, and Travel to Montserrat, Obtain Darkwood and the road to Galileo can finish. |
| **0.99.46** | a fever | The Necromancer title raises one of each kind of undead at full strength, there is one Torquemada, and the Inquisition learns of his death from Raphael or not at all. |
| **0.99.45** | no dead ends | Every dialogue reply a player can choose now goes somewhere, fifteen replies do what their identical twins do, and Lord Javier's first-meeting donation charges once. |
| **0.99.44** | aimed | The attack wands fly their spells at what you aim at instead of striking their wielder, and the Snakebreed Venom Sac is green on the ground. |
| **0.99.43** | a dead man's ledger | Killing Shylocke now clears his debt, his collectors on the Plains can be told he is dead, and the robbers speak of him as dead. |
| **0.99.42** | the master comes | Relican's undead summon him for saves past Montserrat, Bishop Diego fights like a veteran, and the Horde's goblins and shamans greet the Khan's Champion. |
| **0.99.41** | the road north | The silver mine turns as one, Sahar's word opens the road to Montaillou, Relican takes Sir Tomas's journal, Javier sees the ring, and the Grove sentry and Sahar walk out to meet you. |
| **0.99.40** | whose cave it is | Ravine Cave East decides its owner on arrival, Butu's warriors watch and Hrargrub talks, the Khan's goblins spare his friends, and taking off his mark costs what it says. |
| **0.99.39** | the order remembers | Killing Guard Esteban or any Templar closes the Knights Templar to you: Javier refuses you, and Esteban's death now earns the Enemy of the Knights Templar title. |
| **0.99.38** | each in their own way | Companions' damage grows with them through a signature of their own, a Necromancer can compel Jameson, and three creatures and an item look like themselves. |
| **0.99.37** | promises the spirits were made | The Djinn's trial counts after you win, Machiavelli pays once, goblin standing survives joining an order, and the ether plane's spirits answer for the bridge. |
| **0.99.36** | the summit's question | A Templar sent to the Cathedral by Amir no longer stalls when the scene starts. |
| **0.99.35** | the Bonecaller's swing | The Bonecaller no longer flickers into GRANNY MODEL when it attacks. |
| **0.99.34** | with thanks | The credits roll thanks everyone who reported bugs. |
| **0.99.33** | the playtester's list | The Priestess gets a real body, allied Hujark and snakebreed behave as allies, and nine more fixes from a playtest. |
| **0.99.32** | momma's pie | The Goblin Girl stops asking about the woodcutter after the pie, and goes away to bake it. |
| **0.99.31** | the last snake counts | Machiavelli's quest completes no matter which of his attackers dies last. |
| **0.99.30** | the questions stay | Renaldo, the prisoner in the stocks, keeps his whole conversation when you come back to him. |
| **0.99.29** | the shaman's boon | Rakeb's shop reopens and sells magic; the camera shows the Daeva of Pain's whole speech when Faust frees it. |
| **0.99.28** | the champion goes home | Ernesto has an ending slide, for travelling with you and for dying with you. |
| **0.99.27** | Felipe fights back | Felipe is a real fight, a lie to him is a Speech check and he tells you to begone, and a goblin friend asking the camp gate about Darsh is no longer attacked. |
| **0.99.26** | the killing blow is yours | Items, titles and kill counts from a death now go to you even when a companion lands the blow; Felipe remembers what you told him; Ernesto grows on level-up; and the Mongol Camp gate greets you once. |
| **0.99.25** | the guild runner | Once you side with the thieves, a Guild Runner at both sewer entrances will take you straight to Juanita for 5 gold. |
| **0.99.24** | the trolls talk like trolls | The trolls' dialogue is short and in their own voice, the ore chest warns before it is theft and the chief no longer vanishes, and the lost boy Tomas can be sold out, with a double-cross if you free him anyway. |
| **0.99.23** | the war leader has to die first | Goblin bands no longer lose their war leader before you meet them, and when he falls they break off, slow down and come back. The Khan's death and his Champion's standing reach every band. Enemies that die talking now say a dying line. |
| **0.99.22** | the auras say what they are | Acid Touch, Cold Zone, Lava Burn and Deepest Winter now describe themselves as an aura that damages nearby enemies every few seconds, instead of claiming melee range. |
| **0.99.21** | companions say what they are | Asking a companion how they are holding up now gives exact health, armor and fighting skill instead of ranges, and each level-up line says what it gave them. |
| **0.99.20** | caltrops at ankle height | Thieves' caltrops were a single spike as tall as a person. They are now a low cluster of iron points, land near the thief rather than under it, and the combat log tells you when you step on them. |
| **0.99.19** | Fernand keeps up | Fernand walked noticeably slower than the rest of the party and kept falling behind. He now walks about as fast as Grace, without changing how he fights. |
| **0.99.18** | Grace in her own voice | Captain Isabella's beat after her confession is rewritten in Grace's own plain, proud register, and a perceptive hero notices how she feels about them. |
| **0.99.17** | the version on the title screen | The title screen shows "Fixt" and the installed version in white in the lower right of every painting, so you can see at a glance which release you are running. |
| **0.99.16** | the tank shows its state | DaVinci's siege tank no longer says "once completed" for ever: its description changes when the gear is fitted, and again when DaVinci has given it its spirit gem. |
| **0.99.15** | the oath pays, and four factions answer the siege | The Crypt's knights are paid and tiered like the undead, the oath's milestones pay, and each faction meets the siege its own way: a Templar's word, a Necromancer's new hand, a Wielder's quiet hill, an Inquisitor's writ, and the wish a Knight of Saladin's elder should have made. |
| **0.99.14** | the war you can see | The Doomed Plateau's two armies fight each other, the war tide shows on the battlefield, the Bonecaller moves behind its horde and can be spoken to, a herald offers a truce, and siding with the dead has a price. |
| **0.99.13** | what the Plateau playtest found | Jehanne no longer hears about a Council you have not met, the Bonewright is named and its risen fall with it, the Revenant Sergeant is named and its whistle calls the undead, and Farsight sees farther. |
| **0.99.12** | the probe: archers who hold, and a sentry | A playtest probe: two archer groups in the Shrine hold their ground, and a Deathwatch on the Doomed Plateau raises the alarm if it sees you. |
| **0.99.11** | falling back | Badly wounded English soldiers run back to their druids to be healed, while a druid lives. Chase them down or let them go. |
| **0.99.10** | what the re-score found | The siege holds work, the Shrine's druids stand on the path, Rumjun Khan can be spoken to and joins you, and five smaller repairs. |
| **0.99.9** | the brood dies with the caller | Montserrat's Snakebreed Summoners summon their brood, and when one dies, everything summoned on that map dies with it. |
| **0.99.8** | the raid has a leader | The raid on the burned hamlet has a Druid War-Priest. Kill him, out-talk him, wrest his men free with Tribal, or have the Weird Woman call off the Cathars. |
| **0.99.7** | the war leaders | Wilderness goblin bands have war leaders. Kill one and his band loses heart and attacks slower. |
| **0.99.6** | the hall stands down | [Issue #11](https://github.com/EricHype/LionheartFixt/issues/11): Sahar's ring now stands down the hall group and its runner in the abbey's first level, who were left off the list. |
| **0.99.5** | the sieges are held too | In the Gate and Temple District sieges, kill every druid priest and the English soldiers stand down, wake in Spain, and can be talked to; hit one and the siege turns again. |
| **0.99.4** | the acolytes' ward | The first enemy role. While any Hujark Acolyte on a map lives, the Hujark warriors there are warded, and the ward breaks when the last acolyte falls. Seven act 5 maps. |
| **0.99.3** | what you did follows you | Two choices reach later acts: break the druids' standard and two archer groups on the road to England have deserted; kill the Goblin Khan and his bands fight with less heart afterwards, or keep their distance from his Champion. |
| **0.99.2** | showing, not telling | Hints that show rather than tell: the Shrine's soldiers seem spellbound in the journal and to Sir Roger, a soldier reaching for a potion says so over his head, and the Acid Wash valve's line plays only for whoever finds it. |
| **0.99.1** | what the game already said | Every line Fixt has written was checked against the game's own dialogue, quests and scripts, and 166 were corrected. Jehanne was never burned at Rouen, the Daeva of Pain is Boruta, the Hujark took Nostradamus in, and the troll peace no longer credits you with an argument you never made. |
| **0.99.0** | the Shrine, Alamut, and the epilogue stage | **Released untested.** Act 7's "druids" were passive soldiers; real druids now call wolves and hold the soldiers on three maps, and how the Druid Master ends gets its own slide. Alamut: the Acid Wash hurts everyone and hides a valve, Assassin Masters may call dogs, and the dark endings show slides. Every ending now plays on a stage with each character in view. |
| **0.98.1** | where the four roads met | The druids' standard now stands at the junction the game's own text describes, so you fight through half the siege to reach it. |
| **0.98.0** | the standard at the crossroads | **Act 6 gets a real choice.** A druid standard holds the English army at the Crossroads Siege. Break it with Thought, Divine or Tribal magic, brute strength, Jehanne's sacrifice or the War Golem's, and most of the army wakes, stands down and can be talked to. Killing them afterwards costs Karma and darkens your ending. English soldiers now have to work for their healing draught, and enemy heals and buffs print to the log. Many spawns had no script name, so scripts aimed at them reached nobody in 16 maps; they are named now. |
| **0.97.4** | the ending can finish | Since 0.71.0 the end slides could crash the game, and since 0.73.0 no companion slide could be reached. Both are fixed, and the credits roll last. |
| **0.97.3** | the war in the caves | Allying with the Hujark or taking safe conduct meant more fighting than ignoring Huko. Four faults fixed, so his choice does what it says. |
| **0.97.2** | the pen at Toulouse | **[Issue #9.](https://github.com/EricHype/LionheartFixt/issues/9)** Talk the titans into leaving and their prisoners no longer simply vanish. |
| **0.97.1** | everything DaVinci recorded | The last four of DaVinci's unreachable recordings now play. |
| **0.97.0** | the yard had no slaves in it | Assassins and thieves drop caltrops you can see and step on, and the slaver camp finally has captives. |
| **0.96.1** | the Templars' theme | The one faction theme the game never used now plays when you are made a Templar knight. |
| **0.96.0** | the vacant chair | Killing the Grand Inquisitor is now the most expensive thing you can do in the game. |
| **0.95.1** | the companions, in the game's rhythm | All 47 companion end slides rewritten to the game's own sentence lengths. |
| **0.95.0** | the hammer of heretics | The Grand Inquisitor's battle speech, recorded and never heard, plays when you finally cross him. |
| **0.94.0** | four lines one wire away | Four recorded lines, each a single connection from being heard, are heard, and there are monks under the cathedral. |

Every release is one line in [`docs/changelog.md`](docs/changelog.md), and every release is written up in full in [`docs/releases.md`](docs/releases.md).

Everything the shipped game defines and then references from nothing -- unplaced quest items, the enemy cans that nothing spawns, and why that count was first reported as 48 and is honestly zero, two whole summon tiers, and which of them Fixt has since picked up -- is surveyed in [`docs/unused-content.md`](docs/unused-content.md), along with the four ways that survey was wrong before it was right.

Three things were **read and deliberately left alone**, and the reasoning is in the release
notes: Torquemada's *purify the shadow dryad* quest (she cannot be killed; unfinished, not
cut), the Mountain Pass's sealed door (no map behind it), and the Act 8 goblin companion
arcs (they return with Act 8).

## Status

**0.1.0 through 0.99.74 are published**, and every act of the game has been surveyed, built and
released. The 0.21-0.25 line is the first work aimed at how the game *plays* rather than at what was
cut from it, with 0.25.0 the first to change how enemies fight; every release before and since is one
line in [`docs/changelog.md`](docs/changelog.md).

Most of what shipped after 0.4.0 has been played once, by one tester, which is how the 0.8.x repairs
were found. **From 0.11.0 onward much of the line is built and not yet played through**, which is a
deliberate trade rather than an oversight -- development runs ahead of testing and the backlog is
worked off in patches. Where a playthrough has reached the new work it has paid for itself: Fernand
Desoto's release-and-rejoin cycle took seven attempts before it was signed off in play at 0.28.1, and
a player's crash report is what found a bad class name that had been shipping since 0.13.0. A fortnight of reports from one playthrough closed the siege tank quest, DaVinci's
parting gift and Alvaro's cart horse, and opened three defects this mod had shipped:
a cutscene that could not end, a horse built on a wolf, and a crash. What a playthrough finds is repaired on
`main` and cut as a patch release.

**The backlog is countable rather than impressionistic.** Of the 2,051 rows in
[`docs/qa.md`](docs/qa.md), **750 across 72 of its 100 release sections carry no pass or fail note at
all**, and they concentrate in everything after 0.55.0. Worth playing first, in this order: companion
growth (`CG1`, which decides whether an engine hook nothing in the shipped game ever used actually
fires), the Montserrat cellar (`UC`, `SN`, `WA`, `HW`, `WD`), the Inquisition chambers (`TQ`, `RJ`),
the ending slides, the Lava Troll Hide (`TH1`-`TH8`), Fernand's combat AI (`FA1`-`FA6`), the trolls
(`LT1`-`LT12`) and all of 0.30.0 (`GB`, `MF`, `GL`).

**What a playthrough does not find, a static rule sometimes can.** 0.71.10's headline shipped
broken: its builder wrote a field name into a block's indentation, so the scene that release existed
for was seven dead lines, and every automated gate passed it -- `resource_format` round-tripped it,
the array counts agreed, and the class name on the first line was real. It was found a release later
by **A0.18**, a rule that rejects a value which is itself an assignment, measured against the
**4,035,942** `key=value` lines of the shipped game to prove it could not misfire. 0.72.0 carries
both the rule and the repair.

Every release's automated gates pass -- `tools/validate.py`, `tools/reachability.py`, which checks
that every node this mod adds can still be arrived at, `tools/test_triggers.py` for the map builders
in `tools/lhbuild.py`, and `tools/test_md2bbcode.py` for the forum-post converter. The human
gates are recorded per release in [`docs/qa.md`](docs/qa.md), and as walkable cases in
[`docs/playtest-guide/`](docs/playtest-guide/).

## How it is made

Nothing here is guessed. A release starts with a survey of the shipped archive -- every
dialogue node nothing reaches, every level part that starts switched off and is never
switched on -- followed by reads of the exact shapes the game uses for the thing being
built, so that every relay, generator, polygon and requirement in Fixt is a shape the game
ships somewhere else. When a read overturns a plan, the plan is corrected in place beside
the wrong claim, not rewritten. When something is new content, it says so.

**A check adds a route. It never removes one.** Every scene here can still be solved
exactly the way vanilla solved it, by a character with none of these stats. That is also
the test: a check that silently replaced a shipped route is the bug to look for.

New lines follow the game's own lore order. Nothing at Montserrat names the Old Man of the
Mountain, because Act 4 does.

| | |
|---|---|
| [`docs/design.md`](docs/design.md) | the diagnosis, measured, and the phase plan |
| [`docs/plan.md`](docs/plan.md) | the work, section by section and map by map |
| [`docs/releases.md`](docs/releases.md) | every release: survey, tiers, decisions, what was built, what was left alone |
| [`docs/changelog.md`](docs/changelog.md) | every release in one line, newest first -- the history the README used to carry |
| [`docs/engine-notes.md`](docs/engine-notes.md) | what the engine actually does: how content is reached, what reaches a save, the four shapes that crash, and the method rules each mistake paid for |
| [`docs/qa.md`](docs/qa.md) | every case a release has to pass, and which have |
| [`docs/playtest-guide/`](docs/playtest-guide/) | the same cases as a route to walk, built by `build.py` |
| [`dist/`](dist/) | release notes and forum posts per version; `README.txt` is what a player reads after unzipping |
| [`tools/`](tools/) | this repo's own scripts: `validate.py` is the gate every release passes, `lhbuild.py` emits map and dialogue-tree blocks, `md2bbcode.py` converts a forum post, `savecheck.py` reads a save so a playtest can be checked rather than remembered, and each has a test beside it |
| [`LICENSE`](LICENSE) / [`NOTICE`](NOTICE) | MIT, and what the MIT grant does and does not cover |

**The tooling lives separately**, in
[LionheartModTools](https://github.com/EricHype/LionheartModTools) - the archive packer,
the resource-format parser, `modmanager.py`, the map editor and the `lionheart-modding`
skill. You need that repo checked out to build or install this one. Fixt is content; the
tools are tools.

<!-- thanks:begin -->
## Thanks

Every bug report makes Fixt better. Thank you to everyone who took the time to write one up.

| Reporter | Where | What they found |
|---|---|---|
| 0gpa | Steam | the missing Lava Troll Hide |
| Laz Sundays | RPG Codex | a long playtest: wands, enchantment balance, the Scimitar questline, Weng Choi, cloaks and more |
| LucianCumpata | GitHub | the Lord Javier cutscene in the Cathedral |
| Mixxer5 | GitHub | the peaceful Montserrat path and a Lord Javier cutscene |
| pgavryushov | GitHub | Quinn's quests, wasp stingers, capes and scrolls |
| Phevrlezz | Steam | installing on a non-English copy |
| Przemyslaw92pl | GitHub | magic bonus balance |
| sacellem | Steam | the Inquisition chambers crash and installing on a Mac |
| Stricken145 | GitHub and Steam | seven reports, from the Inquisition chambers crash to the trolls and the Titans |
| uroshpet | GitHub | a twelve-item list that became 0.99.33 |

Thanks also to Litmanen, for carrying reports between the forums.

The same names are in the game's credits, after the original team. Found a bug? Open an issue.
<!-- thanks:end -->

## Compatibility

Fixt is one mod and expects to be the only one editing these files. It installs over any
earlier Fixt release. New level parts do not appear on a save that has already visited
their map (see Installing); each release's notes say which map that means, and dialogue-only
changes work on any save.

Measured, so you can judge an upgrade mid-playthrough: Fixt touches **98 map files** (95 edited, 3
created) and **624 non-map files**. A save already in progress picks up all 624 of the second
kind -- dialogue, items, races, quests, perks, requirement checks -- and picks up a map's changes
only for the maps it has not yet entered. Where there is a choice, this mod now prefers the dialogue
side for that reason: companion growth installs from the tree every companion opens on a click rather
than from a map, precisely so that it reaches a game you are already playing.
