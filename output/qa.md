# QA Report — Lumen Vault

**Reviewer:** QA Reviewer (`roles/qa.md`)  
**Date:** 2026-12-03  
**Build Tested:** `output/game/main.py`, `output/game/requirements.txt`, `output/game/README.md`, `output/game/verify_game.py`  
**Reference Specs:** `brief.txt`, `output/design.md`, `tasks/developer.md`, `tasks/qa.md`  

---

## 1. Environment & Verification Commands

- **OS / Shell:** Windows (PowerShell 5.1 sandboxed session)
- **Interpreter & Packages:** `output/game/.venv/Scripts/python.exe` (Python `3.13.9`, `pygame==2.6.1`, SDL `2.28.4`)
  - Verified via `.\output\game\.venv\Scripts\python.exe -m pip show pygame` -> `Name: pygame`, `Version: 2.6.1`.
  - Real SDL display probe (`.\.venv\Scripts\python.exe -c "import pygame, main; ..."` without `SDL_VIDEODRIVER=dummy`) -> `Driver: windows Size: (672, 608)`.
- **Developer Suite Run (Automated, `SDL_VIDEODRIVER=dummy`):**
  - `Set-Location 'output\game'; .\.venv\Scripts\python.exe verify_game.py` -> **15 / 15 tests passed** in `0.259s` (`OK`, exit `0`).
- **Independent QA Script Run (`output/qa/qa_verification.py`, Automated + Live Window):**
  - `.\output\game\.venv\Scripts\python.exe output\qa\qa_verification.py` -> **All checks passed** (exit `0`):
    - Verified all 4 sentinel AI rules, frightened fleeing, and final-`1.5s` `6 Hz` flash (`#2563EB` / `#93C5FD`).
    - Reproduced `QA-002` (`WIN` reached on last power pellet leaves `power_timer=5.0s` active until `Enter` restart).
    - Ran active-enemy full-game playtests across 7 seeds (`1, 2, 3, 7, 42, 100, 4680`): **6/7 wins** (`WIN` scores `2,080–2,480`, `67.4s–85.8s`, `1–3` powered sentinels eaten) and **1/7 loss** (`Seed 2`: `LOSS`, score `1,840`, `60` pellets remaining, `54.5s`, `3` sentinels eaten).
    - Verified live `main.py` window (`FindWindowW(None, "Lumen Vault")`, real `windows` SDL driver) exits with code `0` on Win32 `WM_CLOSE` and Win32 `WM_KEYDOWN(VK_ESCAPE, lParam=0x00010001)` from `TITLE`.
- **Visual Inspection:** Inspected all 5 rendered PNGs in `output/game/verification/` (`title.png`, `playing.png`, `power.png`, `win.png`, `loss.png`).

---

## 2. Verification Matrix (Evidence Classification)

Evidence labels used below:
- **Observed (Visual / Live Window):** Directly observed in rendered PNG screenshots or live `main.py` OS process/window behavior.
- **Automated:** Executed via `verify_game.py` or `output/qa/qa_verification.py` using `main.Game` / `main.Actor` / Pygame event & update APIs.
- **Source Inspection:** Verified by reading `output/game/main.py`, `README.md`, and `requirements.txt`.
- **Not Tested:** Could not be executed in the current environment (documented explicitly).

