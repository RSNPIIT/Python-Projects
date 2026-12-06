"""High-Resolution Procedural Cairo Texture Atlas & Helper Utilities."""

from __future__ import annotations

import math
import cairo
import numpy as np


def cairo_surface_to_rgba(surface: cairo.ImageSurface) -> np.ndarray:
    """Convert little-endian PyCairo ARGB32 (BGRA premultiplied) to straight RGBA uint8."""
    w = surface.get_width()
    h = surface.get_height()
    buf = np.frombuffer(surface.get_data(), dtype=np.uint8).reshape((h, w, 4))
    rgba = np.empty_like(buf)
    alpha = buf[:, :, 3:4].astype(np.float32)
    safe_a = np.where(alpha > 0.0, alpha, 1.0)
    # Un-premultiply RGB so standard OpenGL SRC_ALPHA, ONE_MINUS_SRC_ALPHA blends cleanly
    rgba[:, :, 0] = np.clip(buf[:, :, 2:3].astype(np.float32) * 255.0 / safe_a, 0, 255).astype(np.uint8)[:, :, 0]
    rgba[:, :, 1] = np.clip(buf[:, :, 1:2].astype(np.float32) * 255.0 / safe_a, 0, 255).astype(np.uint8)[:, :, 0]
    rgba[:, :, 2] = np.clip(buf[:, :, 0:1].astype(np.float32) * 255.0 / safe_a, 0, 255).astype(np.uint8)[:, :, 0]
    rgba[:, :, 3] = buf[:, :, 3]
    return rgba


# Normalized UV rectangles (u0, v0, u1, v1) with slight half-texel inset to prevent mip bleeding
def tile_uv(col: int, row: int, pad: float = 0.006) -> tuple[float, float, float, float]:
    step = 0.25
    return (
        col * step + pad,
        row * step + pad,
        (col + 1) * step - pad,
        (row + 1) * step - pad,
    )


UV_SOLID = (0.04, 0.04, 0.20, 0.20)
UV_SALOON = tile_uv(1, 0)
UV_TRADE = tile_uv(2, 0)
UV_METRO_SIGN = (0.756, 0.006, 0.994, 0.120)
UV_TOKYO_SIGN = (0.756, 0.130, 0.994, 0.244)
UV_HAZARD_STRIPE = tile_uv(0, 1)
UV_WOOD_PLANKS = tile_uv(1, 1)
UV_TRAIN_WINDOWS = tile_uv(2, 1)
UV_FREIGHT_RIBS = tile_uv(3, 1)
UV_BLDG_WINDOW = tile_uv(0, 2)
UV_BOOMBOX = tile_uv(1, 2)
UV_COIN_FACE = tile_uv(2, 2)
UV_TNT_LABEL = tile_uv(3, 2)


def _draw_star(ctx: cairo.Context, cx: float, cy: float, r_outer: float, r_inner: float, points: int = 5) -> None:
    for i in range(points * 2):
        ang = -math.pi / 2 + i * math.pi / points
        r = r_outer if i % 2 == 0 else r_inner
        x = cx + math.cos(ang) * r
        y = cy + math.sin(ang) * r
        if i == 0:
            ctx.move_to(x, y)
        else:
            ctx.line_to(x, y)
    ctx.close_path()


