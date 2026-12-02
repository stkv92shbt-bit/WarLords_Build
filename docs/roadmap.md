# WarLord — Roadmap and Scope

*The game is now called WarLord. The village is only the first setting. Last updated 2 December 2026.*

The Build Checklist holds work that is happening. This doc holds everything that is a project of its own: win conditions, game modes, run structure, settings, and the systems deliberately not being decided yet. Nothing here is scheduled until it moves into the checklist.

---

## Contents

- [One: What this game is](#one-what-this-game-is)
- [Two: What this game is not](#two-what-this-game-is-not)
- [Three: How a settlement falls](#three-how-a-settlement-falls)
- [Four: The three modes to build](#four-the-three-modes-to-build)
- [Five: Runs as a sequence of objectives](#five-runs-as-a-sequence-of-objectives)
- [Six: Later modes](#six-later-modes)
- [Seven: Settings](#seven-settings)
- [Eight: Deferred systems](#eight-deferred-systems)
- [Nine: The scope line](#nine-the-scope-line)
- [Appendix: Open decisions](#appendix-open-decisions)

---

## One: What this game is

A short, readable tactical assault game. You take a squad of four into a defended settlement, complete clear objectives, and get out.

| Property | Target |
|---|---|
| Run length | **10&ndash;15 minutes for the first build.** The longest modes later run 20&ndash;40 minutes across several districts. |
| Abilities | Few and simple, so a weapon or upgrade lands hard |
| Weapons | A small set, each a different verb, with one or two upgrade tiers at most |
| Difficulty | Scales through better defenders and worse ground, never through bigger piles |
| Variety | Comes from shifting tactics and objective sequences, not from a growing goal list |
| Understanding | A new player should grasp the whole game in one run |

The design test: **replayability comes from varied decisions, not varied content.** Every feature is judged by whether it makes the player plan differently, not by whether it adds something new to look at.

---

## Two: What this game is not

Written down so it stays decided.

- No campaign, no story mode, no cutscenes
- No skill trees, and no stacking of multiple progression systems
- No loot treadmill, no gear tiers beyond two, no stat rolls
- No daily or weekly obligations
- No open world, no persistent settlement to manage
- No difficulty that comes from enemy count alone
- No setting that is only a palette swap. A new setting must change tactics or it does not ship.
- No weapon that is only a bigger number. A small set only works if each one plays differently.

---

## Three: How a settlement falls

The catalogue, grouped by mechanism. Each one suggests an objective, and the useful ones force a genuinely different plan.

### Force — overwhelm the defence

| Method | Objective it suggests |
|---|---|
| Storm the walls or gates | **Assault.** Destroy the garrison. |
| Breach by ram, sap or bombardment | **Breach.** Escort or protect something that opens a wall, then push through. |
| Attrition | Folded into Assault rather than its own mode. |

### Position — take what matters, not who holds it

| Method | Objective it suggests |
|---|---|
| Seize the gatehouse | **Seize and Hold.** Capture key points and hold them against counterattack. |
| Seize the granary, armoury or well | As above. Different buildings, different counterattack pressure. |
| Cut the water supply | **Disable.** Destroy a specific thing, then survive the response. |
| Siege lines and blockade | **Encircle.** Hold several perimeter points at once. |
| Control the heights | Not a mode. A terrain advantage inside other modes. |

### Leadership — break the command, not the bodies

| Method | Objective it suggests |
|---|---|
| Kill or capture the commander | **Decapitation.** Reach one target. Much later. |
| Kill the officers | A modifier on other modes: fewer officers, weaker morale. |
| Destroy the signal, bell or banner | **Silence.** Stops reinforcements being called. |

### Will — break the defenders rather than the defences

| Method | Objective it suggests |
|---|---|
| Shock, flanking charge, terror | Morale. Supports objectives; never the final one. |
| Ultimatum under threat of force | **Standoff.** Meet conditions, then survive a countdown. |

### Subversion — get in without a fight

Much later. Needs detection and stealth, the largest new system in the catalogue.

| Method | Objective it suggests |
|---|---|
| A sympathiser opens the gate | **Infiltration.** Reach a point unseen and open the way. |
| Disguise, night entry, a festival | As above, varied by condition. |
| Bribe the garrison | Not a mode. Possibly a pre-run choice. |

### Inversion — the other side of all of it

| Method | Objective it suggests |
|---|---|
| Being the defender | **Hold the Line.** Protect a structure against waves, with a larger team and a different map set. |

### On morale

Decided: **morale is never the final win condition.** Granting a win because the enemy's will broke, when the player was most of the way there, feels like a victory taken away rather than earned. Morale works as an opening or middle objective, where breaking a garrison earns something concrete &mdash; fewer defenders for what comes next.

---

## Four: The three modes to build

Confirmed, in this order. Each covers one fundamental posture &mdash; attack, control, defend &mdash; and reuses what the previous one built.

### Mode one: Assault

| | |
|---|---|
| Win | Eliminate the garrison |
| Lose | Squad wiped, or the player falls |
| Teaches | Core combat, attrition management, when to commit |
| New systems | Garrison composition, win and lose states, run timer |
| Reuses | Everything already built |

### Mode two: Seize and Hold

| | |
|---|---|
| Win | Capture two or three key points and hold them for a set time |
| Lose | Timer expires, or squad wiped |
| Teaches | Where to commit a small squad, splitting forces, using chokepoints |
| New systems | Capture zones, contest logic, counterattack waves |
| Reuses | Combat, squad, terrain |

The mode that makes terrain matter.

### Mode three: Hold the Line

| | |
|---|---|
| Win | Survive a set number of waves, or protect a structure to the end |
| Lose | The structure falls, or squad wiped |
| Teaches | Preparation, terrain as a force multiplier, fighting outnumbered |
| New systems | Wave spawner, defendable structure with health, larger friendly team |
| Reuses | Everything, including the spawn director |

Inverts the game, with its own map set.

---

## Five: Runs as a sequence of objectives

Decided direction, built after the three modes exist individually.

A full run chains several objectives, each one changing the conditions of the next. For example, silencing the bell first means the decapitation that follows faces no reinforcements.

**The rule that falls out of it: objectives that produce an advantage go early; objectives that produce a conclusion go last.**

| Objective | Position in a run | Why |
|---|---|---|
| Silence | Opening only | Its payoff is fewer reinforcements later |
| Seize and Hold | Opening or middle | Its payoff is ground held for the finale |
| Disable, Sabotage | Opening or middle | Weakens what follows |
| Morale break | Opening or middle, never last | Earns fewer defenders; ending on it feels unearned |
| Assault | Middle or final | A natural conclusion |
| Decapitation | Final | A natural conclusion |
| Hold the Line | Final, or its own run | A climax, or an inverted run entirely |

The first build is a single objective at 10&ndash;15 minutes. Sequences, consequences between objectives and multi-district maps come with the longer modes.

---

## Six: Later modes

In rough order of how much new machinery each needs. Decapitation and Infiltration are much later by decision.

| Mode | Needs |
|---|---|
| **Silence** | A reinforcement system to shut off |
| **Sabotage** | Destructible structures and a reinforcement timer |
| **Breach** | An escortable siege object, and walls that break |
| **Extraction** | A follower who can die, and a retreat route under fire |
| **Encircle** | Multiple simultaneous hold points, straining a four-unit squad |
| **Decapitation** | A commander worth reaching. Much later. |
| **Infiltration** | Detection and stealth. Last. |

---

## Seven: Settings

A setting ships only when it changes tactics.

| Setting | Tactical identity |
|---|---|
| **Village** *(first)* | Open ground, low buildings, few chokepoints. Teaches the basics. Buildings from the Medieval Village kit. |
| **Garrisoned fort** | Compact, walled, two or three entrances. Chokepoint play. |
| **Port town** | Water and bridges everywhere. Movement constrained. |
| **City** | Dense, narrow streets, heavy occlusion. Ambush country. |
| **Castle** | Layered: outer wall, courtyard, keep. Sequential penetration. |
| **Old ruins** | Broken cover, uneven height, open flanks. |
| **Hobbit village** | Small scale, hills and burrows, constant line-of-sight breaks. |
| **Palace** | Wide courtyards against narrow interiors. |

Tall settings like the city and castle need buildings that fade out between the camera and the player, the way canopies do in v5. With free orbit and zoom, occlusion is now managed by fading and camera choice rather than by keeping everything low.

---

## Eight: Deferred systems

Not decided yet, on purpose. Each has a trigger.

| System | Current thinking | Decide when |
|---|---|---|
| **Named squad members** | Names and one trait each. Permanent loss within a run. | The squad slice is built |
| **Squad replacement rate** | One new member per round, not an instant refill | Mode one has a round structure |
| **Teammate respawn** | Not yet; strays fill the squad instead | Later |
| **Weapons** | A small set, each a distinct verb | Combat feel is settled |
| **Upgrades** | One or two tiers. A special weapon changes how a run plays | Weapons exist |
| **XP or currency** | Undecided between the two. Possibly neither. | There is a run structure |
| **Loot** | Minimal. Rewards are situations, not stat lines. | After modes one and two |
| **Procedural generation** | Hand-authored chunks assembled by rule; the map builder authors the chunks | Three hand-made maps play well |
| **Boss pool** | Three drawn from seven, bag-shuffled. Occasional announced mid-map spawn. | Mode one is complete |
| **Garrison composition** | Typed squads holding specific areas, by rule | Three defender types exist |
| **Pity timer** | Used by the spawn director's overrun roll; later for item spawns and random events | Those systems exist |
| **Sound** | &mdash; | Art is done |
| **Controller** | Full camera swivel arrives with it | Desktop play is settled |
| **First-person view** | Same camera at zero distance with a wider field of view | Third-person combat is settled |
| **Mobile and offline** | Offline install via a service worker on GitHub Pages | The base game is complete |

---

## Nine: The scope line

### In the base game

- Movement and combat that feel good on their own
- Heightfield terrain with real slopes and cliffs, and trees that shape fights
- A squad of three plus the player, with simple stances
- Three defender types and one boss
- A spawn director that paces pressure, with a chance of being overrun
- **Mode one: Assault**, single objective, 10&ndash;15 minutes
- One setting, the village, with a handful of hand-made maps
- Scaling difficulty

### Not in the base game

Modes two and three, objective sequences, multi-district maps, every later mode, every setting beyond the village, named squad members, loot, XP or currency, weapon upgrades beyond a starting set, procedural generation, the full formation and response matrix, sound, controller, first person, mobile and offline.

The base game ships when one objective on one setting is worth playing five times.

---

## Appendix: Open decisions

| Question | Status |
|---|---|
| Three modes: Assault, Seize and Hold, Hold the Line | **Confirmed** |
| Run length for the first build | **Confirmed: 10&ndash;15 minutes** |
| Morale as a win condition | **Decided: never the final objective** |
| A real name for the game | **Decided: WarLord**, 2 December 2026 |
| Weapon set, and what a special weapon does | Deferred until combat feel is settled |
