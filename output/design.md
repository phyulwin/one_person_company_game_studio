# Lumen Vault — Game Design Document

## 1. Overview & Original Concept

- **Title:** **Lumen Vault**
- **Genre:** Single-player, top-down 2D arcade maze game
- **Target Stack:** Python 3 + Pygame (100% procedural shapes and colors; no external image, font-file, or audio assets)
- **Window Size:** `672 x 608` pixels (`21 x 17` tile maze at `32 x 32` px per tile, plus a `64` px top HUD bar)
- **Frame Rate:** `60 FPS` (`dt` clamped to `<= 0.05` s)

### Characters (Original Shape-Based Designs)

All characters are drawn purely with `pygame.draw` primitives (`circle`, `polygon`, `rect`, `line`) on a `32 x 32` tile grid:

1. **Pip (Player):**
   - **Visual:** Luminous Cyan (`#22D3EE`) circular body (radius `12` px) with a Gold (`#FEF08A`) directional visor/chevron pointing in the current facing direction and two dark eyes (`#0F172A`).
   - **Role:** Vault runner navigating the corridors to collect every lumen pellet while evading or neutralizing the four Vault Sentinels.

2. **The Four Vault Sentinels (Enemies):**
   - **1 — Crimson Gear:**
     - **Normal Visual:** Red (`#EF4444`) octagon with a Dark Crimson (`#991B1B`) inner diamond and directional eyes.
     - **Behavior:** Direct stalker — favors paths toward Pip's current tile when within Manhattan distance `<= 8`.
   - **2 — Amber Prism:**
     - **Normal Visual:** Orange-Amber (`#F97316`) hexagon with a Burnt Orange (`#9A3412`) inner ring and directional eyes.
     - **Behavior:** Ambusher — favors paths toward `2` tiles ahead of Pip's facing direction when within Manhattan distance `<= 8`.
   - **3 — Violet Coil:**
     - **Normal Visual:** Violet (`#A855F7`) pentagon/shield with a Deep Purple (`#581C87`) inner core and directional eyes.
     - **Behavior:** Flanker — targets a lateral offset `(player_tx + 2*dy, player_ty - 2*dx)` when `3 < dist <= 8`, or Pip's tile when `dist <= 3`.
   - **4 — Teal Rook:**
     - **Normal Visual:** Teal (`#14B8A6`) chamfered square with a Deep Teal (`#115E59`) inner block and directional eyes.
     - **Behavior:** Patrol opportunist — patrols randomly unless Pip enters close range (Manhattan distance `<= 5`), then pursues Pip's tile.
   - **Powered-Up Visual (All 4 Sentinels while `power_timer > 0`):**
     - Turn **Electric Blue (`#2563EB`)** with a **Pale Ice (`#BFDBFE`)** inner ring and a flat/wavy worried mouth line so the player can immediately tell contact is safe.
     - During the final `1.5` seconds (`0 < power_timer <= 1.5`), flash between `#2563EB` and `#93C5FD` at `6 Hz` to signal the effect is about to expire.

---

## 2. Color Palette & Rendering Spec

- **Window / Maze Floor:** Deep Slate `#0B1020` `(11, 16, 32)`
- **HUD Background:** Midnight Navy `#111827` `(17, 24, 39)` with a `2 px` `#1F2937` bottom border
- **Wall Tiles (`#`):** Steel Indigo `#1E3A5F` `(30, 58, 95)` filled `32 x 32` rect with an inset `2 px` Cyan-Blue `#38BDF8` `(56, 189, 248)` border (radius `4 px`)
- **Regular Pellet (`.`):** Warm Ivory `#FDE68A` `(253, 230, 138)` centered circle, radius `4 px`
- **Power Pellet (`O`):** Radiant Gold `#F59E0B` `(245, 158, 11)` outer circle pulsing radius `7–9 px` with a `#FEF3C7` inner core (radius `4 px`)
- **Text:** Default Pygame system font (`pygame.font.SysFont(None, size)`), Crisp White `#F8FAFC`, Accent Cyan `#22D3EE`, Gold `#FBBF24`, Alert Red `#F87171`, Victory Emerald `#34D399`.

---

## 3. Maze Layout, Legend & Coordinates

### Dimensions & Origin
- **Grid:** `21` columns (`x = 0..20`) by `17` rows (`y = 0..16`).
- **Pixel Mapping:** Tile `(tx, ty)` occupies `x in [tx * 32, (tx + 1) * 32)` and `y in [64 + ty * 32, 64 + (ty + 1) * 32)`.
- **Tile Center:** `(tx * 32 + 16, 64 + ty * 32 + 16)`.

### Tile Legend
| Symbol | Meaning | Walkable? | Collectible Points |
| :---: | :--- | :---: | :---: |
| `#` | Solid Wall (blocks player & all enemies) | No | — |
| `.` | Corridor with Regular Pellet | Yes | `10` |
| `O` | Corridor with Power Pellet | Yes | `50` (+ `5.0 s` power) |
| `P` | Player (`Pip`) Starting Tile (no pellet) | Yes | — |
| `1` | Enemy 1 (`Crimson Gear`) Start Tile (no pellet) | Yes | — |
| `2` | Enemy 2 (`Amber Prism`) Start Tile (no pellet) | Yes | — |
| `3` | Enemy 3 (`Violet Coil`) Start Tile (no pellet) | Yes | — |
| `4` | Enemy 4 (`Teal Rook`) Start Tile (no pellet) | Yes | — |
| `_` | Empty Walkable Floor (vault vestibule, no pellet) | Yes | — |

