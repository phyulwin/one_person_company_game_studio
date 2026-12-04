# One-Person Game Studio

**CS 4680 · Prompt Engineering**

I ran a one-person game studio that built a Pac-Man-inspired maze game in Python and Pygame. The player collects pellets, avoids enemies, and wins by clearing the maze.

## Team setup

I ran four agents in separate terminals within one Herdr workspace.

| Role | AI tool | Responsibility |
|---|---|---|
| Coordinator | Codex | Turns my brief into tasks and assigns revisions. |
| Game designer | Claude Code | Defines the maze, controls, and scoring. |
| Developer | Codex | Builds and revises the game. |
| QA reviewer | Claude Code | Tests the game and retests fixes. |

Each role had an instruction file in `roles/` specifying its job, inputs, outputs, and quality criteria.

## Build and review

I gave the game brief only to the coordinator, who created task files in `tasks/`. Agents read their assignments, saved deliverables in `output/`, and marked tasks complete. Shared files handled every handoff. QA reviewed the first build, the coordinator assigned a revision, and QA checked the updated game.

## Baseline comparison

I gave the same brief to one AI in a single prompt and compared both builds on gameplay, completeness, and remaining issues.

![](screenshot.png)
