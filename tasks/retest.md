# QA revision retest

Owner: QA reviewer (existing terminal t18)
Status: DONE

## Inputs
- `roles/qa.md`, `brief.txt`, `output/qa.md`, `tasks/revision.md`
- Revised `output/game/`, including verification images and acceptance checks.
- Revision is DONE; developer reports 17 passing tests.

## Required checks
- QA-002: Independently reproduce wins on a final power pellet and a regular pellet while powered; verify no active power HUD or frightened enemies on victory, correct final score, stopped simulation, and full Enter restart.
- QA-001: Verify title hazard guidance and nonfatal life-loss feedback; feedback expires after 1.2 seconds without blocking movement. Confirm exactly one life deducted, starting positions restored, and score/pellet progress retained.
- Rerun existing acceptance checks and inspect revised screenshots. Record exact commands and observed results; distinguish simulated events from physical desktop input.
- Use assertions for corrected behavior; the initial reproduction script merely printed the old power-timer observation.

## Outputs and handoff
- Append a dated retest section to `output/qa.md`; preserve all original findings and report PASS/FAIL per finding, evidence, and unresolved limitations.
- Optional new reproducible scripts in `output/qa/`; do not edit game code.
- Mark this task DONE after saving results, or BLOCKED with the exact error.

## Retest completion evidence - 2026-12-03
- Appended dated retest results to `output/qa.md` preserving all original findings intact.
- Updated `output/qa/qa_verification.py` with independent assertions for QA-001 and QA-002.
- Ran `Set-Location 'output\game'; .\.venv\Scripts\python.exe verify_game.py`: 17/17 tests passed in 0.301s (exit 0).
- Ran `.\output\game\.venv\Scripts\python.exe output\qa\qa_verification.py`: all checks passed (exit 0), including QA-001 (title guidance + non-blocking 1.2s notice + expiry), QA-002 (final power pellet & powered regular pellet wins clearing power HUD/enemies, frozen simulation, full Enter restart), AI/flash checks, 7-seed active-enemy playtest (6/7 wins), and live `main.py` window `WM_CLOSE` / `WM_KEYDOWN(VK_ESCAPE)` exits (`0`) on `TITLE`.
- Visually inspected `title.png`, `life_lost.png`, `life_notice_expired.png`, `win_final_power.png`, and `win_final_regular.png`.
- Remaining environmental limitation: physical desktop keystrokes and mouse close on `PLAYING`/`WIN`/`LOSS` could not be tested in the sandboxed window station.
