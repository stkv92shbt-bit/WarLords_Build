# WarLord — v5 Plan

*Agreed 2 December 2026. The move from hex tiles and pixel sprites to a metric heightfield, 3D characters and a perspective camera. Supersedes the hex and sprite sections of the Design Overview until that doc is rewritten after v5 lands.*

---

## Contents

- [One: Decisions locked](#one-decisions-locked)
- [Two: The v5 test map](#two-the-v5-test-map)
- [Three: Camera, zoom and lock-on](#three-camera-zoom-and-lock-on)
- [Four: Trees, reconciled with the nature kit](#four-trees-reconciled-with-the-nature-kit)
- [Five: Characters and animation](#five-characters-and-animation)
- [Six: Spawn director](#six-spawn-director)
- [Seven: The open feel questions, reassessed](#seven-the-open-feel-questions-reassessed)
- [Eight: Build order and what is likely to change](#eight-build-order-and-what-is-likely-to-change)
- [Nine: Dev menu layout](#nine-dev-menu-layout)
- [Appendix A: References](#appendix-a-references)
- [Appendix B: Source grades](#appendix-b-source-grades)

---

## One: Decisions locked

| Area | Decision |
|---|---|
| Units | Metres. Character 1.81 m tall. |
| Speeds | Game pace matched to the animation clips: jog about 4.5 m/s, sprint about 7 m/s. Final values set when the locomotion clips arrive. |
| Terrain | Heightfield, one sample per metre. Maximum walkable slope is a dev slider, default 40&deg;. Steeper than that is a cliff. |
| Camera | Perspective, about 32&deg; field of view in third person. Default pitch 39&deg;, never below 25&deg;. Lazy follow, free orbit. Full swivel arrives with controller input. |
| Lock-on | Camera stays centred on the player and widens only as far as needed to keep the target in frame, capped at the zoom maximum. |
| Zoom | On-screen slider, live. Range and any lock decided after play. |
| Pixel filter | Toggle plus a strength slider. |
| Trees | Quaternius Stylized Nature MegaKit. Trunks solid, all foliage walk-through. Canopies between camera and player dither out. |
| Characters | Quaternius Universal Base Characters, animated by the Universal Animation Library. |
| Spawning | Rules driven by a pacing director, not painted spawn points. |
| Enemy health bar | Removed. Player UI to be redone later. |
| Old test maps | Scrapped. |
| Hex painter | Archived. A separate map builder comes later and exports into the game. |
| Hosting | GitHub Pages from a public repo; Claude runs the push for every release. Published pages for quick test builds until the repo is connected. |

---

## Two: The v5 test map

An 80 &times; 80 m arena of flat grass, bounded by a low rock rim.

- **West half: open ground.** Flat grass, no trees. The control area for combat feel.
- **East half: tree grid.** Trees on a 6 m grid with a small random offset, mixed from the walk-under models in section four. Between them, random patches of terrain variation: gentle mounds up to 1.5 m, hollows down to 1 m, and a few short steep banks.
- **North edge: slope test strip.** Ramps at 20&deg;, 30&deg;, 40&deg;, 50&deg; and 60&deg;, each labelled, plus one 3 m cliff with a flat top. This is where the walkable-slope slider gets tested, and where ledge knockback gets re-tested.
- **Next map:** built from the image you send. Each pixel becomes one height sample, one metre apart.

---

## Three: Camera, zoom and lock-on

- **Follow.** The camera target eases toward the player with a critically damped spring, so it lags slightly and settles without overshoot.
- **Orbit.** Q and E rotate continuously while held. Right mouse drag also rotates. The 60&deg; snaps are gone.
- **Pitch.** Default 39&deg;. Clamped to 25&deg;&ndash;75&deg;. A dev slider sets it; play can tilt it within the clamp.
- **Zoom slider.** Camera distance from the player, about 4&ndash;30 m, default 12 m. Always centred on the player.
- **Lock-on and zoom.** While locked, the camera works out the shortest distance that keeps both fighters inside the middle 80% of the frame. It uses the larger of that and your slider setting, capped at the slider's maximum. On release it eases back to your setting over half a second.
- **First person later.** Same camera, distance zero and a wider field of view. Nothing in v5 should assume the camera is outside the player.

---

## Four: Trees, reconciled with the nature kit

Measured from the files. Heights are in metres, matching the character's 1.81 m.

| Use | Models | Why |
|---|---|---|
| Walk-under groves | CommonTree 1, 2, 3, 5; Pine 1, 3, 4 | Lowest leaves sit at 2.16&ndash;2.89 m, clear of the player's head |
| Tall canopy | CommonTree 4 | Leaves start at 5.8 m; good for open fighting under cover |
| Grove edges only | Pine 2, Pine 5 | Branches start at 1.1 and 1.45 m. Walk-through, but they hide the player more |
| Landmarks | TwistedTree 1&ndash;5 | 14&ndash;18 m tall with canopies up to 11 m across. One or two per map |
| Variety | DeadTree 1&ndash;5 | 9&ndash;16 m, bark only, no leaves to fade |
| Ground cover | Bushes, grass, ferns, flowers, clover, mushrooms | No collision, no slow |
| Props, from the second pack | Rock and Rock Moss 1&ndash;7, WoodLog and WoodLog Moss, TreeStump and TreeStump Moss | The free MegaKit has no boulders, logs or stumps. Faceted rocks sit naturally beside painted trees. Rocks dress cliffs on the heightfield |

- **Collision.** Trunks only, as a vertical cylinder per tree. Radius measured from each model's bark near the ground, not its overall size, which includes branches.
- **Leaves** are alpha-cut cards, not solid blobs. That is the kit's look: stylised rather than flat-shaded low poly.
- **Fading.** Each canopy whose bounding sphere crosses the line from camera to player dithers to about 15% over a quarter second, then back. Trunks stay solid. A player silhouette shows through anything else that blocks the view.
- **Second pack, left out.** Its trees, bushes, grass and flowers are faceted solid blobs and clash with the MegaKit's painted leaves in the same grove. Autumn and snow variants, cactus, palm and lilypad are off-theme for now. Corn and wheat are kept aside for village farm fields in phase seven. Its models are in centimetres, so they load at one hundredth scale.
- **Weight.** 2,000&ndash;7,000 triangles per tree. Sixty trees is roughly 250,000 triangles, comfortable for the MacBook Air.
- **Textures.** Bark textures ship as 4&ndash;6 MB images. They are shrunk to 512 px for the web; normal maps are dropped while the pixel filter is part of the look.

---

## Five: Characters and animation

- **Skeletons match.** The base characters and Animation Library 2 share the same 65 bones, so every clip plays on every character with no retargeting.
- **Gap: no locomotion.** Library 2 has sword combos, block, dash, knockback, slides and a zombie walk, but no idle, walk, run, jump or death. Those are in the first Universal Animation Library, whose free Standard version is a separate download from quaternius.com.
- **Placeholder look.** The free base characters wear plain bodysuits. Clothing and armour come later.
- **Combat clips available now:** Sword Regular A, B and C for the light chain; Sword Heavy Combo; Sword Block for guard; Sword Dash; Hit Knockback; Zombie Walk and Zombie Scratch for a first enemy.
- **Consequence:** attack timings will move to match the clips, so every number in the attack table is provisional until step three.

### Decided 2 December

| Question | Decision | Consequence accepted |
|---|---|---|
| Who moves the character | Hybrid: code drives walking and running; attacks and dashes use the clips' root motion | Some foot slide while running until speeds are matched to clips |
| Feet on uneven ground | Drop the hips to the lower foot now; foot IK later | The upper foot dips slightly on steep slopes until IK lands |
| Hit checks | Arcs, fired at the frame the swing connects | Rarely, a hit lands where the blade visibly missed |
| Locomotion clips | Universal Animation Library 1, free Standard version, 45 animations | Character work starts once it is uploaded |

---

## Six: Spawn director

### What Left 4 Dead did

Valve's Director tracked a stress value per survivor, called intensity. It rose with damage taken and with infected dying nearby, and decayed only while nothing was attacking that survivor (Booth, 2009). It cycled through four states:

| State | Left 4 Dead rule |
|---|---|
| Build Up | Full population until intensity passes a peak threshold |
| Sustain Peak | Full population for another 3&ndash;5 s |
| Peak Fade | Minimal population until intensity drops, and only after a natural break in combat |
| Relax | Minimal population for 30&ndash;45 s, then back to Build Up |

Mobs arrived every 90&ndash;180 s on Normal, and 75% of them came from behind the team. Every spawn used areas no survivor could see (Booth, 2009). The design goal was pacing, not difficulty: the algorithm changes how often the pressure comes, not how hard it hits.

### Our version

Intensity runs from 0 to 100 for the player.

- **Rises:** by the share of maximum health lost in each hit, and by up to 8 when an enemy dies within 10 m, less the further away it died.
- **Decays:** 6 a second, only once no enemy has been within 4 m or mid-attack for a full second.
- **Peak threshold:** 70.

| State | Our rule | Starting values |
|---|---|---|
| Build Up | Spawn tokens accrue; an enemy spawns when a token is free and the alive count is under the cap | One token per 6 s; cap three, rising by one a minute to six |
| Sustain Peak | Keep spawning after the peak | 3&ndash;5 s |
| Peak Fade | No spawns until intensity falls below 35 and combat has paused for 2 s | &mdash; |
| Relax | No spawns | 20&ndash;35 s, shorter than Left 4 Dead's because the arena has no route to travel |

**Mobs.** During Build Up, a group of three to five arrives together every 60&ndash;120 s, from one direction, 75% of the time from behind the camera.

**Overrun.** Each mob rolls for an overrun.

- Base chance 10%, rising by five points after every mob that did not overrun, and resetting when one does. This is the pity timer from the Checklist's filed-for-later list.
- An overrun mob is double size, comes from two directions, and ignores the alive cap.
- The Director keeps spawning through it until intensity reaches 100 or 20 s pass, then drops straight to Peak Fade.

**Placement rules**, in order:

1. Walkable ground, clear of trunks.
2. 15&ndash;30 m from the player; never closer than 10 m.
3. Not visible: outside the camera's view, or with a trunk or canopy blocking the line of sight.
4. Prefer behind the camera; allow ahead when nothing behind qualifies.
5. Not on the player's trail: nowhere within 4 m of where the player stood in the last 10 s.

**Dependency.** The Director needs several enemies alive at once. The arena still assumes one enemy everywhere: telegraph, damage, lock-on and HUD. That refactor, step 3.5 below, has to come first.

---

## Seven: The open feel questions, reassessed

| Question | Status | Why |
|---|---|---|
| 360&deg; movement with momentum, or four directions? | **Closed: 360&deg;** | It was only ever in doubt because of the sprite art cost. 3D characters make it free. |
| Camera rotation, or lock-on only? | **Closed: both** | Free orbit chosen, lock-on kept. |
| Does ledge knockback feel good? | **Open, re-test** | Ledges are now cliffs on the heightfield. Test on the slope strip's 3 m cliff. |
| Does telegraph-and-punish hold with one enemy type? | **Reframed** | The real test is three to five enemies at once. Needs step 3.5. |
| Is ~4.5 s of sprint right? | **Reset** | At 7 m/s that is about 30 m. Re-judge against the 80 m arena after the metric re-tune. |
| What is the steepest walkable slope? | **New** | Slider, default 40&deg;. |
| What zoom range, or one fixed distance? | **New** | Slider, live. |
| How dense can a grove be and still be fightable? | **New** | Test in the east half. |
| How strong should the pixel filter be, if on at all? | **New** | Toggle and slider. |

---

## Eight: Build order and what is likely to change

Rated by how costly a later change would be. **Critical** items are foundations: get them right before building on them. **Volatile** items will change and must stay cheap to replace.

| Step | Contains | Critical, build properly | Volatile, keep loose |
|---|---|---|---|
| 1. Terrain and camera | Heightfield in metres, slope limit, cliffs, ground physics, perspective camera, zoom, orbit, pixel filter, nested dev menu, test map | Map data format with a `version` field that is actually read; camera with modes so first person slots in; an input layer with analog axes so a controller slots in | Slope limit value, zoom range, test map layout |
| 2. Groves and fading | Tree loading, grid placement, trunk collision, canopy dithering, ground cover | Asset loader and how models are cached and copied | Which models, grove density, fade strength |
| 3. Characters | Base character, animation state machine, attacks driven by clip timing | Animation state machine; actor and character separation | Every attack number; the placeholder character |
| 3.5. Many actors | Actor lists, one telegraph per enemy, damage routed by target, lock-on target selection | All of it: everything after depends on it | &mdash; |
| 4. Spawn director | Intensity, states, mobs, overrun, placement | State machine and placement checks | Every timer and threshold, all on dev sliders |

**Deliberately not built yet:** player UI, the map builder, village buildings from the Medieval Village kit, the enemy roster beyond one type, sound.

---

## Nine: Dev menu layout

Grouped by what each control affects, as tabs in the pause menu.

| Tab | Contents |
|---|---|
| Camera | Pitch, zoom range, orbit speed, field of view, pixel filter toggle and strength |
| Movement | Walk, jog, sprint speeds; acceleration; stamina rates; maximum walkable slope |
| Combat | Attack values; invincible; telegraph display |
| Enemies | Freeze, force rout, Director state readout, mob timer, overrun chance, pacing durations |
| World | Load map, tree fade radius and strength, show trunk colliders |
| Time | Time scale, single step, reset fight |
| Controls | Key bindings |

---

## Appendix A: References

Booth, M. (2009). *The AI systems of Left 4 Dead* [Conference presentation]. Artificial Intelligence and Interactive Digital Entertainment Conference. Valve. https://cdn.fastly.steamstatic.com/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf

Quaternius. (2025). *Universal Animation Library*. https://quaternius.com/packs/universalanimationlibrary.html

Quaternius. (n.d.). *Universal Base Characters*. https://quaternius.com/packs/universalbasecharacters.html

---

## Appendix B: Source grades

Internal reference only. Not for anything published.

| Source | Claim | Grade | Note |
|---|---|---|---|
| Booth (2009), Valve slides | Intensity rules, four pacing states, 3&ndash;5 s sustain, 30&ndash;45 s relax, 90&ndash;180 s mobs, 75% from behind, spawns out of sight | A2 | Primary source by the Director's creator, hosted by Valve. Slides, so some numbers lack context. |
| quaternius.com, Universal Animation Library page | 120+ animations including locomotion and death; Standard version free | B3 | Creator's own page; does not list which clips are in Standard. |
| The uploaded asset files, measured 2 December | Tree heights, leaf heights, triangle counts, shared 65-bone skeleton, missing locomotion clips | A1 | Read directly from the files. |