| Check | Method | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- |
| Installation & dependency spec | Source Inspection + Automated (`pip show pygame`) | `requirements.txt` lists Pygame; `README.md` gives PowerShell setup/launch/controls; `.venv` has Pygame | `requirements.txt` lists `pygame==2.6.1`; `README.md` documents exact `.venv` commands & controls; `pip show pygame` confirms `2.6.1` | **PASS** |
| Real window launch & title screen visual | Observed (Live Window + `title.png`) | `main.py` opens `672x608` window titled `Lumen Vault`; title, shapes, and controls visible | `Driver: windows Size: (672, 608)`; `FindWindowW` located `Lumen Vault`; `title.png` shows title, Pip, 4 sentinels, scoring legend, `Arrow Keys: Move \| Esc: Exit`, and `Press ENTER to Start Game` | **PASS** |
| Enter starts game from Title | Automated (`verify_game.py`) + Source Inspection | `K_RETURN` or `K_KP_ENTER` transitions `TITLE` -> `PLAYING` with fresh state | Confirmed `TITLE` freezes `elapsed == 0` until `Enter`, then enters `PLAYING` with fresh state | **PASS** |
| Arrow movement, buffered turns, reversals, wall blocking | Automated (`verify_game.py`) | Arrow keys move along open corridors, buffer turns to next open tile, reverse mid-edge, and block on all `#` wall edges | All 4 directions, buffered turn, mid-edge reversal, and every walkable-to-wall boundary tested and blocked cleanly | **PASS** |
| Maze layout, reachability, separate starts | Automated (`verify_game.py`) | 1 maze (`21x17`), 183 walkable tiles all reachable from `P=(10,15)`, 168 `.` + 4 `O`, distinct starts for `P` and `1..4` | Verified 183/183 BFS reachable, 168 regular + 4 power pellets, 5 distinct start tiles, closed `#` outer border | **PASS** |
| Four enemy movement & AI rules | Automated (`verify_game.py` + `qa_verification.py`) | Walls block all 4 enemies; Crimson Gear chases `<=8`, Amber Prism targets 2-ahead `<=8`, Violet Coil flanks `3<dist<=8` / direct `<=3`, Teal Rook chases `<=5`; powered mode flees | 2,400 frames/enemy normal & powered stayed on walkable tiles; `qa_verification.py` confirmed all 4 target behaviors, dist>5 random fallback, and powered flee | **PASS** |
| Pellet disappearance & one-time scoring | Automated (`verify_game.py`) + Visual (`playing.png`) | Regular = 10 pts, Power = 50 pts; collected pellets disappear and award points once | Verified `collect_pellet()` pops `self.pellets` and replaces tile with `_`; duplicate calls award 0 | **PASS** |
| Power duration (5s), renewal, appearance & flash | Automated (`verify_game.py` + `qa_verification.py`) + Visual (`power.png`) | Power lasts 5.0s, resets to 5.0s on another `O`, enemies turn blue (`#2563EB`) and flash `#93C5FD` at 6 Hz in final 1.5s, then revert | `verify_game.py` verified 5.0s expiry (100x0.05s) and refresh (`1.2s -> 5.0s`); `qa_verification.py` verified 300x(1/60s) expiry and `#2563EB`/`#93C5FD` flash; `power.png` shows blue sentinels + HUD countdown bar | **PASS** |
| Powered enemy contact & normal life-loss collision | Automated (`verify_game.py`) | Powered contact adds 200 pts and resets only that sentinel with 0.5s cooldown; normal contact deducts 1 life (even on simultaneous overlap), resets positions, preserves score/pellets | Confirmed 200 pts + single-enemy reset + 0.5s cooldown immunity; confirmed simultaneous 4-enemy overlap deducts exactly 1 life, resets positions, keeps score/pellets | **PASS** |
| HUD accuracy (score, lives, remaining pellets) | Visual (`playing.png`, `power.png`) + Source Inspection | HUD displays current score, lives, remaining pellets, and power timer when active | `playing.png` shows `SCORE: 0`, `PELLETS: 172`, `LIVES: 3` (+ 3 icons); `power.png` adds `POWER: 4.8s` + bar | **PASS** |
| Win & loss conditions, final score, frozen simulation | Automated (`verify_game.py` + `qa_verification.py`) + Visual (`win.png`, `loss.png`) | Clearing all 172 pellets triggers `WIN`; 0 lives triggers `LOSS`; final score shown; simulation stops | Reached `WIN` (1,880 parked; 2,080–2,480 active enemies) and `LOSS` (730 scripted; 1,840 active enemies); `update()` freezes on `WIN`/`LOSS`. **See QA-002** for `POWER` HUD leak on powered `WIN` | **PASS (with QA-002 note)** |
| Restart via Enter from Win and Loss | Automated (`verify_game.py` + `qa_verification.py`) | Enter resets maze, all 172 pellets, positions, 3 lives, score 0, power 0.0 | Verified `K_RETURN` from `LOSS` and `K_KP_ENTER` / `K_RETURN` from `WIN` (including powered `WIN`) restore full initial state | **PASS** |
| Escape & window close from all 4 screens | Automated (`verify_game.py`) + Observed Live Window (`qa_verification.py` on `TITLE`) | `Escape` and window close (`X`) exit cleanly from `TITLE`, `PLAYING`, `WIN`, `LOSS` | Automated `handle_event` passes for `QUIT` and `K_ESCAPE` on all 4 screens; live `main.py` window exited `0` on `WM_CLOSE` and `WM_KEYDOWN(VK_ESCAPE)` from `TITLE` | **PARTIAL** (live desktop `PLAYING`/`WIN`/`LOSS` not interactively tested) |
| Physical desktop keyboard play & mouse close (`X`) | **Not Tested** | Physical arrow taps/holds, `Enter`, `Esc`, and clicking `X` on desktop window work cleanly | Sandboxed terminal session has an isolated window station (`GetClientRect=(0,0)`), preventing interactive desktop visual play and mouse/physical keystroke testing | **NOT TESTED** |