### Tile Map (`21 x 17`)

```text
#####################
#O....#.......#....O#
#.###.#.#####.#.###.#
#...................#
#.#.###.#.#.#.###.#.#
#.#.....#.#.#.....#.#
#.#####.#...#.#####.#
#.....#._1_2_.#.....#
###.#.#.#####.#.#.###
#...#..._3_4_...#...#
#.#####.#...#.#####.#
#.......#.#.#.......#
#.###.###.#.###.###.#
#O..#...........#..O#
#.#.#.####.####.#.#.#
#.........P.........#
#####################
```

### Exact Starting Coordinates & Collectible Counts
- **Player (`P`):** `(10, 15)`
- **Enemy 1 (`1` — Crimson Gear):** `(9, 7)` (initial facing: `LEFT`)
- **Enemy 2 (`2` — Amber Prism):** `(11, 7)` (initial facing: `RIGHT`)
- **Enemy 3 (`3` — Violet Coil):** `(9, 9)` (initial facing: `LEFT`)
- **Enemy 4 (`4` — Teal Rook):** `(11, 9)` (initial facing: `RIGHT`)
- **Power Pellets (`O`):** `4` total at `(1, 1)`, `(19, 1)`, `(1, 13)`, `(19, 13)`
- **Regular Pellets (`.`):** `168` total
- **Total Collectibles:** `172` (`168 * 10 + 4 * 50 = 1,880` points from pellets alone)

### Reachability Verification
From player starting tile `P = (10, 15)` using 4-directional orthogonal movement (`UP`, `DOWN`, `LEFT`, `RIGHT`) across non-`#` tiles:
- Total tiles: `357` (`174` wall `#`, `183` walkable).
- BFS from `(10, 15)` reaches **`183 / 183` walkable tiles (`100%`)**, including all `168` regular pellets, all `4` power pellets, and all `4` enemy starting tiles (`1` at BFS dist `13`, `2` at `13`, `3` at `7`, `4` at `7`).
- Dead-end count: `0` (every walkable tile has degree `>= 2`).
- Outer boundary (`x = 0`, `x = 20`, `y = 0`, `y = 16`) is completely walled (`#`).

---

## 4. Screens & Controls

### Game States
1. `TITLE` — Title & controls screen
2. `PLAYING` — Active maze gameplay
3. `WIN` — Victory screen (all 172 pellets collected)
4. `LOSS` — Game Over screen (all 3 lives lost)

### Global Controls (All Screens)
- **Window Close Button (`pygame.QUIT`)** or **`Escape` (`pygame.K_ESCAPE`):** Exits the application cleanly from any screen (`TITLE`, `PLAYING`, `WIN`, `LOSS`).

### Title Screen (`TITLE`)
- Displays:
  - Title: **LUMEN VAULT**
  - Visual showcase of Pip, the 4 Sentinels, Regular Pellet (`10 pts`), Power Pellet (`50 pts`, `5s` power), and Powered Sentinel (`200 pts`)
  - Controls summary: `Arrow Keys: Move` | `Enter: Start Game` | `Esc: Exit`
- **Action:** Pressing `Enter` (`K_RETURN` or `K_KP_ENTER`) initializes a fresh game and transitions to `PLAYING`.

### Gameplay HUD (`PLAYING`, Top `64 px`)
- **Left:** `SCORE: <score>`
- **Center:** `PELLETS: <remaining>` (starts at `172`, decrements on each collection) plus a visible `POWER: <seconds>s` indicator bar/text whenever `power_timer > 0`.
- **Right:** `LIVES: <lives>` (integer + mini Pip icons, starts at `3`).

### Win & Loss Screens (`WIN`, `LOSS`)
- Gameplay simulation stops immediately upon entering `WIN` or `LOSS` (no further movement, collisions, or timer updates).
- **`WIN` displays:** `"VAULT CLEARED! YOU WIN!"`, **Final Score**, and prompt `"Press ENTER to Play Again  |  ESC to Exit"`.
- **`LOSS` displays:** `"OUT OF LIVES — GAME OVER"`, **Final Score**, remaining pellets count, and prompt `"Press ENTER to Play Again  |  ESC to Exit"`.
- **Restart (`Enter` on `WIN` or `LOSS`):** Pressing `K_RETURN` or `K_KP_ENTER` calls `reset_game()` and enters `PLAYING`, restoring:
  - Original maze with all `168` regular pellets and `4` power pellets
  - Player at `(10, 15)` stationary and all 4 enemies at `(9,7)`, `(11,7)`, `(9,9)`, `(11,9)`
  - `lives = 3`
  - `score = 0`
  - `power_timer = 0.0` (all enemies normal)

---

