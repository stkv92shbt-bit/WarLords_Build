# WarLord — Code Map
*Arena v5 (`warlord/index.html`, 1221 lines). Generated 2 December 2026 by a Haiku subagent. Line numbers go stale after any edit — regenerate after each build.*

## Contents
1. [Constants and tuning](#1-constants-and-tuning)
2. [Terrain](#2-terrain)
3. [Map format v5](#3-map-format-v5)
4. [Assets](#4-assets)
5. [Actors and movement](#5-actors-and-movement)
6. [Combat](#6-combat)
7. [Input layer](#7-input-layer)
8. [Camera rig](#8-camera-rig)
9. [Canopy fading](#9-canopy-fading)
10. [Enemy](#10-enemy)
11. [UI](#11-ui)
12. [Frame loop order](#12-frame-loop-order)
13. [Single-actor assumptions](#13-single-actor-assumptions)
14. [Known bugs](#14-known-bugs)

---

## 1. Constants and tuning

| Name | Line | Value |
|---|---|---|
| CHAR_H | 140 | 1.81 |
| ACTOR_R | 140 | 0.35 |
| TUNE.jog | 142 | 4.5 |
| TUNE.sprintMult | 142 | 1.55 |
| TUNE.guardMoveMult | 142 | 0.45 |
| TUNE.accelGround | 143 | 14 |
| TUNE.accelAir | 143 | 4 |
| TUNE.grip | 143 | 9 |
| TUNE.sprintDrain | 144 | 0.22 |
| TUNE.guardDrain | 144 | 0.42 |
| TUNE.staminaRefill | 144 | 0.3 |
| TUNE.windedUntil | 144 | 0.2 |
| TUNE.gravity | 145 | 19 |
| TUNE.jumpApex | 145 | 0.9 (m above take-off) |
| TUNE.maxSlopeDeg | 146 | 40 |
| CAM.fov | 149 | 32 |
| CAM.pitchDefault | 149 | 39 |
| CAM.pitchMin | 149 | 25 |
| CAM.pitchMax | 149 | 75 |
| CAM.dist | 150 | 12 |
| CAM.distMin | 150 | 4 |
| CAM.distMax | 150 | 30 |
| CAM.followTime | 150 | 0.22 |
| CAM.orbitSpeed | 150 | 110 (deg/s) |
| CAM.pixel | 151 | true |
| CAM.pixelSize | 151 | 3 |
| WORLD.fadeMin | 153 | 0.15 |
| WORLD.fadeMargin | 153 | 0.6 |
| WORLD.fadeTime | 153 | 0.25 |
| WORLD.showColliders | 153 | false |
| WORLD.cover | 153 | true |
| SPAWN.min | 154 | 10 |
| SPAWN.max | 154 | 16 |
| RAMPS | 205 | [20, 30, 40, 50, 60] (degrees) |
| P (start values) | 530–531 | stamina 1, hp 100, maxHp 100 |
| E.hp / E.maxHp | 533 | 120 / 120 |
| E.speed, range, arcDeg, dmg, kb, reach | 534 | 3.3, 2.4, 110, 12, 9, 1.1 |
| FLEE_REGEN | 863 | 2.0 (hp/s, after 2 s unhit) |
| FLEE_RETURN | 863 | 0.40 (fraction of maxHp to rejoin) |

### ACT: player attacks (line 650–655)
`t` is the runtime cooldown timer, set to 0 at start. `windup` is the delay before `resolve`.

| Attack | Line | cd | windup | root | lunge | dmg | range | arc | kb | reach | radial | speed | life |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| light | 651 | 0.272 | 0.05 | 0.10 | 3.1 | 7 | 1.85 | 105 | 1.7 | 1.1 | – | – | – |
| heavy | 652 | 0.95 | 0.28 | 0.40 | 5.6 | 22 | 2.45 | 155 | 13 | 1.1 | – | – | – |
| slam | 653 | 5.00 | 0.22 | 0.45 | 0 | 16 | – | – | 15 | 1.2 | 4.4 | – | – |
| bolt | 654 | 1.20 | 0.08 | 0.14 | 0 | 11 | – | – | 5.5 | – | – | 18 | 1.6 |

---

## 2. Terrain

| Item | Line | Notes |
|---|---|---|
| TERRAIN | 178 | `W, D, cell, x0, z0, h` (Float32Array), `playHalf: 40` (unused) |
| cellOf(x, z) | 179–184 | Cell index `i, j` and in-cell `u, v` (clamped to the grid) |
| H(i, j) | 185 | Height sample at grid vertex |
| ground(x, z) | 186–193 | Returns `{ h, gx, gz, slope }` |
| heightAt | 194 | `ground(x, z).h` |
| inMap | 195–196 | Inside the grid, 1 m inset |
| maxSlope | 197 | `TUNE.maxSlopeDeg` in radians |
| walkableAt | 198 | `inMap` and slope at or below the limit |
| buildTerrain | 300–316 | Mesh with two triangles per cell, vertex colours |
| colourTerrain | 319–334 | Grass / dirt / rock by slope; darker under canopies |
| noise2 | 299 | Hash noise for colour variation |
| shadeAt | 335 | Placeholder, replaced in `loadMap` (line 494) |

`ground()` splits each 1 m cell along the v00–v11 diagonal. If `v >= u` it uses the triangle (v00, v01, v11). Otherwise it uses (v00, v10, v11). `buildTerrain` (line 307) draws the same two triangles, so feet match the visible ground.

---

## 3. Map format v5

Fields (comment, lines 201–204): `version` (5), `units` ('m'), `name`, `cell`, `width`, `depth`, `x0`, `z0`, `heights` (row-major, cm precision), `trees` `[model, x, z, yaw, scale]`, `props` (same shape), `cover` (same shape), `labels` `[text, x, y, z]`, `start` `[x, z]`.

**parseMap** (276–282) checks only: `version === 5`, `units === 'm'`, and `heights.length === width * depth`. The other fields are not checked.

### testMap() layout (206–274)
| Part | Lines | Contents |
|---|---|---|
| Setup | 207–212 | Seeded RNG (seed 11), 7 mounds, 4 hollows, 3 banks |
| Height loop | 214–236 | Per-cell height, rounded to 0.01 m at line 235 |
| East terrain | 217–225 | Gentle mounds and hollows for x in (3, 39), z in (−29, 39); steep banks |
| North platform | 226–227 | 3 m high where z ≤ −33 and \|x\| ≤ 34 (south face is the cliff) |
| Ramps | 228–231 | Five ramps at x = −24 + 12k, slopes from RAMPS |
| Rim | 232–234 | Rock rising outside \|x\|, \|z\| > 40, capped at 8 m |
| Trees | 237–248 | 6 × 11 grid on 6 m spacing; pines on edges; skip zone 241; landmark TwistedTree_1 at (33, 32), line 248 |
| Cover | 249–256 | 320 ground-cover entries, x 5–39, z −27 to 38 (east grove only) |
| Props | 257–269 | Boulders at cliff foot (259–262), rim rocks (263–268), logs and stumps (269) |
| Labels | 270–271 | Slope labels at ramps, "3 m cliff", "tree grid" |
| Return | 272–273 | `start: [-20, 12]` |

---

## 4. Assets

| Function | Lines | Role |
|---|---|---|
| gltfLoader, MODELS, MANIFEST | 364–366 | Loader, cache keyed by name, manifest |
| loadModel(name, url, meta, onDone) | 367–383 | Bakes world matrix into geometry; metalness 0, roughness 1 (376); grass vertex colours off and DoubleSide (378); `leaf` flag from `/Leaves\|Leaf/` on material name (379) |
| loadAssets(map) | 384–393 | Reads `assets/nature/manifest.json` (385); trees and cover from `assets/nature/<name>.gltf` (390); props from `assets/props/<name>.glb` (391) |
| placeInstanced(list, fade) | 400–445 | One InstancedMesh per part per model; returns records (loadMap pushes tree records to `TREES`, line 493) |
| footBase | 399 | Lowest of five ground samples under the footprint |
| propColliders(list) | 446–451 | Colliders for names matching `Rock\|Stump`; logs skipped (448) |
| buildColliderViz | 452–459 | Magenta wireframe cylinders; visible when `WORLD.showColliders` |
| makeLabel | 460–466 | Canvas sprite placed at ground + 1.6 m + y |
| treeShadows | 467–479 | Soft radial-gradient discs; radius `min(r, 6) * 0.75` (477) |

### Trunk colliders
Computed in placeInstanced, lines 414–417. Only for `kind === 'tree'` with a `trunk` entry in the manifest (DeadTree_2 has none). The trunk offset (`trunk.x`, `trunk.z`) is scaled by `s` and rotated by `yaw`. Radius is `trunk.r * s * 0.8`. Top is `base + height * s`.

### Canopy dither (patchFade, 338–361)
- Applied only when `fade` is true (line 422), which is the tree pass at line 493. Cover (497) and props (500) are not patched.
- Every material of every tree model is patched, including trunks.
- `aFade` (per instance, 1 = opaque) is written by `updateFades` (line 812).
- `aCutY` (line 428): leaf parts get −1e4, so the whole canopy dithers. Other parts get `base + 2 m × s`, so trunks are solid below 2 m. Above that they also fade.
- Fragment shader discards by 4×4 Bayer threshold (352–356).

---

## 5. Actors and movement

| Item | Line | Notes |
|---|---|---|
| makeActor | 512–527 | Capsule body, nose cone, optional X-ray ghost, shadow disc |
| playerArt / enemyArt | 528 | Player has silhouette (true) |
| P | 529–531 | `pos, vel, vy, air, facing, rooted, guarding, wasGuarding, guardLock, sprinting, sprintBan, stamina, exhausted, hp, maxHp, flash, dead` |
| E | 532–535 | `pos, vel, vy, air, facing, hp, maxHp, flash, dead, state, t, atkCd, strafe, hitUsed, speed, range, arcDeg, dmg, kb, reach, fleeRolled, fleeT, fleeTo, lastHit` |
| blockedAt(a, nx, nz) | 538–546 | Slope rules below |
| collideProps(a) | 547–556 | Pushes actor out of colliders; zeroes inward velocity |
| tryMove(a, dx, dz) | 557–563 | Full move, then x-only or z-only slide, then stop; calls collideProps |
| physics(a, dt) | 564–584 | Gravity, snap, slide; returns ground sample |

### Slope rules
- **Airborne** (541): blocked only by ground higher than `pos.y + 0.05`. Ledges below do not block.
- **On foot, level or downhill** (543): always allowed when rise is at most 0.02.
- **On foot, uphill** (545): blocked if the target slope exceeds `maxSlopeDeg`. Downhill onto steep ground is not blocked.
- **Snap** (575): `snap = 0.08 + speed · dt · tan(maxSlope) · 1.3`. If the actor is steep, or more than `snap` above ground, it goes airborne (576). Otherwise it is pinned to ground (577).
- **Slide** (579–582): on steep ground, velocity accelerates down the gradient by `gravity · sin(slope)`.

---

## 6. Combat

| Item | Line | Notes |
|---|---|---|
| angleTo, wrapPi, flatDist | 587–589 | Helpers |
| inArc(from, facing, to, range, arcDeg, reach) | 590–595 | Vertical test first (591, miss if \|dy\| > reach); then range (593); then half-arc `arcDeg / 2` (594) |
| ARC_FWD | 596 | −π/2, forward direction for arc drawing |
| fxPool | 597 | Live effect list (arcs, pulses, telegraph) |
| arcFx | 598–605 | Ring sector mesh, life and max life |
| pulseFx | 606–611 | Expanding ring, grows with `maxR` in the frame loop (1167) |
| bolts | 612 | Live bolt list |
| fireBolt | 613–617 | Capsule from P.pos + 1.1 m, direction from `P.facing` |
| removeBolt | 618 | Disposes and splices |
| guardDome | 619–620 | Guard sphere, shown while guarding |
| godMode, freezeAI | 623 | Debug flags |
| hurtEnemy(dmg, fromPos, kb) | 625–635 | Fleeing takes ×1.3 (628); below 10% HP, 15% chance to flee, rolled once (633); otherwise stagger (634); death at 631 |
| hurtPlayer(dmg, fromPos, kb) | 636–647 | Guard: ×0.3 damage, ×0.25 knockback, stamina −0.22 (639); roots 0.2 s (645) |
| ACT | 650–655 | See section 1 |
| pending | 656 | Queue of `{ at, fn }` delayed callbacks |
| resolve(name) | 657–667 | Bolt fires (659); slam radial check (660–664); arc check (665–666) |
| trigger(name) | 668–675 | Gates (670); sets cooldown and root; queues lunge (673) and resolve (674) |

---

## 7. Input layer

| Item | Line | Notes |
|---|---|---|
| ACTIONS | 681–687 | 16 actions with labels |
| DEFAULT_BINDS | 688–689 | W A S D move, Space jump, Shift sprint, Tab lock, J light, K heavy, I slam, O bolt, L guard, Q/E orbit, H hide, Esc pause |
| binds | 690–691 | Loaded from localStorage key `hexarena.binds` |
| saveBinds | 692 | Writes binds |
| normCode | 693 | Right-hand modifiers map to left |
| keyLabel | 694–698 | Display names |
| down, isDown | 699–700 | Set of held codes |
| mouse | 701 | `dx, dy, wheel, orbiting` |
| INPUT.move() | 704 | Axes `x` (right) and `y` (forward), each −1..1 |
| INPUT.camera(dt) | 706–711 | Yaw from Q/E (707) and `−mouse.dx × 0.25`; pitch `mouse.dy × 0.2` (708); zoom `wheel × 0.01` (709); clears mouse deltas |
| listening, hudVisible, lockOn, paused, stepOnce, timeScale | 713 | Global state flags |

### Keydown order (715–734)
1. If `listening`, capture the key, swap if in use, save, and return (717–721). Escape cancels.
2. Return if the target is a TEXTAREA (722).
3. Prevent default for Tab and bound keys (723).
4. Pause toggle on `binds.pause`, `KeyP` if unbound, or Escape while paused (724).
5. Return if paused or auto-repeat (725).
6. Add to `down` (726).
7. Then HUD toggle (727), lock toggle (728), light (729), heavy (730), slam (731), bolt (732), jump (733).

Other listeners: keyup (735), blur clears `down` (736), contextmenu blocked (737), RMB orbit pointerdown/up/move (738–740), wheel (741).

---

## 8. Camera rig

| Item | Line | Notes |
|---|---|---|
| RIG | 747–748 | `mode, yaw, pitch, dist, lockDist, follow, vel` |
| smoothDamp | 749–754 | Critically damped spring, time = `CAM.followTime` |
| placeCamera(dist, out) | 755–761 | Spherical offset from `follow`; floor clamp at ground + 0.6 m (758–759); `lookAt` |
| probeCam | 762 | Separate camera for lock fit tests |
| lockFitDistance() | 764–773 | Steps from `RIG.dist` outward in 0.5 m; first distance where the target is inside the middle 80% of the frame (770) |
| updateCamera(dt) | 774–790 | See below |
| setZoom(d) | 791–794 | Clamps to distMin/distMax; updates slider and label |
| sZoom oninput | 795 | Slider to setZoom |

### updateCamera detail
- Pitch clamp (777); wheel zoom (778).
- Follow aim: `P.pos` plus 0.65 × CHAR_H (779).
- Yaw assist (784–785): if the enemy is more than 60° off the view axis, yaw turns toward it at up to 3 rad/s (`3 * dt`).
- Lock widening (786): `want = max(RIG.dist, lockFitDistance())`.
- Ease (788): `lockDist` moves toward `want` at `dt * 4`.

---

## 9. Canopy fading

| Item | Line | Notes |
|---|---|---|
| segPointDist(a, b, p) | 798–801 | Closest point on segment a→b to p; returns `{ d, t }` |
| updateFades(dt) | 802–815 | Per tree |

### Segment test (806–812)
The segment runs from the camera (`eye`) to P's head (`P.pos` + 0.7 × CHAR_H). For each tree with a radius, the closest point to the tree centre `(cx, cy, cz)` is found with parameter `t`. A tree fades when `t < 0.98` and the distance `d < r + WORLD.fadeMargin` (809). Target is `WORLD.fadeMin` or 1. `fade` steps toward target by `dt / WORLD.fadeTime` (804, 811). Writes each slot's `aFade` (812).

---

## 10. Enemy

| Item | Line | Notes |
|---|---|---|
| treeClear(x, z) | 820 | No collider within r + ACTOR_R + 0.2 |
| inView(x, y, z) | 821 | Projected into the camera |
| spawnEnemy() | 822–836 | Interim rule below; resets E fields |
| nearestWalkable(x, z, minD) | 837–843 | Ring search out to 30 m |
| telegraph | 846 | Single arc decal for windup |
| startTelegraph | 847 | Calls `arcFx` with life 999 |
| clearTelegraph | 848–852 | Removes from fxPool and scene |
| startFlee() | 853–862 | Picks the walkable spot farthest from P (60 tries) |
| FLEE_REGEN, FLEE_RETURN | 863 | See section 1 |
| enemyAI(dt) | 864–936 | State machine, then physics |

### spawnEnemy interim rule (822–831)
48 random candidates at SPAWN.min to SPAWN.max from P, on walkable ground, clear of trunks (827), within 2.5 m of P's height (828). Out-of-view candidates are preferred (831). Falls back to `nearestWalkable(…, 3)`, then to P's own position.

### enemyAI states
| State | Line | Exits to |
|---|---|---|
| (dead, E.dead > 0) | 865–870 | Respawn via spawnEnemy when the timer ends (868) |
| (frozen, freezeAI) | 871 | None; physics only |
| approach | 879–884 | circle (883); windup (882, when atkCd ≤ 0 and in reach); stays approach while far (881) |
| circle | 885–892 | approach (890, beyond 4.5 m); commit (891, timer and atkCd ≤ 0) |
| commit | 893–897 | windup (895, in reach); circle (896, timer) |
| windup | 898–910 | strike (905–909, when telegraph timer ends) |
| strike | 911–914 | recover (913); hit check at 912 |
| recover | 915–918 | circle (917) |
| stagger | 919–922 | approach (921). Entered from hurtEnemy (634) |
| flee | 923–929 | regroup (928, at target or after 7 s) |
| regroup | 930–933 | approach (932, once hp ≥ FLEE_RETURN) |

Note: hurtEnemy sets `E.state = 'dead'` at line 631, but enemyAI branches on `E.dead`, not on that state string.

---

## 11. UI

| Item | Line | Notes |
|---|---|---|
| layout() | 940–946 | Buffer = viewport ÷ pixelSize (941–942); `px` class toggles pixelated rendering (944) |
| renderControls() | 950–957 | Controls panel, from current binds |
| TABS | 960 | Camera, Movement, Combat, Enemies, World, Time, Controls |
| setPaused(v) | 962–966 | Toggles overlay; clears `down` on pause |
| slider(label, obj, key, min, max, step, unit, onChange) | 967–975 | Returns HTML; binds oninput after a tick |
| toggle(label, get, set) | 976–980 | Button with aria-pressed |
| button(label, fn) | 981–985 | Button with onclick after a tick |
| renderTabs() | 986–989 | Tab buttons |
| renderTab() | 990–1073 | Tab bodies below |
| bindRow | 1074 | One rebinding row |
| tryLoad(text) | 1075–1078 | Parses map JSON, reports errors in `#mapMsg` |
| copyMap() | 1079–1083 | Copies `MAP` as JSON, or fills the paste box |
| jumpTo(where) | 1085–1090 | Teleports P to a named spot (spots at 1086) |
| resetFight() | 1091–1102 | Resets P, cooldowns, bolts, camera, and calls spawnEnemy |

### renderTab contents
| Tab | Lines | Holds |
|---|---|---|
| Camera | 993–1007 | Default pitch, pitch floor, pitch ceiling, field of view, zoom min and max, follow lag, orbit speed, pixel filter toggle, pixel size |
| Movement | 1008–1020 | Jog speed, sprint multiplier, ground acceleration, air control, grip, max walkable slope, jump height, sprint drain, stamina refill |
| Combat | 1021–1033 | Invincible toggle; light and heavy damage and range; slam radius; bolt speed; vertical reach |
| Enemies | 1034–1044 | Freeze toggle, Force rout, Respawn; enemy speed, reach, damage; spawn min and max |
| World | 1045–1062 | Jump-to buttons; tree fade opacity, margin, time; trunk colliders and ground cover toggles; Test arena, Copy map JSON; file input; paste box and Load |
| Time | 1063–1065 | 1×, 0.5×, 0.25× buttons; Step 1 frame; Reset fight |
| Controls | 1066–1068 | Rebinding in two columns; Restore defaults |

---

## 12. Frame loop order

`frame(now)` runs from line 1113. Steps in order:
1. Clamp raw dt to 0.05 s and update FPS counters (1114–1115).
2. If paused and not stepping, render and return (1116).
3. Set `dt` from timeScale, or 1/60 for a single step (1117–1118).
4. Decay ACT cooldowns, root, guardLock, sprintBan, flashes (1120–1124).
5. Run due `pending` callbacks (1125). Respawn P via resetFight when `P.dead` ends (1126).
6. Read move axes, zero them when rooted or dead, build camera-relative `wish` (1129–1132).
7. Stamina, exhaustion, guard, sprint state and drain (1133–1142).
8. Accelerate or grip P's velocity (1144–1148).
9. `physics(P, dt)` (1149).
10. P facing: toward E when locked, else along velocity (1150–1152).
11. `enemyAI(dt)` (1154).
12. Sync art, flash tints, shadows (1156–1161).
13. Update fxPool and bolts, with bolt hits (1163–1180).
14. `updateCamera` (1182), `updateFades` (1183), render (1184).
15. HUD refresh every 0.1 s (1186–1201).
16. Request next frame (1202).

---

## 13. Single-actor assumptions

These drive the next refactor.

| Where | Line | Assumption |
|---|---|---|
| Globals `P`, `E` | 529, 532 | One player, one enemy |
| `playerArt`, `enemyArt` | 528 | Fixed art pair |
| `lockOn` | 713, 728, 782, 1120, 1151, 1193 | Boolean; always targets E |
| `lockFitDistance` | 764–766 | Frames E only |
| `updateCamera` aim and yaw assist | 779, 784 | Aims at P and E |
| `telegraph` | 846–852, 901–904, 1164 | Single telegraph object |
| `E.fleeTo`, `E.fleeRolled`, `E.fleeT` | 535, 633, 861 | Single flee state |
| `hurtEnemy`, `hurtPlayer` | 625, 636 | Hard-wired E and P pair |
| `ACT.x.t` cooldowns | 650, 1098, 1121, 1200 | Cooldowns on P only |
| `pending` | 656, 1125 | Queue has no actor key |
| `bolts` | 612, 1170–1180 | Bolts test only against E (1176) |
| `collideProps`, `tryMove` | 547, 557 | Called with one actor at a time |
| `guardDome`, guard state | 619–620, 1135–1142 | P only |
| `spawnEnemy` | 822 | Writes E only |
| `resetFight` | 1091 | Resets P and E together |
| `strafeBag` | 167, 917 | Shared bag for E's strafe |
| HUD element IDs | 90–105, 1189–1200 | One readout per field |
| `window.__arena` | 1208–1211 | Exposes P and E |

---

## 14. Known bugs

Found by reading the code. None were run in a browser.

1. **Mouse drag stays in memory while paused.** `pointermove` adds to `mouse.dx` and `mouse.dy` (740) while `mouse.orbiting` is set. `INPUT.camera` reads and clears them (707–708), but only `updateCamera` calls it (1182). The paused early return at 1116 skips that. If RMB is still held when Esc pauses, pointer capture (738) keeps move events on the canvas. The accumulated drag then applies in one jump on resume.
2. **Test arena button has no error handler.** Line 1057 calls `loadMap(testMap()).then(...)` with no `.catch`. Failures, such as a model fetch failing in `loadAssets` (390), become unhandled rejections and `#mapMsg` is not updated. `tryLoad` (1076) does have a catch.
3. **"Ramps" jump spot is off the ramps.** The spot is `[0, -16]` (1086). The ramp zone starts at z = −33 and the x = 0 ramp (40°) ends near z = −28.4 (ramp zone, line 230). The spot sits about 12 m south of that, on flat ground.

