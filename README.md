# Hex Village

Browser game prototype: a three-quarter view hex combat arena in Three.js, plus the hex map painter that feeds it.

| Path | What |
|---|---|
| `hexvillage/index.html` | Arena, single file. Loads three@0.187.0 from jsDelivr. |
| `mappainter/index.html` | Map painter, single file, no dependencies. |
| `tests/verify.py` | Headless checks (Playwright + Chrome). `python3 -I tests/verify.py <repo> <three/build dir>` |

Design notes, roadmap and checklist live in the claude.ai project "Webapp Games".
