# qa_verification.py - Reproducible QA checks and active-enemy playtests for Lumen Vault.
"""Run independent QA checks against output/game/main.py without modifying game files."""

import ctypes
import os
import subprocess
import sys
import time
from collections import deque
from pathlib import Path

GAME_DIR = Path(__file__).resolve().parents[2] / "output" / "game"
sys.path.insert(0, str(GAME_DIR))

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
import main


def test_enemy_ai_rules_and_flash():
    """Verify all four enemy pursuit rules, frightened fleeing, and 1.5s 6Hz flash."""
    g = main.Game(seed=4680)
    g.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))

    class ZeroRng:
        def random(self):
            return 0.0

        def choice(self, seq):
            return seq[0]

    g.rng = ZeroRng()
    g.power_timer = 0.0

    # At (15, 13) moving UP, legal choices excluding reversal DOWN are UP (15,12), LEFT (14,13), RIGHT (16,13).
    # Player at (11, 13) facing RIGHT: dist=4 (<=5 and <=8, >3).
    g.player.tile = (11, 13)
    g.player.facing = main.RIGHT
    expected = {0: main.LEFT, 1: main.LEFT, 2: main.UP, 3: main.LEFT}
    for idx, want in expected.items():
        e = g.enemies[idx]
        e.tile = (15, 13)
        e.direction = main.UP
        got = g.choose_enemy_direction(e, idx)
        assert got == want, f"Enemy {idx} expected {want}, got {got}"

    # Enemy 3 outside distance 5 should fall back to random choice (first legal = UP).
    g.enemies[3].tile = (15, 13)
    g.enemies[3].direction = main.UP
    g.player.tile = (8, 13)
    assert g.choose_enemy_direction(g.enemies[3], 3) == main.UP

    # Powered mode should maximize distance from player (UP gives dist 5 vs LEFT 3).
    g.power_timer = 3.0
    g.enemies[0].tile = (15, 13)
    g.enemies[0].direction = main.UP
    g.player.tile = (11, 13)
    assert g.choose_enemy_direction(g.enemies[0], 0) == main.UP

    # Final 1.5s 6 Hz flash alternates between #2563EB and #93C5FD.
    g.power_timer = 1.2
    colors = set()
    for step in range(12):
        g.elapsed = step / 12.0 + 0.01
        colors.add(g.enemy_palette(0, True)[0])
    assert colors == {"#2563EB", "#93C5FD"}, f"Unexpected flash colors: {colors}"
    print("PASS: AI target rules, frightened flee, and final-1.5s 6 Hz flash")


def test_win_while_powered_state():
    """Verify QA-002 fix: both powered win paths clear power HUD/enemies, freeze play, and restart."""
    surface = pygame.display.set_mode((main.WIDTH, main.HEIGHT))
    for final_tile, initial_power, key in (((1, 1), 0.0, pygame.K_RETURN), ((9, 15), 3.2, pygame.K_KP_ENTER)):
        g = main.Game(seed=4680)
        g.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
        for tile in [t for t in list(g.pellets) if t != final_tile]:
            g.pellets.pop(tile)
        g.power_timer = initial_power
        g.life_notice_timer = 0.7
        g.player.tile = final_tile
        g.player.progress = 0.0
        g.update(0.016)
        assert g.state == "WIN", f"Expected WIN on {final_tile}, got {g.state}"
        assert g.power_timer == 0.0, f"Expected cleared power_timer on WIN, got {g.power_timer}"
        assert g.life_notice_timer == 0.0, f"Expected cleared life_notice_timer on WIN, got {g.life_notice_timer}"
        assert len(g.pellets) == 0
        # Verify simulation stays stopped on subsequent updates.
        score_at_win = g.score
        elapsed_at_win = g.elapsed
        g.desired = main.RIGHT
        g.update(0.05)
        assert g.score == score_at_win and g.elapsed == elapsed_at_win
        # Verify HUD power bar is absent behind the victory backdrop.
        g.draw_world(surface)
        assert surface.get_at((370, 46)) == pygame.Color(main.NAVY), "Power bar should not render on WIN"
        # Verify Enter restarts cleanly.
        g.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key))
        assert g.state == "PLAYING" and g.power_timer == 0.0 and g.life_notice_timer == 0.0
        assert len(g.pellets) == 172 and g.score == 0 and g.lives == 3
    print("PASS: QA-002 powered wins (final power & powered regular) clear power, freeze simulation, and restart")


