# Pygame Maze Game | CS 4680 One-Person Company

This project simulates a small game studio. I act as the studio owner and give a game brief to an AI coordinator. The coordinator assigns work to a designer, a developer, and a QA reviewer. I compare their result with a game produced by one AI using the same brief in a single prompt.

## Game

The project is an original 2D maze game built with Python and Pygame. The player uses the arrow keys to navigate the maze, collect pellets, and avoid enemies. Power pellets temporarily let the player defeat enemies. The player wins by collecting every pellet and loses by running out of lives.

## AI team

Each agent runs in its own terminal in a shared Herdr workspace. I give the project request and feedback to the coordinator.

| Role | AI tool | Instruction file | Responsibility |
| --- | --- | --- | --- |
| Coordinator | Codex | `roles/coordinator.md` | Turns the game brief into task files and assigns revisions. |
| Game designer | Claude Code | `roles/designer.md` | Defines the maze layout, characters, and game rules. |
| Pygame developer | Codex | `roles/developer.md` | Builds the game and implements the assigned revision. |
| QA reviewer | Claude Code | `roles/qa.md` | Tests the game, records a finding, and retests the revised build. |

## Workflow

1. I give the coordinator `brief.txt`. The coordinator creates task files in `tasks/` with an owner, inputs, output paths, and acceptance criteria.
2. The designer reads `tasks/design.md`, writes `output/design.md`, and marks the task `DONE`.
3. The coordinator marks development `READY`. The developer reads the design, saves the playable build in `output/game/`, and marks development `DONE`.
4. The coordinator marks QA `READY`. The reviewer tests the build and records the results in `output/qa.md`.
5. The coordinator assigns a change based on a QA finding. The developer revises the game, and QA records whether the revised build passes the retest.

Agents hand off work through the shared task and output files. Each worker marks its task `DONE` after saving the deliverable or `BLOCKED` if it cannot proceed.

## Repository layout

| Path | Contents |
| --- | --- |
| `brief.txt` | Game requirements used for both runs |
| `roles/` | Instructions for the four agents |
| `tasks/` | Task assignments, statuses, and revision records |
| `output/design.md` | Maze layout and game rules |
| `output/game/` | Playable game produced by the team |
| `output/qa.md` | Initial QA findings and retest results |
| `output/baseline/` | Game produced by one AI from one prompt |

## Run the team game

Once the build is available, run these commands from the repository root.

```bash
cd output/game
python -m pip install -r requirements.txt
python main.py
```

Use the arrow keys to move. See `output/game/README.md` for the full controls.

## Single-AI baseline and comparison

The baseline uses a fresh AI session. It receives the contents of `brief.txt` in one prompt and produces its own version of the game. Both versions are evaluated using the same checks.

**Baseline AI tool:** [Enter the tool and model used.]

| Check | Multi-agent build | Single-AI baseline |
| --- | --- | --- |
| Launches using the documented command | Pending | Pending |
| Movement and wall collisions work | Pending | Pending |
| Pellets, scoring, and power-ups work | Pending | Pending |
| Life loss, win, and loss conditions work | Pending | Pending |
| Restart resets the game | Pending | Pending |
