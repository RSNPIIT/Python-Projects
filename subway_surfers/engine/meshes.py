"""Sculpted 3D Geometry Builder: Organic Capsules/Spheres, Detailed Rolling Stock & Natural Cliffs."""

from __future__ import annotations

import math
import numpy as np

from .textures import (
    UV_BLDG_WINDOW,
    UV_BOOMBOX,
    UV_COIN_FACE,
    UV_FREIGHT_RIBS,
    UV_HAZARD_STRIPE,
    UV_METRO_SIGN,
    UV_SALOON,
    UV_SOLID,
    UV_TNT_LABEL,
    UV_TOKYO_SIGN,
    UV_TRADE,
    UV_TRAIN_WINDOWS,
    UV_WOOD_PLANKS,
)


def _norm3(x: float, y: float, z: float) -> tuple[float, float, float]:
    ln = max(1e-6, math.sqrt(x * x + y * y + z * z))
    return (x / ln, y / ln, z / ln)


class MeshBuilder:
    """Accumulates interleaved 12-float vertices: pos(3), norm(3), color(3), uv(2), ao(1)."""

    def __init__(self) -> None:
        self._verts: list[tuple[float, ...]] = []

    def add_quad(
        self,
        p0: tuple[float, float, float],
        p1: tuple[float, float, float],
        p2: tuple[float, float, float],
        p3: tuple[float, float, float],
        normal: tuple[float, float, float],
        color: tuple[float, float, float],
        uv_rect: tuple[float, float, float, float] = UV_SOLID,
        ao_bottom: float = 1.0,
        ao_top: float = 1.0,
    ) -> None:
        u0, v0, u1, v1 = uv_rect
        nx, ny, nz = normal
        r, g, b = color
        v_bl = (*p0, nx, ny, nz, r, g, b, u0, v1, ao_bottom)
        v_br = (*p1, nx, ny, nz, r, g, b, u1, v1, ao_bottom)
        v_tr = (*p2, nx, ny, nz, r, g, b, u1, v0, ao_top)
        v_tl = (*p3, nx, ny, nz, r, g, b, u0, v0, ao_top)
        self._verts.extend((v_bl, v_br, v_tr, v_bl, v_tr, v_tl))

    def add_smooth_quad(
        self,
        p0: tuple[float, float, float],
        p1: tuple[float, float, float],
        p2: tuple[float, float, float],
        p3: tuple[float, float, float],
        n0: tuple[float, float, float],
        n1: tuple[float, float, float],
        n2: tuple[float, float, float],
        n3: tuple[float, float, float],
        color: tuple[float, float, float],
        ao0: float = 1.0,
        ao1: float = 1.0,
        ao2: float = 1.0,
        ao3: float = 1.0,
    ) -> None:
        u0, v0, _, _ = UV_SOLID
        r, g, b = color
        v0v = (*p0, *n0, r, g, b, u0, v0, ao0)
        v1v = (*p1, *n1, r, g, b, u0, v0, ao1)
        v2v = (*p2, *n2, r, g, b, u0, v0, ao2)
        v3v = (*p3, *n3, r, g, b, u0, v0, ao3)
        self._verts.extend((v0v, v1v, v2v, v0v, v2v, v3v))

    def add_tri(
        self,
        p0: tuple[float, float, float],
        p1: tuple[float, float, float],
        p2: tuple[float, float, float],
        color: tuple[float, float, float],
        ao: float = 1.0,
    ) -> None:
        ux, uy, uz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        vx, vy, vz = p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2]
        nx, ny, nz = _norm3(uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx)
        u0, v0, _, _ = UV_SOLID
        r, g, b = color
        self._verts.append((*p0, nx, ny, nz, r, g, b, u0, v0, ao))
        self._verts.append((*p1, nx, ny, nz, r, g, b, u0, v0, ao))
        self._verts.append((*p2, nx, ny, nz, r, g, b, u0, v0, ao))

    def add_box(
        self,
        cx: float,
        cy: float,
        cz: float,
        sx: float,
        sy: float,
        sz: float,
        color: tuple[float, float, float],
        uv_front: tuple[float, float, float, float] = UV_SOLID,
        uv_side: tuple[float, float, float, float] = UV_SOLID,
        ao_bot: float = 0.76,
        ao_top: float = 1.0,
    ) -> None:
        hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
        x0, x1 = cx - hx, cx + hx
        y0, y1 = cy - hy, cy + hy
        z0, z1 = cz - hz, cz + hz

        self.add_quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), (0, 0, 1), color, uv_front, ao_bot, ao_top)
        self.add_quad((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (0, 0, -1), color, uv_front, ao_bot, ao_top)
        self.add_quad((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (1, 0, 0), color, uv_side, ao_bot, ao_top)
        self.add_quad((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0), (-1, 0, 0), color, uv_side, ao_bot, ao_top)
        top_c = (min(1.0, color[0] * 1.03), min(1.0, color[1] * 1.03), min(1.0, color[2] * 1.03))
        self.add_quad((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0), (0, 1, 0), top_c, UV_SOLID, ao_top, ao_top)
        bot_c = (color[0] * 0.68, color[1] * 0.68, color[2] * 0.68)
        self.add_quad((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), (0, -1, 0), bot_c, UV_SOLID, ao_bot * 0.75, ao_bot * 0.75)

    def add_sphere(
        self,
        cx: float,
        cy: float,
        cz: float,
        rx: float,
        ry: float,
        rz: float,
        rings: int = 9,
        sectors: int = 14,
        color: tuple[float, float, float] = (1.0, 1.0, 1.0),
        ao_bot: float = 0.80,
        ao_top: float = 1.0,
    ) -> None:
        """Smooth-shaded ellipsoid/sphere for organic heads, joints, dome tops & foliage."""
        inv_rx2 = 1.0 / max(1e-5, rx * rx)
        inv_ry2 = 1.0 / max(1e-5, ry * ry)
        inv_rz2 = 1.0 / max(1e-5, rz * rz)

        def pt_norm(ir: int, isec: int):
            phi = math.pi * (ir / rings)
            theta = math.tau * (isec / sectors)
            sp, cp = math.sin(phi), math.cos(phi)
            ct, st = math.cos(theta), math.sin(theta)
            lx, ly, lz = rx * sp * ct, ry * cp, rz * sp * st
            nx, ny, nz = _norm3(lx * inv_rx2, ly * inv_ry2, lz * inv_rz2)
            ao = ao_bot + (ao_top - ao_bot) * (cp * 0.5 + 0.5)
            return (cx + lx, cy + ly, cz + lz), (nx, ny, nz), ao

        for r in range(rings):
            for s in range(sectors):
                p00, n00, a00 = pt_norm(r, s)
                p10, n10, a10 = pt_norm(r, s + 1)
                p11, n11, a11 = pt_norm(r + 1, s + 1)
                p01, n01, a01 = pt_norm(r + 1, s)
                self.add_smooth_quad(p00, p10, p11, p01, n00, n10, n11, n01, color, a00, a10, a11, a01)

    def add_cylinder(
        self,
        cx: float,
        cy: float,
        cz: float,
        r_bot: float,
        r_top: float,
        height: float,
        segs: int,
        color: tuple[float, float, float],
        axis: str = "y",
        cap_uv: tuple[float, float, float, float] = UV_SOLID,
        side_uv: tuple[float, float, float, float] = UV_SOLID,
        ao_bot: float = 0.85,
        ao_top: float = 1.0,
        smooth: bool = True,
    ) -> None:
        h0, h1 = -height * 0.5, height * 0.5
        u0, v0, u1, v1 = cap_uv
        uc, vc = (u0 + u1) * 0.5, (v0 + v1) * 0.5
        ur, vr = (u1 - u0) * 0.5, (v1 - v0) * 0.5

        def xform(lx: float, ly: float, lz: float) -> tuple[float, float, float]:
            if axis == "y":
                return (cx + lx, cy + ly, cz + lz)
            if axis == "z":
                return (cx + lx, cy - lz, cz + ly)
            return (cx + ly, cy + lx, cz + lz)

        def nform(nx: float, ny: float, nz: float) -> tuple[float, float, float]:
            if axis == "y":
                return _norm3(nx, ny, nz)
            if axis == "z":
                return _norm3(nx, -nz, ny)
            return _norm3(ny, nx, nz)

        r, g, b = color
        su0, sv0, su1, sv1 = side_uv
        slope_y = (r_bot - r_top) / max(height, 0.01)

        for i in range(segs):
            a0 = (i / segs) * math.tau
            a1 = ((i + 1) / segs) * math.tau
            c0, s0 = math.cos(a0), math.sin(a0)
            c1, s1 = math.cos(a1), math.sin(a1)

            p00 = xform(c0 * r_bot, h0, s0 * r_bot)
            p10 = xform(c1 * r_bot, h0, s1 * r_bot)
            p11 = xform(c1 * r_top, h1, s1 * r_top)
            p01 = xform(c0 * r_top, h1, s0 * r_top)

            if smooth:
                n0 = nform(c0, slope_y, s0)
                n1 = nform(c1, slope_y, s1)
            else:
                am = (a0 + a1) * 0.5
                n0 = n1 = nform(math.cos(am), slope_y, math.sin(am))

            uu0 = su0 + (i / segs) * (su1 - su0)
            uu1 = su0 + ((i + 1) / segs) * (su1 - su0)
            v_bl = (*p00, *n0, r, g, b, uu0, sv1, ao_bot)
            v_br = (*p10, *n1, r, g, b, uu1, sv1, ao_bot)
            v_tr = (*p11, *n1, r, g, b, uu1, sv0, ao_top)
            v_tl = (*p01, *n0, r, g, b, uu0, sv0, ao_top)
            self._verts.extend((v_bl, v_br, v_tr, v_bl, v_tr, v_tl))

            if r_top > 0.001:
                nt = nform(0.0, 1.0, 0.0)
                pc = xform(0.0, h1, 0.0)
                self._verts.extend((
                    (*pc, *nt, r, g, b, uc, vc, ao_top),
                    (*p01, *nt, r, g, b, uc + c0 * ur, vc + s0 * vr, ao_top),
                    (*p11, *nt, r, g, b, uc + c1 * ur, vc + s1 * vr, ao_top),
                ))
            if r_bot > 0.001:
                nb = nform(0.0, -1.0, 0.0)
                pc = xform(0.0, h0, 0.0)
                self._verts.extend((
                    (*pc, *nb, r, g, b, uc, vc, ao_bot),
                    (*p10, *nb, r, g, b, uc + c1 * ur, vc + s1 * vr, ao_bot),
                    (*p00, *nb, r, g, b, uc + c0 * ur, vc + s0 * vr, ao_bot),
                ))

    def build(self) -> np.ndarray:
        if not self._verts:
            return np.zeros((3, 12), dtype=np.float32)
        return np.array(self._verts, dtype=np.float32)


# ---------------------------------------------------------------------------
# WORLD INSTANCED MESH BUILDERS
# ---------------------------------------------------------------------------
def build_passenger_train(moving_express: bool = False) -> np.ndarray:
    mb = MeshBuilder()
    length = 14.5
    width = 2.18
    roof_y = 3.12

    # Heavy dark steel under-chassis, bogie trucks & 8 3D steel wheels!
    mb.add_box(0.0, 0.36, 0.0, width * 0.82, 0.48, length * 0.92, (0.13, 0.15, 0.18), ao_bot=0.25, ao_top=0.52)
    for bz in (-4.8, 4.8):
        mb.add_box(0.0, 0.30, bz, width * 0.94, 0.28, 2.5, (0.18, 0.20, 0.24), ao_bot=0.28, ao_top=0.55)
        for wz in (bz - 0.78, bz + 0.78):
            for wx in (-0.72, 0.72):
                mb.add_cylinder(wx, 0.28, wz, 0.28, 0.28, 0.14, 10, (0.34, 0.37, 0.42), axis="x", ao_bot=0.35, ao_top=0.75)

    if moving_express:
        body_col = (0.86, 0.18, 0.17)
        roof_col = (0.28, 0.30, 0.35)
        skirt_col = (0.94, 0.76, 0.20)
    else:
        # Rich commuter mint-teal with realistic weathered steel roof!
        body_col = (0.42, 0.76, 0.68)
        roof_col = (0.48, 0.80, 0.73)
        skirt_col = (0.24, 0.52, 0.47)

    # Lower protective skirt + main passenger body with window bays
    mb.add_box(0.0, 0.86, 0.0, width, 0.62, length, skirt_col, ao_bot=0.48, ao_top=0.88)
    mb.add_box(0.0, 1.94, 0.0, width * 0.99, 1.54, length * 0.99, body_col, uv_front=UV_SOLID, uv_side=UV_TRAIN_WINDOWS, ao_bot=0.84, ao_top=0.98)

    # Smooth 6-segment arched barrel roof (no blocky staircase steps!)
    hz = length * 0.495
    arch_pts = [
        (-width * 0.495, 2.71),
        (-width * 0.42, 2.94),
        (-width * 0.24, 3.09),
        (0.0, roof_y),
        (width * 0.24, 3.09),
        (width * 0.42, 2.94),
        (width * 0.495, 2.71),
    ]
    for i in range(len(arch_pts) - 1):
        x0, y0 = arch_pts[i]
        x1, y1 = arch_pts[i + 1]
        n0 = _norm3(x0 * 0.8, 1.2, 0.0)
        n1 = _norm3(x1 * 0.8, 1.2, 0.0)
        mb.add_smooth_quad(
            (x0, y0, hz), (x1, y1, hz), (x1, y1, -hz), (x0, y0, -hz),
            n0, n1, n1, n0, roof_col, 0.94, 0.98, 0.98, 0.94
        )
    # Front & back roof arch end-caps
    for z_end in (-hz, hz):
        for i in range(1, len(arch_pts) - 1):
            p_a = (arch_pts[0][0], arch_pts[0][1], z_end)
            p_b = (arch_pts[i][0], arch_pts[i][1], z_end)
            p_c = (arch_pts[i + 1][0], arch_pts[i + 1][1], z_end)
            mb.add_tri(p_a, p_b, p_c, roof_col, 0.92)

    # Low-profile dark gunmetal HVAC louver vents & longitudinal anti-slip roof ribs
    for rx in (-0.52, 0.52):
        mb.add_box(rx, roof_y - 0.02, 0.0, 0.07, 0.04, length * 0.92, (0.30, 0.54, 0.50))
    for az in (-4.0, 4.0):
        mb.add_box(0.0, roof_y + 0.02, az, 0.92, 0.08, 1.65, (0.25, 0.31, 0.34), ao_bot=0.72)

    # Black rubber inter-car vestibule diaphragm at back (-Z)
    mb.add_box(0.0, 1.78, -length * 0.5 - 0.08, 1.28, 2.05, 0.18, (0.14, 0.15, 0.17), ao_bot=0.5)

    # Front cab details (+Z faces toward runner!)
    fz = length * 0.5
    mb.add_box(0.0, 2.12, fz + 0.03, width * 0.78, 0.72, 0.08, (0.10, 0.15, 0.22))
    mb.add_box(0.0, 2.12, fz + 0.05, 0.06, 0.72, 0.06, (0.28, 0.32, 0.36))  # Center windshield mullion
    # Yellow cab grab handles
    for gx in (-0.98, 0.98):
        mb.add_cylinder(gx, 1.55, fz + 0.05, 0.03, 0.03, 0.78, 6, (0.96, 0.78, 0.14))
    # Heavy steel coupler & ribbed cowcatcher
    mb.add_box(0.0, 0.56, fz + 0.08, width * 1.02, 0.24, 0.24, (0.58, 0.62, 0.66), ao_bot=0.55)
    mb.add_box(0.0, 0.34, fz + 0.14, width * 0.88, 0.20, 0.22, (0.22, 0.25, 0.28), ao_bot=0.4)

    # Recessed twin halogen headlights with dark bezels!
    hl_col = (1.85, 1.60, 1.10) if moving_express else (1.15, 1.05, 0.82)
    for hx in (-0.68, 0.68):
        mb.add_cylinder(hx, 1.02, fz + 0.03, 0.18, 0.18, 0.08, 10, (0.16, 0.18, 0.22), axis="z")
        mb.add_cylinder(hx, 1.02, fz + 0.06, 0.13, 0.13, 0.06, 10, hl_col, axis="z", ao_bot=1.0, ao_top=1.0)
    if moving_express:
        mb.add_box(0.0, 2.72, fz + 0.04, 1.05, 0.18, 0.08, (1.7, 1.05, 0.28))

    return mb.build()


def build_freight_boxcar() -> np.ndarray:
    mb = MeshBuilder()
    length = 14.0
    width = 2.20
    roof_y = 3.12

    # Undercarriage & 8 steel wheels
    mb.add_box(0.0, 0.36, 0.0, width * 0.84, 0.48, length * 0.92, (0.14, 0.14, 0.16), ao_bot=0.25, ao_top=0.52)
    for bz in (-4.6, 4.6):
        for wz in (bz - 0.75, bz + 0.75):
            for wx in (-0.72, 0.72):
                mb.add_cylinder(wx, 0.28, wz, 0.28, 0.28, 0.14, 10, (0.32, 0.34, 0.38), axis="x", ao_bot=0.35)

    maroon = (0.58, 0.26, 0.28)
    door_m = (0.50, 0.21, 0.23)
    trim_m = (0.38, 0.16, 0.18)

    mb.add_box(0.0, 1.78, 0.0, width, 2.40, length, maroon, uv_front=UV_FREIGHT_RIBS, uv_side=UV_FREIGHT_RIBS, ao_bot=0.62, ao_top=0.96)
    # Sliding central freight doors on both sides + heavy steel corner posts
    for sx in (-width * 0.505, width * 0.505):
        mb.add_box(sx, 1.76, 0.0, 0.08, 2.22, 3.4, door_m, uv_side=UV_FREIGHT_RIBS)
        mb.add_box(sx, 0.62, 0.0, 0.12, 0.08, 7.2, (0.24, 0.22, 0.24))
        for cz in (-length * 0.49, length * 0.49):
            mb.add_box(sx, 1.78, cz, 0.10, 2.42, 0.22, trim_m)

    # Raised weathered timber roof walk + transverse ribs
    mb.add_box(0.0, 3.03, 0.0, width * 0.96, 0.16, length * 0.99, (0.64, 0.32, 0.34))
    mb.add_box(0.0, roof_y - 0.01, 0.0, 0.68, 0.05, length * 0.96, (0.54, 0.38, 0.24), uv_side=UV_WOOD_PLANKS)
    return mb.build()


def build_cargo_crate() -> np.ndarray:
    """Heavy timber-framed railway crate with diagonal X-bracing & iron corner brackets!"""
    mb = MeshBuilder()
    length = 13.0
    width = 2.20
    roof_y = 3.12

    # Steel flatbed chassis + wheels
    mb.add_box(0.0, 0.34, 0.0, width * 0.92, 0.42, length * 0.96, (0.16, 0.17, 0.20), ao_bot=0.28, ao_top=0.58)
    for wz in (-4.5, -3.1, 3.1, 4.5):
        for wx in (-0.72, 0.72):
            mb.add_cylinder(wx, 0.26, wz, 0.26, 0.26, 0.14, 9, (0.32, 0.34, 0.38), axis="x", ao_bot=0.35)

    plank_gold = (0.88, 0.64, 0.28)
    frame_oak = (0.68, 0.44, 0.16)
    iron_dark = (0.22, 0.22, 0.25)

    mb.add_box(0.0, 1.78, 0.0, width * 0.90, 2.48, length * 0.93, plank_gold, uv_front=UV_WOOD_PLANKS, uv_side=UV_WOOD_PLANKS, ao_bot=0.70, ao_top=0.98)

    # Heavy top & bottom longitudinal oak beams + iron corner plates
    mb.add_box(0.0, 3.03, 0.0, width * 1.02, 0.16, length, frame_oak)
    mb.add_box(0.0, 0.60, 0.0, width * 1.01, 0.16, length, frame_oak, ao_bot=0.58)

    bays = [-4.2, 0.0, 4.2]
    posts_z = [-6.2, -2.1, 2.1, 6.2]
    for sx in (-width * 0.47, width * 0.47):
        for pz in posts_z:
            mb.add_box(sx, 1.82, pz, 0.16, 2.44, 0.22, frame_oak)
            mb.add_box(sx * 1.03, 2.98, pz, 0.14, 0.20, 0.26, iron_dark)
        # Diagonal timber braces in each side bay!
        for bz in bays:
            mb.add_cylinder(sx, 1.82, bz, 0.07, 0.07, 3.9, 6, frame_oak, axis="z", smooth=False)
            # Angled strut
            p_lo = (sx, 0.68, bz - 1.85)
            p_hi = (sx, 2.94, bz + 1.85)
            n_out = (1.0 if sx > 0 else -1.0, 0.0, 0.0)
            mb.add_quad(
                (p_lo[0], p_lo[1], p_lo[2] - 0.12),
                (p_lo[0], p_lo[1], p_lo[2] + 0.12),
                (p_hi[0], p_hi[1], p_hi[2] + 0.12),
                (p_hi[0], p_hi[1], p_hi[2] - 0.12),
                n_out, frame_oak, UV_SOLID, 0.78, 0.98
            )

    # Individual roof timber boards with subtle shade variation
    for i in range(10):
        pz = -5.6 + i * 1.24
        sh = 0.94 + (i % 3) * 0.04
        mb.add_box(0.0, roof_y - 0.01, pz, width * 0.92, 0.05, 1.08, (0.86 * sh, 0.62 * sh, 0.26 * sh))
    return mb.build()


def build_boarding_ramp() -> np.ndarray:
    mb = MeshBuilder()
    w = 2.14
    z_front = 3.10
    z_back = -3.10
    y_top = 3.12

    deck_col = (0.82, 0.58, 0.24)
    rail_col = (0.96, 0.76, 0.14)
    side_col = (0.42, 0.28, 0.15)

    hw = w * 0.5
    ny, nz = _norm3(0.0, z_front - z_back, y_top)[1:]

    mb.add_quad(
        (-hw, 0.05, z_front), (hw, 0.05, z_front),
        (hw, y_top, z_back), (-hw, y_top, z_back),
        (0.0, ny, nz), deck_col, UV_WOOD_PLANKS, ao_bottom=0.78, ao_top=1.0,
    )
    # Raised steel side stringers along the ramp slope!
    for sx in (-hw + 0.06, hw - 0.06):
        mb.add_quad(
            (sx - 0.06, 0.14, z_front), (sx + 0.06, 0.14, z_front),
            (sx + 0.06, y_top + 0.12, z_back), (sx - 0.06, y_top + 0.12, z_back),
            (0.0, ny, nz), rail_col, UV_SOLID, 0.88, 1.0
        )
    mb.add_tri((-hw, 0.0, z_front), (-hw, 0.0, z_back), (-hw, y_top, z_back), side_col, 0.70)
    mb.add_tri((hw, 0.0, z_back), (hw, 0.0, z_front), (hw, y_top, z_back), side_col, 0.70)
    mb.add_quad((hw, 0.0, z_back), (-hw, 0.0, z_back), (-hw, y_top, z_back), (hw, y_top, z_back), (0, 0, -1), side_col, UV_SOLID, 0.55, 0.88)

    for i in range(7):
        t = (i + 0.5) / 7.0
        cz = z_front + (z_back - z_front) * t
        cy = y_top * t + 0.06
        mb.add_box(0.0, cy, cz, w * 0.88, 0.07, 0.15, rail_col)
    return mb.build()


def build_barrier_low() -> np.ndarray:
    mb = MeshBuilder()
    for lx in (-0.80, 0.80):
        mb.add_box(lx, 0.07, 0.0, 0.24, 0.14, 0.76, (0.26, 0.28, 0.32), ao_bot=0.4)
        mb.add_box(lx, 0.62, 0.0, 0.12, 1.16, 0.14, (0.50, 0.53, 0.58))
    mb.add_box(0.0, 0.96, 0.0, 2.10, 0.36, 0.16, (1.0, 1.0, 1.0), uv_front=UV_HAZARD_STRIPE)
    mb.add_box(0.0, 0.46, 0.0, 1.98, 0.18, 0.12, (0.76, 0.58, 0.42))
    for lx in (-0.68, 0.68):
        mb.add_cylinder(lx, 1.22, 0.0, 0.08, 0.08, 0.12, 10, (1.35, 0.20, 0.14))
    return mb.build()


def build_barrier_high() -> np.ndarray:
    mb = MeshBuilder()
    for lx in (-0.95, 0.95):
        mb.add_box(lx, 0.08, 0.0, 0.26, 0.16, 0.88, (0.26, 0.28, 0.32), ao_bot=0.4)
        mb.add_box(lx, 1.44, 0.0, 0.14, 2.78, 0.16, (0.50, 0.53, 0.58))
    mb.add_box(0.0, 2.46, 0.0, 2.14, 0.42, 0.18, (1.0, 1.0, 1.0), uv_front=UV_HAZARD_STRIPE)
    mb.add_box(0.0, 1.72, 0.0, 2.14, 0.42, 0.18, (1.0, 1.0, 1.0), uv_front=UV_HAZARD_STRIPE)
    return mb.build()


def build_signal_pillar() -> np.ndarray:
    mb = MeshBuilder()
    mb.add_box(0.0, 0.20, 0.0, 0.88, 0.40, 0.88, (0.30, 0.32, 0.36), ao_bot=0.4)
    mb.add_cylinder(0.0, 1.85, 0.0, 0.15, 0.13, 3.1, 12, (0.26, 0.28, 0.32))
    mb.add_box(0.0, 2.86, 0.14, 0.50, 1.06, 0.26, (0.14, 0.15, 0.18))
    mb.add_cylinder(0.0, 3.08, 0.29, 0.14, 0.14, 0.08, 12, (1.5, 0.20, 0.14), axis="z")
    mb.add_cylinder(0.0, 2.64, 0.29, 0.14, 0.14, 0.08, 12, (1.4, 0.85, 0.16), axis="z")
    return mb.build()


def build_arch_landmark(biome: int = 0) -> np.ndarray:
    mb = MeshBuilder()
    if biome == 0:
        wood_dark = (0.54, 0.27, 0.20)
        wood_trim = (0.88, 0.62, 0.30)
        sign_uv = UV_SALOON
    elif biome == 1:
        wood_dark = (0.32, 0.35, 0.42)
        wood_trim = (0.84, 0.68, 0.22)
        sign_uv = UV_METRO_SIGN
    else:
        wood_dark = (0.72, 0.14, 0.24)
        wood_trim = (0.16, 0.86, 0.98)
        sign_uv = UV_TOKYO_SIGN

    for sx in (-5.05, 5.05):
        mb.add_box(sx, 0.25, 0.0, 1.75, 0.50, 4.2, (0.36, 0.24, 0.20), ao_bot=0.38)
        mb.add_box(sx, 3.05, 0.0, 1.42, 5.8, 3.8, wood_dark, ao_bot=0.50, ao_top=0.95)
        mb.add_box(sx * 0.82, 2.85, 0.0, 0.42, 5.4, 3.4, (wood_dark[0] * 0.82, wood_dark[1] * 0.82, wood_dark[2] * 0.82), ao_bot=0.45)
        # Warm glowing lantern hanging on each gate post!
        mb.add_sphere(sx * 0.78, 4.35, 1.95, 0.18, 0.24, 0.18, 7, 10, (1.6, 1.15, 0.52), ao_bot=1.0, ao_top=1.0)

    mb.add_box(0.0, 6.25, 0.0, 11.8, 1.55, 3.9, wood_dark)
    mb.add_box(0.0, 7.12, 0.0, 12.4, 0.28, 4.3, wood_trim)
    mb.add_box(0.0, 5.42, 0.0, 12.1, 0.24, 4.1, wood_trim)
    mb.add_box(0.0, 6.28, 1.98, 7.8, 1.28, 0.18, (1.0, 1.0, 1.0), uv_front=sign_uv)

    mb.add_box(-6.8, 7.8, 0.0, 4.2, 0.22, 1.1, (0.38, 0.18, 0.16))
    mb.add_box(6.8, 8.2, 0.0, 4.4, 0.22, 1.1, (0.38, 0.18, 0.16))
    return mb.build()


def build_trade_storefront(biome: int = 0) -> np.ndarray:
    mb = MeshBuilder()
    if biome == 0:
        wall = (0.72, 0.46, 0.37)
        trim = (0.90, 0.70, 0.50)
        awning = (0.82, 0.20, 0.16)
    elif biome == 1:
        wall = (0.58, 0.30, 0.24)
        trim = (0.74, 0.76, 0.80)
        awning = (0.16, 0.42, 0.70)
    else:
        wall = (0.18, 0.16, 0.30)
        trim = (0.92, 0.24, 0.68)
        awning = (0.10, 0.80, 0.94)

    mb.add_box(0.0, 0.22, 0.0, 6.2, 0.44, 7.4, (0.42, 0.30, 0.26), ao_bot=0.40)
    mb.add_box(0.0, 3.85, 0.0, 5.6, 7.5, 6.8, wall, ao_bot=0.52, ao_top=0.98)
    mb.add_box(0.0, 7.85, 0.0, 6.15, 0.55, 7.35, trim)

    sign_uv = UV_TRADE if biome == 0 else (UV_METRO_SIGN if biome == 1 else UV_TOKYO_SIGN)
    mb.add_box(-2.84, 6.55, 0.0, 0.16, 1.25, 4.6, (1.0, 1.0, 1.0), uv_side=sign_uv)
    mb.add_box(0.0, 6.55, 3.44, 4.2, 1.25, 0.16, (1.0, 1.0, 1.0), uv_front=sign_uv)

    for wz in (-1.6, 1.6):
        mb.add_box(-2.83, 4.75, wz, 0.12, 1.15, 1.25, (1.0, 1.0, 1.0), uv_side=UV_BLDG_WINDOW)
        mb.add_box(-2.83, 1.85, wz, 0.12, 1.25, 1.25, (1.0, 1.0, 1.0), uv_side=UV_BLDG_WINDOW)

    # Porch awning + wooden porch posts
    mb.add_quad(
        (-4.20, 2.75, -3.5), (-4.20, 2.75, 3.5),
        (-2.75, 3.68, 3.5), (-2.75, 3.68, -3.5),
        (-0.6, 0.8, 0.0), awning, UV_SOLID, 0.82, 1.0
    )
    for pz in (-3.1, 3.1):
        mb.add_cylinder(-4.0, 1.38, pz, 0.10, 0.10, 2.76, 8, trim, ao_bot=0.45)

    if biome == 0:
        mb.add_sphere(-2.95, 8.20, 0.0, 0.22, 0.58, 0.44, 8, 10, (0.94, 0.92, 0.88))
        mb.add_cylinder(-2.95, 8.68, 0.0, 0.12, 0.12, 2.6, 8, (0.95, 0.93, 0.90), axis="z")
        mb.add_sphere(-2.95, 9.05, -1.55, 0.12, 0.36, 0.14, 6, 8, (0.96, 0.94, 0.90))
        mb.add_sphere(-2.95, 9.05, 1.55, 0.12, 0.36, 0.14, 6, 8, (0.96, 0.94, 0.90))

    return mb.build()


def build_watchtower(biome: int = 0) -> np.ndarray:
    mb = MeshBuilder()
    leg_c = (0.56, 0.30, 0.22) if biome == 0 else ((0.34, 0.36, 0.40) if biome == 1 else (0.22, 0.18, 0.34))
    cabin_c = (0.80, 0.50, 0.38) if biome == 0 else ((0.48, 0.50, 0.54) if biome == 1 else (0.16, 0.14, 0.26))
    roof_c = (0.78, 0.22, 0.18) if biome == 0 else ((0.22, 0.36, 0.54) if biome == 1 else (0.92, 0.18, 0.58))

    for lx in (-1.35, 1.35):
        for lz in (-1.35, 1.35):
            mb.add_cylinder(lx, 3.2, lz, 0.18, 0.15, 6.4, 8, leg_c, ao_bot=0.42)
    mb.add_box(0.0, 6.4, 0.0, 3.7, 0.32, 3.7, leg_c)
    mb.add_box(0.0, 7.8, 0.0, 3.0, 2.5, 3.0, cabin_c)

    rx, rz = 2.05, 2.05
    y_base, y_peak = 9.05, 11.45
    mb.add_tri((-rx, y_base, rz), (rx, y_base, rz), (0.0, y_peak, rz), (0.92, 0.82, 0.72))
    mb.add_tri((rx, y_base, -rz), (-rx, y_base, -rz), (0.0, y_peak, -rz), (0.92, 0.82, 0.72))
    mb.add_quad((-rx, y_base, -rz), (-rx, y_base, rz), (0.0, y_peak, rz), (0.0, y_peak, -rz), (-0.76, 0.65, 0.0), roof_c)
    mb.add_quad((rx, y_base, rz), (rx, y_base, -rz), (0.0, y_peak, -rz), (0.0, y_peak, rz), (0.76, 0.65, 0.0), roof_c)
    return mb.build()


def build_cactus_or_tree(biome: int = 0) -> np.ndarray:
    mb = MeshBuilder()
    if biome == 0:
        # Organic Saguaro Cactus with smooth hemispherical dome tops & elbow bends!
        green = (0.18, 0.56, 0.32)
        mb.add_cylinder(0.0, 1.70, 0.0, 0.34, 0.29, 3.4, 12, green, ao_bot=0.52)
        mb.add_sphere(0.0, 3.40, 0.0, 0.29, 0.28, 0.29, 7, 12, green)
        # Left arm + rounded elbow + dome tip
        mb.add_cylinder(-0.46, 1.85, 0.0, 0.19, 0.19, 0.68, 10, green, axis="x")
        mb.add_sphere(-0.80, 1.85, 0.0, 0.19, 0.19, 0.19, 6, 10, green)
        mb.add_cylinder(-0.80, 2.42, 0.0, 0.19, 0.17, 1.14, 10, green)
        mb.add_sphere(-0.80, 2.99, 0.0, 0.17, 0.17, 0.17, 6, 10, green)
        # Right arm + rounded elbow + dome tip
        mb.add_cylinder(0.44, 1.35, 0.0, 0.18, 0.18, 0.64, 10, green, axis="x")
        mb.add_sphere(0.76, 1.35, 0.0, 0.18, 0.18, 0.18, 6, 10, green)
        mb.add_cylinder(0.76, 1.96, 0.0, 0.18, 0.16, 1.22, 10, green)
        mb.add_sphere(0.76, 2.57, 0.0, 0.16, 0.16, 0.16, 6, 10, green)
    elif biome == 1:
        # Lush multi-sphere deciduous tree canopy (no blocky leaves!)
        mb.add_cylinder(0.0, 1.15, 0.0, 0.24, 0.16, 2.3, 10, (0.38, 0.25, 0.16), ao_bot=0.48)
        mb.add_sphere(0.0, 2.95, 0.0, 1.15, 1.05, 1.15, 8, 12, (0.20, 0.56, 0.24), ao_bot=0.68)
        mb.add_sphere(-0.55, 2.65, 0.35, 0.78, 0.72, 0.78, 7, 10, (0.18, 0.50, 0.22), ao_bot=0.65)
        mb.add_sphere(0.52, 3.25, -0.28, 0.82, 0.76, 0.82, 7, 10, (0.25, 0.64, 0.28), ao_bot=0.75)
    else:
        # Organic multi-cluster Sakura Cherry Blossom canopy!
        mb.add_cylinder(0.0, 1.15, 0.0, 0.24, 0.15, 2.3, 10, (0.26, 0.14, 0.20), ao_bot=0.48)
        mb.add_sphere(0.0, 2.95, 0.0, 1.20, 0.98, 1.20, 8, 12, (0.96, 0.44, 0.74), ao_bot=0.72)
        mb.add_sphere(-0.58, 2.68, 0.32, 0.82, 0.68, 0.82, 7, 10, (0.92, 0.36, 0.68), ao_bot=0.68)
        mb.add_sphere(0.54, 3.28, -0.25, 0.84, 0.72, 0.84, 7, 10, (1.0, 0.62, 0.86), ao_bot=0.80)
    return mb.build()


def build_mesa_or_skyline(biome: int = 0) -> np.ndarray:
    mb = MeshBuilder()
    if biome == 0:
        # Sculpted faceted multi-tier Sandstone Butte & Spire (zero stacked cubes!)
        segs = 11
        tiers = [
            (0.00, 0.68, 1.00),  # Wide talus scree skirt at base
            (0.26, 0.52, 0.90),  # Lower cliff wall
            (0.58, 0.44, 0.96),  # Stepped sandstone ledge
            (0.64, 0.36, 0.92),  # Upper sheer face
            (0.96, 0.31, 1.00),  # Flat weathered mesa rim
        ]
        # Deterministic organic crag offsets around perimeter
        radii_mod = [1.0 + 0.18 * math.sin(i * 2.3 + 0.5) + 0.10 * math.cos(i * 4.1) for i in range(segs)]
        base_col = (0.86, 0.44, 0.34)

        for t in range(len(tiers) - 1):
            y0, r0, ao0 = tiers[t]
            y1, r1, ao1 = tiers[t + 1]
            for i in range(segs):
                inext = (i + 1) % segs
                a0 = (i / segs) * math.tau
                a1 = (inext / segs) * math.tau
                m0, m1 = radii_mod[i], radii_mod[inext]

                p00 = (math.cos(a0) * r0 * m0, y0, math.sin(a0) * r0 * m0)
                p10 = (math.cos(a1) * r0 * m1, y0, math.sin(a1) * r0 * m1)
                p11 = (math.cos(a1) * r1 * m1, y1, math.sin(a1) * r1 * m1)
                p01 = (math.cos(a0) * r1 * m0, y1, math.sin(a0) * r1 * m0)

                ux, uy, uz = p10[0] - p00[0], p10[1] - p00[1], p10[2] - p00[2]
                vx, vy, vz = p01[0] - p00[0], p01[1] - p00[1], p01[2] - p00[2]
                fn = _norm3(uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx)
                mb.add_quad(p00, p10, p11, p01, fn, base_col, UV_SOLID, ao0 * (0.55 if t == 0 else 0.85), ao1)

        # Cap the flat mesa top + side pinnacle spire!
        y_top, r_top, _ = tiers[-1]
        for i in range(segs):
            inext = (i + 1) % segs
            a0, a1 = (i / segs) * math.tau, (inext / segs) * math.tau
            p0 = (math.cos(a0) * r_top * radii_mod[i], y_top, math.sin(a0) * r_top * radii_mod[i])
            p1 = (math.cos(a1) * r_top * radii_mod[inext], y_top, math.sin(a1) * r_top * radii_mod[inext])
            mb.add_tri((0.0, y_top + 0.02, 0.0), p1, p0, (0.94, 0.54, 0.42), 1.0)

        mb.add_cylinder(0.28, 0.56, 0.22, 0.22, 0.11, 1.12, 8, (0.88, 0.48, 0.37), ao_bot=0.65, smooth=False)
    elif biome == 1:
        mb.add_box(0.0, 0.50, 0.0, 0.85, 1.0, 0.85, (0.32, 0.36, 0.44), uv_front=UV_BLDG_WINDOW, uv_side=UV_BLDG_WINDOW, ao_bot=0.48)
        mb.add_box(0.0, 1.03, 0.0, 0.62, 0.08, 0.62, (0.24, 0.27, 0.33))
    else:
        mb.add_box(0.0, 0.50, 0.0, 0.82, 1.0, 0.82, (0.12, 0.14, 0.28), ao_bot=0.45)
        mb.add_box(0.0, 0.98, 0.0, 0.86, 0.04, 0.86, (0.15, 0.92, 1.0))
    return mb.build()


def build_spotlight_post() -> np.ndarray:
    mb = MeshBuilder()
    mb.add_cylinder(0.0, 2.2, 0.0, 0.10, 0.08, 4.4, 10, (0.32, 0.34, 0.40), ao_bot=0.45)
    mb.add_box(0.0, 4.45, 0.0, 0.48, 0.38, 0.58, (0.24, 0.26, 0.32))
    mb.add_box(0.0, 4.45, 0.31, 0.38, 0.28, 0.06, (1.5, 1.30, 0.95))
    return mb.build()


def build_lightbeam_cone() -> np.ndarray:
    mb = MeshBuilder()
    mb.add_cylinder(0.0, 0.0, 0.0, 1.0, 0.22, 1.0, 14, (1.0, 0.90, 0.72), ao_bot=0.0, ao_top=0.92)
    return mb.build()


def build_sleeper_row() -> np.ndarray:
    """Creosote wooden railroad ties + iron tie-plates + realistic I-profile steel rails!"""
    mb = MeshBuilder()
    tie_col = (0.36, 0.23, 0.20)
    rail_top = (0.88, 0.91, 0.95)
    rail_web = (0.34, 0.35, 0.38)
    plate_col = (0.24, 0.21, 0.22)

    for lx in (-2.75, 0.0, 2.75):
        mb.add_box(lx, 0.045, 0.0, 2.32, 0.09, 0.34, tie_col, uv_front=UV_WOOD_PLANKS, ao_bot=0.45, ao_top=0.92)
        for rx in (lx - 0.72, lx + 0.72):
            mb.add_box(rx, 0.10, 0.0, 0.24, 0.035, 0.40, plate_col)
            # Dark rail web + gleaming top rail head for authentic I-beam rail look!
            mb.add_box(rx, 0.135, 0.0, 0.05, 0.06, 1.68, rail_web, ao_bot=0.55)
            mb.add_box(rx, 0.175, 0.0, 0.095, 0.045, 1.68, rail_top, ao_bot=0.90, ao_top=1.0)
    return mb.build()


def build_coin_mesh() -> np.ndarray:
    mb = MeshBuilder()
    mb.add_cylinder(
        0.0, 0.0, 0.0, 0.46, 0.46, 0.14, 18,
        (1.0, 0.84, 0.16), axis="z", cap_uv=UV_COIN_FACE, ao_bot=0.95, ao_top=1.0
    )
    return mb.build()


def build_powerup_jetpack() -> np.ndarray:
    mb = MeshBuilder()
    mb.add_cylinder(-0.22, 0.0, 0.0, 0.18, 0.18, 0.80, 12, (0.95, 0.24, 0.16))
    mb.add_sphere(-0.22, 0.40, 0.0, 0.18, 0.16, 0.18, 6, 10, (0.95, 0.24, 0.16))
    mb.add_cylinder(0.22, 0.0, 0.0, 0.18, 0.18, 0.80, 12, (0.16, 0.78, 0.98))
    mb.add_sphere(0.22, 0.40, 0.0, 0.18, 0.16, 0.18, 6, 10, (0.16, 0.78, 0.98))
    mb.add_box(0.0, 0.05, 0.0, 0.62, 0.20, 0.26, (0.98, 0.84, 0.20))
    mb.add_cylinder(-0.22, -0.48, 0.0, 0.22, 0.12, 0.18, 10, (0.26, 0.28, 0.32))
    mb.add_cylinder(0.22, -0.48, 0.0, 0.22, 0.12, 0.18, 10, (0.26, 0.28, 0.32))
    return mb.build()


def build_powerup_magnet() -> np.ndarray:
    mb = MeshBuilder()
    red = (0.95, 0.18, 0.22)
    tip = (0.90, 0.94, 0.98)
    mb.add_cylinder(-0.28, 0.06, 0.0, 0.11, 0.11, 0.54, 10, red)
    mb.add_cylinder(0.28, 0.06, 0.0, 0.11, 0.11, 0.54, 10, red)
    mb.add_cylinder(0.0, -0.24, 0.0, 0.11, 0.11, 0.62, 10, red, axis="x")
    mb.add_cylinder(-0.28, 0.39, 0.0, 0.115, 0.115, 0.16, 10, tip)
    mb.add_cylinder(0.28, 0.39, 0.0, 0.115, 0.115, 0.16, 10, tip)
    return mb.build()


def build_powerup_sneakers() -> np.ndarray:
    mb = MeshBuilder()
    green = (0.20, 0.92, 0.34)
    white = (0.98, 0.98, 0.98)
    mb.add_box(0.0, -0.18, 0.0, 0.42, 0.16, 0.84, white)
    mb.add_sphere(0.0, -0.06, 0.24, 0.20, 0.14, 0.22, 7, 10, green)
    mb.add_cylinder(0.0, 0.10, -0.14, 0.19, 0.18, 0.40, 10, green)
    mb.add_cylinder(0.0, -0.34, 0.0, 0.18, 0.18, 0.16, 12, (1.0, 0.86, 0.18))
    return mb.build()


def build_powerup_multiplier() -> np.ndarray:
    mb = MeshBuilder()
    gold = (1.0, 0.82, 0.14)
    mb.add_cylinder(0.0, 0.0, 0.0, 0.46, 0.46, 0.16, 16, gold, axis="z", cap_uv=UV_COIN_FACE)
    return mb.build()


def build_pickup_key() -> np.ndarray:
    mb = MeshBuilder()
    cyan_gold = (0.28, 0.95, 1.0)
    mb.add_cylinder(0.0, 0.28, 0.0, 0.28, 0.28, 0.14, 14, cyan_gold, axis="z")
    mb.add_cylinder(0.0, -0.16, 0.0, 0.07, 0.07, 0.64, 10, cyan_gold)
    mb.add_box(0.16, -0.36, 0.0, 0.24, 0.11, 0.12, cyan_gold)
    mb.add_box(0.14, -0.18, 0.0, 0.18, 0.09, 0.12, cyan_gold)
    return mb.build()


def build_tnt_barrel() -> np.ndarray:
    mb = MeshBuilder()
    mb.add_cylinder(0.0, 0.52, 0.0, 0.37, 0.37, 1.04, 14, (1.0, 1.0, 1.0), side_uv=UV_TNT_LABEL, ao_bot=0.52)
    return mb.build()


# ---------------------------------------------------------------------------
# SCULPTED ORGANIC CHARACTER, SNEAKER, BOOMBOX & HOVERBOARD PART MESHES
# ---------------------------------------------------------------------------
def build_character_parts() -> dict[str, np.ndarray]:
    parts: dict[str, np.ndarray] = {}

    # 1. Smooth unit sphere (heads, shoulders, knees, elbows, hands, hips!)
    sp = MeshBuilder()
    sp.add_sphere(0.0, 0.0, 0.0, 0.5, 0.5, 0.5, 10, 14, (1.0, 1.0, 1.0), ao_bot=0.82, ao_top=1.0)
    parts["unit_sphere"] = sp.build()

    # 2. Smooth tapered anatomical capsule limb (wider at top joint, tapered toward wrist/ankle + end caps!)
    limb = MeshBuilder()
    limb.add_cylinder(0.0, 0.0, 0.0, 0.38, 0.50, 1.0, 12, (1.0, 1.0, 1.0), ao_bot=0.84, ao_top=1.0)
    limb.add_sphere(0.0, 0.50, 0.0, 0.50, 0.22, 0.50, 6, 12, (1.0, 1.0, 1.0))
    limb.add_sphere(0.0, -0.50, 0.0, 0.38, 0.18, 0.38, 6, 12, (1.0, 1.0, 1.0))
    parts["capsule_limb"] = limb.build()

    # 3. Contoured athletic torso (smooth elliptical chest tapering cleanly to waist — no boxy sharp edges!)
    torso = MeshBuilder()
    segs = 14
    t_rings = [
        (-0.50, 0.44, 0.28, 0.82),
        (-0.15, 0.46, 0.30, 0.90),
        (0.25, 0.52, 0.33, 0.97),
        (0.46, 0.48, 0.30, 1.00),
    ]
    for r in range(len(t_rings) - 1):
        y0, rx0, rz0, ao0 = t_rings[r]
        y1, rx1, rz1, ao1 = t_rings[r + 1]
        for i in range(segs):
            a0 = (i / segs) * math.tau
            a1 = ((i + 1) / segs) * math.tau
            c0, s0 = math.cos(a0), math.sin(a0)
            c1, s1 = math.cos(a1), math.sin(a1)
            p00 = (c0 * rx0, y0, s0 * rz0)
            p10 = (c1 * rx0, y0, s1 * rz0)
            p11 = (c1 * rx1, y1, s1 * rz1)
            p01 = (c0 * rx1, y1, s0 * rz1)
            n0 = _norm3(c0 / rx0, 0.15, s0 / rz0)
            n1 = _norm3(c1 / rx0, 0.15, s1 / rz0)
            torso.add_smooth_quad(p00, p10, p11, p01, n0, n1, n1, n0, (1.0, 1.0, 1.0), ao0, ao0, ao1, ao1)
    torso.add_sphere(0.0, 0.46, 0.0, 0.46, 0.10, 0.29, 5, segs, (1.0, 1.0, 1.0))
    parts["torso"] = torso.build()

    # 4. Smooth unit cylinder & rounded box for caps, socks, trim, visors
    c = MeshBuilder()
    c.add_cylinder(0.0, 0.0, 0.0, 0.5, 0.5, 1.0, 14, (1.0, 1.0, 1.0), ao_bot=0.86, ao_top=1.0)
    parts["unit_cyl"] = c.build()

    b = MeshBuilder()
    b.add_box(0.0, 0.0, 0.0, 1.0, 1.0, 1.0, (1.0, 1.0, 1.0), ao_bot=0.84, ao_top=1.0)
    parts["unit_box"] = b.build()

    # 5. Sculpted 3D Running Sneaker (rounded toe cap, thick white midsole, tongue & heel collar!)
    shoe = MeshBuilder()
    shoe.add_cylinder(0.0, -0.26, -0.02, 0.46, 0.44, 0.24, 12, (0.96, 0.96, 0.96), ao_bot=0.72)  # White midsole
    shoe.add_sphere(0.0, -0.10, -0.18, 0.42, 0.26, 0.48, 8, 12, (1.0, 1.0, 1.0))                  # Colored vamp/toe
    shoe.add_cylinder(0.0, 0.06, 0.12, 0.38, 0.36, 0.34, 12, (1.0, 1.0, 1.0))                     # Heel collar
    shoe.add_box(0.0, 0.08, -0.08, 0.34, 0.08, 0.26, (0.98, 0.98, 0.98))                          # White laces
    parts["sneaker"] = shoe.build()

    # 6. Retro Boombox with chrome handle, antenna & speaker grille
    bb = MeshBuilder()
    bb.add_box(0.0, 0.0, 0.0, 0.56, 0.34, 0.26, (0.24, 0.54, 0.80), uv_front=UV_BOOMBOX, uv_side=UV_BOOMBOX)
    bb.add_box(0.0, 0.0, 0.0, 0.57, 0.14, 0.27, (0.88, 0.26, 0.16), uv_front=UV_BOOMBOX, uv_side=UV_SOLID)
    bb.add_box(0.0, 0.22, 0.0, 0.42, 0.035, 0.045, (0.86, 0.89, 0.93))
    bb.add_box(-0.19, 0.19, 0.0, 0.035, 0.08, 0.045, (0.86, 0.89, 0.93))
    bb.add_box(0.19, 0.19, 0.0, 0.035, 0.08, 0.045, (0.86, 0.89, 0.93))
    bb.add_cylinder(0.22, 0.32, -0.06, 0.012, 0.008, 0.34, 6, (0.90, 0.92, 0.95))
    parts["boombox"] = bb.build()

    # 7. Contoured Hoverboard with bevels, grip pad & glowing thrusters
    hb = MeshBuilder()
    hb.add_box(0.0, 0.0, 0.0, 0.72, 0.08, 1.65, (1.0, 1.0, 1.0))
    hb.add_box(0.0, 0.045, 0.0, 0.52, 0.015, 1.35, (0.16, 0.18, 0.22))  # Dark grip tape
    hb.add_cylinder(0.0, 0.0, -0.82, 0.36, 0.36, 0.08, 14, (1.0, 1.0, 1.0))
    hb.add_cylinder(0.0, 0.0, 0.82, 0.36, 0.36, 0.08, 14, (1.0, 1.0, 1.0))
    hb.add_cylinder(-0.38, -0.02, 0.24, 0.08, 0.08, 0.56, 10, (0.20, 0.98, 1.0), axis="z")
    hb.add_cylinder(0.38, -0.02, 0.24, 0.08, 0.08, 0.56, 10, (0.20, 0.98, 1.0), axis="z")
    parts["hoverboard"] = hb.build()

    return parts
