# WarLord — Code Map
*Arena v7 (`warlord/index.html`, 1602 lines). Generated 2 December 2026 by a Haiku subagent. Line numbers go stale after any edit — regenerate after each build.*

v7 replaces the single enemy `E` with the `ENEMIES` list and a spawn director. The single-actor list from v5 is closed: v7 completed it, so it is no longer kept as a section.

## Contents
1. [Constants and tuning](#1-constants-and-tuning)
2. [Terrain](#2-terrain)
3. [Map format v5](#3-map-format-v5)
4. [Assets](#4-assets)
5. [Characters](#5-characters)
6. [Actors and movement](#6-actors-and-movement)
7. [Combat](#7-combat)
8. [Input layer](#8-input-layer)
9. [Camera rig](#9-camera-rig)
10. [Canopy fading](#10-canopy-fading)
11. [Enemies: spawning, pool and targeting](#11-enemies-spawning-pool-and-targeting)
12. [Pacing director](#12-pacing-director)
13. [Enemy AI and attack tokens](#13-enemy-ai-and-attack-tokens)
14. [UI](#14-ui)
15. [Frame loop order](#15-frame-loop-order)
16. [Debug handle `window.__arena`](#16-debug-handle-windowarena)
17. [Known bugs](#17-known-bugs)

---

## 1. Constants and tuning

| Name | Line | Value |
|---|---|---|
| CHAR_H, ACTOR_R | 141 | 1.81 m, 0.35 m |
| TUNE.jog, sprintMult, guardMoveMult | 143 | 4.5, 1.55, 0.45 |
| TUNE.accelGround, accelAir, grip | 144 | 14, 4, 9 |
| TUNE.sprintDrain, guardDrain, staminaRefill, windedUntil | 145 | 0.22, 0.42, 0.3, 0.2 |
| TUNE.gravity, jumpApex | 146 | 19, 0.9 (m above take-off) |
| TUNE.maxSlopeDeg | 147 | 40 |
| TUNE.attackRate, rootMotion | 148 | 1, 1 |
| TUNE.rollCost, rollRate, iFrom, iTo | 149 | 0.25, 1.25, 0.04 s, 0.42 s (invulnerable window) |
| CAM.fov, pitchDefault, pitchMin, pitchMax | 152 | 32, 39, 25, 75 |
| CAM.dist, distMin, distMax, followTime, orbitSpeed | 153 | 12, 4, 30, 0.22, 110 (deg/s) |
| CAM.pixel, pixelSize | 154 | true, 3 |
| WORLD.fadeMin, fadeMargin, fadeTime, showColliders, cover | 156 | 0.15, 0.6, 0.25, false, true |
| SPAWN.min, SPAWN.max | 157 | 15, 30 (m from player) |
| SPAWN.trail, trailGap, hardCap | 157 | 10 s of trail, 4 m, 10 enemies |
| FOE.speed, range, arcDeg, dmg, kb, reach | 159 | 3.3, 2.4, 110, 12, 9, 1.1 |
| FOE.maxHp, maxAttackers, waitRing | 159 | 120, 2 (attack tokens), 4.2 m |
| DIR (pacing director) | 161–168 | See section 12 |
| E_WINDUP | 1142 | 0.5 s telegraph |
| LOCK_RANGE | 1058 | 25 m |
| FLEE_REGEN, FLEE_RETURN | 1172 | 2.0 hp/s (after 2 s unhit), 0.40 (fraction of maxHp to rejoin) |
| `DEG` | 138 | π / 180 |

### ACT: player attacks (lines 779–786)
`t` is the runtime cooldown timer. `cd` is the cooldown set when an attack starts. `end` and `hitTime` are fractions or clip seconds used by `startMove`. Damage and reach come from the table.

| Attack | Line | Clip | rate | cd | dmg | range | arc | kb | reach | Other |
|---|---|---|---|---|---|---|---|---|---|---|
| light | 780 | Sword_Regular_A / _B (alternates by `P.chain`) | 1.15 | 0 | 7 | 1.85 | 110 | 1.7 | 1.1 | Chains; press buffered mid-swing |
| heavy | 781 | Sword_Attack | 1.1 | 0.95 | 22 | 2.45 | 155 | 13 | 1.1 | `end` 0.62 |
| slam | 782 | Sword_Regular_C | 1.0 | 5.00 | 16 | – | – | 15 | 1.2 | `radial` 4.4 m |
| bolt | 783 | Spell_Simple_Shoot | 1.0 | 1.20 | 11 | – | – | 5.5 | – | `hitTime` 0.15, `speed` 18, `life` 1.6 |
| dash | 784 | Sword_Dash | 1.1 | 2.5 | 14 | 2.2 | 100 | 7 | 1.1 | `end` 0.62, `cost` 0.15 stamina |
| roll | 785 | Roll | fixed (`TUNE.rollRate`) | 0.1 | – | – | – | – | – | `end` 0.72, `noHit` |

---

## 2. Terrain

| Item | Line | Notes |
|---|---|---|
| TERRAIN | 192 | `W, D, cell, x0, z0, h` (Float32Array), `playHalf: 40` (unused) |
| cellOf(x, z) | 193–198 | Cell index `i, j` and in-cell `u, v` (clamped to the grid) |
| H(i, j) | 199 | Height sample at grid vertex |
| ground(x, z) | 200–207 | Returns `{ h, gx, gz, slope }` |
| heightAt | 208 | `ground(x, z).h` |
| inMap | 209–210 | Inside the grid, 1 m inset |
| maxSlope | 211 | `TUNE.maxSlopeDeg` in radians |
| walkableAt | 212 | `inMap` and slope at or below the limit |
| noise2 | 313 | Hash noise for colour variation |
| buildTerrain | 314–331 | Mesh with two triangles per cell, vertex colours |
| C_GRASS, C_DIRT, C_ROCK | 332 | Terrain colours |
| colourTerrain | 333–348 | Grass / dirt / rock by slope; darker under canopies (344) |
| shadeAt | 349 | Placeholder; replaced in `loadMap` (line 508) |

`ground()` splits each 1 m cell along the v00–v11 diagonal. If `v >= u` it uses the triangle (v00, v01, v11). Otherwise it uses (v00, v10, v11). `buildTerrain` draws the same two triangles, so feet match the visible ground.

---

## 3. Map format v5

Fields (comment, lines 215–218): `version` (5), `units` ('m'), `name`, `cell`, `width`, `depth`, `x0`, `z0`, `heights` (row-major, cm precision), `trees` `[model, x, z, yaw, scale]`, `props` (same shape), `cover` (same shape), `labels` `[text, x, y, z]`, `start` `[x, z]`.

**parseMap** (290–296) checks only: `version === 5`, `units === 'm'`, and `heights.length === width * depth`. The other fields are not checked.

### testMap() layout (220–288)
| Part | Contents |
|---|---|
| RAMPS (219) | `[20, 30, 40, 50, 60]` degrees |
| Setup | Seeded RNG (seed 11), mounds, hollows, banks |
| Height loop | Per-cell height, rounded to 0.01 m |
| East terrain | Gentle mounds and hollows; steep banks |
| North platform | 3 m high where z ≤ −33 and \|x\| ≤ 34 (south face is the cliff) |
| Ramps | Five ramps at x = −24 + 12k, slopes from RAMPS |
| Rim | Rock rising outside \|x\|, \|z\| > 40, capped at 8 m |
| Trees | 6 × 11 grid on 6 m spacing; pines on edges; landmark TwistedTree_1 at (33, 32) |
| Cover | 320 ground-cover entries, east grove only |
| Props | Boulders at cliff foot, rim rocks, logs and stumps |
| Labels | Slope labels at ramps, "3 m cliff", "tree grid" |
| Return | `start: [-20, 12]` |

---

## 4. Assets

| Function | Lines | Role |
|---|---|---|
| gltfLoader, MODELS, MANIFEST | 378–380 | Loader, cache keyed by name, manifest |
| loadModel(name, url, meta, onDone) | 381–397 | Bakes world matrix into geometry; metalness 0, roughness 1; `leaf` flag from `/Leaves\|Leaf/` on material name |
| loadAssets(map) | 398–408 | Reads `assets/nature/manifest.json`; trees and cover from `assets/nature/<name>.gltf`; props from `assets/props/<name>.glb` |
| TREES, COLLIDERS, colliderViz | 410–412 | Tree records and trunk and prop colliders |
| footBase(x, z, r) | 413 | Lowest of five ground samples under the footprint |
| placeInstanced(list, fade) | 414–459 | One InstancedMesh per part per model; returns records; computes trunk colliders (see below) |
| propColliders(list) | 460–465 | Colliders for names matching `Rock\|Stump`; logs skipped |
| buildColliderViz | 466–473 | Magenta wireframe cylinders; visible when `WORLD.showColliders` |
| makeLabel | 474–480 | Canvas sprite placed at ground + 1.6 m + y |
| treeShadows | 481–495 | Soft radial-gradient discs; radius `min(r, 6) * 0.75` |

### Trunk colliders
Computed inside placeInstanced. Only for `kind === 'tree'` with a `trunk` entry in the manifest (DeadTree_2 has none). The trunk offset (`trunk.x`, `trunk.z`) is scaled by `s` and rotated by `yaw`. Radius is `trunk.r * s * 0.8`. Top is `base + height * s`.

### Canopy dither (patchFade, 352–376)
- Applied only when `fade` is true, which is the tree pass in loadMap (line 504). Cover and props are not patched.
- Every material of every tree model is patched, including trunks.
- `aFade` (per instance, 1 = opaque) is written by `updateFades` (line 983).
- `aCutY`: leaf parts get −1e4, so the whole canopy dithers. Other parts get `base + 2 m × s`, so trunks are solid below 2 m.
- Fragment shader discards by 4×4 Bayer threshold.

### Loading a map
| Function | Lines | Role |
|---|---|---|
| MAP | 496 | Current map data |
| clearWorld() | 497–500 | Empties the world group and records |
| loadMap(data) | 501–522 | Parses, loads models, builds terrain, trees, cover, props, labels, then `resetFight()`; returns a status string |
| coverMeshes | 523 | Cover meshes, toggled by `WORLD.cover` |

---

## 5. Characters

| Item | Lines | Notes |
|---|---|---|
| THREE, GLTFLoader | 124–126 | Dynamic imports; error panel if they fail |
| SkeletonUtils, CLIPS, CLIPMETA, CHAR_SRC | 531 | Loaded clip data and metadata |
| loadCharacters() | 532–540 | Loads hero, enemy, clips and clip metadata |
| LOCO, CLIP_SPEED | 541–542 | Locomotion clip names; measured speed per clip |
| makeSword(tone) | 543–553 | Blade, tip, guard and grip; enemy tone adds red emissive |
| GHOST | 554 | X-ray ghost material for the silhouette |
| class Character | 556–634 | Animated body; methods below |
| Character constructor | 557 | `(kind, blade, silhouette)` |
| Character.play(name, o) | 582 | One-shot clip over locomotion; options `rate, from, hold, stop, fade, keep` |
| Character.stop(fade) | 592 | Fades the one-shot out |
| Character.reset() | 593 | Stops all actions, restarts locomotion |
| Character.update(dt, a, speed) | 594 | Locomotion blend, air and landing state, foot IK, ground tilt |
| rmAt(clip, t) | 635–639 | Root motion sample for a clip at time t |

---

## 6. Actors and movement

| Item | Lines | Notes |
|---|---|---|
| P | 640–642 | Player: `pos, vel, vy, air, facing, rooted, guarding, wasGuarding, guardLock, sprinting, sprintBan, stamina, exhausted, hp, maxHp, flash, dead, char, move, buffer, chain, landFrom`; `bufferT` and `dodged` are added at runtime |
| ENEMIES, enemyPool | 644 | All enemies (alive or dying) and idle pooled characters |
| enemySeq, lockTarget | 645 | Id counter and current lock-on target |
| alive() | 646 | Enemies with `dead <= 0` |
| blockedAt(a, nx, nz) | 649–657 | Slope rules below |
| collideProps(a) | 658–667 | Pushes actor out of colliders; zeroes inward velocity |
| tryMove(a, dx, dz) | 668–674 | Full move, then x-only or z-only slide, then stop; calls collideProps |
| physics(a, dt) | 675–696 | Gravity, snap, slide; returns ground sample |

### Slope rules
- **Airborne**: blocked only by ground higher than `pos.y + 0.05`. Ledges below do not block.
- **On foot, level or downhill**: always allowed when rise is at most 0.02.
- **On foot, uphill**: blocked if the target slope exceeds `maxSlopeDeg`. Downhill onto steep ground is not blocked.
- **Snap** (in physics): `snap = 0.08 + speed · dt · tan(maxSlope) · 1.3`. If the actor is steep, or more than `snap` above ground, it goes airborne. Otherwise it is pinned to ground.
- **Slide**: on steep ground, velocity accelerates down the gradient by `gravity · sin(slope)`.

---

## 7. Combat

| Item | Lines | Notes |
|---|---|---|
| angleTo, wrapPi, flatDist | 698–700 | Helpers |
| inArc(from, facing, to, range, arcDeg, reach) | 701–706 | Vertical test first (miss if \|dy\| > reach); then range; then half-arc |
| ARC_FWD | 707 | −π/2, forward direction for arc drawing |
| fxPool | 708 | Live effect list (arcs, pulses, telegraph) |
| arcFx(at, facing, range, arcDeg, color, life, opacity) | 709–716 | Ring sector mesh; `held` flag keeps it alive until cleared |
| pulseFx(at, maxR, color, life) | 717–722 | Expanding ring |
| bolts | 723 | Live bolt list |
| fireBolt() | 724–728 | Capsule from P.pos + 1.1 m, direction from `P.facing` |
| removeBolt(i) | 729 | Disposes and splices |
| guardDome | 730–732 | Guard sphere, shown while guarding |
| godMode, freezeAI | 734 | Debug flags |
| flashEl, flashTimer | 735 | Red hurt flash overlay |
| hurtEnemy(e, dmg, fromPos, kb) | 736–753 | Fleeing takes ×1.3; hit adds intensity on death near player; below 10% HP, 15% chance to flee (rolled once); otherwise stagger; death sets `dead = 2.6` and passes lock on |
| rolling() | 755 | True while `P.move` is a roll |
| invulnerable() | 756 | True during the roll's `iFrom` to `iTo` window |
| hurtPlayer(dmg, fromPos, kb) | 757–771 | Invulnerable: dodge counted, no damage. Guard: ×0.3 damage, ×0.25 knockback, stamina −0.22. Hit interrupts attacks; death at hp ≤ 0 |
| ACT | 779–786 | See section 1 |
| pending | 787 | Queue of `{ at, fn }` delayed callbacks |
| resolve(name) | 788–800 | Bolt fires; slam radial check; arc check for the rest; roll does nothing |
| canAct() | 801 | Alive, not rooted, not guarding, no guard lock, on ground |
| canRoll() | 802 | Not winded and stamina ≥ half the roll cost |
| inputWish() | 804–808 | Camera-relative ground direction from held keys, or null |
| trigger(name) | 809–822 | Buffers mid-swing input; light chains after the hit lands; roll can cancel recovery; otherwise starts the move if cooldown and stamina allow |
| startMove(name) | 823–837 | Sets cooldown, spends stamina, chooses clip and rate, records the hit time and end |
| updateMove(dt) | 838–852 | Applies clip root motion, resolves the hit at `hitAt`, runs the buffered input, ends the move |

---

## 8. Input layer

| Item | Lines | Notes |
|---|---|---|
| ACTIONS | 858–864 | 19 actions with labels |
| DEFAULT_BINDS | 865–866 | W A S D move; Space jump; Shift sprint; Tab lock; R switch target; U dodge roll; Y sword dash; J light; K heavy; I slam; O bolt; L guard; Q / E orbit; H hide panels; Esc pause |
| binds | 867 | Loaded from localStorage key `hexarena.binds` |
| saveBinds | 869 | Writes binds |
| normCode | 870 | Right-hand modifiers map to left |
| keyLabel | 871–875 | Display names |
| down, isDown | 876–877 | Set of held codes |
| mouse | 878 | `dx, dy, wheel, orbiting` |
| INPUT.move() | 881 | Axes `x` (right) and `y` (forward), each −1..1 |
| INPUT.camera(dt) | 883–888 | Yaw from Q/E and `−mouse.dx × 0.25`; pitch `mouse.dy × 0.2`; zoom `wheel × 0.01`; clears mouse deltas |
| listening, hudVisible, paused, stepOnce, timeScale | 890 | Global state flags |

### Keydown order (892–914)
1. If `listening`, capture the key, swap if in use, save, and return. Escape cancels.
2. Return if the target is a TEXTAREA.
3. Prevent default for Tab and bound keys.
4. Pause toggle on `binds.pause`, `KeyP` if unbound, or Escape while paused.
5. Return if paused or auto-repeat.
6. Add to `down`.
7. Then HUD toggle, lock toggle (`binds.lock`), next target (`binds.lockNext`), light, roll, dash, heavy, slam, bolt, and jump.

Other listeners: keyup (915), blur clears `down` (916), contextmenu blocked (917), RMB orbit pointerdown/up/move (918–920), wheel zoom (921).

---

## 9. Camera rig

| Item | Lines | Notes |
|---|---|---|
| RIG | 927–928 | `mode, yaw, pitch, dist, lockDist, follow, vel` |
| smoothDamp | 929–934 | Critically damped spring, time = `CAM.followTime` |
| placeCamera(dist, out) | 935–941 | Spherical offset from `follow`; floor clamp at ground + 0.6 m; `lookAt` |
| probeCam | 942 | Separate camera for lock fit tests |
| lockFitDistance(E) | 944–953 | Steps outward in 0.5 m until the target is inside the middle 80% of the frame |
| updateCamera(dt) | 954–971 | See below |
| setZoom(d) | 972–977 | Clamps to distMin/distMax; updates slider and label |
| sZoom oninput | 976 | Slider to setZoom |

### updateCamera detail
- Pitch clamp; wheel zoom.
- Follow aim: `P.pos` plus 0.65 × CHAR_H (959).
- Yaw assist: if `lockTarget` is more than 60° off the view axis, yaw turns toward it at up to 3 rad/s (`3 * dt`).
- Lock widening: `want = max(RIG.dist, lockFitDistance(E))`.
- Ease: `lockDist` moves toward `want` at `dt * 4`.

---

## 10. Canopy fading

| Item | Lines | Notes |
|---|---|---|
| segPointDist(a, b, p) | 979–982 | Closest point on segment a→b to p; returns `{ d, t }` |
| updateFades(dt) | 983–997 | Per tree |

### Segment test
The segment runs from the camera (`eye`) to P's head (`P.pos` + 0.7 × CHAR_H). For each tree with a radius, the closest point to the tree centre is found with parameter `t`. A tree fades when `t < 0.98` and the distance `d < r + WORLD.fadeMargin`. Target is `WORLD.fadeMin` or 1. `fade` steps toward target by `dt / WORLD.fadeTime`. Writes each slot's `aFade`.

---

## 11. Enemies: spawning, pool and targeting

| Item | Lines | Notes |
|---|---|---|
| treeClear(x, z) | 1002 | No collider within r + ACTOR_R + 0.2 |
| inView(x, y, z) | 1003 | Projected into the camera |
| trail, trailClock | 1004–1005 | Where the player has been recently: `{ x, z, age }` |
| updateTrail(dt) | 1006–1011 | Ages entries, drops those older than `SPAWN.trail`, records a point every 0.5 s |
| offTrail(x, z) | 1012 | False within `SPAWN.trailGap` of a trail point |
| spawnSpot(dir, spread, strict) | 1013–1028 | Random walkable spot 15–30 m away, off trail and preferably out of view; strict returns null when none fits |
| nearestWalkable(x, z, minD) | 1029–1035 | Ring search out to 30 m |
| makeEnemy(spot) | 1036–1044 | Takes a pooled character or creates one; builds the enemy record |
| despawn(e) | 1045–1050 | Clears telegraph and token, returns the character to the pool, removes from ENEMIES, clears lock if it was the target |
| clearEnemies() | 1051 | Despawns every enemy |
| spawnEnemy() | 1052–1056 | One enemy now; used by duel mode, dev menu and tests |
| LOCK_RANGE | 1058 | 25 m |
| pickTarget(skip) | 1059–1068 | Nearest enemy within 25 m, weighted toward the middle of the view |
| nextTarget() | 1069–1079 | Next enemy clockwise around the player from the current target |

### Enemy record (makeEnemy, 1036–1044)
`id, pos, vel, vy, air, facing, hp, maxHp, flash, dead, state, t, atkCd, strafe, hitUsed, speed, range, arcDeg, dmg, kb, reach, fleeRolled, fleeT, fleeTo, lastHit, char, atkT, atkRm, atkRate, telegraph, token`.

---

## 12. Pacing director

Constants are in `DIR` (line 161). The director is inspired by Booth's 2009 AI Director design and Left 4 Dead's pacing.

| Item | Lines | Notes |
|---|---|---|
| DIR | 161–168 | `mode` ('director' or 'duel'); `peakAt` 70, `fadeTo` 30, `decay` 4 per s, `calmRange` 8 m; `peakMin/Max` 3–5 s; `relaxMin/Max` 20–35 s; `tokenEvery` 6 s; `capBase` 3, `capMax` 6, `capStep` 60 s; `mobMin/Max` 60–120 s; `mobSizeMin/Max` 3–5; `mobBehind` 0.75; `overrunBase` 0.10, `overrunStep` 0.05 |
| director | 1088 | State: `state, intensity, t, tokens, tokenT, elapsed, mobT, overrun, mobs, overruns, log` |
| rnd(a, b) | 1089 | Random number in a range |
| resetDirector() | 1090–1093 | Build state, one token, first mob timer, overrun chance at base |
| addIntensity(v) | 1094 | Adds intensity, capped at 100 |
| aliveCap() | 1095 | `capBase` plus one per minute, up to `capMax` |
| setDirState(s, t) | 1096 | Changes state, logs it (last 8 kept) |
| mobDirection() | 1098 | 75% from behind the camera, otherwise to the sides |
| spawnMob(force) | 1099–1112 | Spawns a mob; an overrun doubles size from two directions; pity timer raises overrun chance after each miss |
| updateDirector(dt) | 1113–1135 | Duel mode spawns one enemy when none exist. Otherwise: intensity decays when no enemy is near, tokens spawn enemies up to the cap, the mob timer runs in build, and states move build → peak → fade → relax → build |

### States
| State | Lines | Behaviour | Exits to |
|---|---|---|---|
| build | 1124–1127 | Spends tokens; runs mob timer | peak (intensity ≥ 70) |
| peak | 1128–1129 | Spends tokens | fade (timer ends) |
| fade | 1130–1131 | No spawns; intensity falls | relax (intensity ≤ 30) |
| relax | 1132–1133 | No spawns | build (timer ends) |

---

## 13. Enemy AI and attack tokens

| Item | Lines | Notes |
|---|---|---|
| E_ATTACK, E_WINDUP | 1142 | `'Sword_Attack'`; telegraph length 0.5 s |
| tokensHeld() | 1143 | Count of living enemies holding a token |
| mayAttack(e) | 1144 | Cooldown is zero and a token is free or held |
| takeToken(e) | 1145 | Takes a token if fewer than `FOE.maxAttackers` are held |
| startTelegraph(e) | 1146–1150 | Red arc decal held for the windup; plays the attack clip timed to E_WINDUP |
| enemyRootMotion(e, dt) | 1151–1155 | Applies attack clip root motion through collision |
| clearTelegraph(e) | 1156–1160 | Removes the decal from fxPool and the scene |
| startFlee(e) | 1161–1171 | Picks the walkable spot farthest from P (60 tries); state flee |
| FLEE_REGEN, FLEE_RETURN | 1172 | See section 1 |
| enemyAI(E, dt) | 1173–1247 | State machine, then physics |
| separate() | 1249–1262 | Pushes bodies apart: enemies from each other and from the player (the player is never shoved) |

### enemyAI states
| State | Lines | Exits to |
|---|---|---|
| (dead, `E.dead > 0`) | 1174–1179 | Physics only; despawned when the timer ends |
| (frozen, `freezeAI`) | 1180 | None; physics only |
| approach | 1189–1194 | windup (token taken, in reach); circle (otherwise in ring); stays approach while far |
| circle | 1195–1202 | approach (beyond ring + 1.5 m); commit (timer and token available) |
| commit | 1203–1207 | windup (in reach); circle (timer ends) |
| windup | 1208–1219 | strike (telegraph timer ends) |
| strike | 1220–1224 | Hit check once (1222); recover when timer ends |
| recover | 1225–1228 | circle; sets a new strafe direction and releases the token |
| stagger | 1229–1233 | approach. Entered from hurtEnemy |
| flee | 1234–1240 | regroup (at target or after 7 s) |
| regroup | 1241–1244 | approach (once hp ≥ `FLEE_RETURN` × maxHp) |

Note: hurtEnemy sets `e.state = 'dead'` on death, but enemyAI branches on `E.dead` first, so the string is only used for display.

---

## 14. UI

| Item | Lines | Notes |
|---|---|---|
| layout() | 1266–1271 | Buffer = viewport ÷ pixelSize; `px` class toggles pixelated rendering |
| renderControls() | 1276–1283 | Controls panel, from current binds |
| TABS | 1287 | Camera, Movement, Combat, Enemies, World, Time, Controls |
| setPaused(v) | 1289–1292 | Toggles overlay; clears `down` on pause |
| slider(label, obj, key, min, max, step, unit, onChange) | 1294–1302 | Returns HTML; binds oninput after a tick |
| toggle(label, get, set) | 1303–1307 | Button with aria-pressed |
| button(label, fn) | 1308–1312 | Button with onclick after a tick |
| renderTabs() | 1313–1316 | Tab buttons |
| renderTab() | 1317–1428 | Tab bodies below |
| bindRow | 1429 | One rebinding row |
| applyFoe() | 1430 | Copies FOE speed, range and dmg to every live enemy |
| directorText(long) | 1431–1436 | HUD line for the director; duel mode shows enemy count |
| tryLoad(text) | 1437–1440 | Parses map JSON, reports errors in `#mapMsg` |
| copyMap() | 1441–1445 | Copies `MAP` as JSON, or fills the paste box |
| jumpTo(where) | 1447–1451 | Teleports P to a named spot |
| resetFight() | 1453–1466 | Resets P, cooldowns, bolts, camera and enemies |

### renderTab contents
| Tab | Line | Holds |
|---|---|---|
| Camera | 1320 | Default pitch, pitch floor and ceiling, field of view, zoom min and max, follow lag, orbit speed, pixel filter, pixel size |
| Movement | 1335 | Jog speed, sprint multiplier, ground acceleration, air control, grip, max walkable slope, jump height, sprint drain, stamina refill |
| Combat | 1348 | Invincible toggle; light and heavy damage and range; slam radius; bolt speed; vertical reach; attack speed; lunge; roll stamina, speed and i-frame end; dash damage and cooldown |
| Enemies | 1369 | Duel mode, Freeze, Clear; Spawn one, Force mob, Force overrun; Force rout (target), Skip to relax; director readout and log; enemy speed, reach, damage, attackers at once, waiting ring; spawn distance and trail memory; director timings, caps and overrun chances |
| World | 1400 | Jump-to buttons; tree fade opacity, margin, time; trunk colliders and ground cover toggles; Test arena, Copy map JSON; file input; paste box and Load |
| Time | 1418 | 1×, 0.5×, 0.25× buttons; Step 1 frame; Reset fight |
| Controls | 1421 | Rebinding in two columns; Restore defaults |

---

## 15. Frame loop order

`frame(now)` runs from line 1471. Steps in order:
1. Clamp raw dt to 0.05 s and update FPS counters (1472–1473).
2. If paused and not stepping, render and return (1474).
3. Set `dt` from timeScale, or 1/60 for a single step (1475–1476).
4. Re-pick lock if the target died (1478). Decay ACT cooldowns, root, guardLock, sprintBan, flashes (1479–1483).
5. Run due `pending` callbacks (1484). Respawn P via resetFight when `P.dead` ends (1485).
6. `updateMove(dt)` (1488). Run a buffered press once the actor can act (1489–1491).
7. Read move axes, zero them when rooted or dead, build camera-relative `wish` (1493–1494).
8. Exhaustion, guard, sprint state and stamina drain (1497–1505).
9. Accelerate or grip P's velocity (1511–1513).
10. `physics(P, dt)` (1515). Landing crouch (1516–1519).
11. P facing: toward lock target when locked, else along velocity (1521–1522).
12. `updateTrail(dt)` (1525) and `updateDirector(dt)` (1526).
13. `enemyAI(ENEMIES[i], dt)` for each enemy, backwards (1527). `separate()` (1528).
14. Sync art, enemy character updates (1530–1531).
15. Update fxPool (1533–1538) and bolts with hits against any alive enemy (1540–1552).
16. `updateCamera` (1553), `updateFades` (1554), render (1555).
17. HUD refresh every 0.1 s (1557–1570), including lock, AI and director readouts (1564–1567).
18. Request next frame (1574).

---

## 16. Debug handle `window.__arena`

Set at lines 1580–1587. Each entry is a live reference, or a getter where marked.

| Group | Fields |
|---|---|
| State | `P`, `ENEMIES`, `director`, `DIR`, `FOE`, `SPAWN`, `TUNE`, `CAM`, `RIG`, `WORLD`, `ACT`, `pending`, `bolts`, `trail`, `TERRAIN`, `TREES`, `COLLIDERS`, `camera` |
| Getters | `E` (first enemy, for duel tests), `target` (lockTarget), `state` (`{ lockOn, paused, MAP }`), `CLIPMETA` (function returning CLIPMETA) |
| Alive and targeting | `alive`, `pickTarget`, `nextTarget`, `setTarget`, `setLock` |
| Spawning | `spawnEnemy`, `spawnMob`, `spawnSpot`, `clearEnemies`, `inView`, `setMode` (sets `DIR.mode` and resets the fight) |
| Director | `setDirState`, `resetDirector`, `updateDirector` |
| Actions and combat | `startFlee`, `trigger`, `hurtPlayer`, `invulnerable`, `tokensHeld`, `separate` |
| Movement and terrain | `ground`, `heightAt`, `walkableAt`, `physics`, `colourTerrain` |
| Map and reset | `loadMap`, `testMap`, `jumpTo`, `resetFight` |
| Camera and rendering | `updateCamera`, `updateFades`, `setZoom`, `layout` |
| Flags | `setFreeze` (sets `freezeAI`) |

---

## 17. Known bugs

None open. The v7 suite (44 checks) passes in headless Chrome.
