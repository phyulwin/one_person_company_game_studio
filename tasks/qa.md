# Initial QA task

Owner: QA reviewer (existing Herdr bottom-right pane; t18; roles/qa.md confirmed)
Status: DONE

## Inputs
- `brief.txt`
- `roles/qa.md`
- `output/design.md`
- `output/game/`
- `tasks/developer.md` completion evidence

## Output
- `output/qa.md`
- Optional reproducible QA scripts/evidence in `output/qa/`; no game edits

## Work
- Begin only after coordinator sets this task READY and confirms the runnable build
- Test against the brief and design; distinguish observed gameplay, automated checks, and source inspection
- Record environment, exact commands, steps, expected/actual results, and PASS/FAIL/NOT TESTED for each check
- Record concrete defects with finding IDs and severity; if no defect, identify a concrete improvement supported by playtesting when available
- Preserve initial findings for comparison with the subsequent revision and retest

## Completion checks
- Documented installation and launch succeed; title and controls visible
- Arrow movement and walls; all four enemy movement rules; collectible reachability
- Pellet disappearance and one-time scoring: regular 10, power 50, powered enemy 200
- Five-second power expiry and timer renewal; enemy colors and collision behavior
- Enemy reset after powered contact; normal collision deducts exactly one life
- Initial three lives; score and collected pellets persist after life loss
- HUD score/lives/remaining pellets accurate
- Both win and loss reached; final scores correct; gameplay stopped
- Enter from each result fully resets maze, collectibles, positions, lives, score, and active power
- Escape and window close tested from title, gameplay, win, and loss screens
- Actionable evidence sufficient for coordinator to assign at least one QA-requested developer revision

## Handoff
- Coordinator released REVIEW on 2026-12-03 after developer marked DONE and required game files were verified; pay particular attention to desktop input/exit checks left unverified by developer.
- Save the report before changing this task's Status to DONE
- Use BLOCKED and record the reason if the game cannot be run
- Leave implementation changes to developer; await `tasks/retest.md` after revision

## QA completion evidence - 2026-12-03
- Saved `output/qa.md` and reproducible QA script `output/qa/qa_verification.py`.
- Ran `.\.venv\Scripts\python.exe verify_game.py` from `output/game` -> 15/15 passed (0.259s).
- Ran `.\output\game\.venv\Scripts\python.exe output\qa\qa_verification.py` -> verified all 4 sentinel AI rules, frightened fleeing, final-1.5s 6 Hz flash, 7-seed active-enemy playtests (6/7 wins, 1 loss), live-window `WM_CLOSE` and `WM_KEYDOWN(VK_ESCAPE)` clean exits (`0`) on `TITLE`, and documented `QA-001`, `QA-002`, and `QA-003` (including sandbox desktop input limitation).
