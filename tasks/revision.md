# Developer revision

Owner: Developer (existing terminal t14)
Status: DONE

## Inputs
- `brief.txt`, `output/design.md`, `output/qa.md`, `output/game/`
- Follow `roles/developer.md`; initial BUILD and REVIEW are DONE.

## Findings and required changes
- QA-002: Winning while powered leaves the active POWER display and blue enemies frozen behind the victory overlay. Clear the power effect on entering WIN, or restrict its rendering to PLAYING; preserve final score and restart behavior.
- QA-001: Nonfatal life loss resets positions without feedback; title does not explain dangerous versus powered enemies. Add a brief non-blocking life-loss notice or spawn flash and a concise title explanation. Movement must remain available immediately; preserve one-life deduction, score, pellets, and position reset.

## Outputs and verification
- Update `output/game/` and relevant checks/documentation.
- Verify final power-pellet and powered regular-pellet wins, clean restart, nonfatal collision feedback and expiry, simultaneous collisions, and immediate movement during feedback.
- Inspect revised title, feedback, and victory rendering; rerun the existing acceptance suite.
- Keep initial findings in `output/qa.md` unchanged for QA retest.

## Handoff
- Record changes, exact commands, results, and limitations here; mark DONE after saving outputs.
- If blocked, record the precise error and mark BLOCKED.

## Revision evidence - 2026-12-03

- QA-002: Winning clears power and transient life-loss feedback before the victory overlay; final score and restart behavior remain intact.
- QA-001: Added a 1.2-second non-blocking life-loss HUD notice and title guidance explaining dangerous colored sentinels versus safe powered blue sentinels; updated README.
- Exact verification command, run from `output/game`: `.\.venv\Scripts\python.exe verify_game.py`.
- Result: **17/17 tests passed**, exit 0, 0.296 seconds (Python 3.13.9, Pygame 2.6.1).
- Added regression coverage for final-power-pellet and powered-regular-pellet wins, cleared power HUD, final score, fresh restarts, simultaneous collisions costing one life, preserved score/pellets/positions, immediate arrow movement during feedback, and notice expiry at 1.2 seconds.
- Inspected regenerated `verification/title.png`, `life_lost.png`, `life_notice_expired.png`, `win_final_power.png`, and `win_final_regular.png`: clear text, unobstructed counters, expired notice removed, and no active power display on victory.
- Initial `output/qa.md` preserved byte-for-byte: SHA256 before/after `0FD4C5B63AF3C99AFBB90D3EFA4EF692519D33A09661E113110E35D7E605AB8F`.
- Limitation: revision verified through simulated events and rendered surfaces; physical desktop input was not retested. No blockers; ready for independent QA retest.
