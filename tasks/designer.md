# Designer task

Owner: Designer (existing Herdr top-right pane; t17; roles/designer.md confirmed)
Status: DONE

## Inputs
- `brief.txt`
- `roles/designer.md`
- This task; `tasks/designer.md` replaces the older `tasks/design.md` name for this request

## Output
- `output/design.md`

## Work
- Original title, simple shape-based characters, colors, and screen layouts
- Rectangular tile map, legend, exact separate player/four-enemy starts, regular and power pellet placement
- Reachability assessment from the player's starting tile
- Precise movement, enemy decisions, collision, scoring, timer, lives, and restart rules from the brief

## Completion checks
- One maze; all pellets reachable; walls block player and all four enemies
- Title screen; Enter starts; arrows move; Escape/window close exits on every screen
- HUD: score, lives, remaining collectibles
- Regular pellet 10 points; power pellet 50 points; five-second renewable power timer
- Powered enemy contact: 200 points and enemy reset; visible powered enemy colors
- Three initial lives; normal collision loses only one life and resets positions while retaining score and collected pellets
- Win after all regular/power pellets; loss after last life; final score on both screens
- Enter on either result resets maze, pellets, positions, three lives, zero score, and power state
- Saved design sufficient for implementation with no external artwork or audio

## Handoff
- Save output before changing this task's Status to DONE
- Add completion notes and reachability evidence here
- Use BLOCKED with the precise reason if completion is impossible
- Coordinator verifies output before releasing developer

### Completion Notes
- Saved full game specification to `output/design.md` for **Lumen Vault** (original title, Pip explorer + 4 distinct shape-based Vault Sentinels: Crimson Gear, Amber Prism, Violet Coil, Teal Rook).
- Defined `21 x 17` rectangular tile map (`32 x 32` px tiles + `64 px` top HUD, `672 x 608` window), complete tile legend, exact separate spawn tiles (`P=(10,15)`, `1=(9,7)`, `2=(11,7)`, `3=(9,9)`, `4=(11,9)`), `168` regular pellets (`.`, 10 pts), and `4` power pellets (`O`, 50 pts + renewable `5.0 s` timer).
- Documented screen states (`TITLE`, `PLAYING`, `WIN`, `LOSS`), HUD fields (`SCORE`, `PELLETS`, `LIVES`, `POWER`), arrow-key grid-aligned movement, wall blocking, intersection AI, powered enemy colors/flashing (`#2563EB` / `#93C5FD`) + `200`-pt contact reset, single-life-loss collision guard, and full `Enter` restart / `Escape` & window-close exit rules.

### Reachability Evidence
- Verified programmatically via 4-directional BFS from `P = (10, 15)` on the `21 x 17` map in `output/design.md`:
  - Total tiles: `357` (`174` wall `#`, `183` walkable).
  - Reachable walkable tiles from `P`: `183 / 183` (`100%`, unreachable set = empty).
  - All `168` regular pellets (`.`) and all `4` power pellets (`O` at `(1,1)`, `(19,1)`, `(1,13)`, `(19,13)`) are reachable from `P`.
  - Enemy starting tile BFS distances from `P`: `1` at `13`, `2` at `13`, `3` at `7`, `4` at `7`.
  - Dead-end walkable tiles (degree `<= 1`): `0`.