def build_world_atlas_rgba(size: int = 1024) -> np.ndarray:
    """Renders crisp 2D material & signage tiles onto a 1024x1024 RGBA texture atlas."""
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    ctx = cairo.Context(surf)
    ts = size // 4  # 256 px per tile

    # Fill background white
    ctx.set_source_rgba(1.0, 1.0, 1.0, 1.0)
    ctx.paint()

    # --- TILE (1, 0): "SALOON" Western Sign ---
    x0, y0 = ts * 1, ts * 0
    ctx.save()
    ctx.translate(x0, y0)
    ctx.set_source_rgb(0.36, 0.14, 0.12)
    ctx.rectangle(0, 0, ts, ts)
    ctx.fill()
    # Gold border bars top/bottom & vertical end dividers (matching reference image!)
    ctx.set_source_rgb(0.95, 0.68, 0.30)
    ctx.rectangle(0, 0, ts, 22)
    ctx.rectangle(0, ts - 22, ts, 22)
    ctx.rectangle(18, 28, 12, ts - 56)
    ctx.rectangle(ts - 30, 28, 12, ts - 56)
    ctx.fill()
    ctx.select_font_face("Georgia", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(44)
    ext = ctx.text_extents("SALOON")
    tx = (ts - ext.width) * 0.5 - ext.x_bearing
    ty = (ts - ext.height) * 0.5 - ext.y_bearing
    ctx.set_source_rgb(0.18, 0.06, 0.05)
    ctx.move_to(tx + 3, ty + 4)
    ctx.show_text("SALOON")
    ctx.set_source_rgb(0.98, 0.76, 0.36)
    ctx.move_to(tx, ty)
    ctx.show_text("SALOON")
    ctx.restore()

    # --- TILE (2, 0): "TRADE" Frontier Storefront Sign ---
    x0, y0 = ts * 2, ts * 0
    ctx.save()
    ctx.translate(x0, y0)
    ctx.set_source_rgb(0.14, 0.36, 0.22)
    ctx.rectangle(0, 0, ts, ts)
    ctx.fill()
    ctx.set_source_rgb(0.92, 0.72, 0.34)
    ctx.set_line_width(14)
    ctx.rectangle(10, 10, ts - 20, ts - 20)
    ctx.stroke()
    ctx.select_font_face("Georgia", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(52)
    ext = ctx.text_extents("TRADE")
    tx = (ts - ext.width) * 0.5 - ext.x_bearing
    ty = (ts - ext.height) * 0.5 - ext.y_bearing
    ctx.set_source_rgb(0.08, 0.18, 0.10)
    ctx.move_to(tx + 3, ty + 3)
    ctx.show_text("TRADE")
    ctx.set_source_rgb(0.96, 0.76, 0.32)
    ctx.move_to(tx, ty)
    ctx.show_text("TRADE")
    ctx.restore()

    # --- TILE (3, 0): "METRO CENTRAL" (top) & "NEO TOKYO" (bottom) ---
    x0, y0 = ts * 3, ts * 0
    ctx.save()
    ctx.translate(x0, y0)
    # Top half: Metro
    ctx.set_source_rgb(0.10, 0.18, 0.34)
    ctx.rectangle(0, 0, ts, ts // 2)
    ctx.fill()
    ctx.set_source_rgb(0.96, 0.76, 0.18)
    ctx.rectangle(0, 0, ts, 10)
    ctx.rectangle(0, ts // 2 - 10, ts, 10)
    ctx.fill()
    ctx.select_font_face("Helvetica", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(34)
    ext = ctx.text_extents("METRO YARD")
    ctx.set_source_rgb(0.98, 0.98, 1.0)
    ctx.move_to((ts - ext.width) * 0.5 - ext.x_bearing, 76)
    ctx.show_text("METRO YARD")

    # Bottom half: Tokyo
    ctx.set_source_rgb(0.12, 0.06, 0.24)
    ctx.rectangle(0, ts // 2, ts, ts // 2)
    ctx.fill()
    ctx.set_source_rgb(0.15, 0.92, 1.0)
    ctx.rectangle(0, ts // 2 + 4, ts, 8)
    ctx.set_source_rgb(1.0, 0.22, 0.68)
    ctx.rectangle(0, ts - 12, ts, 8)
    ctx.fill()
    ctx.set_font_size(34)
    ext = ctx.text_extents("NEO TOKYO")
    ctx.set_source_rgb(0.45, 0.96, 1.0)
    ctx.move_to((ts - ext.width) * 0.5 - ext.x_bearing, ts // 2 + 76)
    ctx.show_text("NEO TOKYO")
    ctx.restore()

    # --- TILE (0, 1): Red & White Railroad Barricade Stripes ---
    x0, y0 = ts * 0, ts * 1
    ctx.save()
    ctx.translate(x0, y0)
    stripes = 6
    sw = ts / stripes
    for i in range(stripes):
        if i % 2 == 0:
            ctx.set_source_rgb(0.88, 0.16, 0.14)
        else:
            ctx.set_source_rgb(0.97, 0.96, 0.95)
        ctx.rectangle(i * sw, 0, sw + 1, ts)
        ctx.fill()
    # Subtle top/bottom bevel & bolts
    ctx.set_source_rgba(0.0, 0.0, 0.0, 0.22)
    ctx.rectangle(0, ts - 18, ts, 18)
    ctx.fill()
    ctx.set_source_rgba(1.0, 1.0, 1.0, 0.25)
    ctx.rectangle(0, 0, ts, 14)
    ctx.fill()
    ctx.restore()

    # --- TILE (1, 1): Warm Timber Cargo Crate Planks ---
    x0, y0 = ts * 1, ts * 1
    ctx.save()
    ctx.translate(x0, y0)
    planks = 6
    ph = ts / planks
    for i in range(planks):
        shade = 0.96 + (i % 3) * 0.04
        ctx.set_source_rgb(0.88 * shade, 0.64 * shade, 0.30 * shade)
        ctx.rectangle(0, i * ph, ts, ph)
        ctx.fill()
        ctx.set_source_rgb(0.54, 0.35, 0.14)
        ctx.rectangle(0, i * ph, ts, 4)
        ctx.fill()
    # Outer wood frame shadow
    ctx.set_source_rgba(0.38, 0.22, 0.08, 0.45)
    ctx.set_line_width(18)
    ctx.rectangle(9, 9, ts - 18, ts - 18)
    ctx.stroke()
    ctx.restore()

    # --- TILE (2, 1): Sleek Passenger Train Windows & Doors ---
    x0, y0 = ts * 2, ts * 1
    ctx.save()
    ctx.translate(x0, y0)
    ctx.set_source_rgb(0.95, 0.97, 0.96)
    ctx.rectangle(0, 0, ts, ts)
    ctx.fill()
    # Accent waist stripe
    ctx.set_source_rgb(0.22, 0.68, 0.62)
    ctx.rectangle(0, int(ts * 0.56), ts, int(ts * 0.14))
    ctx.fill()
    # 3 tinted glossy windows
    for i in range(3):
        wx = 18 + i * 80
        wy = 36
        ww, wh = 60, 86
        ctx.set_source_rgb(0.14, 0.22, 0.30)
        ctx.rectangle(wx, wy, ww, wh)
        ctx.fill()
        # Diagonal sky reflection streak
        ctx.set_source_rgba(0.65, 0.88, 1.0, 0.45)
        ctx.move_to(wx + 8, wy + wh - 8)
        ctx.line_to(wx + 28, wy + 8)
        ctx.line_to(wx + 44, wy + 8)
        ctx.line_to(wx + 24, wy + wh - 8)
        ctx.close_path()
        ctx.fill()
        ctx.set_source_rgb(0.75, 0.80, 0.82)
        ctx.set_line_width(4)
        ctx.rectangle(wx, wy, ww, wh)
        ctx.stroke()
    ctx.restore()

    # --- TILE (3, 1): Corrugated Freight Boxcar Ribs ---
    x0, y0 = ts * 3, ts * 1
    ctx.save()
    ctx.translate(x0, y0)
    ctx.set_source_rgb(0.92, 0.90, 0.90)
    ctx.rectangle(0, 0, ts, ts)
    ctx.fill()
    ribs = 12
    rw = ts / ribs
    for i in range(ribs):
        ctx.set_source_rgba(0.0, 0.0, 0.0, 0.20)
        ctx.rectangle(i * rw, 16, rw * 0.38, ts - 32)
        ctx.fill()
        ctx.set_source_rgba(1.0, 1.0, 1.0, 0.16)
        ctx.rectangle(i * rw + rw * 0.38, 16, rw * 0.25, ts - 32)
        ctx.fill()
    ctx.restore()

    # --- TILE (0, 2): Glowing Mullioned Storefront Window ---
    x0, y0 = ts * 0, ts * 2
    ctx.save()
    ctx.translate(x0, y0)
    ctx.set_source_rgb(0.62, 0.42, 0.32)
    ctx.rectangle(0, 0, ts, ts)
    ctx.fill()
    grad = cairo.LinearGradient(0, 24, 0, ts - 24)
    grad.add_color_stop_rgb(0.0, 0.96, 0.86, 0.98)
    grad.add_color_stop_rgb(1.0, 0.82, 0.68, 0.95)
    ctx.set_source(grad)
    ctx.rectangle(24, 24, ts - 48, ts - 48)
    ctx.fill()
    ctx.set_source_rgb(0.55, 0.36, 0.26)
    ctx.rectangle(ts // 2 - 8, 20, 16, ts - 40)
    ctx.rectangle(20, ts // 2 - 8, ts - 40, 16)
    ctx.fill()
    ctx.restore()

    # --- TILE (1, 2): Retro Boombox Speaker Grille ---
    x0, y0 = ts * 1, ts * 2
    ctx.save()
    ctx.translate(x0, y0)
    ctx.set_source_rgb(0.88, 0.30, 0.18)
    ctx.rectangle(0, 0, ts, ts)
    ctx.fill()
    ctx.set_source_rgb(0.18, 0.56, 0.82)
    ctx.rectangle(10, 14, ts - 20, 48)
    ctx.fill()
    for sx in (64, ts - 64):
        ctx.set_source_rgb(0.14, 0.15, 0.18)
        ctx.arc(sx, 156, 46, 0, math.tau)
        ctx.fill()
        ctx.set_source_rgb(0.85, 0.88, 0.92)
        ctx.set_line_width(6)
        ctx.arc(sx, 156, 46, 0, math.tau)
        ctx.stroke()
        ctx.arc(sx, 156, 16, 0, math.tau)
        ctx.fill()
    ctx.set_source_rgb(0.95, 0.82, 0.22)
    ctx.rectangle(ts // 2 - 26, 126, 52, 56)
    ctx.fill()
    ctx.restore()

    # --- TILE (2, 2): Gold Star Coin Face ---
    x0, y0 = ts * 2, ts * 2
    ctx.save()
    ctx.translate(x0, y0)
    ctx.set_source_rgb(1.0, 0.78, 0.12)
    ctx.rectangle(0, 0, ts, ts)
    ctx.fill()
    ctx.set_source_rgb(0.92, 0.62, 0.06)
    ctx.set_line_width(18)
    ctx.arc(ts * 0.5, ts * 0.5, ts * 0.38, 0, math.tau)
    ctx.stroke()
    ctx.set_source_rgb(1.0, 0.92, 0.38)
    _draw_star(ctx, ts * 0.5, ts * 0.5, ts * 0.27, ts * 0.12, 5)
    ctx.fill()
    ctx.restore()

    # --- TILE (3, 2): Red TNT Barrel Stencil ---
    x0, y0 = ts * 3, ts * 2
    ctx.save()
    ctx.translate(x0, y0)
    ctx.set_source_rgb(0.84, 0.20, 0.18)
    ctx.rectangle(0, 0, ts, ts)
    ctx.fill()
    ctx.set_source_rgb(0.22, 0.20, 0.22)
    ctx.rectangle(0, 36, ts, 20)
    ctx.rectangle(0, ts - 56, ts, 20)
    ctx.fill()
    ctx.set_source_rgb(0.96, 0.88, 0.72)
    ctx.rectangle(24, 88, ts - 48, 80)
    ctx.fill()
    ctx.select_font_face("Helvetica", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(56)
    ext = ctx.text_extents("TNT")
    ctx.set_source_rgb(0.15, 0.10, 0.10)
    ctx.move_to((ts - ext.width) * 0.5 - ext.x_bearing, 148)
    ctx.show_text("TNT")
    ctx.restore()

    surf.flush()
    return cairo_surface_to_rgba(surf)