---

## 3. Initial Findings (Preserved for Revision & Retest)

### QA-001 (Minor — Playtest UX & Feedback): Instantaneous life-loss reset with no visual cue, plus missing threat explanation on Title screen
- **Category:** Usability / Playability Improvement (supported by code inspection and playtesting)
- **Locations:** `output/game/main.py` (`resolve_collisions` lines 236–247; `draw` lines 373–388)
- **Steps to Reproduce:**
  1. Launch `main.py`, review the `TITLE` screen (`output/game/verification/title.png`), and press `Enter` to start.
  2. Navigate into any normal (non-powered) sentinel while having `2` or `3` lives left.
- **Expected Result:**
  - On `TITLE`, a new player can tell at a glance that normal colored sentinels are dangerous (cost a life) while powered blue sentinels are safe (`200 pts`).
  - On losing a life during active 60 FPS gameplay, the player receives clear visual feedback (e.g., a brief non-blocking `"LIFE LOST"` HUD/maze notice or spawn ring flash on Pip) so the sudden reset back to `(10, 15)` is immediately legible.
- **Actual Result:**
  - `title.png` shows Pip and the 4 colored sentinels in a row plus `"Three lives. Four sentinels. One vault."` and `"200 pts"` next to a blue sentinel, but never states that normal sentinels cost a life on contact.
  - On non-fatal enemy contact, `resolve_collisions()` silently decrements `self.lives` and instantaneously teleports Pip to `(10, 15)` and all 4 sentinels to their spawns within a single `16.7 ms` frame (`dt`), with no visual hit cue or message. (Additionally, `self.desired` clears to `STILL`, and because held keys are not polled after respawn, a player holding an arrow key must release and re-press it to move.)
- **Actionable Recommendation:**
  - Add a brief **non-blocking** respawn notice/flash timer (e.g., `1.2 s` banner `"LIFE LOST — N LIVES LEFT"` or pulse ring around Pip after life loss) without delaying immediate movement or position reset so existing automated tests continue to pass.
  - Add a concise cue on the `TITLE` screen clarifying normal sentinels vs. powered sentinels (e.g., `"Avoid colored sentinels  |  Eat blue sentinels during power"`).

---

