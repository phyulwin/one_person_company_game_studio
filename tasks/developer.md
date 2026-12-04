# Developer task

Owner: Developer (existing Herdr bottom-left pane; t14; roles/developer.md confirmed)
Status: DONE

## Inputs
- `brief.txt`
- `roles/developer.md`
- `output/design.md` after designer completion
- This task; `tasks/developer.md` replaces the older `tasks/development.md` name for this request

## Outputs
- `output/game/main.py`
- `output/game/requirements.txt`
- `output/game/README.md`
- Supporting source files in `output/game/` as needed

## Work
- Begin only after coordinator sets this task READY and verifies the saved design
- Implement the complete original Python/Pygame maze game from the brief and design
- Render with simple shapes/colors; no required external art or sound
- Include file-name comments at the top of full source files and explanatory comments for functions, classes, and logical blocks
- Use appropriate error handling; no regex-based text updates or code emojis

## Completion checks
- Launch using the README's exact PowerShell commands; record interpreter and dependency setup
- Title, gameplay, win, loss, and fresh restart operate correctly
- Arrows move through corridors; walls block player and all four moving enemies
- Every pellet reachable and collected once; regular 10, power 50, powered enemy 200 points
- Power expires after five seconds; another power pellet restarts timer; enemies visibly change color
- Three lives; one collision costs one life; position reset retains score and collection progress
- HUD includes score, lives, and remaining pellets; both result screens include final score
- Win requires all collectible types; result screens stop gameplay
- Enter from results resets score, lives, positions, pellets, maze, and power state
- Escape/window close exits from every screen
- `requirements.txt` lists Pygame; README includes installation, launch, and controls

## Handoff
- Coordinator verified designer task DONE and output/design.md exists; build released on 2026-12-03.
- Coordinator blocker (2026-12-03): Herdr sent the build request and a shorter retry to confirmed developer terminal t14, but both returned exactly `{"started":false,"status":"idle","turn":1}`. Reading the terminal shows both messages in the input area and no new worker turn; output/game/ remains empty. No explicit worker error was emitted. Existing session preserved; user intervention is needed to submit the pending input in t14. Once submitted, treat this as authorization to resume the build, set READY, and complete this existing task before QA starts.
- Record checks performed, commands, results, and any unverified behavior here
- Blocker resolved (2026-12-03): user submitted the pending input; coordinator confirmed t14 is working on the build and creating output/game/.venv. BUILD authorization is active.
- Save all outputs before changing this task's Status to DONE
- Use BLOCKED with the precise reason if completion is impossible
- Coordinator verifies files before releasing QA

## Developer completion evidence - 2026-12-03

- Saved `output/game/main.py`, `requirements.txt`, `README.md`, `verify_game.py`, `.gitignore`, and five rendered PNGs in `output/game/verification/`.
- Environment: `C:\ProgramData\anaconda3\python.exe`, Python 3.13.9; project `.venv`; Pygame 2.6.1 / SDL 2.28.4. Created with `python -m venv output/game/.venv` from the workspace root.
- Initial pip download encountered `[WinError 10013] An attempt was made to access a socket in a way forbidden by its access permissions`; authorized escalation installed Pygame successfully. From `output/game`, the README command `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` exited 0 with the dependency satisfied.
- Launched the README command `.\.venv\Scripts\python.exe main.py` from `output/game`; process remained running and Windows enumerated the `Lumen Vault` window. It is left open for QA.
- `.\.venv\Scripts\python.exe verify_game.py`: **15 tests passed**, exit 0, 0.233 seconds. The first run exposed floating-point residue at tile boundaries; fixed movement budget tolerance, then reran the complete suite successfully.
- Verified title/Enter, all arrow directions, buffered turns, immediate reversals, every player wall boundary, and 2,400 frames per enemy in both normal and powered modes without wall entry.
- Verified 183 reachable floor tiles, 168 regular and four power pellets, separate starts, single collection awards, 10/50/200 scoring, five-second expiry, timer refresh, palette changes, enemy respawn and cooldown, one-life deductions on simultaneous contact, and preservation of collected progress.
- Traversed the complete maze through real movement/update methods with enemies parked: WIN, 1,880 pellet points, zero collectibles remaining. Separate collision scenarios reached LOSS; both result restarts restored all required state. Result simulation froze; Escape and QUIT events exited all four states.
- Visually inspected `title.png`, `playing.png`, `power.png`, `win.png`, and `loss.png`: readable HUD, power countdown, distinct characters, complete result prompts and final scores, no clipped labels.
- **Unverified for QA:** physical desktop keystrokes, clicking the window close button, and a full human playthrough with active enemies. Windows automation reported `failed to activate captured window`; refreshed selection and retry reported `user input was detected in this window; call get_window_state before continuing`. No game-window input was injected; event-handler and rendered-surface checks above passed independently.
