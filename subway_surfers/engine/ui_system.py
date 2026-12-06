"""Ultra-Snappy Single-Draw GPU Vector UI System with Permanent Cache & Quit Confirmation."""

from __future__ import annotations

import math
from dataclasses import dataclass
import cairo
import moderngl
import numpy as np

from cpp_core.bridge import (
    BIOME_NEON_TOKYO,
    BIOME_SUNSET_CANYON,
    BIOME_URBAN_METRO,
    EngineTelemetry,
    STATE_GAME_OVER,
    STATE_MENU,
    STATE_PAUSED,
    STATE_RUNNING,
    STATE_SAVE_ME,
)
from . import shaders
from .renderer import BOARD_THEMES, CREW_THEMES
from .save_manager import SaveManager
from .textures import cairo_surface_to_rgba


def _rounded_rect(ctx: cairo.Context, x: float, y: float, w: float, h: float, r: float) -> None:
    r = min(r, w * 0.5, h * 0.5)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi * 0.5, 0.0)
    ctx.arc(x + w - r, y + h - r, r, 0.0, math.pi * 0.5)
    ctx.arc(x + r, y + h - r, r, math.pi * 0.5, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, math.pi * 1.5)
    ctx.close_path()


def _star_path(ctx: cairo.Context, cx: float, cy: float, r_out: float, r_in: float, rot: float = -math.pi / 2) -> None:
    for i in range(10):
        a = rot + i * math.pi / 5.0
        r = r_out if i % 2 == 0 else r_in
        px = cx + math.cos(a) * r
        py = cy + math.sin(a) * r
        if i == 0:
            ctx.move_to(px, py)
        else:
            ctx.line_to(px, py)
    ctx.close_path()


@dataclass
class SpriteRegion:
    u0: float
    v0: float
    u1: float
    v1: float
    w: float
    h: float


@dataclass
class ToastPopup:
    text: str
    accent: tuple[float, float, float]
    age: float = 0.0
    life: float = 1.25


@dataclass
class HitBox:
    action_id: str
    x: float
    y: float
    w: float
    h: float

    def contains(self, mx: float, my: float) -> bool:
        return self.x <= mx <= self.x + self.w and self.y <= my <= self.y + self.h


class UISpriteSheet:
    """2048x2048 GPU RGBA shelf-packer with protected permanent HUD/glyph region."""

    def __init__(self, ctx: moderngl.Context, size: int = 2048) -> None:
        self.ctx = ctx
        self.size = size
        self.tex = ctx.texture((size, size), 4, np.zeros((size, size, 4), dtype=np.uint8).tobytes())
        self.tex.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.tex.repeat_x = False
        self.tex.repeat_y = False

        self.cursor_x = 4
        self.cursor_y = 4
        self.row_h = 0
        self.cache: dict[str, SpriteRegion] = {}
        self._perm_cache: dict[str, SpriteRegion] = {}
        self._perm_y: int = 4

    def freeze_permanent_region(self) -> None:
        """Locks all core HUD icons & glyphs so dynamic eviction can NEVER remove them!"""
        self._perm_y = self.cursor_y + self.row_h + 6
        self.cursor_x = 4
        self.cursor_y = self._perm_y
        self.row_h = 0
        self._perm_cache = dict(self.cache)

    def clear_dynamic_if_full(self) -> None:
        if self.cursor_y > self.size - 220:
            self.cache = dict(self._perm_cache)
            self.cursor_x = 4
            self.cursor_y = self._perm_y
            self.row_h = 0

    def pack_surface(self, key: str, surf: cairo.ImageSurface, logical_scale: float = 2.0) -> SpriteRegion:
        surf.flush()
        pw, ph = surf.get_width(), surf.get_height()
        if self.cursor_x + pw + 4 > self.size:
            self.cursor_x = 4
            self.cursor_y += self.row_h + 4
            self.row_h = 0

        if self.cursor_y + ph + 4 > self.size:
            self.clear_dynamic_if_full()

        rgba = cairo_surface_to_rgba(surf)
        x, y = self.cursor_x, self.cursor_y
        self.tex.write(rgba.tobytes(), viewport=(x, y, pw, ph))

        self.cursor_x += pw + 4
        self.row_h = max(self.row_h, ph)

        inv = 1.0 / float(self.size)
        reg = SpriteRegion(
            (x + 0.5) * inv,
            (y + 0.5) * inv,
            (x + pw - 0.5) * inv,
            (y + ph - 0.5) * inv,
            pw / logical_scale,
            ph / logical_scale,
        )
        self.cache[key] = reg
        return reg


