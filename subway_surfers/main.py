#!/usr/bin/env python3
"""Subway Surfers 3D — Hybrid C++20 + OpenGL 4.1 Micro-Bump PBR + Snappy GPU UI."""

from __future__ import annotations

import os
import sys
from pathlib import Path


def _ensure_venv() -> None:
    try:
        import moderngl  # noqa: F401
        import pygame  # noqa: F401
        import cairo  # noqa: F401
        import glm  # noqa: F401
    except ImportError:
        here = Path(__file__).resolve().parent
        venv_dir = here.parent / "venv"
        venv_py = venv_dir / "bin" / "python"
        if venv_py.exists() and Path(sys.prefix) != venv_dir:
            os.execv(str(venv_py), [str(venv_py), str(Path(__file__).resolve()), *sys.argv[1:]])
        raise


_ensure_venv()

import time
import moderngl
import pygame

from cpp_core import (
    BIOME_NEON_TOKYO,
    BIOME_SUNSET_CANYON,
    BIOME_URBAN_METRO,
    EVT_COIN,
    EVT_CRASH,
    EVT_HOVERBOARD_BREAK,
    EVT_HOVERBOARD_ON,
    EVT_JUMP,
    EVT_LAND_GROUND,
    EVT_LAND_ROOF,
    EVT_LANE_SWITCH,
    EVT_MILESTONE,
    EVT_NEAR_MISS,
    EVT_PICKUP_KEY,
    EVT_POWERUP_JETPACK,
    EVT_POWERUP_MAGNET,
    EVT_POWERUP_MULT,
    EVT_POWERUP_SNEAKERS,
    EVT_ROLL_SLAM,
    EVT_RUN_START,
    EVT_STUMBLE,
    EVT_SUPER_JUMP,
    EVT_TRAIN_HORN,
    NativeSurferCore,
    STATE_GAME_OVER,
    STATE_MENU,
    STATE_PAUSED,
    STATE_RUNNING,
    STATE_SAVE_ME,
)
from engine.audio_synth import AudioEngine
from engine.renderer import WorldRenderer
from engine.save_manager import SaveManager
from engine.ui_system import SnappyUISystem


