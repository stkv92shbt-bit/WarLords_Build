# WarLord — Design Overview

*Status: arena v5 live. Last updated 2 December 2026.*

The starting point for every session. Decisions and their reasoning live in the v5 Plan; the running order of work lives in the Build Checklist; modes and scope live in the Roadmap. The hex-era overview (sprites, orthographic camera, hex tiles) is kept in the project as `claude/hex-village-design-overview.md`, for history only.

---

## Contents

- [One: The game in one paragraph](#one-the-game-in-one-paragraph)
- [Two: What is locked](#two-what-is-locked)
- [Three: Controls](#three-controls)
- [Four: Combat shape](#four-combat-shape)
- [Five: Where things live](#five-where-things-live)
- [Appendix A: Lessons from the build](#appendix-a-lessons-from-the-build)

---

## One: The game in one paragraph

A third-person tactical assault game in the browser. You and a small squad storm a defended settlement through groves and over uneven ground, read telegraphed attacks and punish them, and complete one clear objective in 10&ndash;15 minutes. A pacing director, modelled on Left 4 Dead's, decides when the pressure comes and occasionally lets it overrun you.

---

## Two: What is locked

| Decision | Choice |
|---|---|
| Platform | Desktop browser, MacBook Air first. Controller and mobile later. |
| Engine | Three.js, single page, hosted on GitHub Pages |
| Units | Metres. Character 1.81 m. |
| World | Heightfield, one sample per metre; maximum walkable slope on a slider, default 40&deg; |
| Camera | Perspective, 32&deg; field of view, 39&deg; default pitch, never below 25&deg;; lazy follow, free orbit, zoom slider |
| Lock-on | Camera stays on the player and widens only as far as needed to keep the target in frame |
| Art | Quaternius CC0 packs: Stylized Nature MegaKit trees, Ultimate Nature rocks and logs, Universal Base Characters, Universal Animation Libraries 1 and 2 |
| Character movement | Hybrid: code drives walking and running; attacks and dashes use the clips' root motion |
| Feet on slopes | Hip drop now, foot IK later |
| Hit checks | Arcs matching the telegraphs, fired at the frame the swing connects |
| Spawning | A pacing director, not painted spawn points |
| Trees | Trunks solid; all foliage walk-through; canopies between camera and player dither out |
| Name | WarLord |

---

## Three: Controls

| Input | Action |
|---|---|
| W A S D | Move, camera-relative, with momentum |
| Shift (hold) | Sprint, shares stamina with guard |
| Space | Jump |
| Q / E (hold), right-drag | Orbit; right-drag also tilts within 25&deg;&ndash;75&deg; |
| Mouse wheel, on-screen slider | Zoom, 4&ndash;30 m |
| Tab | Lock-on toggle |
| J, K, I, O | Light, heavy, slam, bolt |
| L (hold) | Guard |
| H | Hide panels |
| Esc or P | Pause menu, in tabs: Camera, Movement, Combat, Enemies, World, Time, Controls |

All keys rebind in the Controls tab. Movement and camera read an input layer of axes, so a gamepad plugs in without touching gameplay code.

---

## Four: Combat shape

Every enemy attack is telegraphed for half a second with a red arc showing exactly where it lands. The enemy tracks you during the windup, so backing off slightly will not save you but backing off properly will. A hit during the windup cancels the attack. Read the telegraph, then punish it.

Stagger scales with damage: light attacks interrupt without locking the enemy down, heavies buy real room. The enemy cycles circle, commit, windup, strike, recover. Below 10% health it may break and flee, taking extra damage while it runs, then regroup and return. Attacks only land within a vertical reach, so an enemy on a cliff above is out of range.

---

## Five: Where things live

| What | Where |
|---|---|
| Play | https://stkv92shbt-bit.github.io/WarLords_Build/ |
| Source | https://github.com/stkv92shbt-bit/WarLords_Build, folder `warlord/` |
| Tests | `tests/verify_v5.py`, run before every push |
| Decisions, spawn director rules, build order | v5 Plan |
| Running order and status | Build Checklist |
| Modes, settings, scope | Roadmap |
| Line-by-line reference | Code Map, regenerated after each build |

---

## Appendix A: Lessons from the build

Carried forward because each still applies.

- **Dark colours clamp to black in linear space.** Scale colours; never offset their lightness.
- **Ring geometry does not point where an actor faces.** Arcs are centred at &minus;90&deg; in ring space.
- **An AI's circling distance must be reconciled with its reach.** Any attack decision checks reach first; the commit step closes the gap.
- **Hits need an active window, not an instant**, with any lunge applied first.
- **Knockback and attack range interact.** Light knockback stays small so light attacks can chain.
- **The pixel buffer must never be supersampled.** Pixel ratio stays at one while the filter is on.
- **Sample the ground on the triangles you draw.** Bilinear height sampling floats feet over the visible mesh on cliffs; v5 samples the same two triangles per cell.
- **Asset kits carry their own shader assumptions.** The MegaKit's grass stores a shading mask in its vertex colours; read as colour, it turned the grass black.
- **Model origins are not trunk positions.** Some pines' trunks sit a metre off centre; colliders come from measured bark, not the model origin.
- **A screenshot catches what tests do not**: black grass, rock colour bleeding onto flat ground, a camera facing away from the thing being tested.