class SnappyUISystem:
    """High-refresh GPU UI with Tactile Bevels, Rolling Counters & Quit Confirmation Modal."""

    MAX_QUADS = 1024
    SCALE = 2.0

    def __init__(self, ctx: moderngl.Context, width: int, height: int, save_mgr: SaveManager) -> None:
        self.ctx = ctx
        self.width = width
        self.height = height
        self.save_mgr = save_mgr

        self.prog_ui = ctx.program(vertex_shader=shaders.UI_VERT, fragment_shader=shaders.UI_FRAG)
        unit_quad = np.array([0, 0, 1, 0, 1, 1, 0, 0, 1, 1, 0, 1], dtype=np.float32)
        self.vbo_unit = ctx.buffer(unit_quad.tobytes())
        self.vbo_quads = ctx.buffer(reserve=self.MAX_QUADS * 48, dynamic=True)
        self.vao_ui = ctx.vertex_array(
            self.prog_ui,
            [
                (self.vbo_unit, "2f", "in_unit"),
                (self.vbo_quads, "4f 4f 4f /i", "i_rect", "i_uv_rect", "i_tint"),
            ],
        )
        self._quad_buf = np.zeros((self.MAX_QUADS, 12), dtype=np.float32)
        self._quad_count = 0

        self.sheet = UISpriteSheet(ctx, 2048)
        self._bake_core_sprites()
        self.sheet.freeze_permanent_region()

        # Snappy UI state & spring physics
        self.menu_tab = 0  # 0=Home, 1=Crew&Boards, 2=Worlds, 3=Upgrades
        self.tab_anim = 1.0
        self.quit_confirm_open = False
        self.quit_anim = 0.0

        self.hovered_id: str | None = None
        self.pressed_id: str | None = None
        self.btn_scales: dict[str, float] = {}
        self.btn_vels: dict[str, float] = {}
        self.hitboxes: list[HitBox] = []

        self.coin_pulse = 1.0
        self.score_pulse = 1.0
        self._rolling_score = 0.0
        self.save_me_timer = 3.6
        self.last_run_new_best = False
        self.toasts: list[ToastPopup] = []
        self.mouse_pos = (-999.0, -999.0)
        self.fps_display = 60

    def resize(self, width: int, height: int) -> None:
        self.width = max(1, width)
        self.height = max(1, height)

    def open_quit_confirm(self) -> None:
        if not self.quit_confirm_open:
            self.quit_confirm_open = True
            self.quit_anim = 0.0

    def close_quit_confirm(self) -> None:
        self.quit_confirm_open = False

    # -----------------------------------------------------------------------
    # CRISP PYCAIRO PERMANENT HUD SPRITES
    # -----------------------------------------------------------------------
    def _bake_core_sprites(self) -> None:
        s = self.SCALE

        # 1. Pure white pixel block (protected forever in _perm_cache!)
        ws = cairo.ImageSurface(cairo.FORMAT_ARGB32, 16, 16)
        c = cairo.Context(ws)
        c.set_source_rgba(1.0, 1.0, 1.0, 1.0)
        c.paint()
        self.sheet.pack_surface("white", ws, s)

        # 2. Screenshot-Accurate Glossy Blue Pause Button ("||" top-left)
        ps = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(64 * s), int(64 * s))
        c = cairo.Context(ps)
        c.scale(s, s)
        _rounded_rect(c, 3, 6, 58, 55, 14)
        c.set_source_rgba(0.05, 0.10, 0.20, 0.72)
        c.fill()
        _rounded_rect(c, 3, 3, 58, 56, 14)
        c.set_source_rgb(0.09, 0.15, 0.25)
        c.fill()
        _rounded_rect(c, 6, 6, 52, 50, 11)
        c.set_source_rgb(0.90, 0.96, 1.0)
        c.fill()
        grad = cairo.LinearGradient(0, 8, 0, 52)
        grad.add_color_stop_rgb(0.0, 0.46, 0.78, 0.98)
        grad.add_color_stop_rgb(0.55, 0.31, 0.64, 0.90)
        grad.add_color_stop_rgb(1.0, 0.22, 0.52, 0.80)
        _rounded_rect(c, 8.5, 8.5, 47, 45, 9)
        c.set_source(grad)
        c.fill()
        # Top glass highlight sheen
        _rounded_rect(c, 10, 10, 44, 18, 7)
        c.set_source_rgba(1.0, 1.0, 1.0, 0.22)
        c.fill()
        for bx in (21, 35):
            _rounded_rect(c, bx, 19, 8, 25, 3.5)
            c.set_source_rgba(0.08, 0.24, 0.42, 0.55)
            c.fill()
            _rounded_rect(c, bx, 17.5, 8, 25, 3.5)
            c.set_source_rgb(1.0, 1.0, 1.0)
            c.fill()
        self.sheet.pack_surface("icon_pause", ps, s)

        # 3. Dark Navy Glassmorphic HUD Capsules
        for key, pw, ph in (("pill_score", 252, 46), ("pill_coin", 146, 42), ("pill_small", 136, 36)):
            ms = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(pw * s), int(ph * s))
            c = cairo.Context(ms)
            c.scale(s, s)
            _rounded_rect(c, 2, 4.5, pw - 4, ph - 5.5, (ph - 5.5) * 0.48)
            c.set_source_rgba(0.02, 0.04, 0.10, 0.50)
            c.fill()
            pg = cairo.LinearGradient(0, 2, 0, ph - 4)
            pg.add_color_stop_rgba(0.0, 0.14, 0.18, 0.30, 0.94)
            pg.add_color_stop_rgba(1.0, 0.08, 0.11, 0.20, 0.94)
            _rounded_rect(c, 2, 2, pw - 4, ph - 6, (ph - 6) * 0.48)
            c.set_source(pg)
            c.fill_preserve()
            c.set_source_rgba(1.0, 1.0, 1.0, 0.15)
            c.set_line_width(1.3)
            c.stroke()
            self.sheet.pack_surface(key, ms, s)

        # 4. Frosted Modal Card Backdrop (reusable rounded container!)
        md = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(440 * s), int(300 * s))
        c = cairo.Context(md)
        c.scale(s, s)
        _rounded_rect(c, 6, 10, 428, 284, 24)
        c.set_source_rgba(0.02, 0.03, 0.08, 0.65)
        c.fill()
        mg = cairo.LinearGradient(0, 6, 0, 290)
        mg.add_color_stop_rgba(0.0, 0.13, 0.17, 0.29, 0.97)
        mg.add_color_stop_rgba(1.0, 0.07, 0.09, 0.18, 0.97)
        _rounded_rect(c, 6, 6, 428, 284, 24)
        c.set_source(mg)
        c.fill_preserve()
        c.set_source_rgba(1.0, 0.86, 0.38, 0.42)
        c.set_line_width(2.2)
        c.stroke()
        self.sheet.pack_surface("modal_box", md, s)

        # 5. Golden 3D-Shaded Star Icon
        st = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(44 * s), int(44 * s))
        c = cairo.Context(st)
        c.scale(s, s)
        _star_path(c, 22, 24, 18, 8.5, -math.pi / 2 + 0.12)
        c.set_source_rgba(0.42, 0.22, 0.02, 0.65)
        c.fill()
        g_st = cairo.LinearGradient(8, 6, 34, 38)
        g_st.add_color_stop_rgb(0.0, 1.0, 0.96, 0.42)
        g_st.add_color_stop_rgb(0.55, 1.0, 0.78, 0.10)
        g_st.add_color_stop_rgb(1.0, 0.90, 0.52, 0.04)
        _star_path(c, 22, 21, 18, 8.5, -math.pi / 2 + 0.12)
        c.set_source(g_st)
        c.fill_preserve()
        c.set_source_rgb(1.0, 0.94, 0.56)
        c.set_line_width(1.8)
        c.stroke()
        self.sheet.pack_surface("icon_star", st, s)

        # 6. Gleaming Gold Star-Coin Icon
        cn = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(38 * s), int(38 * s))
        c = cairo.Context(cn)
        c.scale(s, s)
        c.arc(19, 20.5, 15, 0, math.tau)
        c.set_source_rgba(0.40, 0.20, 0.02, 0.55)
        c.fill()
        g_cn = cairo.LinearGradient(6, 5, 32, 33)
        g_cn.add_color_stop_rgb(0.0, 1.0, 0.94, 0.34)
        g_cn.add_color_stop_rgb(1.0, 0.92, 0.56, 0.06)
        c.arc(19, 18.5, 15, 0, math.tau)
        c.set_source(g_cn)
        c.fill()
        c.arc(19, 18.5, 11.5, 0, math.tau)
        c.set_source_rgb(0.84, 0.50, 0.05)
        c.set_line_width(1.8)
        c.stroke()
        _star_path(c, 19, 18.5, 7.8, 3.6)
        c.set_source_rgb(1.0, 0.95, 0.52)
        c.fill()
        self.sheet.pack_surface("icon_coin", cn, s)

        # 7. Cyan Revival Key Icon
        ky = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(34 * s), int(34 * s))
        c = cairo.Context(ky)
        c.scale(s, s)
        c.set_source_rgb(0.28, 0.94, 1.0)
        c.set_line_width(4.0)
        c.arc(12, 17, 6.2, 0, math.tau)
        c.stroke()
        c.move_to(18, 17)
        c.line_to(30, 17)
        c.move_to(25, 17)
        c.line_to(25, 23)
        c.move_to(29, 17)
        c.line_to(29, 23)
        c.stroke()
        self.sheet.pack_surface("icon_key", ky, s)

        # 8. Tabular Bold HUD Digits & Symbols (Protected in _perm_cache!)
        chars = "0123456789x+msKM.,:"
        for style, rgb in (("w", (1.0, 1.0, 1.0)), ("g", (1.0, 0.85, 0.18))):
            for ch in chars:
                gs = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(24 * s), int(34 * s))
                c = cairo.Context(gs)
                c.scale(s, s)
                c.select_font_face("Helvetica Neue", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
                c.set_font_size(25.5 if ch != "x" else 21.5)
                ext = c.text_extents(ch)
                tx = (24 - ext.width) * 0.5 - ext.x_bearing
                ty = 26
                c.move_to(tx + 1.2, ty + 1.8)
                c.set_source_rgba(0.03, 0.05, 0.12, 0.80)
                c.show_text(ch)
                c.move_to(tx, ty)
                c.set_source_rgb(*rgb)
                c.show_text(ch)
                self.sheet.pack_surface(f"glyph_{style}_{ch}", gs, s)

    def _get_card_sprite(
        self,
        cache_key: str,
        w: int,
        h: int,
        title: str,
        subtitle: str = "",
        bg_top: tuple[float, float, float, float] = (0.15, 0.20, 0.34, 0.96),
        bg_bot: tuple[float, float, float, float] = (0.08, 0.11, 0.21, 0.96),
        border: tuple[float, float, float, float] = (1.0, 1.0, 1.0, 0.26),
        title_col: tuple[float, float, float] = (1.0, 1.0, 1.0),
        sub_col: tuple[float, float, float] = (0.82, 0.90, 1.0),
        title_size: float = 19.0,
        sub_size: float = 12.5,
        radius: float = 14.0,
        gloss: bool = True,
    ) -> SpriteRegion:
        if cache_key in self.sheet.cache:
            return self.sheet.cache[cache_key]

        self.sheet.clear_dynamic_if_full()
        s = self.SCALE
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, int((w + 10) * s), int((h + 12) * s))
        c = cairo.Context(surf)
        c.scale(s, s)

        # Tactile arcade bottom bevel & soft shadow
        _rounded_rect(c, 5, 7.5, w, h, radius)
        c.set_source_rgba(0.02, 0.04, 0.10, 0.55)
        c.fill()

        grad = cairo.LinearGradient(0, 3, 0, 3 + h)
        grad.add_color_stop_rgba(0.0, *bg_top)
        grad.add_color_stop_rgba(1.0, *bg_bot)
        _rounded_rect(c, 5, 3.5, w, h, radius)
        c.set_source(grad)
        c.fill_preserve()

        c.set_source_rgba(*border)
        c.set_line_width(2.0)
        c.stroke()

        # Subtle top inner glass highlight so buttons look sleek & crisp!
        if gloss and h >= 32:
            _rounded_rect(c, 8, 5.5, w - 6, h * 0.42, max(4.0, radius - 3.0))
            c.set_source_rgba(1.0, 1.0, 1.0, 0.11)
            c.fill()

        c.select_font_face("Helvetica Neue", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        c.set_font_size(title_size)
        ext = c.text_extents(title)
        tx = 5 + (w - ext.width) * 0.5 - ext.x_bearing
        ty = 3.5 + (h * (0.43 if subtitle else 0.53)) - ext.height * 0.5 - ext.y_bearing

        c.move_to(tx + 1.1, ty + 1.5)
        c.set_source_rgba(0.02, 0.04, 0.10, 0.62)
        c.show_text(title)
        c.move_to(tx, ty)
        c.set_source_rgb(*title_col)
        c.show_text(title)

        if subtitle:
            c.set_font_size(sub_size)
            sext = c.text_extents(subtitle)
            sx = 5 + (w - sext.width) * 0.5 - sext.x_bearing
            sy = 3.5 + h * 0.76 - sext.height * 0.5 - sext.y_bearing
            c.move_to(sx, sy)
            c.set_source_rgb(*sub_col)
            c.show_text(subtitle)

        return self.sheet.pack_surface(cache_key, surf, s)

    # -----------------------------------------------------------------------
    # QUAD EMITTERS & SPRING BUTTON HELPERS
    # -----------------------------------------------------------------------
    def _emit(
        self,
        reg: SpriteRegion,
        x: float,
        y: float,
        w: float | None = None,
        h: float | None = None,
        tint: tuple[float, float, float, float] = (1.0, 1.0, 1.0, 1.0),
    ) -> None:
        if self._quad_count >= self.MAX_QUADS:
            return
        qw = reg.w if w is None else w
        qh = reg.h if h is None else h
        row = self._quad_buf[self._quad_count]
        row[0], row[1], row[2], row[3] = x, y, qw, qh
        row[4], row[5], row[6], row[7] = reg.u0, reg.v0, reg.u1, reg.v1
        row[8], row[9], row[10], row[11] = tint
        self._quad_count += 1

    def _emit_rect(self, x: float, y: float, w: float, h: float, rgba: tuple[float, float, float, float]) -> None:
        self._emit(self.sheet.cache["white"], x, y, w, h, rgba)

    def _emit_number_str(
        self,
        text: str,
        right_x: float,
        y: float,
        style: str = "w",
        scale: float = 1.0,
        align: str = "right",
        alpha: float = 1.0,
    ) -> float:
        adv = 15.6 * scale
        total_w = len(text) * adv
        start_x = (right_x - total_w) if align == "right" else (right_x - total_w * 0.5 if align == "center" else right_x)
        cx = start_x
        for ch in text:
            reg = self.sheet.cache.get(f"glyph_{style}_{ch}")
            if reg is not None:
                gw, gh = reg.w * scale, reg.h * scale
                self._emit(reg, cx - (gw - adv) * 0.5, y, gw, gh, (1.0, 1.0, 1.0, alpha))
            cx += adv
        return total_w

    def _button(
        self,
        action_id: str,
        cx: float,
        cy: float,
        w: int,
        h: int,
        title: str,
        subtitle: str = "",
        style: str = "navy",
        title_size: float = 18.5,
        alpha: float = 1.0,
        extra_scale: float = 1.0,
    ) -> None:
        palettes = {
            "green": ((0.18, 0.82, 0.34, 0.98), (0.09, 0.54, 0.20, 0.98), (0.78, 1.0, 0.84, 0.72), (1.0, 1.0, 1.0)),
            "gold": ((1.0, 0.78, 0.16, 0.98), (0.88, 0.50, 0.05, 0.98), (1.0, 0.95, 0.68, 0.78), (0.14, 0.08, 0.02)),
            "cyan": ((0.15, 0.70, 0.94, 0.97), (0.08, 0.44, 0.74, 0.97), (0.72, 0.95, 1.0, 0.65), (1.0, 1.0, 1.0)),
            "active": ((0.22, 0.60, 0.96, 0.98), (0.12, 0.38, 0.76, 0.98), (1.0, 0.88, 0.34, 0.95), (1.0, 1.0, 1.0)),
            "navy": ((0.15, 0.20, 0.34, 0.95), (0.09, 0.12, 0.23, 0.95), (1.0, 1.0, 1.0, 0.26), (1.0, 1.0, 1.0)),
            "crimson": ((0.88, 0.22, 0.20, 0.98), (0.62, 0.10, 0.12, 0.98), (1.0, 0.76, 0.76, 0.65), (1.0, 1.0, 1.0)),
        }
        bg_t, bg_b, brd, tcol = palettes.get(style, palettes["navy"])
        sub_c = (0.20, 0.12, 0.02) if style == "gold" else (0.84, 0.92, 1.0)
        key = f"btn|{style}|{w}x{h}|{title}|{subtitle}|{title_size}"
        reg = self._get_card_sprite(key, w, h, title, subtitle, bg_t, bg_b, brd, tcol, sub_c, title_size=title_size)

        sc = self.btn_scales.get(action_id, 1.0) * extra_scale
        dw, dh = reg.w * sc, reg.h * sc
        bx, by = cx - dw * 0.5, cy - dh * 0.5

        tint_boost = 1.08 if self.hovered_id == action_id else 1.0
        self._emit(reg, bx, by, dw, dh, (tint_boost, tint_boost, tint_boost, alpha))
        self.hitboxes.append(HitBox(action_id, cx - w * 0.5, cy - h * 0.5, float(w), float(h)))

    # -----------------------------------------------------------------------
    # TOASTS, ANIMATIONS & INPUT DISPATCH
    # -----------------------------------------------------------------------
    def push_toast(self, text: str, accent: tuple[float, float, float] = (1.0, 0.84, 0.18)) -> None:
        # Deduplicate consecutive identical toasts
        if self.toasts and self.toasts[-1].text == text:
            self.toasts[-1].age = 0.0
            return
        self.toasts.append(ToastPopup(text=text, accent=accent))
        if len(self.toasts) > 2:
            self.toasts.pop(0)

    def trigger_coin_pulse(self) -> None:
        self.coin_pulse = 1.35

    def trigger_score_pulse(self) -> None:
        self.score_pulse = 1.22

    def set_menu_tab(self, tab: int) -> None:
        if self.menu_tab != tab:
            self.menu_tab = tab
            self.tab_anim = 0.0

    def update(self, dt: float, mx: float, my: float, fps: float) -> str | None:
        self.mouse_pos = (mx, my)
        self.fps_display = int(round(fps))
        self.tab_anim = min(1.0, self.tab_anim + dt * 7.5)
        if self.quit_confirm_open:
            self.quit_anim = min(1.0, self.quit_anim + dt * 9.5)

        self.coin_pulse += (1.0 - self.coin_pulse) * min(1.0, dt * 16.0)
        self.score_pulse += (1.0 - self.score_pulse) * min(1.0, dt * 12.0)

        for t in self.toasts:
            t.age += dt
        self.toasts = [t for t in self.toasts if t.age < t.life]

        new_hover: str | None = None
        for hb in reversed(self.hitboxes):
            if hb.contains(mx, my):
                new_hover = hb.action_id
                break

        hover_changed = (new_hover is not None and new_hover != self.hovered_id)
        self.hovered_id = new_hover

        active_ids = {hb.action_id for hb in self.hitboxes}
        for aid in list(active_ids | set(self.btn_scales.keys())):
            cur = self.btn_scales.get(aid, 1.0)
            vel = self.btn_vels.get(aid, 0.0)
            target = 0.92 if self.pressed_id == aid else (1.06 if self.hovered_id == aid else 1.0)
            force = 540.0 * (target - cur) - 29.0 * vel
            vel += force * dt
            cur += vel * dt
            self.btn_scales[aid] = cur
            self.btn_vels[aid] = vel

        return "hover_tick" if hover_changed else None

    def on_mouse_down(self, mx: float, my: float) -> None:
        self.mouse_pos = (mx, my)
        for hb in reversed(self.hitboxes):
            if hb.contains(mx, my):
                self.pressed_id = hb.action_id
                self.btn_scales[hb.action_id] = 0.91
                return

    def on_mouse_up(self, mx: float, my: float) -> str | None:
        clicked: str | None = None
        for hb in reversed(self.hitboxes):
            if hb.contains(mx, my):
                if self.pressed_id == hb.action_id or self.pressed_id is None:
                    clicked = hb.action_id
                break
        self.pressed_id = None
        return clicked

    # -----------------------------------------------------------------------
    # RENDER FULL SNAPPY HUD & OVERLAYS IN ONE GPU DRAW CALL!
    # -----------------------------------------------------------------------
    def render(self, tel: EngineTelemetry, dt: float, output_fbo: moderngl.Framebuffer | None = None) -> None:
        self._quad_count = 0
        self.hitboxes.clear()

        W, H = float(self.width), float(self.height)
        cx = W * 0.5
        sd = self.save_mgr.data

        # Smooth rolling display score for juicy arcade feedback!
        target_score = float(tel.score if tel.state != STATE_MENU else sd.high_score)
        if tel.state == STATE_RUNNING and target_score >= self._rolling_score:
            self._rolling_score += (target_score - self._rolling_score) * min(1.0, dt * 18.0)
            if target_score - self._rolling_score < 1.2:
                self._rolling_score = target_score
        else:
            self._rolling_score = target_score

        # -------------------------------------------------------------------
        # 1. TOP-RIGHT SCREENSHOT-ACCURATE SCORE & COIN PILLS
        # -------------------------------------------------------------------
        pill_score = self.sheet.cache["pill_score"]
        pill_coin = self.sheet.cache["pill_coin"]
        icon_star = self.sheet.cache["icon_star"]
        icon_coin = self.sheet.cache["icon_coin"]

        sx = W - pill_score.w - 18.0
        sy = 16.0
        self._emit(pill_score, sx, sy)

        mult_val = tel.effective_multiplier if tel.state != STATE_MENU else sd.star_multiplier
        self._emit_number_str(f"x{mult_val}", sx + 14.0, sy + 7.0, style="g", scale=0.94, align="left")
        star_s = 36.0 * (1.10 if tel.mult_time > 0.0 else 1.0)
        self._emit(icon_star, sx + 66.0 - (star_s - 36.0) * 0.5, sy + 5.0 - (star_s - 36.0) * 0.5, star_s, star_s)

        disp_score = int(round(self._rolling_score))
        score_str = f"{disp_score:06d}" if tel.state == STATE_RUNNING else f"{disp_score}"
        self._emit_number_str(score_str, sx + pill_score.w - 16.0, sy + 6.5, style="w", scale=0.98 * self.score_pulse, align="right")

        coin_x = W - pill_coin.w - 18.0
        coin_y = sy + pill_score.h + 8.0
        self._emit(pill_coin, coin_x, coin_y)

        disp_coins = tel.run_coins if tel.state != STATE_MENU else sd.total_coins
        self._emit_number_str(str(disp_coins), coin_x + pill_coin.w - 46.0, coin_y + 5.0, style="w", scale=0.94, align="right")
        csz = 30.0 * self.coin_pulse
        self._emit(icon_coin, coin_x + pill_coin.w - 38.0 - (csz - 30.0) * 0.5, coin_y + 6.0 - (csz - 30.0) * 0.5, csz, csz)

        # -------------------------------------------------------------------
        # 2. STATE-SPECIFIC HUD & INTERACTIVE MODALS
        # -------------------------------------------------------------------
        if tel.state == STATE_RUNNING:
            self._render_running_hud(tel, W, H)
        elif not self.quit_confirm_open:
            if tel.state == STATE_MENU:
                self._render_menu_overlay(tel, W, H, cx)
            elif tel.state == STATE_PAUSED:
                self._render_paused_modal(W, H, cx)
            elif tel.state == STATE_SAVE_ME:
                self.save_me_timer = max(0.0, self.save_me_timer - dt)
                self._render_save_me_modal(tel, W, H, cx)
            elif tel.state == STATE_GAME_OVER:
                self._render_game_over_modal(tel, W, H, cx)

        # -------------------------------------------------------------------
        # 3. COMPACT SLEEK CALLOUT TOAST PILLS
        # -------------------------------------------------------------------
        if not self.quit_confirm_open:
            for idx, toast in enumerate(self.toasts):
                u = toast.age / toast.life
                pop = min(1.0, toast.age * 12.0)
                overshoot = 1.0 + math.sin(pop * math.pi) * 0.10
                alpha = 1.0 - max(0.0, (u - 0.65) / 0.35)
                slide_y = 42.0 + idx * 38.0 - (1.0 - pop) * 14.0
                reg = self._get_card_sprite(
                    f"toast|{toast.text}",
                    196,
                    32,
                    toast.text,
                    "",
                    bg_top=(0.11, 0.15, 0.27, 0.92),
                    bg_bot=(0.06, 0.09, 0.18, 0.92),
                    border=(*toast.accent, 0.80),
                    title_col=toast.accent,
                    title_size=14.5,
                    radius=16.0,
                    gloss=False,
                )
                tw, th = reg.w * overshoot, reg.h * overshoot
                self._emit(reg, cx - tw * 0.5, slide_y - th * 0.5, tw, th, (1.0, 1.0, 1.0, alpha))

        # -------------------------------------------------------------------
        # 4. TOPMOST "ARE YOU SURE YOU WANT TO QUIT?" CONFIRMATION DIALOG
        # -------------------------------------------------------------------
        if self.quit_confirm_open:
            # Clear underlying hitboxes so clicks only interact with the Quit dialog!
            self.hitboxes.clear()
            self._render_quit_confirm_modal(W, H, cx)

        # -------------------------------------------------------------------
        # FLUSH SINGLE INSTANCED GPU DRAW CALL
        # -------------------------------------------------------------------
        if self._quad_count > 0:
            target = output_fbo if output_fbo is not None else self.ctx.screen
            target.use()
            self.ctx.viewport = (0, 0, target.width, target.height)
            self.ctx.disable(moderngl.DEPTH_TEST | moderngl.CULL_FACE)
            self.ctx.enable(moderngl.BLEND)
            self.ctx.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA)

            self.sheet.tex.use(location=0)
            self.prog_ui["u_ui_tex"].value = 0
            self.prog_ui["u_screen_size"].value = (W, H)
            self.vbo_quads.write(self._quad_buf[: self._quad_count].tobytes())
            self.vao_ui.render(instances=self._quad_count)
            self.ctx.disable(moderngl.BLEND)

    # -----------------------------------------------------------------------
    # INDIVIDUAL SCREEN LAYOUTS
    # -----------------------------------------------------------------------
    def _render_running_hud(self, tel: EngineTelemetry, W: float, H: float) -> None:
        sd = self.save_mgr.data

        # Top-Left Glossy Blue Pause Button
        p_reg = self.sheet.cache["icon_pause"]
        ps = self.btn_scales.get("pause", 1.0)
        pw, ph = 56.0 * ps, 56.0 * ps
        px, py = 18.0 - (pw - 56.0) * 0.5, 16.0 - (ph - 56.0) * 0.5
        self._emit(p_reg, px, py, pw, ph)
        self.hitboxes.append(HitBox("pause", 18.0, 16.0, 56.0, 56.0))

        # Static-key Hoverboard Badge + GPU Cooldown Bar (zero atlas churn!)
        if sd.hoverboards > 0 and not tel.hoverboard_active:
            ready = tel.hoverboard_cooldown <= 0.0
            self._button(
                "use_board",
                84.0,
                96.0,
                132,
                34,
                "HOVERBOARD [E]" if ready else "RECHARGING...",
                style="cyan" if ready else "navy",
                title_size=12.5,
                alpha=0.95 if ready else 0.72,
            )
            if not ready:
                cd_ratio = 1.0 - min(1.0, tel.hoverboard_cooldown / 4.0)
                self._emit_rect(26.0, 108.0, 116.0 * cd_ratio, 3.5, (0.25, 0.92, 1.0, 0.90))

        # Active Power-Up Progress Bars (Bottom-Left stack)
        active_bars: list[tuple[str, float, tuple[float, float, float]]] = []
        if tel.jetpack_time > 0.0:
            active_bars.append(("JETPACK", tel.jetpack_ratio, (1.0, 0.46, 0.16)))
        if tel.magnet_time > 0.0:
            active_bars.append(("MAGNET", tel.magnet_ratio, (1.0, 0.24, 0.46)))
        if tel.sneakers_time > 0.0:
            active_bars.append(("SUPER SNEAKERS", tel.sneakers_ratio, (0.24, 0.96, 0.42)))
        if tel.mult_time > 0.0:
            active_bars.append(("2X MULTIPLIER", tel.mult_ratio, (1.0, 0.84, 0.18)))
        if tel.hoverboard_active:
            active_bars.append(("HOVERBOARD SHIELD", tel.hoverboard_ratio, (0.22, 0.92, 1.0)))

        by = H - 38.0
        for label, ratio, col in active_bars:
            bw, bh = 192.0, 28.0
            bx = 18.0
            reg = self._get_card_sprite(f"pbar|{label}", int(bw), int(bh), label, "", title_size=12.0, radius=9.0, gloss=False)
            self._emit(reg, bx - 5, by - 3.5)
            self._emit_rect(bx + 10, by + bh - 6, (bw - 20) * max(0.0, min(1.0, ratio)), 4.0, (*col, 0.96))
            by -= 36.0

    def _render_menu_overlay(self, tel: EngineTelemetry, W: float, H: float, cx: float) -> None:
        sd = self.save_mgr.data
        ease = 1.0 - (1.0 - self.tab_anim) ** 3
        slide_off = (1.0 - ease) * 24.0

        # Top-Left Keys, Audio & Quit Button
        pill_sm = self.sheet.cache["pill_small"]
        icon_key = self.sheet.cache["icon_key"]
        self._emit(pill_sm, 18.0, 16.0)
        self._emit(icon_key, 26.0, 17.0, 30.0, 30.0)
        self._emit_number_str(str(sd.total_keys), 18.0 + pill_sm.w - 16.0, 20.0, style="w", scale=0.88, align="right")

        aud_lbl = "AUDIO: ON" if (sd.music_enabled or sd.sfx_enabled) else "AUDIO: OFF"
        self._button("toggle_audio", 86.0, 74.0, 134, 32, aud_lbl, style="navy", title_size=12.5)
        self._button("ask_quit", 86.0, 114.0, 134, 32, "QUIT GAME", style="crimson", title_size=12.5)

        if self.menu_tab == 0:
            biome_names = {
                BIOME_SUNSET_CANYON: "WORLD TOUR  •  SUNSET CANYON",
                BIOME_URBAN_METRO: "WORLD TOUR  •  URBAN METRO",
                BIOME_NEON_TOKYO: "WORLD TOUR  •  NEO TOKYO",
            }
            hero = self._get_card_sprite(
                f"hero|{tel.biome}",
                376,
                72,
                "SUBWAY SURFERS 3D",
                biome_names.get(tel.biome, "WORLD TOUR"),
                bg_top=(0.14, 0.19, 0.34, 0.92),
                bg_bot=(0.07, 0.10, 0.20, 0.92),
                border=(1.0, 0.82, 0.28, 0.72),
                title_col=(1.0, 0.88, 0.28),
                sub_col=(0.90, 0.95, 1.0),
                title_size=25.5,
                sub_size=12.5,
                radius=18.0,
            )
            self._emit(hero, cx - hero.w * 0.5, 112.0 - slide_off * 0.4)

            # GPU-scaled Play pulse (constant w=312, h=62 so ZERO dynamic atlas allocations!)
            pulse = 1.0 + math.sin(tel.world_time * 4.0) * 0.018
            play_y = H - 156.0 + slide_off
            self._button(
                "start_run",
                cx,
                play_y,
                312,
                62,
                "TAP OR SPACE TO RUN",
                f"RUNNER: {CREW_THEMES[sd.selected_crew]['name']}",
                style="green",
                title_size=20.5,
                extra_scale=pulse,
            )

            nav_y = H - 82.0 + slide_off
            self._button("tab_crew", cx - 186.0, nav_y, 174, 48, "CREW & BOARDS", style="cyan", title_size=14.5)
            self._button("tab_worlds", cx, nav_y, 174, 48, "WORLD TOUR", style="gold", title_size=14.5)
            self._button("tab_shop", cx + 186.0, nav_y, 174, 48, "UPGRADES", style="navy", title_size=14.5)

            hint = self._get_card_sprite(
                "controls_hint",
                534,
                28,
                "WASD / ARROWS: Move, Jump & Fast-Roll   •   SPACE x2 / E: Hoverboard   •   ESC: Quit",
                "",
                bg_top=(0.06, 0.08, 0.15, 0.78),
                bg_bot=(0.06, 0.08, 0.15, 0.78),
                border=(1.0, 1.0, 1.0, 0.12),
                title_col=(0.86, 0.92, 1.0),
                title_size=11.8,
                radius=10.0,
                gloss=False,
            )
            self._emit(hint, cx - hint.w * 0.5, H - 38.0)

        elif self.menu_tab == 1:
            hdr = self._get_card_sprite("hdr_crew", 340, 48, "SELECT RUNNER & BOARD", "", title_col=(1.0, 0.86, 0.24), title_size=18.5)
            self._emit(hdr, cx - hdr.w * 0.5, H - 295.0 + slide_off)

            cy_crew = H - 212.0 + slide_off
            for i, cinfo in enumerate(CREW_THEMES):
                sel = (sd.selected_crew == i)
                self._button(
                    f"select_crew_{i}",
                    cx + (i - 1) * 184.0,
                    cy_crew,
                    172,
                    58,
                    cinfo["name"],
                    "SELECTED" if sel else cinfo["subtitle"],
                    style="active" if sel else "navy",
                    title_size=17.5,
                )

            cy_brd = H - 140.0 + slide_off
            for i, binfo in enumerate(BOARD_THEMES):
                sel = (sd.selected_board == i)
                self._button(
                    f"select_board_{i}",
                    cx + (i - 1) * 184.0,
                    cy_brd,
                    172,
                    52,
                    binfo["name"],
                    "EQUIPPED" if sel else "HOVERBOARD",
                    style="gold" if sel else "navy",
                    title_size=13.8,
                )

            self._button("tab_home", cx - 110.0, H - 68.0 + slide_off, 170, 46, "BACK", style="navy", title_size=16.0)
            self._button("start_run", cx + 110.0, H - 68.0 + slide_off, 210, 46, "RUN NOW!", style="green", title_size=17.0)

        elif self.menu_tab == 2:
            hdr = self._get_card_sprite("hdr_worlds", 360, 48, "SELECT WORLD TOUR BIOME", "", title_col=(1.0, 0.86, 0.24), title_size=18.5)
            self._emit(hdr, cx - hdr.w * 0.5, H - 250.0 + slide_off)

            worlds = [
                (BIOME_SUNSET_CANYON, "SUNSET CANYON", "Saloon & Red Cliffs"),
                (BIOME_URBAN_METRO, "URBAN METRO", "Brick Yard & Bridges"),
                (BIOME_NEON_TOKYO, "NEO TOKYO", "Cyber Night Express"),
            ]
            wy = H - 160.0 + slide_off
            for i, (bid, wname, wsub) in enumerate(worlds):
                sel = (sd.selected_biome == bid)
                self._button(
                    f"select_biome_{bid}",
                    cx + (i - 1) * 188.0,
                    wy,
                    178,
                    66,
                    wname,
                    "ACTIVE WORLD" if sel else wsub,
                    style="active" if sel else "navy",
                    title_size=15.0,
                )

            self._button("tab_home", cx - 110.0, H - 72.0 + slide_off, 170, 46, "BACK", style="navy", title_size=16.0)
            self._button("start_run", cx + 110.0, H - 72.0 + slide_off, 210, 46, "RUN HERE!", style="green", title_size=17.0)

        elif self.menu_tab == 3:
            self._emit_rect(0.0, 0.0, W, H, (0.02, 0.04, 0.10, 0.52))
            hdr = self._get_card_sprite("hdr_shop", 420, 48, "UPGRADES & BOOST SHOP", "Spend Coins to Extend Power-Up Timers", title_col=(1.0, 0.86, 0.24), title_size=18.5)
            self._emit(hdr, cx - hdr.w * 0.5, H * 0.5 - 196.0)

            items = [
                ("jetpack", "JETPACK FLIGHT"),
                ("magnet", "COIN MAGNET"),
                ("sneakers", "SUPER SNEAKERS"),
                ("multiplier", "2X MULTIPLIER"),
            ]
            ry = H * 0.5 - 102.0
            for key, label in items:
                lvl = sd.upgrades.get(key, 1)
                cost = sd.upgrade_cost(key)
                dur = sd.duration_for(key)
                sub = f"Lv {lvl}/6  ({dur:.1f}s)"
                btn_txt = "MAXED" if cost == 0 else f"UPGRADE  •  {cost} COINS"
                can_buy = cost > 0 and sd.total_coins >= cost
                self._button(
                    f"upg_{key}",
                    cx,
                    ry,
                    480,
                    48,
                    f"{label}   [{sub}]",
                    btn_txt,
                    style="gold" if can_buy else "navy",
                    title_size=15.0,
                )
                ry += 58.0

            self._button(
                "buy_board",
                cx - 126.0,
                ry + 6.0,
                232,
                46,
                "+1 HOVERBOARD",
                "100 COINS",
                style="cyan" if sd.total_coins >= 100 else "navy",
                title_size=14.0,
            )
            star_cost = 250
            star_sub = "MAX x30" if sd.star_multiplier >= 30 else f"{star_cost} COINS"
            self._button(
                "buy_star",
                cx + 126.0,
                ry + 6.0,
                232,
                46,
                f"STAR RANK x{sd.star_multiplier}",
                star_sub,
                style="gold" if (sd.star_multiplier < 30 and sd.total_coins >= star_cost) else "navy",
                title_size=14.0,
            )

            self._button("tab_home", cx, ry + 66.0, 220, 44, "DONE / BACK", style="green", title_size=16.5)

    def _render_paused_modal(self, W: float, H: float, cx: float) -> None:
        sd = self.save_mgr.data
        self._emit_rect(0.0, 0.0, W, H, (0.02, 0.04, 0.10, 0.62))
        cy = H * 0.5
        hdr = self._get_card_sprite("pause_hdr", 320, 56, "GAME PAUSED", "Ready when you are", title_col=(1.0, 0.88, 0.28), title_size=23.0)
        self._emit(hdr, cx - hdr.w * 0.5, cy - 175.0)

        self._button("resume", cx, cy - 75.0, 276, 52, "RESUME  (ESC / P)", style="green", title_size=18.0)
        self._button("restart", cx, cy - 12.0, 276, 48, "RESTART RUN  (R)", style="cyan", title_size=16.5)
        aud_txt = "AUDIO: ON  (M)" if (sd.music_enabled or sd.sfx_enabled) else "AUDIO: MUTED  (M)"
        self._button("toggle_audio", cx, cy + 48.0, 276, 46, aud_txt, style="navy", title_size=16.0)
        self._button("go_menu", cx, cy + 106.0, 276, 46, "MAIN MENU", style="navy", title_size=16.0)
        self._button("ask_quit", cx, cy + 164.0, 276, 46, "QUIT TO DESKTOP", style="crimson", title_size=16.0)

    def _render_save_me_modal(self, tel: EngineTelemetry, W: float, H: float, cx: float) -> None:
        sd = self.save_mgr.data
        self._emit_rect(0.0, 0.0, W, H, (0.03, 0.05, 0.12, 0.52))
        cy = H * 0.5

        hdr = self._get_card_sprite("saveme_hdr", 316, 58, "CAUGHT! SAVE ME?", "Use a Key to blast clear!", title_col=(0.28, 0.95, 1.0), title_size=22.5)
        self._emit(hdr, cx - hdr.w * 0.5, cy - 122.0)

        ratio = max(0.0, min(1.0, self.save_me_timer / 3.6))
        self._emit_rect(cx - 140.0, cy - 44.0, 280.0, 8.0, (1.0, 1.0, 1.0, 0.20))
        self._emit_rect(cx - 140.0, cy - 44.0, 280.0 * ratio, 8.0, (0.28, 0.95, 1.0, 0.96))

        can_revive = sd.total_keys >= 1
        self._button(
            "revive_key",
            cx,
            cy + 14.0,
            286,
            58,
            "REVIVE  •  1 KEY  (E)",
            "Clears tracks & keeps streak!" if can_revive else "No Keys remaining",
            style="cyan" if can_revive else "navy",
            title_size=18.5,
        )
        self._button("skip_save_me", cx, cy + 86.0, 220, 44, "SKIP  (SPACE)", style="navy", title_size=15.5)

    def _render_game_over_modal(self, tel: EngineTelemetry, W: float, H: float, cx: float) -> None:
        sd = self.save_mgr.data
        self._emit_rect(0.0, 0.0, W, H, (0.02, 0.04, 0.10, 0.64))
        cy = H * 0.5

        box = self.sheet.cache["modal_box"]
        self._emit(box, cx - 195.0, cy - 150.0, 390.0, 236.0)

        badge_title = "NEW HIGH SCORE!" if self.last_run_new_best else "RUN COMPLETE"
        badge_col = (1.0, 0.88, 0.24) if self.last_run_new_best else (0.92, 0.96, 1.0)
        hdr = self._get_card_sprite(
            f"go_hdr|{self.last_run_new_best}",
            340,
            50,
            badge_title,
            "",
            bg_top=(0.18, 0.24, 0.42, 0.96),
            bg_bot=(0.11, 0.15, 0.28, 0.96),
            title_col=badge_col,
            title_size=22.0,
        )
        self._emit(hdr, cx - hdr.w * 0.5, cy - 136.0)

        # Render live score & coins using protected permanent glyphs (zero dynamic cache growth!)
        self._emit(self.sheet.cache["icon_star"], cx - 128.0, cy - 64.0, 36.0, 36.0)
        self._emit_number_str(str(tel.score), cx + 124.0, cy - 62.0, style="g", scale=1.22, align="right")

        self._emit(self.sheet.cache["icon_coin"], cx - 125.0, cy - 14.0, 30.0, 30.0)
        self._emit_number_str(f"+{tel.run_coins}", cx + 124.0, cy - 15.0, style="w", scale=1.02, align="right")

        self._button("restart", cx, cy + 122.0, 304, 58, "PLAY AGAIN  (SPACE)", style="green", title_size=20.0)
        self._button("go_menu", cx - 72.0, cy + 188.0, 152, 44, "MENU  (ESC)", style="navy", title_size=14.5)
        self._button("ask_quit", cx + 88.0, cy + 188.0, 148, 44, "QUIT", style="crimson", title_size=14.5)

    def _render_quit_confirm_modal(self, W: float, H: float, cx: float) -> None:
        """Crisp 'Are you sure you want to quit?' confirmation dialog!"""
        ease = 1.0 - (1.0 - self.quit_anim) ** 3
        sc = 0.88 + 0.12 * ease
        cy = H * 0.5

        self._emit_rect(0.0, 0.0, W, H, (0.01, 0.02, 0.06, 0.72 * ease))

        box = self.sheet.cache["modal_box"]
        bw, bh = 420.0 * sc, 224.0 * sc
        self._emit(box, cx - bw * 0.5, cy - bh * 0.5, bw, bh, (1.0, 1.0, 1.0, ease))

        qcard = self._get_card_sprite(
            "quit_confirm_header",
            372,
            74,
            "ARE YOU SURE YOU WANT TO QUIT?",
            "Your coins, high score & upgrades are saved.",
            bg_top=(0.18, 0.14, 0.24, 0.96),
            bg_bot=(0.11, 0.09, 0.18, 0.96),
            border=(1.0, 0.52, 0.44, 0.55),
            title_col=(1.0, 0.92, 0.36),
            sub_col=(0.88, 0.92, 0.98),
            title_size=18.0,
            sub_size=13.0,
            radius=14.0,
        )
        qw, qh = qcard.w * sc, qcard.h * sc
        self._emit(qcard, cx - qw * 0.5, cy - 82.0 * sc, qw, qh, (1.0, 1.0, 1.0, ease))

        self._button(
            "cancel_quit",
            cx - 96.0 * sc,
            cy + 46.0 * sc,
            178,
            52,
            "STAY & PLAY",
            "ESC",
            style="green",
            title_size=16.5,
            alpha=ease,
            extra_scale=sc,
        )
        self._button(
            "confirm_quit",
            cx + 98.0 * sc,
            cy + 46.0 * sc,
            174,
            52,
            "YES, QUIT",
            "ENTER / Q",
            style="crimson",
            title_size=16.5,
            alpha=ease,
            extra_scale=sc,
        )
