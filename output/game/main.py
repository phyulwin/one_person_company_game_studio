# main.py - Lumen Vault, a self-contained Pygame maze game.
"""Collect every lumen and outmaneuver the four Vault Sentinels."""

import math
import random
import sys
from collections import deque

try:
    import pygame
except ImportError:
    print("Pygame is missing. Run: python -m pip install -r requirements.txt", file=sys.stderr)
    raise SystemExit(1)


# Fixed geometry and the approved original maze define the complete game world.
TILE, HUD = 32, 64
WIDTH, HEIGHT = 672, 608
UP, DOWN, LEFT, RIGHT, STILL = (0, -1), (0, 1), (-1, 0), (1, 0), (0, 0)
DIRECTIONS = (UP, DOWN, LEFT, RIGHT)
KEY_DIRECTIONS = {pygame.K_UP: UP, pygame.K_DOWN: DOWN,
                  pygame.K_LEFT: LEFT, pygame.K_RIGHT: RIGHT}
MAZE = (
    "#####################",
    "#O....#.......#....O#",
    "#.###.#.#####.#.###.#",
    "#...................#",
    "#.#.###.#.#.#.###.#.#",
    "#.#.....#.#.#.....#.#",
    "#.#####.#...#.#####.#",
    "#.....#._1_2_.#.....#",
    "###.#.#.#####.#.#.###",
    "#...#..._3_4_...#...#",
    "#.#####.#...#.#####.#",
    "#.......#.#.#.......#",
    "#.###.###.#.###.###.#",
    "#O..#...........#..O#",
    "#.#.#.####.####.#.#.#",
    "#.........P.........#",
    "#####################",
)
FLOOR, NAVY, WHITE = "#0B1020", "#111827", "#F8FAFC"
CYAN, GOLD, MUTED = "#22D3EE", "#FBBF24", "#94A3B8"
ENEMY_COLORS = ("#EF4444", "#F97316", "#A855F7", "#14B8A6")
ENEMY_CORES = ("#991B1B", "#9A3412", "#581C87", "#115E59")


# Helpers keep grid coordinates distinct from display coordinates.
def adjacent(tile, direction):
    """Return the orthogonal neighboring tile."""
    return tile[0] + direction[0], tile[1] + direction[1]


def opposite(direction):
    """Return a direction's exact reversal."""
    return -direction[0], -direction[1]