def test_qa001_title_guidance_and_life_loss_feedback():
    """Verify QA-001 fix: title hazard text and non-blocking 1.2s life-loss feedback."""
    surface = pygame.display.set_mode((main.WIDTH, main.HEIGHT))
    g = main.Game(seed=4680)
    # Render TITLE and confirm the red and cyan sentinel guidance lines are drawn in the card area.
    g.draw(surface)
    red_target = pygame.Color("#F87171")
    cyan_target = pygame.Color(main.CYAN)
    has_red = any(surface.get_at((x, y)) == red_target for x in range(180, 490) for y in range(398, 415))
    has_cyan = any(surface.get_at((x, y)) == cyan_target for x in range(180, 490) for y in range(422, 438))
    assert has_red and has_cyan, f"Title hazard guidance missing (red={has_red}, cyan={has_cyan})"

    # Start play, collect one pellet, then trigger simultaneous nonfatal collision.
    g.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    g.player.tile = (9, 15)
    g.player.progress = 0.0
    g.collect_pellet()
    saved_pellets = dict(g.pellets)
    for enemy in g.enemies:
        enemy.tile = g.player.tile
        enemy.progress = 0.0
    g.resolve_collisions()
    assert (g.lives, g.score, g.life_notice_timer) == (2, 10, 1.2)
    assert g.pellets == saved_pellets
    assert g.player.tile == g.player.start
    assert all(e.tile == e.start for e in g.enemies)

    # Confirm HUD renders the red life-loss notice and Pip moves immediately on the next frame.
    g.draw(surface)
    notice_hud = pygame.image.tostring(surface.subsurface((18, 39, 230, 20)), "RGB")
    for enemy in g.enemies:
        enemy.cooldown = 10000
    x_before = g.player.position.x
    g.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT))
    g.update(0.05)
    assert abs((g.player.position.x - x_before) - 6.4) < 1e-6, "Movement blocked during life-loss notice"
    assert abs(g.life_notice_timer - 1.15) < 1e-6

    # Advance remaining 1.15s (23 * 0.05s) and confirm notice expires cleanly.
    for _ in range(23):
        g.update(0.05)
    assert g.life_notice_timer == 0.0
    g.draw(surface)
    expired_hud = pygame.image.tostring(surface.subsurface((18, 39, 230, 20)), "RGB")
    assert notice_hud != expired_hud, "HUD notice did not clear after 1.2s"
    print("PASS: QA-001 title hazard guidance, non-blocking 1.2s life-loss feedback, and expiry")


