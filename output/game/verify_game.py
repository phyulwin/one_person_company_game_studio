# verify_game.py - Deterministic acceptance coverage for Lumen Vault.
"""Exercise real input, simulation, rendering, and exit paths with SDL's dummy display."""

import os
import unittest
from collections import deque
from pathlib import Path

# Select a headless driver before Pygame loads so checks do not disrupt the desktop.
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
import pygame
import main


# Every case starts with a fresh reproducible world and a real Pygame surface.
class AcceptanceTests(unittest.TestCase):
    """Cover the brief's critical behavior and save all screen states for review."""

    @classmethod
    def setUpClass(cls):
        # Initialize only the services that the game itself needs.
        pygame.display.init()
        pygame.font.init()
        cls.surface = pygame.display.set_mode((main.WIDTH, main.HEIGHT))

    @classmethod
    def tearDownClass(cls):
        # Release SDL even when individual assertions fail.
        pygame.quit()

    def setUp(self):
        # A fixed seed makes failures reproducible across repeated runs.
        self.game = main.Game(seed=4680)

    def press(self, key):
        # Deliver the same keydown event shape used by the desktop loop.
        self.game.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key))

    def park_enemies(self):
        # Isolate pellet and timer checks from unrelated enemy contact.
        for enemy in self.game.enemies:
            enemy.cooldown = 10000

    def place_player(self, tile):
        # Set a deliberate scenario without changing the production maze or starts.
        self.game.player.tile = tile
        self.game.player.progress = 0
        self.game.player.direction = main.STILL
        self.game.desired = main.STILL

    def assert_fresh(self):
        # A restart must reset every item listed in the brief, including altered tiles.
        game = self.game
        self.assertEqual(game.state, "PLAYING")
        self.assertEqual((game.score, game.lives, game.power_timer), (0, 3, 0))
        self.assertEqual(game.life_notice_timer, 0)
        self.assertEqual(len(game.pellets), 172)
        self.assertEqual(tuple("".join(row) for row in game.maze), main.MAZE)
        self.assertEqual(game.player.tile, (10, 15))
        self.assertEqual((game.player.direction, game.desired), (main.STILL, main.STILL))
        self.assertEqual([enemy.tile for enemy in game.enemies], [(9, 7), (11, 7), (9, 9), (11, 9)])
        self.assertEqual([enemy.direction for enemy in game.enemies], [main.LEFT, main.RIGHT] * 2)
        self.assertTrue(all(enemy.progress == enemy.cooldown == 0 for enemy in game.enemies))

    def test_title_and_enter(self):
        # The title freezes simulation until normal or keypad Enter starts the game.
        self.assertEqual(self.game.state, "TITLE")
        self.game.update(0.05)
        self.assertEqual(self.game.elapsed, 0)
        self.press(pygame.K_RETURN)
        self.assert_fresh()

    def test_map_reachability(self):
        # Independently enumerate open tiles, boundary walls, spawn uniqueness, and totals.
        game = self.game
        floor = {(x, y) for y, row in enumerate(main.MAZE) for x, char in enumerate(row) if char != "#"}
        seen, queue = {game.player.start}, deque([game.player.start])
        while queue:
            x, y = queue.popleft()
            for tile in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if tile in floor and tile not in seen:
                    seen.add(tile)
                    queue.append(tile)
        self.assertEqual(len(floor), 183)
        self.assertEqual(floor, seen)
        self.assertEqual(list(game.pellets.values()).count("."), 168)
        self.assertEqual(list(game.pellets.values()).count("O"), 4)
        self.assertTrue(set(game.pellets) <= seen)
        self.assertEqual(len({game.player.start} | {e.start for e in game.enemies}), 5)
        self.assertTrue(all(main.MAZE[y][x] == "#" for x in range(21) for y in (0, 16)))
        self.assertTrue(all(main.MAZE[y][x] == "#" for y in range(17) for x in (0, 20)))

    def test_arrows_walls_buffering_and_reversal(self):
        # Actual arrow events move along corridors, buffer turns, and reverse mid-edge.
        self.press(pygame.K_RETURN)
        self.park_enemies()
        self.press(pygame.K_DOWN)
        self.game.update(0.05)
        self.assertEqual(self.game.player.position, main.center((10, 15)))
        self.press(pygame.K_RIGHT)
        self.game.update(0.05)
        moved = self.game.player.position.copy()
        self.assertAlmostEqual(moved.x - main.center((10, 15)).x, 6.4)
        self.press(pygame.K_LEFT)
        self.assertEqual(self.game.player.position, moved)
        self.game.update(0.05)
        self.assertAlmostEqual(self.game.player.position.x, main.center((10, 15)).x)
        self.place_player((10, 15))
        self.press(pygame.K_UP)
        for _ in range(5):
            self.game.update(0.05)
        self.assertEqual(self.game.player.tile, (10, 14))
        self.press(pygame.K_LEFT)
        for _ in range(5):
            self.game.update(0.05)
        self.assertEqual(self.game.player.tile, (10, 13))
        self.game.update(0.05)
        self.assertEqual(self.game.player.direction, main.LEFT)

    def test_every_wall_edge_blocks_player(self):
        # Probe every walkable-to-wall boundary, including the outer border.
        for y, row in enumerate(main.MAZE):
            for x, char in enumerate(row):
                if char == "#":
                    continue
                for direction in main.DIRECTIONS:
                    if not self.game.walkable(main.adjacent((x, y), direction)):
                        actor = main.Actor((x, y), direction)
                        self.game.desired = direction
                        actor.move(128, self.game.choose_player_direction)
                        self.assertEqual(actor.position, main.center((x, y)))

    def test_four_enemies_move_without_entering_walls(self):
        # Run each AI through a long sequence in both normal and frightened modes.
        for powered, speed in ((False, 104), (True, 76)):
            self.game.power_timer = 5 if powered else 0
            visited = [set() for _ in self.game.enemies]
            for _ in range(2400):
                for index, enemy in enumerate(self.game.enemies):
                    enemy.move(speed / 60, lambda actor, i=index: self.game.choose_enemy_direction(actor, i))
                    visited[index].add(enemy.tile)
                    pixel_tile = (int(enemy.position.x // 32), int((enemy.position.y - 64) // 32))
                    self.assertTrue(self.game.walkable(pixel_tile))
                    self.assertTrue(self.game.walkable(enemy.tile))
                    if enemy.progress:
                        self.assertTrue(self.game.walkable(main.adjacent(enemy.tile, enemy.direction)))
            self.assertTrue(all(len(tiles) > 10 for tiles in visited))

    def test_pellet_scores_once_and_refreshes_power(self):
        # Repeated collection calls cannot duplicate regular or power pellet awards.
        self.press(pygame.K_RETURN)
        self.place_player((9, 15))
        self.game.collect_pellet()
        self.game.collect_pellet()
        self.assertEqual((self.game.score, len(self.game.pellets)), (10, 171))
        self.place_player((1, 1))
        self.game.collect_pellet()
        self.assertEqual((self.game.score, self.game.power_timer), (60, 5))
        self.game.power_timer = 1.2
        self.place_player((19, 1))
        self.game.collect_pellet()
        self.game.collect_pellet()
        self.assertEqual((self.game.score, self.game.power_timer), (110, 5))

    def test_power_expires_at_five_seconds_and_changes_colors(self):
        # Exercise 100 actual 50 ms updates and verify the normal appearance returns.
        self.press(pygame.K_RETURN)
        self.park_enemies()
        self.game.power_timer = 5
        for index in range(4):
            self.assertEqual(self.game.enemy_palette(index, True)[0], "#2563EB")
        for _ in range(99):
            self.game.update(0.05)
        self.assertAlmostEqual(self.game.power_timer, 0.05)
        self.game.update(0.05)
        self.assertEqual(self.game.power_timer, 0)
        for index in range(4):
            self.assertEqual(self.game.enemy_palette(index, False)[0], main.ENEMY_COLORS[index])
        self.game.enemies[0].cooldown = 0
        self.game.enemies[0].tile = self.game.player.tile
        self.game.enemies[0].progress = 0
        self.game.resolve_collisions()
        self.assertEqual(self.game.lives, 2)

    def test_powered_collision_score_and_respawn_cooldown(self):
        # Only the contacted sentinel resets and its settling overlap awards nothing.
        self.press(pygame.K_RETURN)
        self.game.power_timer = 5
        enemy = self.game.enemies[0]
        enemy.tile = self.game.player.tile
        self.game.resolve_collisions()
        self.assertEqual((self.game.score, self.game.lives), (200, 3))
        self.assertEqual((enemy.tile, enemy.cooldown), (enemy.start, 0.5))
        self.place_player(enemy.start)
        self.game.resolve_collisions()
        self.assertEqual(self.game.score, 200)
        for _ in range(9):
            self.game.update(0.05)
        self.assertEqual(self.game.score, 200)
        self.assertEqual(enemy.position, main.center(enemy.start))

    def test_single_life_loss_preserves_progress(self):
        # Four simultaneous overlaps must cost one life and retain collected progress.
        self.press(pygame.K_RETURN)
        self.place_player((9, 15))
        self.game.collect_pellet()
        for enemy in self.game.enemies:
            enemy.tile = self.game.player.tile
        self.game.resolve_collisions()
        self.assertEqual((self.game.lives, self.game.score, len(self.game.pellets)), (2, 10, 171))
        self.assertNotIn((9, 15), self.game.pellets)
        self.assertEqual(self.game.player.tile, self.game.player.start)
        self.assertTrue(all(e.tile == e.start for e in self.game.enemies))
        self.game.resolve_collisions()
        self.assertEqual(self.game.lives, 2)

    def test_loss_and_restart(self):
        # Reach loss through three actual collision resolutions, then restart via Enter.
        self.press(pygame.K_RETURN)
        for _ in range(3):
            self.game.enemies[0].tile = self.game.player.tile
            self.game.resolve_collisions()
        self.assertEqual((self.game.state, self.game.lives), ("LOSS", 0))
        self.press(pygame.K_RETURN)
        self.assert_fresh()

    def test_win_requires_power_and_regular_pellets(self):
        # Clearing regular pellets alone cannot win; the last power pellet ends play.
        self.press(pygame.K_RETURN)
        for tile in [tile for tile, kind in self.game.pellets.items() if kind == "."]:
            self.place_player(tile)
            self.game.collect_pellet()
        self.assertEqual((self.game.state, self.game.score, len(self.game.pellets)), ("PLAYING", 1680, 4))
        for tile in list(self.game.pellets):
            self.place_player(tile)
            self.game.collect_pellet()
        self.assertEqual((self.game.state, self.game.score), ("WIN", 1880))
        self.press(pygame.K_KP_ENTER)
        self.assert_fresh()

    def test_physical_route_collects_entire_maze(self):
        # Traverse BFS routes using the real movement/update code, with enemies parked.
        self.press(pygame.K_RETURN)
        self.park_enemies()
        steps = 0
        while self.game.pellets:
            start = self.game.player.tile
            queue, paths = deque([start]), {start: []}
            target = None
            while queue:
                tile = queue.popleft()
                if tile in self.game.pellets:
                    target = tile
                    break
                for direction in main.DIRECTIONS:
                    neighbor = main.adjacent(tile, direction)
                    if self.game.walkable(neighbor) and neighbor not in paths:
                        paths[neighbor] = paths[tile] + [direction]
                        queue.append(neighbor)
            self.assertIsNotNone(target)
            for direction in paths[target]:
                self.game.desired = direction
                for _ in range(5):
                    self.game.update(0.05)
                steps += 1
                self.assertLess(steps, 2000)
                if self.game.state == "WIN":
                    break
        self.assertEqual((self.game.state, self.game.score, self.game.lives), ("WIN", 1880, 3))

    def test_powered_wins_clear_effects_and_restart(self):
        # Reproduce both QA-002 paths through collection and the actual update method.
        folder = Path(__file__).parent / "verification"
        folder.mkdir(exist_ok=True)
        for final_tile, label in (((1, 1), "power"), ((9, 15), "regular")):
            self.game.reset_game()
            for tile in list(self.game.pellets):
                if tile != final_tile:
                    self.place_player(tile)
                    self.game.collect_pellet()
            self.game.power_timer = 2.0
            self.game.life_notice_timer = 0.8
            self.place_player(final_tile)
            self.game.update(0)
            self.assertEqual((self.game.state, self.game.score, len(self.game.pellets)), ("WIN", 1880, 0))
            self.assertEqual((self.game.power_timer, self.game.life_notice_timer), (0, 0))
            self.game.draw(self.surface)
            pygame.image.save(self.surface, folder / f"win_final_{label}.png")
            self.game.draw_world(self.surface)
            self.assertEqual(self.surface.get_at((370, 46)), pygame.Color(main.NAVY))
            self.game.update(0.05)
            self.assertEqual((self.game.score, self.game.power_timer), (1880, 0))
            self.press(pygame.K_RETURN)
            self.assert_fresh()

    def test_life_notice_preserves_play_and_expires(self):
        # Reproduce QA-001 with simultaneous contact, then move during visible feedback.
        self.press(pygame.K_RETURN)
        self.place_player((9, 15))
        self.game.collect_pellet()
        pellets_before = dict(self.game.pellets)
        for enemy in self.game.enemies:
            enemy.tile = self.game.player.tile
        self.game.resolve_collisions()
        self.assertEqual((self.game.lives, self.game.score, self.game.life_notice_timer), (2, 10, 1.2))
        self.assertEqual(self.game.pellets, pellets_before)
        self.assertEqual(self.game.player.tile, self.game.player.start)
        self.assertTrue(all(enemy.tile == enemy.start for enemy in self.game.enemies))
        folder = Path(__file__).parent / "verification"
        folder.mkdir(exist_ok=True)
        self.game.draw(self.surface)
        pygame.image.save(self.surface, folder / "life_lost.png")
        notice_hud = self.surface.subsurface((18, 39, 230, 20)).copy()

        # One normal update after an arrow press must already move Pip while the cue remains.
        self.park_enemies()
        before = self.game.player.position.copy()
        self.press(pygame.K_RIGHT)
        self.game.update(0.05)
        self.assertAlmostEqual(self.game.player.position.x - before.x, 6.4)
        self.assertAlmostEqual(self.game.life_notice_timer, 1.15)
        for _ in range(22):
            self.game.update(0.05)
        self.assertAlmostEqual(self.game.life_notice_timer, 0.05)
        self.game.update(0.05)
        self.assertEqual(self.game.life_notice_timer, 0)
        self.assertEqual((self.game.lives, self.game.state), (2, "PLAYING"))
        self.game.draw(self.surface)
        pygame.image.save(self.surface, folder / "life_notice_expired.png")
        expired_hud = self.surface.subsurface((18, 39, 230, 20))
        self.assertNotEqual(pygame.image.tostring(notice_hud, "RGB"),
                            pygame.image.tostring(expired_hud, "RGB"))

    def test_result_screens_freeze_all_simulation(self):
        # Neither movement nor timers nor scoring can advance behind a result screen.
        for state in ("WIN", "LOSS"):
            self.game.state = state
            self.game.power_timer = 3
            self.game.desired = main.RIGHT
            before = (self.game.player.position, [e.position for e in self.game.enemies],
                      self.game.score, self.game.lives, dict(self.game.pellets), self.game.elapsed)
            self.game.update(0.05)
            after = (self.game.player.position, [e.position for e in self.game.enemies],
                     self.game.score, self.game.lives, dict(self.game.pellets), self.game.elapsed)
            self.assertEqual(before, after)
            self.assertEqual(self.game.power_timer, 3)

    def test_exit_from_every_screen(self):
        # Exercise both global exit event types against every named screen.
        for state in ("TITLE", "PLAYING", "WIN", "LOSS"):
            for event in (pygame.event.Event(pygame.QUIT),
                          pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)):
                self.game.state, self.game.running = state, True
                self.game.handle_event(event)
                self.assertFalse(self.game.running)

    def test_render_all_screens(self):
        # Save actual rendered surfaces for visual inspection, including power mode.
        folder = Path(__file__).parent / "verification"
        folder.mkdir(exist_ok=True)
        for label, state, power in (("title", "TITLE", 0), ("playing", "PLAYING", 0),
                                    ("power", "PLAYING", 4.8), ("win", "WIN", 0), ("loss", "LOSS", 0)):
            self.game.reset_game()
            self.game.state, self.game.power_timer = state, power
            if state == "WIN":
                self.game.pellets.clear()
                self.game.score = 1880
            elif state == "LOSS":
                self.game.lives, self.game.score = 0, 730
            self.game.draw(self.surface)
            self.assertEqual(self.surface.get_size(), (672, 608))
            pygame.image.save(self.surface, folder / f"{label}.png")


# Return a meaningful process status and report startup failures without swallowing them.
if __name__ == "__main__":
    try:
        unittest.main(verbosity=2)
    except pygame.error as error:
        print(f"Verification could not initialize Pygame: {error}")
        raise SystemExit(1)