def distance(a, b):
    """Measure Manhattan distance for simple sentinel decisions."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def center(tile):
    """Map a tile to a pixel center, including the HUD offset."""
    return pygame.Vector2(tile[0] * TILE + 16, HUD + tile[1] * TILE + 16)


# Actors move along legal grid edges, so turns never cut through a wall.
class Actor:
    """A center-to-center moving body with reversible edge progress."""

    def __init__(self, start, direction=STILL):
        # Store reset information independently from the current movement state.
        self.start = start
        self.initial_direction = direction
        self.reset()

    def reset(self, cooldown=0.0):
        # Reset both position and motion; cooldown applies only to eaten enemies.
        self.tile = self.start
        self.direction = self.initial_direction
        self.progress = 0.0
        self.facing = self.direction if self.direction != STILL else RIGHT
        self.cooldown = cooldown

    @property
    def position(self):
        # Derive pixels from a legal edge rather than incrementing loose x/y values.
        return center(self.tile) + pygame.Vector2(self.direction) * self.progress

    @property
    def nearest_tile(self):
        # Select the closer endpoint for pellet collection and enemy targeting.
        return adjacent(self.tile, self.direction) if self.progress >= TILE / 2 else self.tile

    def reverse(self):
        # Changing the edge's origin preserves the current pixel position exactly.
        if self.progress > 0:
            self.tile = adjacent(self.tile, self.direction)
            self.progress = TILE - self.progress
        self.direction = opposite(self.direction)
        self.facing = self.direction

    def move(self, amount, choose_direction):
        # Spend the movement budget one edge at a time, making decisions at centers.
        while amount > 1e-9:
            if self.progress == 0:
                self.direction = choose_direction(self)
                if self.direction == STILL:
                    return
                self.facing = self.direction
            step = min(amount, TILE - self.progress)
            self.progress += step
            amount -= step
            if self.progress >= TILE - 1e-9:
                self.tile = adjacent(self.tile, self.direction)
                self.progress = 0.0


# Game owns simulation and rendering; importing the module never opens a window.
class Game:
    """Four-screen game with isolated reset, input, simulation, and drawing."""

    def __init__(self, seed=None):
        # Seed injection supports repeatable verification without altering play.
        self.rng = random.Random(seed)
        self.running = True
        self.fonts = {size: pygame.font.SysFont(None, size) for size in (20, 24, 28, 34, 46, 66)}
        self.reset_game()
        self.state = "TITLE"

    def walkable(self, tile):
        # Bounds checks also protect movement if the map is changed later.
        x, y = tile
        return 0 <= y < len(self.maze) and 0 <= x < len(self.maze[y]) and self.maze[y][x] != "#"

    def reset_game(self):
        # Rebuild all mutable world state for both initial play and result restarts.
        self.maze = [list(row) for row in MAZE]
        if len(self.maze) != 17 or any(len(row) != 21 for row in self.maze):
            raise ValueError("The maze must contain exactly 21 columns and 17 rows.")
        starts = {char: (x, y) for y, row in enumerate(self.maze)
                  for x, char in enumerate(row) if char in "P1234"}
        self.pellets = {(x, y): char for y, row in enumerate(self.maze)
                        for x, char in enumerate(row) if char in ".O"}
        self.player = Actor(starts["P"])
        self.enemies = [Actor(starts[str(i + 1)], LEFT if i % 2 == 0 else RIGHT)
                        for i in range(4)]
        self.desired = STILL
        self.score, self.lives, self.power_timer, self.elapsed = 0, 3, 0.0, 0.0
        self.life_notice_timer = 0.0
        self.state = "PLAYING"
        self.validate_maze()

    def validate_maze(self):
        # Flood-fill the saved map to reject unreachable collectibles or spawns.
        visited = {self.player.start}
        queue = deque(visited)
        while queue:
            tile = queue.popleft()
            for direction in DIRECTIONS:
                neighbor = adjacent(tile, direction)
                if self.walkable(neighbor) and neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
        required = set(self.pellets) | {enemy.start for enemy in self.enemies}
        if not required <= visited:
            raise ValueError("The maze contains an unreachable collectible or sentinel.")

    def handle_event(self, event):
        # Quit controls have priority on every screen; Enter rebuilds a fresh game.
        if event.type == pygame.QUIT:
            self.running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.running = False
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and self.state != "PLAYING":
                self.reset_game()
            elif event.key in KEY_DIRECTIONS and self.state == "PLAYING":
                self.desired = KEY_DIRECTIONS[event.key]
                if self.player.direction != STILL and self.desired == opposite(self.player.direction):
                    self.player.reverse()

    def choose_player_direction(self, actor):
        # Keep a buffered turn until its corridor opens, otherwise continue straight.
        if self.desired != STILL and self.walkable(adjacent(actor.tile, self.desired)):
            return self.desired
        if actor.direction != STILL and self.walkable(adjacent(actor.tile, actor.direction)):
            return actor.direction
        return STILL

    def choose_enemy_direction(self, actor, index):
        # Exclude immediate reversals where an alternative legal route exists.
        legal = [d for d in DIRECTIONS if self.walkable(adjacent(actor.tile, d))]
        if len(legal) > 1:
            legal = [d for d in legal if d != opposite(actor.direction)]
        if not legal:
            return STILL
        target = self.player.nearest_tile
        nearby = distance(actor.tile, target)
        dx, dy = self.player.facing

        # Distinct targets give each sentinel its documented pursuit personality.
        if self.power_timer > 0:
            if self.rng.random() < 0.75:
                return max(legal, key=lambda d: distance(adjacent(actor.tile, d), target))
        elif nearby <= (5 if index == 3 else 8):
            if index == 1:
                target = target[0] + 2 * dx, target[1] + 2 * dy
            elif index == 2 and nearby > 3:
                target = target[0] + 2 * dy, target[1] - 2 * dx
            if self.rng.random() < 0.75:
                return min(legal, key=lambda d: distance(adjacent(actor.tile, d), target))
        return self.rng.choice(legal)

    def collect_pellet(self):
        # Removing the dictionary entry makes scoring each collectible idempotent.
        tile = self.player.nearest_tile
        if tile in self.pellets and self.player.position.distance_to(center(tile)) <= 12:
            kind = self.pellets.pop(tile)
            self.maze[tile[1]][tile[0]] = "_"
            self.score += 50 if kind == "O" else 10
            if kind == "O":
                self.power_timer = 5.0
            if not self.pellets:
                # Finish transient effects so the frozen victory backdrop looks inactive.
                self.power_timer = 0.0
                self.life_notice_timer = 0.0
                self.state = "WIN"

    def resolve_collisions(self):
        # An eaten enemy is harmless while settling, preventing repeated overlap awards.
        for enemy in self.enemies:
            if enemy.cooldown > 0 or self.player.position.distance_to(enemy.position) >= 20:
                continue
            if self.power_timer > 0:
                self.score += 200
                enemy.reset(cooldown=0.5)
            else:
                # End the collision pass immediately after a single life deduction.
                self.lives -= 1
                if self.lives == 0:
                    self.life_notice_timer = 0.0
                    self.state = "LOSS"
                else:
                    self.player.reset()
                    self.desired = STILL
                    self.power_timer = 0.0
                    for sentinel in self.enemies:
                        sentinel.reset()
                    # Feedback is visual only; no pause, input lock, or immunity is added.
                    self.life_notice_timer = 1.2
                return

    def update(self, dt):
        # Result and title screens freeze the entire simulation, including timers.
        if self.state != "PLAYING":
            return
        dt = min(max(dt, 0.0), 0.05)
        self.elapsed += dt
        # Expire the life-loss notice independently of movement and power simulation.
        self.life_notice_timer = max(0.0, self.life_notice_timer - dt)
        if self.life_notice_timer < 1e-9:
            self.life_notice_timer = 0.0
        self.power_timer = max(0.0, self.power_timer - dt)
        if self.power_timer < 1e-9:
            self.power_timer = 0.0
        self.player.move(128 * dt, self.choose_player_direction)
        self.collect_pellet()
        if self.state != "PLAYING":
            return

        # Sentinels move more slowly during power; cooldown consumes only its own time.
        speed = 76 if self.power_timer > 0 else 104
        for index, enemy in enumerate(self.enemies):
            moving_time = max(0.0, dt - enemy.cooldown)
            enemy.cooldown = max(0.0, enemy.cooldown - dt)
            if moving_time > 0:
                enemy.move(speed * moving_time, lambda actor, i=index: self.choose_enemy_direction(actor, i))
        self.resolve_collisions()

    def text(self, surface, message, size, color, position, centered=False):
        # Shared font rendering keeps labels and prompts aligned consistently.
        rendered = self.fonts[size].render(message, True, color)
        rect = rendered.get_rect(center=position) if centered else rendered.get_rect(topleft=position)
        surface.blit(rendered, rect)

    def draw_player(self, surface, position, facing=RIGHT, radius=12):
        # Pip has a circular cyan body, two eyes, and a directional gold chevron.
        point = pygame.Vector2(position)
        forward, side = pygame.Vector2(facing), pygame.Vector2(-facing[1], facing[0])
        pygame.draw.circle(surface, CYAN, point, radius)
        for sign in (-1, 1):
            eye = point + forward * 3 + side * sign * 4
            pygame.draw.circle(surface, "#0F172A", eye, 2)
        points = [point + forward * 10, point + forward * 5 + side * 4,
                  point + forward * 5 - side * 4]
        pygame.draw.polygon(surface, "#FEF08A", points)

    def enemy_palette(self, index, powered):
        # Flash only during the final 1.5 seconds of the five-second effect.
        if powered:
            flashing = self.power_timer <= 1.5 and int(self.elapsed * 12) % 2 == 0
            return ("#93C5FD" if flashing else "#2563EB"), "#BFDBFE"
        return ENEMY_COLORS[index], ENEMY_CORES[index]

    def draw_enemy(self, surface, position, index, facing=RIGHT, powered=False):
        # Four silhouettes and inner motifs remain distinct without external artwork.
        point = pygame.Vector2(position)
        color, core = self.enemy_palette(index, powered)
        sides = (8, 6, 5, 4)[index]
        if index == 3:
            offsets = [(-8, -12), (8, -12), (12, -8), (12, 8),
                       (8, 12), (-8, 12), (-12, 8), (-12, -8)]
            polygon = [point + pygame.Vector2(offset) for offset in offsets]
        else:
            polygon = [point + pygame.Vector2(math.cos(-math.pi / 2 + i * math.tau / sides),
                                             math.sin(-math.pi / 2 + i * math.tau / sides)) * 13
                       for i in range(sides)]
        pygame.draw.polygon(surface, color, polygon)
        if powered or index == 1:
            pygame.draw.circle(surface, core, point, 7, 2)
        elif index == 0:
            pygame.draw.polygon(surface, core, [point + pygame.Vector2(dx, dy)
                                               for dx, dy in ((0, -8), (8, 0), (0, 8), (-8, 0))])
        else:
            pygame.draw.rect(surface, core, (point.x - 6, point.y - 6, 12, 12), border_radius=2)
        for offset in (-4, 4):
            eye = point + pygame.Vector2(offset, -3)
            pygame.draw.circle(surface, WHITE, eye, 3)
            pygame.draw.circle(surface, FLOOR, eye + pygame.Vector2(facing), 1)
        if powered:
            pygame.draw.lines(surface, WHITE, False,
                              [(point.x - 6, point.y + 7), (point.x - 3, point.y + 5),
                               (point.x, point.y + 7), (point.x + 3, point.y + 5),
                               (point.x + 6, point.y + 7)], 2)

    def draw_world(self, surface):
        # Maze, pellets, and characters share the same tile-center mapping.
        surface.fill(FLOOR)
        for y, row in enumerate(self.maze):
            for x, tile in enumerate(row):
                if tile == "#":
                    rect = pygame.Rect(x * TILE, HUD + y * TILE, TILE, TILE)
                    pygame.draw.rect(surface, "#1E3A5F", rect)
                    pygame.draw.rect(surface, "#38BDF8", rect.inflate(-4, -4), 2, border_radius=4)
        for tile, kind in self.pellets.items():
            point = center(tile)
            if kind == ".":
                pygame.draw.circle(surface, "#FDE68A", point, 4)
            else:
                radius = round(8 + math.sin(self.elapsed * 5))
                pygame.draw.circle(surface, "#F59E0B", point, radius)
                pygame.draw.circle(surface, "#FEF3C7", point, 4)
        for index, enemy in enumerate(self.enemies):
            self.draw_enemy(surface, enemy.position, index, enemy.facing, self.power_timer > 0)
        self.draw_player(surface, self.player.position, self.player.facing)

        # The compact HUD preserves space for a clear countdown and all three lives.
        pygame.draw.rect(surface, NAVY, (0, 0, WIDTH, HUD))
        pygame.draw.line(surface, "#1F2937", (0, HUD - 2), (WIDTH, HUD - 2), 2)
        self.text(surface, f"SCORE: {self.score:,}", 28, WHITE, (18, 12))
        self.text(surface, f"PELLETS: {len(self.pellets)}", 28, WHITE, (252, 12))
        self.text(surface, f"LIVES: {self.lives}", 28, WHITE, (514, 12))
        for index in range(self.lives):
            pygame.draw.circle(surface, CYAN, (530 + index * 24, 46), 6)
        # Replace the small brand label briefly without covering the maze or counters.
        if self.state == "PLAYING" and self.life_notice_timer > 0:
            self.text(surface, f"LIFE LOST - {self.lives} LIVES LEFT", 20, "#F87171", (18, 40))
        else:
            self.text(surface, "LUMEN VAULT", 20, MUTED, (18, 40))
        if self.power_timer > 0:
            self.text(surface, f"POWER: {self.power_timer:.1f}s", 20, GOLD, (252, 39))
            pygame.draw.rect(surface, "#334155", (367, 45, 100, 5), border_radius=2)
            pygame.draw.rect(surface, CYAN, (367, 45, round(100 * self.power_timer / 5), 5), border_radius=2)

    def draw(self, surface):
        # Title uses a quiet framed layout; results retain the frozen maze behind them.
        self.draw_world(surface)
        if self.state == "PLAYING":
            return
        veil = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        veil.fill((11, 16, 32, 235 if self.state == "TITLE" else 218))
        surface.blit(veil, (0, 0))
        pygame.draw.rect(surface, NAVY, (40, 84, 592, 440), border_radius=16)
        pygame.draw.rect(surface, "#1E3A5F", (40, 84, 592, 440), 2, border_radius=16)
        if self.state == "TITLE":
            self.text(surface, "THE SENTINELS ARE WATCHING", 20, MUTED, (336, 122), True)
            self.text(surface, "LUMEN VAULT", 66, CYAN, (336, 176), True)
            self.text(surface, "Gather every lumen. Find your way through.", 24, WHITE, (336, 222), True)
            self.draw_player(surface, (232, 271))
            for index in range(4):
                self.draw_enemy(surface, (284 + index * 52, 271), index)
            self.text(surface, "Arrow Keys: Move   |   Esc: Exit", 28, WHITE, (336, 324), True)
            pygame.draw.circle(surface, "#FDE68A", (122, 370), 4)
            self.text(surface, "10 pts", 24, GOLD, (138, 360))
            pygame.draw.circle(surface, "#F59E0B", (254, 370), 8)
            self.text(surface, "50 pts / 5s power", 24, GOLD, (270, 360))
            self.draw_enemy(surface, (478, 370), 0, powered=True)
            self.text(surface, "200 pts", 24, GOLD, (498, 360))
            # Explain dangerous versus powered contact before a player begins.
            self.text(surface, "Colored sentinels cost a life on contact.", 20, "#F87171", (336, 405), True)
            self.text(surface, "Powered blue sentinels are safe: 200 pts.", 20, CYAN, (336, 429), True)
            self.text(surface, "Press ENTER to Start Game", 34, WHITE, (336, 476), True)
        else:
            # Both outcomes show final score, remaining count, and the restart controls.
            won = self.state == "WIN"
            self.text(surface, "VAULT CLEARED! YOU WIN!" if won else "OUT OF LIVES - GAME OVER",
                      46, "#34D399" if won else "#F87171", (336, 195), True)
            self.text(surface, f"Final Score: {self.score:,}", 46, WHITE, (336, 285), True)
            self.text(surface, f"Pellets remaining: {len(self.pellets)}", 28, MUTED, (336, 340), True)
            self.text(surface, "Press ENTER to Play Again  |  ESC to Exit", 28, CYAN, (336, 450), True)


# The application boundary reports actionable startup failures and always releases SDL.
def main():
    """Launch the 60 FPS desktop game and cleanly release display resources."""
    try:
        pygame.display.init()
        pygame.font.init()
        screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Lumen Vault")
        game = Game()
        clock = pygame.time.Clock()
        while game.running:
            dt = clock.tick(60) / 1000.0
            for event in pygame.event.get():
                game.handle_event(event)
            if not game.running:
                break
            game.update(dt)
            game.draw(screen)
            pygame.display.flip()
        return 0
    except (pygame.error, ValueError, KeyError) as error:
        print(f"Lumen Vault could not run: {error}", file=sys.stderr)
        return 1
    finally:
        pygame.quit()


# Only a direct launch starts the interactive loop; tests import the simulation safely.
if __name__ == "__main__":
    raise SystemExit(main())