## 5. Movement, AI & Collision Rules

### Player Movement (`Pip`)
- **Speed:** `128 px/s` (`4.0` tiles/s).
- **Controls:** `UP`, `DOWN`, `LEFT`, `RIGHT` arrow keys set `desired_dir`. Player starts stationary (`dir = (0, 0)`, visually facing `RIGHT`) until an arrow key is pressed.
- **Grid-Aligned Turning & Wall Blocking:**
  - If `desired_dir == -current_dir` (exact reversal), reverse immediately.
  - When moving toward or positioned at a tile center `(cx, cy)` (within `<= speed * dt + 1` px or crossing the center):
    - If `desired_dir != (0, 0)` and the neighbor tile `(tx + desired_dir.x, ty + desired_dir.y)` is not `#`, snap to `(cx, cy)` and set `current_dir = desired_dir`.
    - Else if the neighbor tile in `current_dir` is `#`, clamp position to `(cx, cy)` and stop (`current_dir = (0, 0)`).
  - Walls (`#`) strictly block movement; player position never enters a wall tile.

### Enemy Movement & Intersection AI
- **Speed:**
  - Normal (`power_timer <= 0`): `104 px/s` (`3.25` tiles/s).
  - Powered (`power_timer > 0`): `76 px/s` (`2.375` tiles/s).
- **Wall Blocking & Tile-Center Decisions:**
  - Enemies travel along corridor centers and cannot enter `#` tiles.
  - On reaching/crossing a tile center `(tx, ty)`, snap to `(cx, cy)` and collect all legal directions `d in [UP, DOWN, LEFT, RIGHT]` where `(tx + d.x, ty + d.y)` is not `#`.
  - Filter out `-current_dir` whenever `len(legal) > 1` so enemies do not oscillate in place.
  - **When `power_timer > 0` (Frightened / Powered Mode):**
    - With `75%` probability, pick the candidate `d` that **maximizes** Manhattan distance from `(tx + d.x, ty + d.y)` to `(player_tx, player_ty)`; with `25%` probability, pick uniformly from the candidates.
  - **When `power_timer <= 0` (Normal Mode):**
    - Let `dist = abs(tx - player_tx) + abs(ty - player_ty)`.
    - **Nearby chase check:**
      - Enemy `1` (`Crimson Gear`): nearby if `dist <= 8`, target `(player_tx, player_ty)`.
      - Enemy `2` (`Amber Prism`): nearby if `dist <= 8`, target `(player_tx + 2 * p_dx, player_ty + 2 * p_dy)`.
      - Enemy `3` (`Violet Coil`): nearby if `dist <= 8`; target `(player_tx + 2 * p_dy, player_ty - 2 * p_dx)` if `dist > 3` else `(player_tx, player_ty)`.
      - Enemy `4` (`Teal Rook`): nearby if `dist <= 5`, target `(player_tx, player_ty)`.
    - If nearby: with `75%` probability, pick the candidate `d` that **minimizes** Manhattan distance from `(tx + d.x, ty + d.y)` to `target`; with `25%` probability (or when not nearby), pick uniformly at random from candidates.

---

## 6. Scoring, Power Effect, Lives & Win/Loss Rules

### Pellet Collection
- Triggered when Pip's center is within `12 px` of a walkable tile center containing `.` or `O`.
- **Regular Pellet (`.`):** Remove pellet from grid, `score += 10`, `remaining_pellets -= 1`.
- **Power Pellet (`O`):** Remove pellet from grid, `score += 50`, `remaining_pellets -= 1`, `power_timer = 5.0` (always resets timer to full `5.0` seconds, even if already powered).
- Each pellet can be collected only once.
- **Win Check:** Immediately if `remaining_pellets == 0`, set state to `WIN` and stop gameplay.

### Power Timer
- Each `PLAYING` frame, if `power_timer > 0`: `power_timer = max(0.0, power_timer - dt)`.
- When `power_timer == 0.0`, all enemies immediately return to normal colors, normal speed, and lethal collision behavior.

### Player–Enemy Collision
- **Hitbox:** Euclidean distance between Pip's center and an enemy's center `< 20 px`.
- **If `power_timer > 0` (Powered Contact):**
  - `score += 200`.
  - Reset **only that enemy** to its starting tile center and initial direction, with a `0.5 s` respawn settle cooldown at its start tile (so standing near its spawn cannot award `200` points multiple times from a single contact).
- **If `power_timer <= 0` (Normal Contact):**
  - Deduct **exactly `1` life** (`lives -= 1`) and immediately `break` out of the enemy collision loop so a single frame/overlap cannot deduct multiple lives.
  - **Loss Check:** If `lives <= 0`, set `lives = 0`, transition to `LOSS`, and stop gameplay.
  - **Life-Lost Reset (`lives > 0`):**
    - Reset Pip to `(10, 15)` center (`current_dir = (0, 0)`, `desired_dir = (0, 0)`).
    - Reset all 4 enemies to their starting tile centers and initial directions.
    - **Retain** `score` and all previously collected pellets (`remaining_pellets` unchanged).
    - Keep `power_timer = 0.0`.