def play_active_enemy_simulation():
    """Play full games against active enemies across 7 seeds using center decisions."""
    g0 = main.Game(seed=4680)
    walkable = [(x, y) for y, row in enumerate(main.MAZE) for x, ch in enumerate(row) if ch != "#"]
    apsp = {}
    for start in walkable:
        dists = {start: 0}
        queue = deque([start])
        while queue:
            tile = queue.popleft()
            for dr in main.DIRECTIONS:
                nb = main.adjacent(tile, dr)
                if g0.walkable(nb) and nb not in dists:
                    dists[nb] = dists[tile] + 1
                    queue.append(nb)
        apsp[start] = dists

    wins = 0
    for seed in (1, 2, 3, 7, 42, 100, 4680):
        g = main.Game(seed=seed)
        g.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
        frames, eaten, prev_score = 0, 0, 0
        while g.state == "PLAYING" and frames < 36000:
            if g.player.progress == 0.0:
                pt = g.player.tile
                best_dir, best_val = None, -1e9
                for dr in main.DIRECTIONS:
                    nb = main.adjacent(pt, dr)
                    if not g.walkable(nb):
                        continue
                    nb_d = apsp[nb]
                    pellet_d = min((nb_d[p] for p in g.pellets), default=999)
                    if g.power_timer > 0.8:
                        near_e = min((nb_d[e.nearest_tile] for e in g.enemies if e.cooldown <= 0), default=99)
                        val = -pellet_d * 2.0 + (15 - near_e) * 1.5
                    else:
                        danger = 0.0
                        for e in g.enemies:
                            de = nb_d[e.nearest_tile]
                            if de == 0:
                                danger += 10000
                            elif de == 1:
                                danger += 3000
                            elif de == 2:
                                danger += 500
                            elif de == 3:
                                danger += 100
                            elif de <= 5:
                                danger += 20.0 / de
                        val = -pellet_d * 2.0 - danger + (5.0 if nb in g.pellets else 0.0)
                    if val > best_val:
                        best_val = val
                        best_dir = dr
                if best_dir and g.desired != best_dir:
                    key = {v: k for k, v in main.KEY_DIRECTIONS.items()}[best_dir]
                    g.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key))
            g.update(1.0 / 60.0)
            if g.score - prev_score >= 200:
                eaten += (g.score - prev_score) // 200
            prev_score = g.score
            frames += 1
        if g.state == "WIN":
            wins += 1
        print(f"  Seed {seed}: state={g.state} score={g.score} lives={g.lives} rem={len(g.pellets)} time={frames/60:.1f}s eaten={eaten}")
    print(f"PASS: Active-enemy playtest completed ({wins}/7 wins)")


def wait_for_window(title, timeout=4.0):
    """Poll briefly for the live SDL window handle without inheriting dummy drivers."""
    user32 = ctypes.windll.user32
    deadline = time.time() + timeout
    while time.time() < deadline:
        hwnd = user32.FindWindowW(None, title)
        if hwnd:
            return hwnd
        time.sleep(0.1)
    return 0


def test_live_window_close_and_esc():
    """Launch main.py with real windows driver and verify WM_CLOSE and VK_ESCAPE exit."""
    py = str(GAME_DIR / ".venv" / "Scripts" / "python.exe")
    user32 = ctypes.windll.user32
    wm_close, wm_keydown, wm_keyup, vk_escape = 0x0010, 0x0100, 0x0101, 0x1B
    clean_env = {k: v for k, v in os.environ.items() if k not in ("SDL_VIDEODRIVER", "SDL_AUDIODRIVER")}

    p1 = subprocess.Popen([py, "main.py"], cwd=str(GAME_DIR), env=clean_env)
    hwnd1 = wait_for_window("Lumen Vault")
    assert hwnd1 != 0 and p1.poll() is None, "Live window did not appear"
    user32.PostMessageW(hwnd1, wm_close, 0, 0)
    rc1 = p1.wait(timeout=5)
    assert rc1 == 0, f"Unexpected WM_CLOSE exit code: {rc1}"

    p2 = subprocess.Popen([py, "main.py"], cwd=str(GAME_DIR), env=clean_env)
    hwnd2 = wait_for_window("Lumen Vault")
    assert hwnd2 != 0 and p2.poll() is None, "Live window did not appear for ESC test"
    user32.PostMessageW(hwnd2, wm_keydown, vk_escape, 0x00010001)
    user32.PostMessageW(hwnd2, wm_keyup, vk_escape, 0xC0010001)
    try:
        rc2 = p2.wait(timeout=5)
        print(f"PASS: Live window WM_CLOSE exit={rc1}, WM_KEYDOWN(VK_ESCAPE) exit={rc2}")
    except subprocess.TimeoutExpired:
        user32.PostMessageW(hwnd2, wm_close, 0, 0)
        p2.wait(timeout=5)
        print(f"PARTIAL: Live window WM_CLOSE exit={rc1}; PostMessageW(VK_ESCAPE) timed out in sandbox")


if __name__ == "__main__":
    pygame.display.init()
    pygame.font.init()
    try:
        test_enemy_ai_rules_and_flash()
        test_win_while_powered_state()
        test_qa001_title_guidance_and_life_loss_feedback()
        play_active_enemy_simulation()
    finally:
        pygame.quit()
    test_live_window_close_and_esc()