### QA-002 (Minor — Visual State Defect): Active `POWER` countdown bar and frightened blue sentinels remain displayed on the `WIN` screen when winning while powered
- **Category:** Functional / Visual Defect
- **Locations:** `output/game/main.py` (`collect_pellet` lines 223–226; `draw_world` lines 358–361)
- **Steps to Reproduce:**
  1. Play until only one pellet remains (for example, one of the four power pellets `O` at `(1, 1)`, or any regular pellet while `power_timer > 0`).
  2. Collect that final pellet (`qa_verification.py::test_win_while_powered_state` reproduces this deterministically).
- **Expected Result:**
  - Entering `WIN` stops gameplay cleanly; neither an active `POWER: 5.0s` countdown bar nor frightened blue enemies should appear as if a power effect is active on the victory screen.
- **Actual Result:**
  - `self.state` transitions to `"WIN"` while `self.power_timer` remains `5.0` (observed `WIN` with `power_timer=5.0s`). `draw()` calls `draw_world()`, which still renders `POWER: 5.0s`, the cyan progress bar in the HUD, and blue frightened sentinels behind the translucent `WIN` veil (`alpha=218`). (Pressing `Enter` still resets `power_timer` to `0.0`.)
- **Actionable Recommendation:**
  - Reset `self.power_timer = 0.0` upon entering `"WIN"` in `collect_pellet()` (or gate the HUD `POWER:` bar and powered enemy rendering on `self.state == "PLAYING"`).

---

### QA-003 (Info — Verification & Coverage Note): `verify_game.py` AI/flash test gaps and sandboxed desktop input limitation
- **Observed:**
  1. `output/game/verify_game.py` verifies wall avoidance for enemies (`test_four_enemies_move_without_entering_walls`) and start/end power palette, but does not assert the four distinct sentinel AI targeting rules, frightened fleeing, or the final-`1.5s` `6 Hz` flash (`#93C5FD` / `#2563EB`). QA independently verified all three in `output/qa/qa_verification.py`.
  2. Inside this sandboxed session, `main.py` launches with the real `windows` SDL driver (`672x608`) and exits `0` on `WM_CLOSE` and `WM_KEYDOWN(VK_ESCAPE)` on `TITLE`, but the sandboxed window station reports `GetClientRect=(0, 0)`, so physical human keystrokes (`Arrow` holds/taps, `Enter`, `Escape`) and mouse `X` close clicks across `PLAYING`, `WIN`, and `LOSS` could not be observed interactively.

---

## 4. QA Decision & Next Step

- **Playable Build Assessment:** All core brief mechanics (maze, controls, scoring, 5s power-up, 3 lives, win/loss, restart, and README/requirements) function reliably and passed both the 15-test developer suite and 7-seed active-enemy playtests.
- **Actionable Revision Requested:** Recommend assigning developer revision to address **QA-002** (clear/hide active power indicator on `WIN`) and **QA-001** (non-blocking life-loss visual feedback + title screen sentinel hazard clarity), optionally adding the AI/flash checks from **QA-003** to `verify_game.py`.
- **Retest Readiness:** Initial findings above are preserved intact; awaiting `tasks/revision.md` and `tasks/retest.md` from the coordinator.


---

## 5. Retest Results — 2026-12-03

**Retest Trigger:** `tasks/revision.md` (`DONE`) and `tasks/retest.md` (`READY`)  
**Revised Build Reviewed:** `output/game/main.py`, `output/game/verify_game.py`, `output/game/README.md`, and `output/game/verification/*.png`  

### Retest Commands & Observed Results
1. **Developer Acceptance Suite (Automated, `SDL_VIDEODRIVER=dummy`):**
   - Command: `Set-Location 'output\game'; .\.venv\Scripts\python.exe verify_game.py`
   - Result: **17 / 17 tests passed** in `0.301s` (`OK`, exit `0`).
