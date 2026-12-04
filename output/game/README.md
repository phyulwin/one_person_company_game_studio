# Lumen Vault

A single-player maze game made entirely from Pygame shapes; collect all 172 lumens while avoiding four sentinels.

## PowerShell setup and launch

Install Python 3.10 or newer, then run these exact commands in PowerShell:

```powershell
# Enter this project's game folder.
Set-Location 'C:\Users\646ca\Downloads\CPP\one_person_company_game_studio\output\game'
# Create an isolated Python environment and install the dependency.
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
# Start the game; activating the environment is unnecessary.
.\.venv\Scripts\python.exe main.py
```

If the project was moved, substitute its new folder in `Set-Location`.

## Controls and scoring

- **Enter / keypad Enter:** start or restart after a result.
- **Arrow keys:** move; turns are buffered until the next open corridor, and reversals are immediate.
- **Escape / window close:** exit from every screen.
- Regular lumen: **10 points**; gold power lumen: **50 points** and **five seconds** of power, refreshed by another gold lumen.
- Powered sentinels turn blue; contact earns **200 points** and returns that sentinel to its spawn with a half-second cooldown.
- Normal sentinel contact costs one of three lives and resets positions while preserving score and collected lumens.
- A life-loss HUD notice lasts 1.2 seconds; press an arrow to move immediately during the notice.
- Collect every regular and power lumen to win; losing all three lives ends the game.
- Winning clears active power and life-loss feedback before showing the final score.
- Enter after either result resets the maze, pellets, positions, score, lives, and power.

## Verification

```powershell
# Run deterministic acceptance checks without opening a desktop window.
.\.venv\Scripts\python.exe verify_game.py
```

Python 3.13.9 and Pygame 2.6.1 were used for build verification; no artwork, sound files, or network access are needed during play.
