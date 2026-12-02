# Hex Village — Code Map
*Reference for build passes. Arena v4.1 (`hexvillage/index.html`, 1187 lines) and Map Painter (`mappainter/index.html`, 777 lines). Generated 2 December 2026 by a Haiku subagent after the v4.1 cleanup. Line numbers go stale after any edit — regenerate after each build.*

## Contents

1. [Arena: constants](#arena-constants)
2. [Arena: state](#arena-state)
3. [Arena: functions](#arena-functions)
4. [Arena: frame loop order](#arena-frame-loop-order)
5. [Arena: enemy AI states](#arena-enemy-ai-states)
6. [Arena: input](#arena-input)
7. [Arena: single-actor assumptions](#arena-single-actor-assumptions)
8. [Arena: camera and occluder](#arena-camera-and-occluder)
9. [Arena: height handling](#arena-height-handling)
10. [Painter: summary](#painter-summary)
11. [Map JSON format](#map-json-format)
12. [Known bugs](#known-bugs)

---

## Arena: constants

| Name | Line | Value |
|---|---|---|
| TEST_MAP_1 | 195 | Map data literal, painter v1 format (`"version":1`). Not printed. |
| HEX_R, SQ3 | 197 | 1/√3 and √3 |
| CHAR_H | 198 | 1.287 |
| STEP_MAX | 199 | 0.26 |
| GRAVITY | 200 | 19 |
| JUMP_V | 200 | 6.2 |
| BLOCK_RISE | 201 | 1.6 |
| ACTOR_R | 202 | 0.28 |
| TREE_R | 202 | 0.3 |
| DEFAULT_HEIGHTS | 203 | [-0.25, 0, 0.2, 0.45, 0.7, 1.0, 1.4] |
| TUNE.walkSpeed | 207 | 4.3 |
| TUNE.accelGround | 207 | 16 |
| TUNE.accelAir | 207 | 5 |
| TUNE.sprintMult | 208 | 1.6 |
| TUNE.guardMoveMult | 208 | 0.45 |
| TUNE.bushMult | 208 | 0.88 |
| TUNE.sprintDrain | 209 | 0.22 |
| TUNE.guardDrain | 209 | 0.42 |
| TUNE.staminaRefill | 209 | 0.3 |
| TUNE.windedUntil | 210 | 0.2 |
| TUNE.camDist | 211 | 60 |
| TUNE.camFollow | 211 | 7 |
| TUNE.yawEase | 211 | 11 |
| cfg | 214 | pitch 39° (as radians), pxPerUnit 64, scale 2, adaptive true |
| TERRAIN | 216–222 | See terrain table below |
| TERRAIN_ORDER | 223 | grass, mud, water, stone, slick (matches painter `terrainKey`) |
| strafeBag | 242 | `Bag([-1, -1, 1, 1])` |
| spawnDirBag | 243 | `Bag([0, 1, 2, 3, 4, 5])` |
| CUT | 348–351 | uniforms uPScreen, uPY, uPViewZ, uCutR (80, overwritten per frame at 1145), uCutOn (1) |
| ARC_FWD | 575 | −π/2 |
| ACT | 645–650 | See attack table below |
| flatDist | 653 | Function: ground-plane distance (`const`, not a number) |
| DEFAULT_BINDS | 688–692 | up KeyW, down KeyS, left KeyA, right KeyD, jump Space, sprint ShiftLeft, lock Tab, light KeyJ, heavy KeyK, slam KeyI, bolt KeyO, guard KeyL, camL KeyQ, camR KeyE, hud KeyH, pause Escape |
| FLEE_REGEN | 813 | 2.0 (hp per second) |
| FLEE_RETURN | 813 | 0.40 (fraction of max hp to return to approach) |

Enemy stats, `E` (lines 498–503): hp 120, speed 3.15, range 1.7, arcDeg 110, dmg 12, kb 6.5.

**Terrain** (lines 217–221)

| Terrain | Speed | Grip | Drop |
|---|---|---|---|
| grass | 1.00 | 7.0 | 0 |
| stone | 1.06 | 9.0 | 0 |
| mud | 0.52 | 13.0 | 0.03 |
| slick | 1.00 | 1.1 | 0 |
| water | 0.44 | 8.0 | 0.08 |

**Attacks** (lines 646–649)

| Attack | cd | windup | root | lunge | dmg | range | arc | kb |
|---|---|---|---|---|---|---|---|---|
| light | 0.272 | 0.05 | 0.10 | 2.2 | 7 | 1.30 | 105 | 1.2 |
| heavy | 0.95 | 0.28 | 0.40 | 4.0 | 22 | 1.75 | 155 | 9.5 |
| slam | 5.00 | 0.22 | 0.45 | 0 | 16 | radial 3.1 | — | 11 |
| bolt | 1.20 | 0.08 | 0.14 | 0 | 11 | — | — | 4 |

Bolt also has speed 13 and life 1.6. Slam has no range or arc; it is a radial pulse.

---

## Arena: state

**P** (lines 493–497), the player.
- 494: pos, vel, vy, air, facing
- 495: rooted, guarding, wasGuarding, guardLock, sprinting, sprintBan
- 496: stamina, exhausted, hp, maxHp, flash, dead

**E** (lines 498–503), the enemy.
- 499: pos, vel, vy, air, facing
- 500: hp, maxHp, flash, dead, state, t, atkCd, strafe, hitUsed
- 501: speed, range, arcDeg, dmg, kb
- 502: fleeRolled, fleeT, fleeTo, lastHit

**MAP** (line 258), set by `Object.assign` in `loadMap` (line 1006).
- Fields: name, radius, tiles, trees, bushes, starts, spawns.
- `parseMap` (line 302) also returns `migrated` (line 327), which is copied onto MAP.

**Globals**

| Global | Line | Note |
|---|---|---|
| THREE | 180 | Dynamic import, `let` |
| godMode, freezeAI | 611 | Dev toggles |
| flashEl | 612 | `#flash` element |
| flashTimer | 613 | Timeout id for hit flash fade |
| canvas, renderer | 332, 333 | |
| scene | 335 | |
| camera | 337 | Orthographic |
| sun | 339 | Lights at 338–340 |
| world | 386 | Group holding all built meshes |
| fxPool | 583 | Arc and pulse effects |
| playerArt, enemyArt | 490 | `makeActor` results |
| playerBar, enemyBar | 491 | `makeBar` results |
| guardDome | 606 | Guard sphere mesh |
| bolts | 599 | Live bolt list |
| pending | 654 | Queued windup callbacks |
| telegraph | 791 | Current enemy telegraph arc, or null |
| usePaintedSpawns | 522 | Dev toggle |
| spawnMarkerBag | 523 | `{ map, bag }` cache for painted spawns |
| binds | 693 | Live key bindings |
| listening | 707 | Action being rebound, or null |
| down | 710 | `Set` of held key codes |
| yawIndex, yawTarget, yawCurrent, hudVisible, lockOn | 711 | Camera yaw and lock-on |
| paused, stepOnce, timeScale | 712 | |
| camTarget | 943 | Smoothed camera follow point |
| bufW, bufH | 900 | Render buffer size |
| last, fpsAcc, fpsN, hudClock | 1029 | Loop timing |
| WHITE, FLEE_TINT | 1030 | Colour lerp targets |
| tmpV | 1031 | Scratch vector |
| $ | 913 | `getElementById` shorthand |

**Debug handle**: `window.__arena` (lines 1178–1182). Exposes 16 keys:
- Data: P, E, MAP, CUT, ACT, TUNE, pending, bolts
- Functions: resetFight, spawnEnemy, startFlee, trigger, loadMap, proceduralArena
- Setters: setFreeze (line 1181), setPaintedSpawns (line 1181)

---

## Arena: functions

| Subsystem | Functions (line) |
|---|---|
| Bag | class Bag (229), next (231) |
| Hex maths | axialToWorld (246), worldToAxial (247), key (254), hexDist (255), tileAt (259) |
| Procedural and parse | mulberry (262), proceduralArena (268), parseMap (302) |
| World build and occluder | worldMat (352), clearWorld (388), jitter (395), instanced (396), prism (406), buildWorld (411) |
| Actors and bars | makeBar (460), setBar (472), makeActor (476) |
| Spawn and start | playerStart (505), walkable (516), treeClear (517), paintedSpawn (524), nearestWalkable (535), spawnEnemy (544) |
| Combat geometry | angleTo (576), wrapPi (577), inArc (578), arcFx (584), pulseFx (593), fireBolt (600), removeBolt (605) |
| Damage | hurtEnemy (614), hurtPlayer (630) |
| Abilities | flatDist (653), resolve (655), trigger (666) |
| Key bindings | saveBinds (695), normCode (696), keyLabel (697), isDown (706), renderBinds (935), renderControls (925) |
| Input | keydown handler (714), keyup (741), blur (742), inputDir (744) |
| Physics | tryMove (754), inBush (778), physics (779) |
| Enemy AI | startTelegraph (792), clearTelegraph (793), startFlee (801), enemyAI (815) |
| Layout and framing | layout (901), setMode (917, aspect mode) |
| Pause and menu | setPaused (944), refreshMenuFacts (949), resetFight (963), toggle (975) |
| Maps | loadMap (1004), tryLoad (1013) |
| Loop | frame (1033) |

---

## Arena: frame loop order

`frame(now)` runs from line 1033. Steps in order:

1. **Timing and pause early-out**, lines 1034–1038. Paused without a single step renders and returns at 1036. `dt` is set at 1037.
2. **Camera yaw**, lines 1040–1047. Ease yawCurrent toward yawTarget. If lock-on is on, pull yaw and facing toward E.
3. **Timers and queue**, lines 1049–1056. Decay ACT cooldowns, rooted, guardLock, sprintBan, flash. Run due `pending` callbacks.
4. **Death countdown**, line 1057. Calls resetFight when P.dead reaches 0.
5. **Stamina, guard and sprint**, lines 1059–1071.
6. **Player movement and physics**, lines 1073–1087.
7. **Enemy AI**, line 1089. Calls `enemyAI(dt)`.
8. **Present actors and bars**, lines 1091–1104.
9. **Effects pool**, lines 1106–1113. Skips the telegraph.
10. **Bolts**, lines 1114–1125. Move, check walls and trees, hit E.
11. **Camera follow**, lines 1127–1134.
12. **Sun**, lines 1136–1138.
13. **Occluder uniforms**, lines 1140–1145.
14. **Render**, line 1147.
15. **HUD** (every 0.1 s), lines 1149–1170.
16. **Schedule next frame**, line 1171.

---

## Arena: enemy AI states

`enemyAI` switch at 836–895. `dead` is not in the switch; it is set in `hurtEnemy`.

| State | Line | Entered from | Exits to |
|---|---|---|---|
| approach | 837 | spawnEnemy (568), stagger (882), regroup (893), circle (848) | windup (840), circle (841) |
| circle | 843 | approach (841), commit (854), recover (878) | approach (848), commit (849) |
| commit | 851 | circle (849) | windup (853), circle (854) |
| windup | 856 | approach (840), commit (853) | strike (865) |
| strike | 870 | windup (865) | recover (874) |
| recover | 876 | strike (874) | circle (878) |
| stagger | 880 | hurtEnemy (628) | approach (882) |
| flee | 884 | startFlee (801), via hurtEnemy (626) and menu Force rout (980) | regroup (889) |
| regroup | 891 | flee (889) | approach (893) |
| dead | 621 (set) | hurtEnemy (621) | spawnEnemy (820), countdown in enemyAI (817) |

---

## Arena: input

`keydown` handler, lines 714–740, in this order:

1. Rebind capture, 716–724. Escape cancels; a clashing key swaps.
2. `preventDefault` for Tab and bound keys, 725.
3. Pause toggle, 726–728. Bound pause key, or KeyP if unbound, or Escape while paused.
4. Return if paused or auto-repeat, 729.
5. Add to `down`, 730.
6. Hide panels, 731.
7. Camera rotate, 732–733.
8. Lock-on toggle, 734.
9. Attacks: light, heavy, slam, bolt, 735–738.
10. Jump, 739. Requires grounded, not rooted, not dead.

`keyup` (741) removes from `down`. `blur` (742) clears it.

---

## Arena: single-actor assumptions

Every place the code assumes one player `P` and one enemy `E`:

- **Singletons**: P (493), E (498), playerArt and enemyArt (490), playerBar and enemyBar (491), guardDome (606), lockOn (711), telegraph (791, one variable).
- **Telegraph**: single `telegraph` variable at 791. Created by startTelegraph (792), cleared by clearTelegraph (793), updated in windup (859–863), skipped by the effects loop (1107).
- **Damage routing**: hurtEnemy (614) is called only for E, from resolve (660, 664) and the bolt hit check (1122). hurtPlayer (630) is called only from enemyAI strike (872). Bolt hit check reads E directly (1121–1122).
- **Lock-on**: toggle (734), yaw pull (1041–1046), camera target blend (1128), HUD (1157).
- **Spawning**: spawnEnemy (544–572) writes the one E. It reads P.pos at 545, 551 and 561. paintedSpawn (524–534) reads P.pos at 531.
- **Start and reset**: playerStart (505–515) uses `MAP.starts[0]` (506). resetFight (963–973) calls spawnEnemy (972).
- **Painted spawns**: paintedSpawn reads `MAP.spawns` (525–533) when usePaintedSpawns (522) is on. spawnEnemy chooses it at 546.
- **Damage and death**: hurtPlayer (630–642) reads one P. enemyAI reads P.pos (826) and P.air (871).
- **HUD**: rAi (1158), fHp and tHp (1160), fEhp and tEhp (1161), enemy bar visibility (1104).
- **Debug handle**: exposes one P and one E (1179).

---

## Arena: camera and occluder

**Yaw**
- Declared: yawIndex, yawTarget, yawCurrent (711).
- Writes yawIndex and yawTarget: camera rotate (732–733), lock-on snap (1046).
- Writes yawCurrent: ease (1040), lock-on pull (1044).
- Reads yawCurrent: inputDir (745), camera position (1131–1132), sun (1136).

**Camera**
- Created: 337. Frustum set in layout (908).
- Follow point: camTarget lerp (1129).
- Position: 1131–1132, using `cfg.pitch` (1130) and `TUNE.camDist` (211).
- Look: 1133. Matrix update: 1134.
- Pitch slider: 914.

**Occluder**
- Uniforms declared: CUT (348–351). uCutOn starts at 1 (350).
- Shader injection: `worldMat` (352–384). onBeforeCompile (354), vertex injection (356–365), fragment injection (366–381), discard test (373–380).
- Applied to: tiles (416), skirt (433), blocks (439), trunks (444), cones (447), bushes (452). Built by `worldMat()` inside `buildWorld`.
- Not applied to: actors (`makeActor` uses `MeshLambertMaterial` directly, 479), bars, effects, bolts (601), guardDome (606).
- Per-frame updates: uPScreen (1142), uPY (1143), uPViewZ (1144), uCutR (1145).
- Menu toggle: HTML button `#mCut` at line 145, handler at 978.

---

## Arena: height handling

- **parseMap** (302–329): heightKey from `d.heightKey` or DEFAULT_HEIGHTS (304). Tile height set at 309 from the clamped index. v1 `block` objects migrated onto tiles (315–318). Trees and bushes take `y` from their tile (322–323).
- **tileAt** (259): axial lookup by world position.
- **tryMove** (754–777): `ok()` at 756–761. Air clearance at 759. Step-up cap at 760 (STEP_MAX). Tree push-out at 767–776.
- **physics** (779–788): calls tryMove (780). Gravity (783). Landing snap (784). Walk-off ledge into air (785). Ground height lerp at rate dt × 18 (786).
- **Geometry**: prism (406–409). Terrain top is `t.h − t.t.drop` (417). Skirt base (429–430, top at 434). Block top is `t.h + BLOCK_RISE` (440). Trunks (444–445), cones (447–449), bushes (452–454) placed at `y`.
- **Placement**: player y on spawn (965). Enemy y on spawn (567). Shadows (1097–1099). Bars (1100–1101).

---

## Painter: summary

**Constants**
- SQ3: 172.
- TERRAIN: 174–180 (grass, mud, water, stone, slick).
- HEIGHTS: 185–193 (seven tiers, `world` in game units).
- OBJECTS: 195–201 (tree, bush, block with `tile: true`, spawn, start).
- DEFAULT_TERRAIN: 203 (0). DEFAULT_HEIGHT: 204 (1).
- NEIGHBOURS: 248.

**State**
- radius (207), index (208), list (209), terrain, height, block (210), objects (211).
- mode (275), tool (276), brushSize (277), selTerrain, selHeight, selObject (278).
- overlayAlpha (279), cam (280), hoverIdx, lineStart (281), painting, eraseStroke, panning, panFrom (282), blockPaint (283), undoStack (284), dirty (389).

**Key functions**
- Hex maths: worldOf (238), worldToAxial (239), tileAtWorld (247), ring (249), hexLine (258).
- Map build: buildMap (215).
- Undo: snapshot (289), undo (293).
- Painting: obstacleMode (304), activeField (305), activeValue (310), applyTiles (315), floodFill (319), borderOf (337), paintAt (362).
- Canvas mapping: worldToScreen (378), screenOf (382), screenToWorld (383).
- Drawing: hexPath (390), drawObject (399), draw (431), loop (500), resize (503).
- Pointer and keys: pointerdown (509), pointermove (541), pointerup (556), wheel (557), keydown (564).
- UI: updateHover (576), updateCounts (585), swatch (591), renderSwatches (599), refreshObstacleUI (619), setMode (625), setTool (640).
- Import and export: toJSON (673), fromJSON (684, with `tierOf` at 693), openIO (725).

**Rendering**
- `draw` (431–499) draws the active layer as the opaque base, the other tile layer washed over it at overlayAlpha, then obstacle caps (460–473), then objects (475–479), then hover and line-start rings (481–498).

**Autosave**
- save (761) writes `hexmap.autosave` to localStorage.
- Interval at 762 (every 8 s). `beforeunload` at 763.
- Restore at 768–771. undoStack cleared at 772 so restore is not undoable. Fit to view at 773. Boot at 766–774.

---

## Map JSON format

Written by `toJSON` (painter, 673–683). Version 2:

```json
{
  "version": 2,
  "radius": 15,
  "terrainKey": ["grass", "mud", "water", "stone", "slick"],
  "heightKey": [-0.25, 0, 0.2, 0.45, 0.7, 1.0, 1.4],
  "tiles": [[q, r, terrainIndex, heightIndex, block], "..."],
  "objects": [["tree", x, z], ["bush", x, z], ["start", x, z], ["spawn", x, z]]
}
```

- `tiles` rows are `[q, r, terrain, height, block]`. `block` is 1 for an impassable tile.
- `heightKey` holds world heights. `heightIndex` indexes into it.
- Obstacles are never written as objects in v2.

**v1 migration.** v1 stored obstacles as `block` objects in `objects`. The game's `parseMap` (315–318) and the painter's `fromJSON` (717–718) both move those onto tiles. The game counts them as `migrated` and reports the count.

**`version` is never read.** Neither file reads the field. The painter writes 2 (675), the game writes 2 for the procedural arena (298), and TEST_MAP_1 carries 1 (line 195).

---

## Known bugs

All ten bugs from the v4 map were fixed in v4.1 and are covered by tests/verify.py.

Items noticed in this pass:

1. **Tree push-out skips the step rule** (`hexvillage/index.html`, 767–776). Cause: the push-out moves the actor to `(nx, nz)` if `tileAt` returns a non-obstacle tile (770–772), without running `ok()` (756–761), so the height step cap and air check do not apply, and `a.pos.y` is left alone. Effect: near a tree on a cliff edge, an actor can be moved onto a higher tile. physics (786) then lerps it up through the wall, or the ledge test (785) drops it.

2. **Queued attacks survive death** (`hexvillage/index.html`, 1053–1056 against 1057). Cause: the `pending` loop runs regardless of `P.dead`. resetFight clears `pending` (969), but only after the 1.6 s death timer (1057). Effect: a windup queued before the killing hit still resolves during the death, dealing damage to E (resolve, 655–664) and applying the lunge velocity to P.

3. **Import clears the map before validating it** (`mappainter/index.html`, 687–688 and 700–708). Cause: fromJSON takes a snapshot (687), then calls buildMap (688), which resets every tile to default, then reads the tile rows (700–708) with no prior check. Effect: a malformed row throws partway through, leaving a partly loaded map with the error message "could not read that". Ctrl+Z (undo, 293) restores the snapshot.