2. **Independent QA Retest Suite (`output/qa/qa_verification.py`, Automated + Live Window):**
   - Command: `.\output\game\.venv\Scripts\python.exe output\qa\qa_verification.py`
   - Result: **All checks passed** (exit `0`):
     - `PASS: AI target rules, frightened flee, and final-1.5s 6 Hz flash`
     - `PASS: QA-002 powered wins (final power & powered regular) clear power, freeze simulation, and restart`
     - `PASS: QA-001 title hazard guidance, non-blocking 1.2s life-loss feedback, and expiry`
     - `PASS: Active-enemy playtest completed (6/7 wins)`
     - `PASS: Live window WM_CLOSE exit=0, WM_KEYDOWN(VK_ESCAPE) exit=0`
3. **Visual Screenshot Inspection (`output/game/verification/`):**
   - `title.png`: Verified clear red/cyan sentinel hazard lines (`"Colored sentinels cost a life on contact."` and `"Powered blue sentinels are safe: 200 pts."`) above `"Press ENTER to Start Game"` with no overlap.
   - `life_lost.png`: Verified HUD displays `LIFE LOST - 2 LIVES LEFT` in `#F87171` at `(18, 40)`, `LIVES: 2` with 2 cyan icons, `SCORE: 10`, `PELLETS: 171`, and reset actor positions.
   - `life_notice_expired.png`: Verified HUD restores `LUMEN VAULT` after `1.2 s` expiry while Pip progressed rightward (`SCORE: 60`, `PELLETS: 166`).
   - `win_final_power.png` & `win_final_regular.png`: Verified `VAULT CLEARED! YOU WIN!`, `Final Score: 1,880`, `Pellets remaining: 0`, and no `POWER:` countdown or progress bar in the HUD behind the victory overlay.

### Finding-by-Finding Retest Disposition

| Finding ID | Retest Checks Performed | Evidence Type | Retest Status |
| :--- | :--- | :--- | :--- |
| **QA-001** | Verified title hazard guidance text, simultaneous nonfatal collision deducting 1 life (`lives: 3 -> 2`), position reset, preserved score/pellets, `1.2 s` HUD notice (`LIFE LOST - 2 LIVES LEFT`), immediate movement on next `0.05 s` frame during feedback, and clean expiry back to `LUMEN VAULT` at `1.2 s`. | Automated (`verify_game.py` + `qa_verification.py`) + Observed Visual (`title.png`, `life_lost.png`, `life_notice_expired.png`) + Source Inspection | **PASS (Resolved)** |
| **QA-002** | Reproduced both victory paths (`(1, 1)` final power pellet and `(9, 15)` regular pellet while `power_timer = 3.2 > 0`). Asserted `power_timer == 0.0`, `life_notice_timer == 0.0`, `state == "WIN"`, `score == 1880`, `len(pellets) == 0`, frozen `update(0.05)`, absent HUD power bar (`NAVY` at `(370, 46)`), and full `Enter` (`K_RETURN` / `K_KP_ENTER`) restart. | Automated (`verify_game.py` + `qa_verification.py`) + Observed Visual (`win_final_power.png`, `win_final_regular.png`) + Source Inspection | **PASS (Resolved)** |
| **QA-003** | Live `main.py` window (`windows` SDL driver) exited `0` on `WM_CLOSE` and `WM_KEYDOWN(VK_ESCAPE)` from `TITLE`. Physical desktop keystrokes (`Arrow` holds/taps, `Enter`, `Escape`) and mouse `X` close on `PLAYING`, `WIN`, and `LOSS` remain unverified in the sandboxed terminal session (`GetClientRect=(0, 0)`). | Observed Live Window (`TITLE` exit) + Automated simulation (`PLAYING`/`WIN`/`LOSS`) + Limitation (`NOT TESTED` for physical desktop input) | **PARTIAL / Unresolved Environmental Limitation** |

### Final QA Sign-Off
- Both actionable revision findings (**QA-001** and **QA-002**) are **PASS** on independent retest.
- **Unresolved Limitation:** Physical desktop keyboard play and mouse window-close clicks across `PLAYING`, `WIN`, and `LOSS` cannot be exercised inside the sandboxed terminal window station and require human desktop spot-check if desired outside the sandbox.