class SubwaySurfersApp:
    def __init__(self) -> None:
        os.environ.setdefault("SDL_VIDEO_HIGHDPI_DISABLED", "0")
        pygame.init()

        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MAJOR_VERSION, 4)
        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_MINOR_VERSION, 1)
        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_PROFILE_MASK, pygame.GL_CONTEXT_PROFILE_CORE)
        pygame.display.gl_set_attribute(pygame.GL_CONTEXT_FORWARD_COMPATIBLE_FLAG, 1)
        pygame.display.gl_set_attribute(pygame.GL_DEPTH_SIZE, 24)
        pygame.display.gl_set_attribute(pygame.GL_DOUBLEBUFFER, 1)

        init_w, init_h = 760, 920
        flags = pygame.OPENGL | pygame.DOUBLEBUF | pygame.RESIZABLE | getattr(pygame, "ALLOW_HIGHDPI", 0)
        pygame.display.set_mode((init_w, init_h), flags, vsync=1)
        pygame.display.set_caption("Subway Surfers 3D  —  C++20 & OpenGL 4.1 PBR")

        self.ctx = moderngl.create_context(require=410)
        self.save_mgr = SaveManager()
        sd = self.save_mgr.data

        self.audio = AudioEngine(sfx_enabled=sd.sfx_enabled, music_enabled=sd.music_enabled)
        self.core = NativeSurferCore()
        self._sync_upgrades_to_core()
        self.core.set_biome(sd.selected_biome)
        self.core.reset_to_menu()

        win_w, win_h = pygame.display.get_window_size()
        fb_w, fb_h = self.ctx.screen.size

        self.renderer = WorldRenderer(self.ctx, fb_w, fb_h)
        self.renderer.crew_index = sd.selected_crew
        self.renderer.board_index = sd.selected_board
        self.renderer.set_biome(sd.selected_biome)

        self.ui = SnappyUISystem(self.ctx, win_w, win_h, self.save_mgr)

        self.running = True
        self.run_recorded = False
        self.was_running_before_quit_prompt = False
        self.last_space_tap = 0.0
        self.drag_origin: tuple[float, float] | None = None
        self.drag_consumed = False

    def _sync_upgrades_to_core(self) -> None:
        sd = self.save_mgr.data
        self.core.configure_upgrades(
            base_mult=sd.star_multiplier,
            jetpack_dur=sd.duration_for("jetpack"),
            magnet_dur=sd.duration_for("magnet"),
            sneakers_dur=sd.duration_for("sneakers"),
            mult_dur=sd.duration_for("multiplier"),
            board_dur=14.0,
        )

    def _request_quit_confirmation(self) -> None:
        """Intercepts window close (X) & Esc/Quit to show 'Are you sure you want to quit?'."""
        if self.ui.quit_confirm_open:
            return
        self.audio.play("ui_click")
        if self.core.tel.state == STATE_RUNNING:
            self.was_running_before_quit_prompt = True
            self.core.set_paused(True)
        else:
            self.was_running_before_quit_prompt = False
        self.ui.open_quit_confirm()

    def _cancel_quit_confirmation(self) -> None:
        self.audio.play("ui_click")
        self.ui.close_quit_confirm()
        if self.was_running_before_quit_prompt and self.core.tel.state == STATE_PAUSED:
            self.core.set_paused(False)
        self.was_running_before_quit_prompt = False

    def _confirm_exit_now(self) -> None:
        tel = self.core.tel
        if tel.state in (STATE_RUNNING, STATE_PAUSED, STATE_SAVE_ME) and not self.run_recorded and (tel.score > 0 or tel.run_coins > 0):
            self.save_mgr.record_run(tel.score, tel.run_coins, tel.run_keys)
            self.run_recorded = True
        self.save_mgr.save()
        self.running = False

    def _begin_new_run(self) -> None:
        self._sync_upgrades_to_core()
        self.run_recorded = False
        self.ui.last_run_new_best = False
        self.ui.save_me_timer = 3.6
        self.core.start_run()
        self.ui.push_toast("SURF'S UP!", (0.32, 0.98, 0.48))

    def _finalize_gameover(self) -> None:
        if not self.run_recorded:
            tel = self.core.tel
            self.ui.last_run_new_best = self.save_mgr.record_run(tel.score, tel.run_coins, tel.run_keys)
            self.run_recorded = True
            if self.ui.last_run_new_best:
                self.audio.play("powerup")
                self.ui.push_toast("NEW HIGH SCORE!", (1.0, 0.88, 0.22))
        self.core.end_run_gameover()

    def _try_summon_hoverboard(self) -> None:
        sd = self.save_mgr.data
        tel = self.core.tel
        if tel.state != STATE_RUNNING or tel.hoverboard_active or tel.hoverboard_cooldown > 0.0:
            return
        if sd.hoverboards > 0:
            sd.hoverboards -= 1
            self.save_mgr.save()
            self.core.activate_hoverboard()
        else:
            self.ui.push_toast("NO HOVERBOARDS!", (1.0, 0.42, 0.35))

    def _handle_ui_action(self, action: str | None) -> None:
        if not action:
            return
        sd = self.save_mgr.data
        tel = self.core.tel

        if action == "ask_quit":
            self._request_quit_confirmation()
            return
        if action == "cancel_quit":
            self._cancel_quit_confirmation()
            return
        if action == "confirm_quit":
            self.audio.play("ui_click")
            self._confirm_exit_now()
            return

        self.audio.play("ui_click")

        if action in ("start_run", "restart"):
            self._begin_new_run()
        elif action == "pause":
            self.core.set_paused(True)
        elif action == "resume":
            self.core.set_paused(False)
        elif action == "go_menu":
            if tel.state in (STATE_SAVE_ME, STATE_PAUSED) and not self.run_recorded and tel.score > 0:
                self.save_mgr.record_run(tel.score, tel.run_coins, tel.run_keys)
                self.run_recorded = True
            self.ui.set_menu_tab(0)
            self.core.reset_to_menu()
        elif action == "use_board":
            self._try_summon_hoverboard()
        elif action == "toggle_audio":
            new_state = not (sd.music_enabled or sd.sfx_enabled)
            sd.music_enabled = new_state
            sd.sfx_enabled = new_state
            self.audio.sfx_enabled = new_state
            self.audio.set_music_enabled(new_state)
            self.save_mgr.save()
        elif action == "tab_home":
            self.ui.set_menu_tab(0)
        elif action == "tab_crew":
            self.ui.set_menu_tab(1)
        elif action == "tab_worlds":
            self.ui.set_menu_tab(2)
        elif action == "tab_shop":
            self.ui.set_menu_tab(3)
        elif action.startswith("select_crew_"):
            idx = int(action.split("_")[-1])
            sd.selected_crew = idx
            self.renderer.crew_index = idx
            self.save_mgr.save()
            self.ui.push_toast(f"RUNNER: {['FRESH', 'JAKE', 'NOVA'][idx]}", (0.28, 0.94, 1.0))
        elif action.startswith("select_board_"):
            idx = int(action.split("_")[-1])
            sd.selected_board = idx
            self.renderer.board_index = idx
            self.save_mgr.save()
            self.ui.push_toast("BOARD EQUIPPED!", (1.0, 0.84, 0.22))
        elif action.startswith("select_biome_"):
            bid = int(action.split("_")[-1])
            sd.selected_biome = bid
            self.core.set_biome(bid)
            self.renderer.set_biome(bid)
            self.save_mgr.save()
            names = {
                BIOME_SUNSET_CANYON: "SUNSET CANYON",
                BIOME_URBAN_METRO: "URBAN METRO",
                BIOME_NEON_TOKYO: "NEO TOKYO",
            }
            self.ui.push_toast(names.get(bid, "WORLD SELECTED"), (1.0, 0.78, 0.28))
        elif action.startswith("upg_"):
            key = action[4:]
            cost = sd.upgrade_cost(key)
            if cost > 0 and sd.total_coins >= cost:
                sd.total_coins -= cost
                sd.upgrades[key] = sd.upgrades.get(key, 1) + 1
                self.save_mgr.save()
                self._sync_upgrades_to_core()
                self.audio.play("powerup")
                self.ui.push_toast(f"{key.upper()} UPGRADED!", (0.32, 0.98, 0.48))
            elif cost > 0:
                self.ui.push_toast("NEED MORE COINS!", (1.0, 0.45, 0.35))
        elif action == "buy_board":
            if sd.total_coins >= 100:
                sd.total_coins -= 100
                sd.hoverboards += 1
                self.save_mgr.save()
                self.audio.play("powerup")
                self.ui.push_toast("+1 HOVERBOARD!", (0.28, 0.95, 1.0))
            else:
                self.ui.push_toast("NEED 100 COINS!", (1.0, 0.45, 0.35))
        elif action == "buy_star":
            if sd.star_multiplier < 30 and sd.total_coins >= 250:
                sd.total_coins -= 250
                sd.star_multiplier += 1
                self.save_mgr.save()
                self._sync_upgrades_to_core()
                self.audio.play("powerup")
                self.ui.push_toast(f"STAR MULTIPLIER x{sd.star_multiplier}!", (1.0, 0.88, 0.22))
        elif action == "revive_key":
            if sd.total_keys >= 1:
                sd.total_keys -= 1
                self.save_mgr.save()
                self.core.revive_run()
                self.ui.save_me_timer = 3.6
                self.ui.push_toast("SAVED! KEEP RUNNING!", (0.28, 0.96, 1.0))
            else:
                self._finalize_gameover()
        elif action == "skip_save_me":
            self._finalize_gameover()

    def _process_engine_events(self) -> None:
        tel = self.core.tel
        ev = int(tel.events)
        if ev == 0:
            return

        if ev & EVT_RUN_START:
            self.audio.play("whistle")
        if ev & EVT_COIN:
            self.audio.play_coin(tel.coin_combo)
            self.ui.trigger_coin_pulse()
        if ev & EVT_LANE_SWITCH:
            self.audio.play("swipe_l" if tel.current_lane < tel.prev_lane else "swipe_r")
        if ev & EVT_SUPER_JUMP:
            self.audio.play("super_jump")
        elif ev & EVT_JUMP:
            self.audio.play("jump")
        if ev & EVT_ROLL_SLAM:
            self.audio.play("roll")
        if ev & EVT_LAND_ROOF:
            self.audio.play("land_roof")
        elif ev & EVT_LAND_GROUND:
            self.audio.play("land_ground")
        if ev & EVT_TRAIN_HORN:
            self.audio.play("horn")
        if ev & EVT_HOVERBOARD_ON:
            self.audio.play("board_on")
            self.ui.push_toast("HOVERBOARD SHIELD!", (0.25, 0.95, 1.0))
        if ev & EVT_HOVERBOARD_BREAK:
            self.audio.play("shield_break")
            self.ui.push_toast("SHIELD SAVED YOU!", (0.28, 0.96, 1.0))
        if ev & EVT_POWERUP_JETPACK:
            self.audio.play("powerup")
            self.ui.push_toast("JETPACK RUSH!", (1.0, 0.48, 0.18))
        if ev & EVT_POWERUP_MAGNET:
            self.audio.play("powerup")
            self.ui.push_toast("COIN MAGNET!", (1.0, 0.28, 0.52))
        if ev & EVT_POWERUP_SNEAKERS:
            self.audio.play("powerup")
            self.ui.push_toast("SUPER SNEAKERS!", (0.28, 0.98, 0.42))
        if ev & EVT_POWERUP_MULT:
            self.audio.play("powerup")
            self.ui.push_toast("2X MULTIPLIER!", (1.0, 0.86, 0.20))
        if ev & EVT_PICKUP_KEY:
            self.audio.play("powerup")
            self.ui.push_toast("+1 REVIVAL KEY!", (0.28, 0.96, 1.0))
        if ev & EVT_NEAR_MISS:
            self.audio.play("swipe_r")
            self.ui.trigger_score_pulse()
            self.ui.push_toast("NEAR MISS! +150", (1.0, 0.86, 0.22))
        if ev & EVT_MILESTONE:
            self.ui.trigger_score_pulse()
        if ev & EVT_STUMBLE:
            self.audio.play("whistle")
            self.ui.push_toast("WATCH OUT!", (1.0, 0.42, 0.26))
        if ev & EVT_CRASH:
            self.audio.play("crash")
            self.ui.save_me_timer = 3.6
            if self.save_mgr.data.total_keys <= 0:
                self._finalize_gameover()

    def _handle_keydown(self, key: int) -> None:
        # 1. If Quit Confirmation Modal is open, handle ESC (Cancel) or ENTER/Q/Y (Confirm)
        if self.ui.quit_confirm_open:
            if key in (pygame.K_ESCAPE, pygame.K_n, pygame.K_SPACE):
                self._cancel_quit_confirmation()
            elif key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_q, pygame.K_y):
                self._confirm_exit_now()
            return

        state = self.core.tel.state
        now = time.perf_counter()

        if key == pygame.K_m:
            self._handle_ui_action("toggle_audio")
            return
        if key in (pygame.K_1, pygame.K_2, pygame.K_3):
            bid = key - pygame.K_1
            self.save_mgr.data.selected_biome = bid
            self.core.set_biome(bid)
            self.renderer.set_biome(bid)
            self.save_mgr.save()
            names = ["SUNSET CANYON", "URBAN METRO", "NEO TOKYO"]
            self.ui.push_toast(names[bid], (1.0, 0.82, 0.25))
            return

        if state == STATE_MENU:
            if key in (pygame.K_SPACE, pygame.K_RETURN):
                self._begin_new_run()
            elif key == pygame.K_ESCAPE:
                if self.ui.menu_tab != 0:
                    self.ui.set_menu_tab(0)
                    self.audio.play("ui_click")
                else:
                    self._request_quit_confirmation()
            elif key == pygame.K_q:
                self._request_quit_confirmation()
            return

        if state == STATE_RUNNING:
            if key in (pygame.K_LEFT, pygame.K_a):
                self.core.move_left()
            elif key in (pygame.K_RIGHT, pygame.K_d):
                self.core.move_right()
            elif key in (pygame.K_UP, pygame.K_w):
                self.core.jump()
            elif key in (pygame.K_DOWN, pygame.K_s):
                self.core.roll()
            elif key == pygame.K_SPACE:
                if now - self.last_space_tap < 0.28:
                    self._try_summon_hoverboard()
                    self.last_space_tap = 0.0
                else:
                    self.core.jump()
                    self.last_space_tap = now
            elif key in (pygame.K_e, pygame.K_h, pygame.K_LSHIFT, pygame.K_RSHIFT):
                self._try_summon_hoverboard()
            elif key in (pygame.K_ESCAPE, pygame.K_p):
                self.core.set_paused(True)
                self.audio.play("ui_click")
            elif key == pygame.K_r:
                self._begin_new_run()
            return

        if state == STATE_PAUSED:
            if key in (pygame.K_ESCAPE, pygame.K_p, pygame.K_SPACE):
                self.core.set_paused(False)
                self.audio.play("ui_click")
            elif key == pygame.K_r:
                self._begin_new_run()
            elif key == pygame.K_q:
                self._request_quit_confirmation()
            return

        if state == STATE_SAVE_ME:
            if key == pygame.K_e:
                self._handle_ui_action("revive_key")
            elif key in (pygame.K_SPACE, pygame.K_ESCAPE):
                self._finalize_gameover()
            return

        if state == STATE_GAME_OVER:
            if key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_r):
                self._begin_new_run()
            elif key == pygame.K_ESCAPE:
                self._handle_ui_action("go_menu")
            elif key == pygame.K_q:
                self._request_quit_confirmation()

    def run(self) -> None:
        prev_t = time.perf_counter()
        fps_smooth = 60.0

        while self.running:
            now = time.perf_counter()
            dt = min(0.05, max(0.0005, now - prev_t))
            prev_t = now
            fps_smooth = fps_smooth * 0.92 + (1.0 / dt) * 0.08

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    # Intercept window close button ("X" / Cmd+Q) -> Show Quit Confirmation!
                    if not self.ui.quit_confirm_open:
                        self._request_quit_confirmation()
                    else:
                        self._confirm_exit_now()
                elif event.type == pygame.VIDEORESIZE:
                    win_w, win_h = pygame.display.get_window_size()
                    fb_w, fb_h = self.ctx.screen.size
                    self.renderer.resize(fb_w, fb_h)
                    self.ui.resize(win_w, win_h)
                elif event.type == pygame.KEYDOWN:
                    self._handle_keydown(event.key)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mx, my = event.pos
                    self.ui.on_mouse_down(mx, my)
                    if not self.ui.quit_confirm_open and self.ui.pressed_id is None and self.core.tel.state == STATE_RUNNING:
                        self.drag_origin = (mx, my)
                        self.drag_consumed = False
                elif event.type == pygame.MOUSEMOTION:
                    if not self.ui.quit_confirm_open and self.drag_origin is not None and not self.drag_consumed and self.core.tel.state == STATE_RUNNING:
                        dx = event.pos[0] - self.drag_origin[0]
                        dy = event.pos[1] - self.drag_origin[1]
                        if abs(dx) > 34 or abs(dy) > 34:
                            self.drag_consumed = True
                            if abs(dx) > abs(dy):
                                if dx < 0:
                                    self.core.move_left()
                                else:
                                    self.core.move_right()
                            else:
                                if dy < 0:
                                    self.core.jump()
                                else:
                                    self.core.roll()
                elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                    self.drag_origin = None
                    clicked = self.ui.on_mouse_up(*event.pos)
                    self._handle_ui_action(clicked)

            if self.core.tel.state == STATE_SAVE_ME and not self.ui.quit_confirm_open and self.ui.save_me_timer <= 0.0:
                self._finalize_gameover()

            # 1. Step C++20 Physics & World Generator
            tel = self.core.step(dt)
            self._process_engine_events()

            # 2. Update Snappy UI Springs & Hover State
            mx, my = pygame.mouse.get_pos()
            if self.ui.update(dt, mx, my, fps_smooth) == "hover_tick":
                self.audio.play("ui_hover")

            # 3. Render 3D World
            fb_w, fb_h = self.ctx.screen.size
            if fb_w != self.renderer.width or fb_h != self.renderer.height:
                self.renderer.resize(fb_w, fb_h)
            self.renderer.render(tel, self.core.instances_view, self.core.particles_view)

            # 4. Composite Single-Draw Retina Vector UI & Modals
            self.ui.render(tel, dt)

            pygame.display.flip()

        self.core.close()
        pygame.quit()


if __name__ == "__main__":
    app = SubwaySurfersApp()
    if "--smoke-test" in sys.argv:
        app._begin_new_run()
        for i in range(60):
            if i == 8:
                app.core.jump()
            elif i == 16:
                app.core.move_right()
            elif i == 24:
                app._try_summon_hoverboard()
            elif i == 40:
                app._request_quit_confirmation()
            elif i == 50:
                app._cancel_quit_confirmation()
            pygame.event.pump()
            tel = app.core.step(1.0 / 60.0)
            app._process_engine_events()
            app.ui.update(1.0 / 60.0, 120.0, 120.0, 60.0)
            app.renderer.render(tel, app.core.instances_view, app.core.particles_view)
            app.ui.render(tel, 1.0 / 60.0)
            pygame.display.flip()
        app.core.close()
        pygame.quit()
        print("Subway Surfers 3D polished smoke test passed cleanly!")
    else:
        app.run()
