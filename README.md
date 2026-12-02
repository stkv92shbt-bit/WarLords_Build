# WarLords Build

Browser combat game prototype in Three.js. Play: https://stkv92shbt-bit.github.io/WarLords_Build/

| Path | What |
|---|---|
| `hexvillage/index.html` | Arena v5: metric heightfield, perspective camera, Quaternius trees. Loads three@0.187.0 from jsDelivr. |
| `hexvillage/assets/` | CC0 models by Quaternius, shrunk for the web (Stylized Nature MegaKit; rocks, logs and stumps from the Ultimate Nature pack). |
| `tests/verify_v5.py` | Headless checks (Playwright + Chrome). `python3 -I tests/verify_v5.py <repo> <three npm package dir>` |
| `docs/` | Plan, build checklist and code map. Masters live in the claude.ai project "Webapp Games". |
| `archive/` | Hex-era builds: arena v4.1, the hex map painter, their tests. |

Assets: Quaternius, CC0 1.0 (https://quaternius.com).
