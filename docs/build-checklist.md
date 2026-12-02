# Hex Village — Build Checklist

*Living document. Updated as work lands. Last updated 2 December 2026, after the art tool stack and the v4.1 cleanup.*

Companion to the Design Overview (decisions and reasoning) and the Roadmap (projects of their own). This doc holds the running order of work and what state each item is in.

---

## Contents

- [How to read this](#how-to-read-this)
- [Live builds](#live-builds)
- [Phase three: combat refinement](#phase-three-combat-refinement)
- [Phase four: the world](#phase-four-the-world)
- [Phase five: art](#phase-five-art)
- [Phase six: squad and morale](#phase-six-squad-and-morale)
- [Phase seven: modes and settings](#phase-seven-modes-and-settings)
- [Phase eight: shipping](#phase-eight-shipping)
- [Known limits](#known-limits)
- [Blocked on a decision](#blocked-on-a-decision)
- [Appendix A: Working efficiently](#appendix-a-working-efficiently)
- [Appendix B: Where the shuffled bag belongs](#appendix-b-where-the-shuffled-bag-belongs)
- [Appendix C: Filed for later](#appendix-c-filed-for-later)
- [Appendix D: Art tool stack and budget](#appendix-d-art-tool-stack-and-budget)
- [Appendix E: Source grades](#appendix-e-source-grades)
- [Appendix F: Code tooling](#appendix-f-code-tooling)

---

## How to read this

| Mark | Meaning |
|---|---|
| `[x]` | Built and verified in a browser |
| `[ ]` | Agreed, not yet built |
| `[?]` | Needs a decision before it can be built |
| `[~]` | Deferred on purpose |

Each item carries a **cost** tag — *small* is under an hour, *medium* is a session, *large* is multiple sessions — and a **model** tag where a cheaper model could do the work. Art items also carry a **tool** tag; see Appendix D.

---

## Live builds

| Build | Version | What it is |
|---|---|---|
| Arena | v4.1 | The playable 1v1 combat test. Loads maps from the painter. |
| Map painter | v4.1 | Hex map editor: terrain, height, objects, obstacle tiles. Exports JSON the arena reads. |

Source of truth is the git repo (`hexvillage/`, `mappainter/`, `tests/`, `docs/`); the published pages are copies of it.

---

## Phase three: combat refinement

Goal: make one-on-one combat good before anything is built on top of it.

### Built

- [x] 360&deg; movement with momentum, per-terrain speed and grip
- [x] Camera: six-position yaw snap, pitch locked at 39&deg;, camera-locked lighting
- [x] Low-resolution render pipeline, 64px character, 72 &times; 88 sprite cell
- [x] Jump, ledges, falls, knockback off height
- [x] Enemy: movement, health, telegraphed attack, commit-to-range, active hit window
- [x] Player attacks: light, heavy, slam, bolt, with real hit detection
- [x] Pause and dev menu: time scale, single step, cheats
- [x] **Guard blocks attacking**, with a 0.12s release lock — *v4*
- [x] **Light attack retune**: 0.272s cooldown, 7 damage — *v4*
- [x] **Shuffled bags** for enemy strafe direction and spawn direction — *v4*
- [x] **Flee and return**: 15% once per life below 10% health. Takes 1.3&times; damage while fleeing, runs to a distant spot, regenerates 2 HP/s when unhit for 2s, returns at 40%. Never despawns — *v4*
- [x] **Force rout** button in the dev menu — *v4*
- [x] **Occluder punch-out**: dithered circular cutout of any world geometry above the player's feet and between camera and player. Toggle in the dev menu — *v4*
- [x] **Key rebinding** for every action, saved in the browser, swaps on clash — *v4*
- [x] **Lock-on toggle** on Tab, **hide panels** on H — *v4*
- [x] **Cleanup pass**: all ten bugs from the code map fixed; feel numbers moved into one `TUNE` table; bolt stats into `ACT`; HUD damage labels read from `ACT`; dead code removed — *v4.1*
- [x] **Health bars visible again**: the fill had been drawn under its own backing since v1 — *v4.1*
- [x] **Painted spawns** toggle in the dev menu: uses the map's spawn markers instead of the 4&ndash;7 tile rule. Off by default — *v4.1*
- [x] **Headless test suite**: `tests/verify.py`, sixteen checks, all passing — *v4.1*

### Still unanswered from the arena

These five gate the whole of phase five. No tool on the Appendix D list speeds them up; only play sessions do.

- [ ] Does 360&deg; movement with momentum beat four-direction movement?
- [ ] Does camera rotation earn its place, or is lock-on enough?
- [ ] Does knocking an enemy off a ledge feel good?
- [ ] Does the telegraph-and-punish loop hold up with one enemy type?
- [ ] Is ~4.5s of sprint from full stamina the right length on a radius-15 map?

---

## Phase four: the world

- [x] **Arena data-driven**: built from painter JSON, v1 and v2 — *v4*
- [x] **Radius 15** maps, with a skirt that steps down from the edge — *v4*
- [x] **Sprint** replaces dash: hold Shift, 1.6&times; speed, attacking ends the sprint — *v4*
- [x] **Shared stamina** for sprint and guard. Emptying it leaves you winded until 20% — *v4*
- [x] **Obstacle tiles**: impassable and unjumpable, 1.6 above their tile — *v4*
- [x] **Trees** with solid trunks; **bushes** with a 12% slow — *v4*
- [x] **Height variation**: tiered hill, sunken mud pit, stone platform in the procedural arena — *v4*
- [x] **Enemy spawns 4&ndash;7 tiles from the player** — *v4*
- [x] **Map loading** in the dev menu: built-in maps, `.json` file, pasted JSON, link to the painter — *v4*
- [x] **Map painter**: hex terrain brush, line, fill, border, freehand objects, seven-tier height, overlay across all modes, obstacle tile brush with paint/erase, v1 migration — *painter v4*
- [x] **Painter import** honours `heightKey` and drops off-map or unknown objects; restoring the autosave no longer leaves a blank-map undo step — *painter v4.1*
- [ ] **Hex map import of hand drawings** — superseded by the painter unless you still want photo import

---

## Phase five: art

Nothing here starts until phase three closes. Every prompt specifies the 39&deg; viewing angle. Tool tags refer to Appendix D; every tool below has a free route.

### Before any character art

- [ ] **Style anchor**: one hero concept sheet, front, side and back, viewed from 39&deg; above. This sheet is the reference fed to every other tool, which is what keeps five generators looking like one game — *small*, tool: GPT Image (free daily allowance)
- [ ] **Palette**: pick one 16&ndash;32 colour palette from Lospec. Every generated or baked asset is quantised to it before it enters the game — *small*, tool: Lospec
- [?] **Pipeline decision**: route A (3D model baked to sprites) or route B (pixel art generated directly). Settle it with one cheap test of each on the style anchor, before either route's full allocation is spent — *medium*
- [ ] **Sprite baker page**: Three.js tool that loads a `.glb`, uses the locked 39&deg; orthographic camera, renders eight yaws &times; N animation frames through the same low-res pipeline into 72 &times; 88 cells, quantises to the palette and exports a spritesheet PNG plus JSON — *medium*. Needed for route A; also renders props
- [ ] **Spritesheet loader** in the arena: reads the baker's JSON, picks the frame from facing relative to camera yaw — *small*, model: Haiku once specced

### Route A: 3D model baked to sprites

Strength: eight directions and every animation frame come out of one model, so they stay consistent by construction, and the 39&deg; angle is exact rather than prompted.

- [ ] Hero model from the style anchor, image to 3D — *small*, tool: Tripo (free monthly credits)
- [ ] Auto-rig, plus idle, walk, run, light attack, heavy attack — *small*, tool: Mixamo (free)
- [ ] Bake eight directions of every animation — *small*, tool: sprite baker
- [ ] Hand cleanup pass on the baked frames — *medium*, tool: LibreSprite or Piskel

### Route B: pixel art generated directly

The original plan. Allocation unchanged from the Design Overview's art budget.

- [ ] Hero base sprite at 39&deg;, prompt iteration — 14 generations, tool: PixelLab
- [ ] Hero rotated to eight directions — 8 generations, tool: PixelLab
- [ ] Hero walk and attack animation — 8 generations, tool: PixelLab
- [~] One animation test with the 30 sign-up credits, to compare against Mixamo — tool: Ludo. Paid tiers are over budget

### Either route

- [ ] Replace the player capsule, review how it reads at 64px
- [ ] Enemy base, using the hero as a style reference — 6 generations on route B, or one model plus rig on route A
- [ ] First four hex terrain textures, 64 &times; 64 tileable. CC0 packs first (Kenney, ambientCG), downscaled and quantised; generate only what no pack covers — tool: FLUX, only if needed
- [ ] Trees, bushes and obstacles. Option to test: keep them as low-poly 3D meshes rendered live through the low-res pipeline, rather than billboards — tool: Tripo or Kenney
- [ ] Decide camera-relative or world-relative attack directions, with real sprites in place

---

## Phase six: squad and morale

Deferred by decision. Thin slice first.

- [~] **Squad of three** plus the player, holding 5&ndash;8 tiles unless engaged — *large*
- [~] **Stray top-up**: when the squad drops to one, unattached teammates join until it is back to three. No teammate respawn yet — *medium*
- [~] **Replacement pacing**: one new member per round rather than an instant refill — *small*, needs a round structure
- [~] **Two stances**: Follow and Push — *medium*
- [~] **One signal**: Focus — *medium*
- [~] **Morale and rout** on the enemy side. Supports objectives; never the final win condition — *large*

---

## Phase seven: modes and settings

See the Roadmap for the full catalogue.

- [~] **Mode one: Assault** with win and lose states, 10&ndash;15 minutes
- [~] **Mode two: Seize and Hold**
- [~] **Mode three: Hold the Line**, larger friendly team, own map set
- [~] Sequenced objectives within one run, each feeding the next
- [~] Settings beyond the village

---

## Phase eight: shipping

- [~] Controller input
- [~] Offline layer: service worker, asset caching, installable. Needs hosting outside the artifact viewer, which refuses service workers; the git repo makes that a small step
- [~] Mobile controls
- [~] Sound — effects from jsfxr (free, browser), music from CC0 packs. Ludo audio not needed

---

## Known limits

Things the current build does that you might hit, recorded so they are not mistaken for regressions.

- **The enemy has no pathfinding.** It steers straight at you and slides along walls. On maps with long obstacle runs it can get stuck behind one. Pathfinding is needed before squads anyway, so it lands in phase six at the latest.
- **Painted spawns far from the start make long walks.** Test map 1's markers sit about twenty tiles from the player start. With the toggle on, the enemy walks the whole way with no pathfinding.
- **Slam now measures horizontally,** like light, heavy and bolt. It hits an enemy on a ledge above you. Every attack will change together when the height-combat rules land.
- **Red height (1.40) is only "blocked" from ground level.** Jump apex is 1.01 above where you stand, so from an Orange tile (1.00) a Red tile is reachable. The painter's label reads "blocked"; the honest label is "blocked from ground".
- **Freehand obstacle objects in v1 maps snap onto tiles** on load. Several clicks on one hex become one block, which is why your 30 became 19.
- **Software rendering runs ~40 fps** on the larger map in the test harness. Real hardware should hold 60; worth confirming on the MacBook Air.

---

## Blocked on a decision

| Item | Question | Blocks |
|---|---|---|
| Photo import | Still wanted now the painter exists? | Nothing |
| Punch-out radius | Currently 1.25 hexes around the character. Right size? | Nothing; easy to tune |
| Enemy count | One enemy for now. More at once for testing? | Nothing until phase six |
| Painted spawns default | Off keeps v4's 4&ndash;7 tile spawns. On makes painted markers matter but sends the enemy on long walks with no pathfinding. | Nothing; one-line change |
| Art route | Route A (Tripo, Mixamo, sprite baker) or route B (PixelLab)? | Every character item in phase five |
| Free-tier licences | Tripo's free models are public under CC BY 4.0 and need attribution. Fine for learning; is this game ever going to be released? | Nothing now; matters before any public release |

---

## Appendix A: Working efficiently

Each build, test and publish cycle costs roughly the same whether it carries one change or eight. Batch requests; v4 carried fourteen changes in one pass.

- **Targeted patches beat rewrites.** v4 was a deliberate rewrite because the arena changed from generated to data-driven. Most rounds should be patches.
- **Commit before and after every build.** The repo's history is the rollback and the diff that review tools read.
- **Run `tests/verify.py` after every build.** Add a check for each bug fixed, so it stays fixed.
- **Screenshots when visual correctness is in doubt.** They caught the black mud tiles, the backwards attack arc and the hidden health-bar fills; tests could not.
- **Verify by measurement where possible.** Reading values out of the running page is cheaper than images and catches different bugs, as long as the test isolates what it measures. The v4 guard-lock test first failed only because the enemy's hits were rooting the player.
- **Cheaper models** suit mechanical work with a tight spec: test scripts, placement tables, data conversion, regenerating the code map. They are a poor fit for debugging from indirect symptoms or for feel tuning.
- **Haiku for the asset plumbing.** Summarising code, packing spritesheets, writing frame manifests and palette-quantise scripts are all tight-spec jobs. The sprite baker's first version and anything judged by eye stay with the main model.
- **Generators are run by hand in their own web apps.** The session's network allowlist refused the art tool's API host on 1 December, so tools without a reachable API are used in the browser and their files brought into the project. The same allowlist blocks the jsDelivr CDN, so tests load Three.js from npm instead.

---

## Appendix B: Where the shuffled bag belongs

| Use | Status |
|---|---|
| Enemy strafe direction | Built, v4 |
| Enemy spawn direction | Built, v4 |
| Painted spawn marker choice | Built, v4.1 |
| Boss pool, three from seven | Phase seven |
| Chunk selection in procedural generation | Phase seven, highest value |
| Enemy response selection | Phase six |
| Defender types | Not a bag: garrisons follow composition rules by area |

---

## Appendix C: Filed for later

- **Pity timer**: raises an outcome's chance each time it fails to happen, preserving the average while preventing long dry runs. For item spawns, random events and bonuses when those exist.

---

## Appendix D: Art tool stack and budget

Budget ceiling: free first. One paid item allowed if it stays under &pound;5 and removes a real bottleneck.

### The stack

| Tool | Job in this project | Free allowance | Paid | Verdict |
|---|---|---|---|---|
| GPT Image (in ChatGPT) | Style anchor and concept sheets; reference images for Tripo | Small daily allowance on the free plan; exact number not published | Plus subscription, over budget | **Use.** Best instruction-follower for "seen from 39&deg; above" |
| Tripo | Image to 3D for the hero, enemies and props | 200&ndash;300 credits a month, roughly eight to thirteen models; limited downloads; public CC BY 4.0 models only | From $15.90 a month, over budget | **Use** on route A. Spend the monthly credits on finals, not experiments |
| Mixamo | Auto-rig humanoid models and apply animations | Free with an Adobe account | None | **Use** on route A |
| Sprite baker (built here) | Render models at the locked 39&deg; into 72 &times; 88 cells | Free | None | **Build** if route A wins |
| PixelLab | Direct pixel-art sprites, rotation, animation | 40 fast generations, then five a day up to 20 | From $12 a month, over budget | **Keep** as route B |
| FLUX 3 (Black Forest Labs) | Terrain or prop textures no CC0 pack covers | No confirmed free credits; open-weights models need your own GPU | Pay per image: Klein about $0.009, Image about $0.048 at ~1MP | **Reserve.** The only paid option that fits under &pound;5 |
| Ludo | Sprite animation, 3D, audio in one place | 30 credits on sign-up, one-off | Indie $15&ndash;20 a month, over budget | **Skip,** apart from one comparison test |
| Kenney, ambientCG, OpenGameArt | CC0 hex tiles, textures, props, sounds | Free | None | **Use first** for terrain and filler |
| Lospec | Palette library | Free | None | **Use** |
| LibreSprite or Piskel | Pixel cleanup and touch-ups | Free | None | **Use.** LibreSprite is the free fork of Aseprite |
| jsfxr | Retro sound effects in the browser | Free | None | **Use** in phase eight |

### Spending rules

1. **Spend &pound;0 until a free allowance actually stalls work.** The likely stall is GPT Image's daily cap during concept iteration.
2. **If one paid item is needed, make it a FLUX credit top-up of about $5&ndash;6.** At the listed rates that buys roughly a hundred FLUX 3 Image generations or several hundred Klein ones. Check the dashboard's minimum top-up first; it is not published.
3. **Never buy a monthly subscription for this project.** Every subscription on the list starts above &pound;5, and the drip allowances outlast a two-week build.
4. **Iterate on free drips, finalise on scarce credits.** GPT Image and PixelLab's daily allowance absorb experiments; Tripo's monthly credits and PixelLab's first 40 go only on assets that passed review.
5. **Every asset goes through the palette.** Mixed generators are the fastest way to lose a consistent look.

---

## Appendix E: Source grades

Internal reference only. Not for anything published. Prices checked 2 December 2026.

| Source | Claim | Grade | Note |
|---|---|---|---|
| tripo3d.ai/pricing | Free plan 300 credits a month; public models under CC BY 4.0; Professional $15.90 a month; no credit packs | B2 | Primary, but its own help page says 200 credits, about thirteen models. Treat the allowance as 200&ndash;300. |
| tripo3d.ai help page, via search | Free: 200 credits, up to 15 downloads a month, ten models stored | B3 | Primary but conflicts with the pricing page. |
| ludo.ai/pricing | 30 sign-up credits; Indie $20 monthly or $15 annual; animation 1.5&ndash;20 credits | B2 | Primary, self-interested. |
| bfl.ai/pricing | FLUX 3 Image $0.048, Klein $0.009 per ~1MP image; no free credits listed; FLUX 3 Max listed without a price | B2 | Primary. Absence of free credits is inferred from the page not mentioning any. |
| help.openai.com free tier FAQ | Free plan includes image creation with separate, stricter usage limits | B2 | Primary; deliberately gives no number. |
| Tom's Guide, TechRadar, 2025 | Free tier limited to about three images a day | C4 | Reliable outlets, but the figure is from 2025 and described as temporary. |
| ludo.ai/compare/pixellab-alternatives | PixelLab has an MCP server for Claude Code that works on the free tier | C3 | Written by a competitor. Verify on pixellab.ai before relying on it. |
| oryn.dev, Nov 2026 | PixelLab: 40 free fast generations, then five a day stacking to 20 | C3 | Carried over from the Design Overview. |
| Plugin directory listings, 2 Dec 2026 | Descriptions of parallax-threejs and code-review-harness in Appendix F | B3 | Directory-reviewed but self-described; not yet tried on this code. |

---

## Appendix F: Code tooling

What helps with the game code, and when to reach for it.

| Tool | Status | Use it for |
|---|---|---|
| Git repo | Local, pushed to GitHub once connected | History, diffs, rollback. Everything below that reviews code reads the diff. |
| `tests/verify.py` | Built, sixteen checks | Run after every build. Playwright with Chrome; Three.js routed from a local npm copy. |
| Haiku subagent | In use | Regenerating the code map, writing test scaffolds, other tight-spec work. |
| parallax-threejs plugin | Added 2 December | Three.js and shader debugging: scene graph, GL state and screenshots in one diagnosis; parameter sweeps; disposal checks. Most useful from phase five, when real textures and sprites arrive. Its browser tools expect a local machine, so they may not all work in a cloud session. |
| code-review-harness plugin | Offered, not added | An independent reviewer that runs the code. Must run in a fresh session that has not seen the code. Worth one pass before phase six. |
| anthropic-skills: frontend-design | Available | Painter and dev-menu UI polish. |
| anthropic-skills: artifact-emulator | Available | Seeing a published page as the viewer shows it. |
| Custom build-pass skill | Not yet written | Would hold this project's rules: the 39&deg; geometry contract, commit before and after, run the tests, regenerate the code map, update this checklist. Worth writing once the workflow stops changing. |
