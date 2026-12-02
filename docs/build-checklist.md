# WarLord — Build Checklist

*Living document. Updated as work lands. Last updated 2 December 2026, after arena v6.*

Companion to the v5 Plan (decisions, spawn director, build order), the Design Overview (what is locked) and the Roadmap. This doc holds the running order of work and what state each item is in.

---

## Contents

- [How to read this](#how-to-read-this)
- [Live builds](#live-builds)
- [Step one: terrain and camera](#step-one-terrain-and-camera)
- [Step two: groves and fading](#step-two-groves-and-fading)
- [Step three: characters](#step-three-characters)
- [Step three and a half: many actors](#step-three-and-a-half-many-actors)
- [Step four: spawn director](#step-four-spawn-director)
- [Later](#later)
- [Open feel questions](#open-feel-questions)
- [Known limits](#known-limits)
- [Blocked on a decision or on you](#blocked-on-a-decision-or-on-you)
- [Appendix A: Working efficiently](#appendix-a-working-efficiently)
- [Appendix B: Where the shuffled bag belongs](#appendix-b-where-the-shuffled-bag-belongs)
- [Appendix C: Filed for later](#appendix-c-filed-for-later)
- [Appendix D: Asset stack](#appendix-d-asset-stack)
- [Appendix E: Code tooling](#appendix-e-code-tooling)

---

## How to read this

| Mark | Meaning |
|---|---|
| `[x]` | Built and verified in a browser |
| `[ ]` | Agreed, not yet built |
| `[?]` | Needs a decision before it can be built |
| `[~]` | Deferred on purpose |

Each item carries a **cost** tag — *small* is under an hour, *medium* is a session, *large* is multiple sessions. **Critical** marks a foundation that later work builds on; **volatile** marks something expected to change.

---

## Live builds

| Build | Version | Where |
|---|---|---|
| Arena | v6 | https://stkv92shbt-bit.github.io/WarLords_Build/ |
| Source | `main` | https://github.com/stkv92shbt-bit/WarLords_Build |
| Arena v4.1, hex painter | Archived | `archive/` in the repo |

Every release: run `tests/verify.py`, commit, push. GitHub Pages serves `main` within a minute or two.

---

## Step one: terrain and camera

- [x] **Metres throughout.** Character 1.81 m — *v5*
- [x] **Heightfield terrain**, one sample per metre, sampled on the same triangles the mesh draws — *v5, critical*
- [x] **Maximum walkable slope**, dev slider, default 40&deg;. Steeper ground blocks uphill movement and is coloured as rock, so the colour always matches the rule — *v5*
- [x] **Cliffs**: walking off falls and lands; standing on ground that is too steep slides down it — *v5*
- [x] **Test arena**: 80 &times; 80 m; flat grass west half; 6 m tree grid with mounds, hollows and steep banks in the east; north platform with 20&ndash;60&deg; ramps and a 3 m cliff; rock rim — *v5, volatile*
- [x] **Perspective camera**, 32&deg; field of view, pitch 39&deg; default, never below 25&deg; — *v5, critical*
- [x] **Lazy follow** with a critically damped spring; **free orbit** on Q/E and right-drag — *v5*
- [x] **Zoom slider** on screen, 4&ndash;30 m, plus mouse wheel — *v5, range volatile*
- [x] **Lock-on widens zoom** only as far as needed to keep the target inside the middle 80% of the frame, and turns the camera to keep the target in front; eases back on release — *v5*
- [x] **Pixel filter** toggle and size slider — *v5*
- [x] **Pause menu in tabs**: Camera, Movement, Combat, Enemies, World, Time, Controls — *v5*
- [x] **Input layer**: movement and camera read axes, not keys, so a gamepad plugs in later — *v5, critical*
- [x] **Map format v5** with a version check; older maps are refused with a clear message — *v5, critical*
- [x] **Enemy health bar** and **painted spawns** removed — *v5*
- [ ] **Image-to-map import**: each pixel one height sample. Waiting on your image — *small*
- [~] **Controller input**, full camera swivel — phase eight

---

## Step two: groves and fading

- [x] **Quaternius trees**, instanced: CommonTree 1&ndash;5, Pine 1&ndash;5, one TwistedTree landmark, one DeadTree — *v5*
- [x] **Trunk-only collision** from measured trunk positions; pines' trunks sit up to 1 m off their model centre — *v5*
- [x] **All foliage walk-through**, no slow; walk-under trees keep leaves above 2.09 m at their smallest scale — *v5*
- [x] **Canopy dithering**: canopies crossing the camera-to-player line fade to 15% over a quarter second; trunks stay solid below 2 m. Strength, margin and time on sliders — *v5*
- [x] **Player silhouette** through trunks and anything else in the way — *v5*
- [x] **Ground cover** in the east half: grass, clover, flowers, bushes, plants, ferns; toggle in World tab — *v5*
- [x] **Rocks, logs, stumps** from the second pack; rocks and stumps solid, logs decorative — *v5*
- [x] **Soft canopy shade** under trees; terrain slightly darker beneath canopies — *v5*
- [ ] **Wind sway** on leaves and grass — *small, cosmetic*
- [ ] **Log colliders** as capsules — *small*

---

## Step three: characters

- [x] **Base characters** replace the capsules: hero and enemy, sharing one 65-bone skeleton. Actor (simulation) and character (model, animation, sword) are separate objects — *v6, critical*
- [x] **Locomotion blend**: idle, walk, jog, sprint by speed. Each clip plays at your speed divided by the speed it was animated at (0.97, 5.36, 8.25 m/s, measured), so feet stay planted at any tuning — *v6*
- [x] **Air and landing**: jump loop while airborne; a short crouch after a drop of more than 0.6 m — *v6*
- [x] **Guard** holds the block pose; **hit**, **knockback** and **death** reactions on both sides — *v6*
- [x] **Hybrid root motion**: attack clips play in place and the body moves by each clip's measured root travel, pushed through collision — *v6, critical*
- [x] **Hits at the clip's hit frame**, measured as peak sword-hand speed — *v6*
- [x] **Attack set** — *v6, volatile*

| Input | Clip | Hit at | Lunge |
|---|---|---|---|
| Light, first | Sword Regular A | 0.22 s | 0.82 m |
| Light, second | Sword Regular B | 0.23 s | none |
| Heavy | Sword Attack | 0.35 s | 1.5 m |
| Slam | Sword Regular C | 0.65 s | 1.56 m |
| Bolt | Spell Simple Shoot | 0.15 s | none |
| Enemy swing | Sword Attack, slowed so its hit lands as the telegraph ends | 0.5 s | 1.5 m |

- [x] **Light chain** A, B, A with buffered presses — *v6*
- [x] **Hip drop** on slopes: the body lowers to the downhill foot — *v6*
- [x] **Procedural sword** on the hand: steel for you, dark red-edged for enemies — *v6, volatile*
- [x] **Silhouette** through trees, masked so it never paints over your own body — *v6*
- [x] **Attack speed** and **lunge strength** sliders in the Combat tab — *v6*
- [ ] **Dodge roll** on its own key, using the Roll clip (5 m of root motion) — *small*
- [ ] **Sword Dash** as a gap closer — *small*
- [ ] **Recovery clips** (A Rec, B Rec) when a chain ends, if the snap back to idle feels abrupt — *small*
- [ ] **Foot IK** — *medium, after the clips settle*
- [ ] **Clothing and armour**; the free base characters wear bodysuits — *needs assets*

---

## Step three and a half: many actors

Everything after depends on this. The code map's single-actor list is the work list.

- [ ] Actor lists for both sides — *large, critical*
- [ ] One telegraph per enemy — *medium*
- [ ] Damage routed by target, not hard-coded to the one enemy — *medium*
- [ ] Lock-on target selection and switching — *medium*
- [ ] Actor-to-actor collision — *small*

---

## Step four: spawn director

Full rules in the v5 Plan, section six.

- [ ] Intensity: rises with damage taken and nearby kills, decays only when nothing is engaging — *medium*
- [ ] Four states: Build Up, Sustain Peak, Peak Fade, Relax — *medium, critical*
- [ ] Spawn tokens and a rising alive cap — *small, volatile*
- [ ] Mobs every 60&ndash;120 s, 75% from behind the camera — *small, volatile*
- [ ] Overrun roll with a pity timer — *small, volatile*
- [ ] Placement: 15&ndash;30 m, hidden from view, not on your recent trail — *medium*
- [ ] Director readout and sliders in the Enemies tab — *small*

---

## Later

- [~] Player UI redesign
- [~] Map builder as a separate application, exporting map format v5
- [~] Village buildings from the Medieval Village kit
- [~] Squad, stances, signals, morale (old phase six)
- [~] Modes and objectives (old phase seven)
- [~] First-person camera mode
- [~] Offline install: service worker on GitHub Pages
- [~] Sound

---

## Open feel questions

| Question | Status |
|---|---|
| Steepest walkable slope? | Open. Slider, default 40&deg;. Try the ramps. |
| Zoom range, or one fixed distance? | Open. Slider live. |
| Grove density you can fight in? | Open. Tree grid in the east half. |
| Pixel filter on, and at what size? | Open. Toggle and slider. |
| Does ledge knockback feel good? | Open. Knock the enemy off the 3 m cliff. |
| Sprint length against an 80 m arena? | Open after the metric re-tune. |
| Telegraph-and-punish with three to five enemies? | Waits for step three and a half. |
| 360&deg; movement; camera rotation | Closed: both kept. |

---

## Known limits

- **Still one enemy.** Many actors is step three and a half.
- **Interim spawn rule**: 10&ndash;16 m away, out of view where possible. The director replaces it.
- **The enemy has no pathfinding.** It steers straight and slides along trunks and cliffs.
- **Damage, range and arc numbers** are still the hex build's, converted to metres. Timing and lunges now come from the clips.
- **Placeholder look**: bodysuit base characters and a box-and-cone sword.
- **Logs have no collider.** You walk through them.
- **The 40&deg; ramp is a boundary case** at the default 40&deg; limit; it climbs.
- **Software rendering runs 20&ndash;26 fps** in the test harness with trees. Real hardware should be far higher; worth checking on the MacBook Air.
- **Grass tufts look darker** than the kit's preview, because the kit's shading mask is meant for its own shader.

---

## Blocked on a decision or on you

| Item | Needs | Blocks |
|---|---|---|
| Height map image | Your image | The next test map |

---

## Appendix A: Working efficiently

Each build, test and publish cycle costs roughly the same whether it carries one change or eight. Batch requests.

- **Targeted patches beat rewrites.** v5 was a deliberate rewrite because the world model changed. Most rounds should be patches.
- **Commit before and after every build**, and push. The repo is the rollback.
- **Run `tests/verify.py` after every build.** Add a check for each bug fixed.
- **Screenshots when visual correctness is in doubt.** In v5 they caught black grass, rock colour bleeding onto flat ground, and the camera facing away from the ramps; in v6, the silhouette painting over the hero's own body and a red bush.
- **Haiku for tight-spec work**: code maps, test scaffolds, asset conversion scripts.
- **Asset prep is scripted** in `tools/`: texture shrinking and trunk measurement for the MegaKit; FBX to metre-scale GLB for the second pack.

---

## Appendix B: Where the shuffled bag belongs

| Use | Status |
|---|---|
| Enemy strafe direction | Built |
| Mob direction in the director | Step four |
| Boss pool, three from seven | Later |
| Chunk selection in procedural generation | Later, highest value |

---

## Appendix C: Filed for later

- **Pity timer**: now used by the director's overrun roll. Also for item spawns and random events when those exist.

---

## Appendix D: Asset stack

All CC0 by Quaternius. Total shipped: about 9 MB. Finger and scale tracks are stripped from the clips (1.4 MB).

| Pack | Used | Left out |
|---|---|---|
| Stylized Nature MegaKit (free) | Trees, ground cover; textures shrunk to 512 px, normal maps dropped | Twisted and dead trees beyond one each, pebbles, path rocks |
| Ultimate Nature pack (FBX) | Rocks, mossy rocks, logs, stumps, converted to GLB at metre scale | Its trees, bushes and grass clash with the MegaKit; autumn, snow, cactus, palm, lilypad off-theme; corn and wheat kept for farm fields |
| Universal Base Characters (free) | Hero (male) and enemy (female); base colour shrunk to 512 px, normal and roughness maps dropped | Hairstyles |
| Universal Animation Library 1 (free) | Idle, walk, jog, sprint, jump, death, hits, roll, sword attack, spell cast | Pistol, sitting, swimming, driving, dancing |
| Universal Animation Library 2 (free) | Sword combos, block, dash, knockback | Farming, parkour, zombie and shield clips for now |
| Medieval Village MegaKit (free) | Not yet; 176 modular building pieces | &mdash; |

---

## Appendix E: Code tooling

| Tool | Status | Use it for |
|---|---|---|
| GitHub repo and Pages | Live | History, diffs, rollback, the public build |
| `tests/verify.py` | Thirty checks | Slopes, cliffs, trunks, camera, fading, map version; v6 adds hit timing, lunge distance, chaining, enemy hits landing, jog rate, guard, hip drop, death |
| Haiku subagent | In use | Code map, scaffolds |
| parallax-threejs plugin | Added | Rendering and shader debugging, parameter sweeps |
| code-review-harness | Not added | An independent run-the-code review, in a fresh session, before step three and a half |
