"""OpenGL 4.1 Core 3D Renderer: Micro-Bump PBR, Soft PCF Shadows, Organic Crew & Dynamic Lights."""

from __future__ import annotations

import math
import glm
import moderngl
import numpy as np

from cpp_core.bridge import (
    BIOME_NEON_TOKYO,
    BIOME_SUNSET_CANYON,
    BIOME_URBAN_METRO,
    EVT_JUMP,
    EVT_LAND_GROUND,
    EVT_LAND_ROOF,
    EVT_ROLL_SLAM,
    EVT_SUPER_JUMP,
    EngineTelemetry,
    MESH_ARCH_SALOON,
    MESH_BARRIER_HIGH,
    MESH_BARRIER_LOW,
    MESH_BLDG_TRADE,
    MESH_BLDG_WATCHTOWER,
    MESH_CARGO_CRATE,
    MESH_COIN,
    MESH_COUNT,
    MESH_PICKUP_KEY,
    MESH_POWER_JETPACK,
    MESH_POWER_MAGNET,
    MESH_POWER_MULTIPLIER,
    MESH_POWER_SNEAKERS,
    MESH_PROP_CACTUS,
    MESH_PROP_LIGHTBEAM,
    MESH_PROP_MESA_ROCK,
    MESH_PROP_SLEEPER,
    MESH_PROP_SPOTLIGHT,
    MESH_PROP_TNT_BARREL,
    MESH_SIGNAL_PILLAR,
    MESH_TRAIN_FREIGHT,
    MESH_TRAIN_MOVING,
    MESH_TRAIN_PASSENGER,
    MESH_TRAIN_RAMP,
)
from . import meshes, shaders
from .textures import build_world_atlas_rgba


MAT_METAL = 0.0
MAT_WOOD = 1.0
MAT_FABRIC = 5.0
MAT_STEEL = 6.0


BIOME_LIGHTING = {
    BIOME_SUNSET_CANYON: {
        "sun_dir": glm.normalize(glm.vec3(0.54, 0.66, 0.42)),
        "sun_color": (2.38, 1.68, 1.16),
        "sky_zenith": (0.54, 0.46, 0.68),
        "sky_mid": (0.93, 0.50, 0.42),
        "sky_horizon": (0.99, 0.68, 0.50),
        "ground_bounce": (0.64, 0.34, 0.26),
        "fog_color": (0.94, 0.55, 0.45),
        "fog_density": 0.0044,
    },
    BIOME_URBAN_METRO: {
        "sun_dir": glm.normalize(glm.vec3(-0.48, 0.72, 0.45)),
        "sun_color": (2.28, 1.98, 1.62),
        "sky_zenith": (0.15, 0.30, 0.65),
        "sky_mid": (0.42, 0.56, 0.82),
        "sky_horizon": (0.94, 0.66, 0.45),
        "ground_bounce": (0.32, 0.35, 0.42),
        "fog_color": (0.70, 0.60, 0.56),
        "fog_density": 0.0044,
    },
    BIOME_NEON_TOKYO: {
        "sun_dir": glm.normalize(glm.vec3(0.38, 0.74, 0.46)),
        "sun_color": (1.68, 1.44, 2.25),
        "sky_zenith": (0.05, 0.04, 0.17),
        "sky_mid": (0.25, 0.09, 0.44),
        "sky_horizon": (0.64, 0.18, 0.58),
        "ground_bounce": (0.16, 0.22, 0.42),
        "fog_color": (0.35, 0.13, 0.45),
        "fog_density": 0.0046,
    },
}

CREW_THEMES = [
    {
        "name": "FRESH",
        "subtitle": "Boombox Funk",
        "skin": (0.45, 0.25, 0.14),
        "top": (0.20, 0.72, 0.14),
        "trim": (0.09, 0.36, 0.10),
        "shorts": (0.86, 0.16, 0.13),
        "hair": (0.20, 0.10, 0.06),
        "shoe": (0.88, 0.15, 0.13),
        "has_boombox": True,
        "has_cap": False,
        "has_visor": False,
    },
    {
        "name": "JAKE",
        "subtitle": "Subway Classic",
        "skin": (0.88, 0.66, 0.52),
        "top": (0.16, 0.40, 0.76),
        "trim": (0.92, 0.93, 0.95),
        "shorts": (0.20, 0.24, 0.34),
        "hair": (0.28, 0.16, 0.09),
        "shoe": (0.18, 0.72, 0.28),
        "has_boombox": False,
        "has_cap": True,
        "has_visor": False,
    },
    {
        "name": "NOVA",
        "subtitle": "Cyber Sprinter",
        "skin": (0.82, 0.62, 0.52),
        "top": (0.20, 0.12, 0.35),
        "trim": (0.14, 0.90, 0.98),
        "shorts": (0.13, 0.13, 0.20),
        "hair": (0.92, 0.22, 0.64),
        "shoe": (0.14, 0.88, 0.98),
        "has_boombox": False,
        "has_cap": False,
        "has_visor": True,
    },
]

BOARD_THEMES = [
    {"name": "SUNSET CRUISER", "color": (0.96, 0.42, 0.12)},
    {"name": "BASS BLASTER", "color": (0.20, 0.88, 0.50)},
    {"name": "CYBER PULSE", "color": (0.94, 0.18, 0.70)},
]


def _set_u(prog: moderngl.Program, name: str, value) -> None:
    if name in prog:
        prog[name].value = value


def _write_u(prog: moderngl.Program, name: str, data: bytes) -> None:
    if name in prog:
        prog[name].write(data)


def _mat4_bytes(m: glm.mat4) -> bytes:
    return bytes(glm.transpose(m))


class WorldRenderer:
    """Hardware-accelerated 3D renderer with Soft Shadows, Micro-Bump PBR, Organic Crew & HDR Bloom."""

    CURVE_X = -0.00082
    CURVE_Y = -0.00050

    def __init__(self, ctx: moderngl.Context, width: int, height: int) -> None:
        self.ctx = ctx
        self.width = max(1, width)
        self.height = max(1, height)
        self.current_biome = BIOME_SUNSET_CANYON
        self.crew_index = 0
        self.board_index = 0

        # Squash & stretch spring state for juicy character feel!
        self._squash_y = 1.0
        self._squash_vel = 0.0
        self._last_world_time = 0.0

        # Compile GLSL 410 Core shader programs
        self.prog_shadow_inst = ctx.program(vertex_shader=shaders.SHADOW_INSTANCED_VERT, fragment_shader=shaders.SHADOW_FRAG)
        self.prog_shadow_single = ctx.program(vertex_shader=shaders.SHADOW_SINGLE_VERT, fragment_shader=shaders.SHADOW_FRAG)
        self.prog_pbr_inst = ctx.program(vertex_shader=shaders.PBR_INSTANCED_VERT, fragment_shader=shaders.PBR_FRAG)
        self.prog_pbr_single = ctx.program(vertex_shader=shaders.PBR_SINGLE_VERT, fragment_shader=shaders.PBR_FRAG)
        self.prog_ground = ctx.program(vertex_shader=shaders.GROUND_VERT, fragment_shader=shaders.GROUND_FRAG)
        self.prog_blob = ctx.program(vertex_shader=shaders.BLOB_SHADOW_VERT, fragment_shader=shaders.BLOB_SHADOW_FRAG)
        self.prog_sky = ctx.program(vertex_shader=shaders.SKY_VERT, fragment_shader=shaders.SKY_FRAG)
        self.prog_beam = ctx.program(vertex_shader=shaders.BEAM_VERT, fragment_shader=shaders.BEAM_FRAG)
        self.prog_particle = ctx.program(vertex_shader=shaders.PARTICLE_VERT, fragment_shader=shaders.PARTICLE_FRAG)
        self.prog_bloom = ctx.program(vertex_shader=shaders.POST_VERT, fragment_shader=shaders.BLOOM_FRAG)
        self.prog_composite = ctx.program(vertex_shader=shaders.POST_VERT, fragment_shader=shaders.COMPOSITE_FRAG)

        self.vao_sky = ctx.vertex_array(self.prog_sky, [])
        self.vao_bloom = ctx.vertex_array(self.prog_bloom, [])
        self.vao_composite = ctx.vertex_array(self.prog_composite, [])

        # Signage & Material Texture Atlas
        atlas_rgba = build_world_atlas_rgba(1024)
        self.tex_atlas = ctx.texture((1024, 1024), 4, atlas_rgba.tobytes())
        self.tex_atlas.build_mipmaps()
        self.tex_atlas.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        self.tex_atlas.anisotropy = 8.0

        # Shadow Map FBO (2048 x 2048)
        self.shadow_size = 2048
        self.tex_shadow = ctx.depth_texture((self.shadow_size, self.shadow_size))
        self.tex_shadow.repeat_x = False
        self.tex_shadow.repeat_y = False
        self.tex_shadow.filter = (moderngl.NEAREST, moderngl.NEAREST)
        self.fbo_shadow = ctx.framebuffer(depth_attachment=self.tex_shadow)

        self._build_framebuffers(self.width, self.height)
        self.vbo_inst_slice = ctx.buffer(reserve=4096 * 64, dynamic=True)
        self._build_ground_mesh()

        # Billboard quad shared by particles & contact shadow disc
        quad_corners = np.array([-1, -1, 1, -1, 1, 1, -1, -1, 1, 1, -1, 1], dtype=np.float32)
        self.vbo_part_quad = ctx.buffer(quad_corners.tobytes())
        self.vao_blob = ctx.vertex_array(self.prog_blob, [(self.vbo_part_quad, "2f", "in_quad")])

        self.vbo_particles = ctx.buffer(reserve=3072 * 48, dynamic=True)
        self.vao_particles = ctx.vertex_array(
            self.prog_particle,
            [
                (self.vbo_part_quad, "2f", "in_quad"),
                (self.vbo_particles, "4f 4f 4f /i", "p_pos_size", "p_col_alpha", "p_vel_kind"),
            ],
        )

        self.mesh_vbos: dict[int, moderngl.Buffer] = {}
        self.vao_inst_pbr: dict[int, moderngl.VertexArray] = {}
        self.vao_inst_shadow: dict[int, moderngl.VertexArray] = {}
        self.vao_beam: moderngl.VertexArray | None = None
        self._build_all_world_meshes(self.current_biome)

        self.char_vbos: dict[str, moderngl.Buffer] = {}
        self.char_vao_pbr: dict[str, moderngl.VertexArray] = {}
        self.char_vao_shadow: dict[str, moderngl.VertexArray] = {}
        self._build_character_vaos()

    def _build_framebuffers(self, w: int, h: int) -> None:
        w, h = max(16, w), max(16, h)
        for attr in ("fbo_msaa", "fbo_hdr", "fbo_bloom_a", "fbo_bloom_b", "tex_hdr", "tex_bloom_a", "tex_bloom_b", "rb_msaa_col", "rb_msaa_dep"):
            obj = getattr(self, attr, None)
            if obj is not None:
                obj.release()

        samples = min(4, self.ctx.max_samples)
        if samples >= 2:
            self.rb_msaa_col = self.ctx.renderbuffer((w, h), components=4, samples=samples, dtype="f2")
            self.rb_msaa_dep = self.ctx.depth_renderbuffer((w, h), samples=samples)
            self.fbo_msaa = self.ctx.framebuffer(color_attachments=[self.rb_msaa_col], depth_attachment=self.rb_msaa_dep)
        else:
            self.rb_msaa_col = None
            self.rb_msaa_dep = None
            self.fbo_msaa = None

        self.tex_hdr = self.ctx.texture((w, h), 4, dtype="f2")
        self.tex_hdr.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.tex_hdr.repeat_x = False
        self.tex_hdr.repeat_y = False
        dep_hdr = self.ctx.depth_renderbuffer((w, h)) if self.fbo_msaa is None else None
        self.fbo_hdr = self.ctx.framebuffer(color_attachments=[self.tex_hdr], depth_attachment=dep_hdr)

        bw, bh = max(8, w // 2), max(8, h // 2)
        self.tex_bloom_a = self.ctx.texture((bw, bh), 4, dtype="f2")
        self.tex_bloom_a.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.tex_bloom_a.repeat_x = False
        self.tex_bloom_a.repeat_y = False
        self.fbo_bloom_a = self.ctx.framebuffer(color_attachments=[self.tex_bloom_a])

        self.tex_bloom_b = self.ctx.texture((bw, bh), 4, dtype="f2")
        self.tex_bloom_b.filter = (moderngl.LINEAR, moderngl.LINEAR)
        self.tex_bloom_b.repeat_x = False
        self.tex_bloom_b.repeat_y = False
        self.fbo_bloom_b = self.ctx.framebuffer(color_attachments=[self.tex_bloom_b])

    def resize(self, width: int, height: int) -> None:
        if width == self.width and height == self.height:
            return
        self.width = max(16, width)
        self.height = max(16, height)
        self._build_framebuffers(self.width, self.height)

    def _build_ground_mesh(self) -> None:
        xs = np.linspace(-44.0, 44.0, 38, dtype=np.float32)
        zs = np.linspace(26.0, -235.0, 96, dtype=np.float32)
        tris = []
        for iz in range(len(zs) - 1):
            z0, z1 = zs[iz], zs[iz + 1]
            for ix in range(len(xs) - 1):
                x0, x1 = xs[ix], xs[ix + 1]
                tris.extend([
                    (x0, 0.0, z0), (x1, 0.0, z0), (x1, 0.0, z1),
                    (x0, 0.0, z0), (x1, 0.0, z1), (x0, 0.0, z1),
                ])
        arr = np.array(tris, dtype=np.float32)
        self.vbo_ground = self.ctx.buffer(arr.tobytes())
        self.vao_ground = self.ctx.vertex_array(self.prog_ground, [(self.vbo_ground, "3f", "in_pos")])

    def _register_instanced_mesh(self, mesh_id: int, vert_array: np.ndarray) -> None:
        if mesh_id in self.vao_inst_pbr:
            self.vao_inst_pbr[mesh_id].release()
            self.vao_inst_shadow[mesh_id].release()
            self.mesh_vbos[mesh_id].release()

        vbo = self.ctx.buffer(vert_array.tobytes())
        self.mesh_vbos[mesh_id] = vbo

        if mesh_id == MESH_PROP_LIGHTBEAM:
            self.vao_beam = self.ctx.vertex_array(
                self.prog_beam,
                [
                    (vbo, "3f 12x 3f 3f", "in_pos", "in_color", "in_uv_ao"),
                    (self.vbo_inst_slice, "4f 4f 4f 16x /i", "i_pos_yaw", "i_scale_pitch", "i_col_roll"),
                ],
            )
        self.vao_inst_pbr[mesh_id] = self.ctx.vertex_array(
            self.prog_pbr_inst,
            [
                (vbo, "3f 3f 3f 3f", "in_pos", "in_norm", "in_color", "in_uv_ao"),
                (self.vbo_inst_slice, "4f 4f 4f 4f /i", "i_pos_yaw", "i_scale_pitch", "i_col_roll", "i_mat"),
            ],
        )
        self.vao_inst_shadow[mesh_id] = self.ctx.vertex_array(
            self.prog_shadow_inst,
            [
                (vbo, "3f 36x", "in_pos"),
                (self.vbo_inst_slice, "4f 4f 4f 16x /i", "i_pos_yaw", "i_scale_pitch", "i_col_roll"),
            ],
        )

    def _build_all_world_meshes(self, biome: int) -> None:
        self._register_instanced_mesh(MESH_TRAIN_PASSENGER, meshes.build_passenger_train(False))
        self._register_instanced_mesh(MESH_TRAIN_MOVING, meshes.build_passenger_train(True))
        self._register_instanced_mesh(MESH_TRAIN_FREIGHT, meshes.build_freight_boxcar())
        self._register_instanced_mesh(MESH_CARGO_CRATE, meshes.build_cargo_crate())
        self._register_instanced_mesh(MESH_TRAIN_RAMP, meshes.build_boarding_ramp())
        self._register_instanced_mesh(MESH_BARRIER_LOW, meshes.build_barrier_low())
        self._register_instanced_mesh(MESH_BARRIER_HIGH, meshes.build_barrier_high())
        self._register_instanced_mesh(MESH_SIGNAL_PILLAR, meshes.build_signal_pillar())
        self._register_instanced_mesh(MESH_ARCH_SALOON, meshes.build_arch_landmark(biome))
        self._register_instanced_mesh(MESH_BLDG_TRADE, meshes.build_trade_storefront(biome))
        self._register_instanced_mesh(MESH_BLDG_WATCHTOWER, meshes.build_watchtower(biome))
        self._register_instanced_mesh(MESH_PROP_CACTUS, meshes.build_cactus_or_tree(biome))
        self._register_instanced_mesh(MESH_PROP_MESA_ROCK, meshes.build_mesa_or_skyline(biome))
        self._register_instanced_mesh(MESH_PROP_SPOTLIGHT, meshes.build_spotlight_post())
        self._register_instanced_mesh(MESH_PROP_LIGHTBEAM, meshes.build_lightbeam_cone())
        self._register_instanced_mesh(MESH_PROP_SLEEPER, meshes.build_sleeper_row())
        self._register_instanced_mesh(MESH_COIN, meshes.build_coin_mesh())
        self._register_instanced_mesh(MESH_POWER_JETPACK, meshes.build_powerup_jetpack())
        self._register_instanced_mesh(MESH_POWER_MAGNET, meshes.build_powerup_magnet())
        self._register_instanced_mesh(MESH_POWER_SNEAKERS, meshes.build_powerup_sneakers())
        self._register_instanced_mesh(MESH_POWER_MULTIPLIER, meshes.build_powerup_multiplier())
        self._register_instanced_mesh(MESH_PICKUP_KEY, meshes.build_pickup_key())
        self._register_instanced_mesh(MESH_PROP_TNT_BARREL, meshes.build_tnt_barrel())

    def set_biome(self, biome: int) -> None:
        if biome == self.current_biome:
            return
        self.current_biome = biome
        self._register_instanced_mesh(MESH_ARCH_SALOON, meshes.build_arch_landmark(biome))
        self._register_instanced_mesh(MESH_BLDG_TRADE, meshes.build_trade_storefront(biome))
        self._register_instanced_mesh(MESH_BLDG_WATCHTOWER, meshes.build_watchtower(biome))
        self._register_instanced_mesh(MESH_PROP_CACTUS, meshes.build_cactus_or_tree(biome))
        self._register_instanced_mesh(MESH_PROP_MESA_ROCK, meshes.build_mesa_or_skyline(biome))

    def _build_character_vaos(self) -> None:
        parts = meshes.build_character_parts()
        for name, arr in parts.items():
            vbo = self.ctx.buffer(arr.tobytes())
            self.char_vbos[name] = vbo
            self.char_vao_pbr[name] = self.ctx.vertex_array(
                self.prog_pbr_single,
                [(vbo, "3f 3f 3f 3f", "in_pos", "in_norm", "in_color", "in_uv_ao")],
            )
            self.char_vao_shadow[name] = self.ctx.vertex_array(
                self.prog_shadow_single,
                [(vbo, "3f 36x", "in_pos")],
            )

    def _update_squash_stretch(self, tel: EngineTelemetry) -> tuple[float, float]:
        dt = max(0.001, min(0.05, tel.world_time - self._last_world_time))
        self._last_world_time = tel.world_time

        ev = int(tel.events)
        if ev & (EVT_JUMP | EVT_SUPER_JUMP):
            self._squash_y = 1.18
            self._squash_vel = 1.2
        elif ev & (EVT_LAND_ROOF | EVT_LAND_GROUND):
            self._squash_y = 0.83
            self._squash_vel = -2.4
        elif ev & EVT_ROLL_SLAM:
            self._squash_y = 0.78

        # Spring back to 1.0
        force = 240.0 * (1.0 - self._squash_y) - 18.0 * self._squash_vel
        self._squash_vel += force * dt
        self._squash_y = max(0.74, min(1.25, self._squash_y + self._squash_vel * dt))
        stretch_xz = 1.0 / math.sqrt(max(0.5, self._squash_y))
        return self._squash_y, stretch_xz

    def _collect_character_draws(
        self, tel: EngineTelemetry
    ) -> list[tuple[str, glm.mat4, tuple[float, float, float], tuple[float, float, float, float]]]:
        """Builds smooth anatomical capsule & sphere transforms for Runner + Gear + Inspector & Dog."""
        draws: list[tuple[str, glm.mat4, tuple[float, float, float], tuple[float, float, float, float]]] = []
        crew = CREW_THEMES[self.crew_index % len(CREW_THEMES)]
        board_col = BOARD_THEMES[self.board_index % len(BOARD_THEMES)]["color"]

        phase = tel.run_phase
        is_menu = (tel.state == 0)
        in_jetpack = (tel.jetpack_time > 0.0)
        on_board = (tel.hoverboard_active != 0)
        rolling = (tel.is_rolling != 0)

        sq_y, sq_xz = self._update_squash_stretch(tel)

        bob_y = 0.0
        if is_menu:
            bob_y = abs(math.sin(phase * 0.8)) * 0.04
        elif tel.is_grounded and not rolling and not on_board:
            bob_y = abs(math.sin(phase)) * 0.095
        elif on_board:
            bob_y = 0.20 + math.sin(tel.world_time * 7.0) * 0.035

        root = glm.translate(glm.mat4(1.0), glm.vec3(tel.player_x, tel.player_y + bob_y, tel.player_z))
        root = glm.rotate(root, tel.player_tilt_z, glm.vec3(0.0, 0.0, 1.0))

        if is_menu:
            root = glm.rotate(root, 0.36 + math.sin(phase * 0.5) * 0.08, glm.vec3(0.0, 1.0, 0.0))
        else:
            root = glm.rotate(root, tel.player_yaw_y, glm.vec3(0.0, 1.0, 0.0))

        if rolling:
            flip_ang = -tel.roll_progress * math.tau
            root = glm.translate(root, glm.vec3(0.0, 0.58, 0.0))
            root = glm.rotate(root, flip_ang, glm.vec3(1.0, 0.0, 0.0))
            root = glm.translate(root, glm.vec3(0.0, -0.58, 0.0))
        elif in_jetpack:
            root = glm.translate(root, glm.vec3(0.0, 0.85, 0.0))
            root = glm.rotate(root, -1.22, glm.vec3(1.0, 0.0, 0.0))
            root = glm.translate(root, glm.vec3(0.0, -0.85, 0.0))
        else:
            root = glm.rotate(root, -tel.player_pitch_x, glm.vec3(1.0, 0.0, 0.0))
            root = glm.scale(root, glm.vec3(sq_xz, sq_y, sq_xz))

        cloth_mat = (0.02, 0.84, 0.0, MAT_FABRIC)
        skin_mat = (0.02, 0.76, 0.0, MAT_FABRIC)
        hair_mat = (0.03, 0.88, 0.0, MAT_FABRIC)
        shoe_mat = (0.08, 0.58, 0.0, MAT_FABRIC)

        def part(mesh_name: str, parent: glm.mat4, pos: tuple[float, float, float], rot_xyz: tuple[float, float, float], scale: tuple[float, float, float], col: tuple[float, float, float], mat=cloth_mat):
            m = glm.translate(parent, glm.vec3(*pos))
            if rot_xyz[0] != 0.0:
                m = glm.rotate(m, rot_xyz[0], glm.vec3(1.0, 0.0, 0.0))
            if rot_xyz[1] != 0.0:
                m = glm.rotate(m, rot_xyz[1], glm.vec3(0.0, 1.0, 0.0))
            if rot_xyz[2] != 0.0:
                m = glm.rotate(m, rot_xyz[2], glm.vec3(0.0, 0.0, 1.0))
            m = glm.scale(m, glm.vec3(*scale))
            draws.append((mesh_name, m, col, mat))

        # Hoverboard beneath feet when active!
        if on_board and not in_jetpack:
            hb_m = glm.translate(glm.mat4(1.0), glm.vec3(tel.player_x, tel.player_y + 0.14 + math.sin(tel.world_time * 7.0) * 0.03, tel.player_z))
            hb_m = glm.rotate(hb_m, tel.player_tilt_z * 1.15, glm.vec3(0.0, 0.0, 1.0))
            hb_m = glm.rotate(hb_m, 0.12, glm.vec3(0.0, 1.0, 0.0))
            draws.append(("hoverboard", hb_m, board_col, (0.55, 0.26, 0.40, MAT_METAL)))

        # Asymmetric expressive limb angles (parkour vault when airborne!)
        airborne_vault = (not is_menu and not tel.is_grounded and not in_jetpack and not on_board and not rolling)
        if is_menu:
            l_leg_ang, r_leg_ang = 0.08 * math.sin(phase * 0.8), -0.08 * math.sin(phase * 0.8)
            arm_swing = 0.16 * math.sin(phase * 0.8)
        elif in_jetpack:
            l_leg_ang = 0.10 * math.sin(tel.world_time * 8.0)
            r_leg_ang = -l_leg_ang
            arm_swing = 0.0
        elif on_board:
            l_leg_ang, r_leg_ang = 0.26, -0.22
            arm_swing = 0.45
        elif rolling:
            l_leg_ang = r_leg_ang = 0.92
            arm_swing = 0.80
        elif airborne_vault:
            # Dynamic asymmetric parkour vault pose: lead knee tucked high, trail leg extended!
            l_leg_ang = 0.88
            r_leg_ang = -0.48
            arm_swing = -0.68
        else:
            s = math.sin(phase)
            l_leg_ang, r_leg_ang = s * 0.86, -s * 0.86
            arm_swing = s * 0.82

        # Contoured Torso, Pelvis & Jersey Trim
        torso_twist = 0.0 if (on_board or in_jetpack) else math.sin(phase) * 0.14
        torso_m = glm.translate(root, glm.vec3(0.0, 1.08, 0.0))
        torso_m = glm.rotate(torso_m, torso_twist, glm.vec3(0.0, 1.0, 0.0))

        part("torso", torso_m, (0.0, 0.10, 0.0), (0.0, 0.0, 0.0), (0.48, 0.56, 0.46), crew["top"], cloth_mat)
        part("unit_cyl", torso_m, (0.0, -0.15, 0.0), (0.0, 0.0, 0.0), (0.44, 0.08, 0.30), crew["trim"], cloth_mat)
        # Neck + Headphones ring around collar!
        part("unit_cyl", torso_m, (0.0, 0.38, 0.0), (0.0, 0.0, 0.0), (0.16, 0.14, 0.16), crew["skin"], skin_mat)
        part("unit_cyl", torso_m, (0.0, 0.35, 0.01), (0.14, 0.0, 0.0), (0.28, 0.06, 0.28), (0.18, 0.20, 0.24), (0.4, 0.35, 0.0, MAT_METAL))

        # Sculpted Rounded Shorts / Pelvis
        part("unit_sphere", root, (0.0, 0.79, 0.0), (0.0, 0.0, 0.0), (0.44, 0.26, 0.30), crew["shorts"], cloth_mat)

        # Organic Rounded Head + Ears + Haircut/Cap/Visor
        head_nod = math.sin(phase * 1.6) * 0.06 if is_menu else (tel.player_tilt_z * -0.35)
        head_m = glm.translate(torso_m, glm.vec3(0.0, 0.54, 0.0))
        head_m = glm.rotate(head_m, head_nod, glm.vec3(0.0, 1.0, 0.0))
        part("unit_sphere", head_m, (0.0, 0.02, 0.0), (0.0, 0.0, 0.0), (0.42, 0.44, 0.43), crew["skin"], skin_mat)
        part("unit_sphere", head_m, (-0.21, 0.01, 0.0), (0.0, 0.0, 0.0), (0.08, 0.11, 0.07), crew["skin"], skin_mat)
        part("unit_sphere", head_m, (0.21, 0.01, 0.0), (0.0, 0.0, 0.0), (0.08, 0.11, 0.07), crew["skin"], skin_mat)

        if crew["has_boombox"]:
            # Fresh's sculpted tapered flat-top hi-fade with rounded crown & clean shaved lines!
            part("unit_cyl", head_m, (0.0, 0.31, -0.01), (0.0, 0.0, 0.0), (0.47, 0.44, 0.47), crew["hair"], hair_mat)
            part("unit_sphere", head_m, (0.0, 0.51, -0.01), (0.0, 0.0, 0.0), (0.46, 0.09, 0.46), crew["hair"], hair_mat)
            part("unit_cyl", head_m, (0.0, 0.10, 0.0), (0.0, 0.0, 0.0), (0.43, 0.035, 0.43), (0.86, 0.68, 0.48), skin_mat)
        elif crew["has_cap"]:
            part("unit_sphere", head_m, (0.0, 0.12, 0.0), (0.0, 0.0, 0.0), (0.45, 0.28, 0.45), (0.86, 0.15, 0.13), cloth_mat)
            part("unit_box", head_m, (0.0, 0.11, 0.22), (0.12, 0.0, 0.0), (0.36, 0.05, 0.26), (0.95, 0.95, 0.95), cloth_mat)
        elif crew["has_visor"]:
            part("unit_sphere", head_m, (0.0, 0.18, 0.02), (-0.22, 0.0, 0.0), (0.45, 0.34, 0.48), crew["hair"], hair_mat)
            part("unit_box", head_m, (0.0, 0.05, -0.18), (0.0, 0.0, 0.0), (0.42, 0.13, 0.16), (0.15, 0.95, 1.0), (0.6, 0.2, 0.85, MAT_METAL))

        # Left Shoulder, Upper Arm, Forearm, Hand & Boombox
        l_sh = glm.translate(torso_m, glm.vec3(-0.26, 0.28, 0.0))
        part("unit_sphere", l_sh, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (0.14, 0.14, 0.14), crew["skin"], skin_mat)
        if crew["has_boombox"] and not in_jetpack and not rolling:
            part("capsule_limb", l_sh, (-0.11, -0.02, -0.04), (0.35, 0.0, 1.15), (0.12, 0.28, 0.12), crew["skin"], skin_mat)
            part("unit_sphere", l_sh, (-0.21, 0.06, -0.08), (0.0, 0.0, 0.0), (0.11, 0.11, 0.11), crew["skin"], skin_mat)
            part("boombox", torso_m, (-0.42, 0.44, -0.05), (0.04, 1.48, -0.06), (0.86, 0.86, 0.86), (1.0, 1.0, 1.0), (0.38, 0.36, 0.12, MAT_METAL))
        else:
            la_ang = 2.65 if in_jetpack else (-arm_swing if not on_board else 0.15)
            l_arm = glm.rotate(l_sh, la_ang, glm.vec3(1.0, 0.0, 0.0))
            l_arm = glm.rotate(l_arm, 0.14 if not on_board else 0.58, glm.vec3(0.0, 0.0, 1.0))
            part("capsule_limb", l_arm, (0.0, -0.14, 0.0), (0.0, 0.0, 0.0), (0.12, 0.26, 0.12), crew["skin"], skin_mat)
            l_elb = glm.translate(l_arm, glm.vec3(0.0, -0.26, 0.0))
            l_elb = glm.rotate(l_elb, 0.55 if not in_jetpack else 0.1, glm.vec3(1.0, 0.0, 0.0))
            part("capsule_limb", l_elb, (0.0, -0.12, 0.0), (0.0, 0.0, 0.0), (0.105, 0.24, 0.105), crew["skin"], skin_mat)
            part("unit_sphere", l_elb, (0.0, -0.25, 0.0), (0.0, 0.0, 0.0), (0.11, 0.11, 0.11), crew["skin"], skin_mat)

        # Right Shoulder, Upper Arm, Bent Elbow, Forearm & Fist
        r_sh = glm.translate(torso_m, glm.vec3(0.26, 0.28, 0.0))
        part("unit_sphere", r_sh, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (0.14, 0.14, 0.14), crew["skin"], skin_mat)
        ra_ang = 2.65 if in_jetpack else (arm_swing if not on_board else -0.15)
        r_arm = glm.rotate(r_sh, ra_ang, glm.vec3(1.0, 0.0, 0.0))
        r_arm = glm.rotate(r_arm, -0.14 if not on_board else -0.58, glm.vec3(0.0, 0.0, 1.0))
        part("capsule_limb", r_arm, (0.0, -0.14, 0.0), (0.0, 0.0, 0.0), (0.12, 0.26, 0.12), crew["skin"], skin_mat)
        r_elb = glm.translate(r_arm, glm.vec3(0.0, -0.26, 0.0))
        r_elb = glm.rotate(r_elb, 0.62 if not in_jetpack else 0.1, glm.vec3(1.0, 0.0, 0.0))
        part("capsule_limb", r_elb, (0.0, -0.12, 0.0), (0.0, 0.0, 0.0), (0.105, 0.24, 0.105), crew["skin"], skin_mat)
        part("unit_sphere", r_elb, (0.0, -0.25, 0.0), (0.0, 0.0, 0.0), (0.11, 0.11, 0.11), crew["skin"], skin_mat)

        if in_jetpack:
            part("unit_cyl", torso_m, (-0.15, 0.12, 0.21), (0.0, 0.0, 0.0), (0.17, 0.54, 0.17), (0.96, 0.26, 0.15), (0.55, 0.28, 0.45, MAT_METAL))
            part("unit_cyl", torso_m, (0.15, 0.12, 0.21), (0.0, 0.0, 0.0), (0.17, 0.54, 0.17), (0.16, 0.84, 1.0), (0.55, 0.28, 0.45, MAT_METAL))

        # Left & Right Anatomical Legs + Spherical Knees + Striped Socks + Sculpted Sneakers!
        super_shoes = (tel.sneakers_time > 0.0)
        for side, l_ang in ((-1, l_leg_ang), (1, r_leg_ang)):
            hip = glm.translate(root, glm.vec3(side * 0.13, 0.72, 0.0))
            hip = glm.rotate(hip, l_ang, glm.vec3(1.0, 0.0, 0.0))

            # Short leg cuff + Thigh capsule + Knee cap
            part("unit_cyl", hip, (0.0, -0.07, 0.0), (0.0, 0.0, 0.0), (0.18, 0.15, 0.18), crew["shorts"], cloth_mat)
            part("capsule_limb", hip, (0.0, -0.20, 0.0), (0.0, 0.0, 0.0), (0.145, 0.28, 0.145), crew["skin"], skin_mat)

            knee = glm.translate(hip, glm.vec3(0.0, -0.35, 0.0))
            if airborne_vault:
                knee_bend = 1.18 if side < 0 else 0.28
            elif on_board or in_jetpack:
                knee_bend = 0.20
            else:
                knee_bend = max(0.08, -l_ang * 1.05)
            part("unit_sphere", knee, (0.0, 0.0, 0.0), (0.0, 0.0, 0.0), (0.125, 0.125, 0.125), crew["skin"], skin_mat)
            knee = glm.rotate(knee, -knee_bend, glm.vec3(1.0, 0.0, 0.0))

            # Athletic tube sock + red stripes
            part("capsule_limb", knee, (0.0, -0.15, 0.0), (0.0, 0.0, 0.0), (0.125, 0.26, 0.125), (0.95, 0.95, 0.93), cloth_mat)
            part("unit_cyl", knee, (0.0, -0.07, 0.0), (0.0, 0.0, 0.0), (0.132, 0.035, 0.132), (0.88, 0.18, 0.15), cloth_mat)

            # Sculpted 3D Sneaker / Super Sneaker!
            if super_shoes:
                part("sneaker", knee, (0.0, -0.28, -0.04), (0.0, 0.0, 0.0), (0.34, 0.34, 0.56), (0.20, 0.96, 0.34), (0.25, 0.35, 0.45, MAT_FABRIC))
            else:
                part("sneaker", knee, (0.0, -0.29, -0.03), (0.0, 0.0, 0.0), (0.24, 0.24, 0.42), crew["shoe"], shoe_mat)

        # -------------------------------------------------------------------
        # CHASER: Inspector & Guard Dog sprinting behind player!
        # -------------------------------------------------------------------
        if tel.chaser_active > 0.04 and not is_menu and not in_jetpack:
            cp = phase * 1.18 + 0.9
            cbob = abs(math.sin(cp)) * 0.095
            c_root = glm.translate(glm.mat4(1.0), glm.vec3(tel.chaser_x, tel.chaser_y + cbob, tel.chaser_z))
            c_root = glm.rotate(c_root, -0.14, glm.vec3(1.0, 0.0, 0.0))

            navy = (0.13, 0.20, 0.40)
            gold = (0.98, 0.82, 0.22)
            skin_i = (0.88, 0.64, 0.52)

            part("torso", c_root, (0.0, 1.08, 0.0), (0.0, 0.0, 0.0), (0.60, 0.62, 0.52), navy, cloth_mat)
            part("unit_sphere", c_root, (0.0, 0.78, 0.0), (0.0, 0.0, 0.0), (0.56, 0.24, 0.38), (0.11, 0.12, 0.15), cloth_mat)
            part("unit_sphere", c_root, (0.0, 1.56, 0.0), (0.0, 0.0, 0.0), (0.42, 0.42, 0.42), skin_i, skin_mat)
            part("unit_cyl", c_root, (0.0, 1.78, 0.0), (0.0, 0.0, 0.0), (0.48, 0.14, 0.48), navy, cloth_mat)
            part("unit_box", c_root, (0.16, 1.24, -0.19), (0.0, 0.0, 0.0), (0.10, 0.12, 0.04), gold, (0.85, 0.2, 0.3, MAT_STEEL))

            isw = math.sin(cp) * 0.78
            part("capsule_limb", c_root, (-0.16, 0.42, 0.0), (isw, 0.0, 0.0), (0.18, 0.54, 0.18), navy, cloth_mat)
            part("capsule_limb", c_root, (0.16, 0.42, 0.0), (-isw, 0.0, 0.0), (0.18, 0.54, 0.18), navy, cloth_mat)
            part("capsule_limb", c_root, (-0.34, 1.16, 0.0), (-isw, 0.0, 0.18), (0.15, 0.42, 0.15), navy, cloth_mat)

            baton_arm = glm.translate(c_root, glm.vec3(0.34, 1.30, 0.0))
            baton_arm = glm.rotate(baton_arm, 2.25 + math.sin(cp * 1.5) * 0.35, glm.vec3(1.0, 0.0, 0.0))
            part("capsule_limb", baton_arm, (0.0, -0.20, 0.0), (0.0, 0.0, 0.0), (0.15, 0.40, 0.15), navy, cloth_mat)
            part("unit_cyl", baton_arm, (0.0, -0.50, -0.05), (0.4, 0.0, 0.0), (0.07, 0.44, 0.07), (0.15, 0.15, 0.18), cloth_mat)

            # Sculpted Guard Dog
            dbob = abs(math.cos(cp * 1.25)) * 0.13
            d_root = glm.translate(glm.mat4(1.0), glm.vec3(tel.chaser_x + 0.74, tel.chaser_y + 0.28 + dbob, tel.chaser_z - 0.35))
            fur = (0.52, 0.31, 0.16)
            part("unit_sphere", d_root, (0.0, 0.15, 0.0), (0.0, 0.0, 0.0), (0.30, 0.28, 0.58), fur, cloth_mat)
            part("unit_sphere", d_root, (0.0, 0.33, -0.26), (0.0, 0.0, 0.0), (0.26, 0.26, 0.28), fur, cloth_mat)
            part("unit_cyl", d_root, (0.0, 0.24, -0.20), (0.4, 0.0, 0.0), (0.28, 0.06, 0.28), (0.88, 0.15, 0.13), cloth_mat)
            d_leg = math.sin(cp * 1.25) * 0.75
            for lx in (-0.10, 0.10):
                part("capsule_limb", d_root, (lx, -0.08, -0.18), (d_leg, 0.0, 0.0), (0.08, 0.26, 0.08), fur, cloth_mat)
                part("capsule_limb", d_root, (lx, -0.08, 0.18), (-d_leg, 0.0, 0.0), (0.08, 0.26, 0.08), fur, cloth_mat)

        return draws

    def _compute_player_aura(self, tel: EngineTelemetry) -> tuple[tuple[float, float, float, float], tuple[float, float, float]]:
        if tel.jetpack_time > 0.0:
            return (tel.player_x, tel.player_y + 0.5, tel.player_z + 0.4, 7.5), (1.4, 0.65, 0.25)
        if tel.hoverboard_active:
            bcol = BOARD_THEMES[self.board_index % len(BOARD_THEMES)]["color"]
            return (tel.player_x, tel.player_y + 0.25, tel.player_z, 5.2), (0.25 + bcol[0] * 0.5, 0.85, 1.0)
        if tel.sneakers_time > 0.0:
            return (tel.player_x, tel.player_y + 0.25, tel.player_z, 4.2), (0.25, 1.1, 0.40)
        if tel.magnet_time > 0.0:
            return (tel.player_x, tel.player_y + 1.0, tel.player_z, 4.2), (1.1, 0.25, 0.50)
        return (0.0, 0.0, 0.0, 0.0), (0.0, 0.0, 0.0)

    def render(
        self,
        tel: EngineTelemetry,
        instances_np: np.ndarray,
        particles_np: np.ndarray,
        output_fbo: moderngl.Framebuffer | None = None,
    ) -> None:
        if tel.biome != self.current_biome:
            self.set_biome(tel.biome)

        light_cfg = BIOME_LIGHTING.get(self.current_biome, BIOME_LIGHTING[BIOME_SUNSET_CANYON])
        sun_dir: glm.vec3 = light_cfg["sun_dir"]

        aspect = self.width / max(1.0, float(self.height))
        cam_pos = glm.vec3(tel.cam_x, tel.cam_y, tel.cam_z)
        look_at = glm.vec3(tel.look_x, tel.look_y, tel.look_z)

        proj = glm.perspective(glm.radians(tel.cam_fov), aspect, 0.35, 260.0)
        view = glm.lookAt(cam_pos, look_at, glm.vec3(0.0, 1.0, 0.0))
        vp = proj * view
        inv_vp = glm.inverse(vp)

        cam_forward = glm.normalize(look_at - cam_pos)
        cam_right = glm.normalize(glm.cross(cam_forward, glm.vec3(0.0, 1.0, 0.0)))
        cam_up = glm.normalize(glm.cross(cam_right, cam_forward))

        focus = glm.vec3(0.0, 2.0, -34.0)
        light_view = glm.lookAt(focus + sun_dir * 85.0, focus, glm.vec3(0.0, 1.0, 0.0))
        light_proj = glm.ortho(-24.0, 24.0, -22.0, 32.0, 8.0, 185.0)
        light_vp = light_proj * light_view

        vp_bytes = _mat4_bytes(vp)
        inv_vp_bytes = _mat4_bytes(inv_vp)
        light_vp_bytes = _mat4_bytes(light_vp)

        hl0 = tuple(float(tel.headlight_0[i]) for i in range(4))
        hl1 = tuple(float(tel.headlight_1[i]) for i in range(4))
        aura_pos, aura_col = self._compute_player_aura(tel)

        char_draws = self._collect_character_draws(tel)

        # ===================================================================
        # PASS 1: DIRECTIONAL SHADOW DEPTH MAP (2048x2048)
        # ===================================================================
        self.fbo_shadow.use()
        self.ctx.viewport = (0, 0, self.shadow_size, self.shadow_size)
        self.ctx.clear(depth=1.0)
        self.ctx.enable(moderngl.DEPTH_TEST)
        self.ctx.disable(moderngl.CULL_FACE | moderngl.BLEND)

        _write_u(self.prog_shadow_inst, "u_light_vp", light_vp_bytes)
        _set_u(self.prog_shadow_inst, "u_curve_x", self.CURVE_X)
        _set_u(self.prog_shadow_inst, "u_curve_y", self.CURVE_Y)

        for m in range(MESH_COUNT):
            if m in (MESH_PROP_LIGHTBEAM, MESH_PROP_SLEEPER):
                continue
            cnt = int(tel.mesh_counts[m])
            if cnt <= 0:
                continue
            off = int(tel.mesh_offsets[m])
            self.vbo_inst_slice.write(instances_np[off : off + cnt].tobytes())
            self.vao_inst_shadow[m].render(instances=cnt)

        _write_u(self.prog_shadow_single, "u_light_vp", light_vp_bytes)
        _set_u(self.prog_shadow_single, "u_curve_x", self.CURVE_X)
        _set_u(self.prog_shadow_single, "u_curve_y", self.CURVE_Y)
        for mesh_name, model_mat, _col, _mat in char_draws:
            _write_u(self.prog_shadow_single, "u_model", _mat4_bytes(model_mat))
            self.char_vao_shadow[mesh_name].render()

        # ===================================================================
        # PASS 2: HDR SCENE RENDER
        # ===================================================================
        target_fbo = self.fbo_msaa if self.fbo_msaa is not None else self.fbo_hdr
        target_fbo.use()
        self.ctx.viewport = (0, 0, self.width, self.height)
        self.ctx.clear(0.0, 0.0, 0.0, 1.0, depth=1.0)

        # 2A. Atmospheric Sky Dome
        self.ctx.disable(moderngl.DEPTH_TEST | moderngl.CULL_FACE | moderngl.BLEND)
        _write_u(self.prog_sky, "u_inv_vp", inv_vp_bytes)
        _set_u(self.prog_sky, "u_cam_pos", tuple(cam_pos))
        _set_u(self.prog_sky, "u_sun_dir", tuple(sun_dir))
        _set_u(self.prog_sky, "u_sky_zenith", light_cfg["sky_zenith"])
        _set_u(self.prog_sky, "u_sky_mid", light_cfg["sky_mid"])
        _set_u(self.prog_sky, "u_sky_horizon", light_cfg["sky_horizon"])
        _set_u(self.prog_sky, "u_time", float(tel.world_time))
        _set_u(self.prog_sky, "u_biome", int(self.current_biome))
        self.vao_sky.render(vertices=3)

        self.tex_shadow.use(location=0)
        self.tex_atlas.use(location=1)
        self.ctx.enable(moderngl.DEPTH_TEST)
        self.ctx.disable(moderngl.CULL_FACE)

        # 2B. Curved Bump-Mapped Trackbed & Terrain
        _write_u(self.prog_ground, "u_vp", vp_bytes)
        _write_u(self.prog_ground, "u_light_vp", light_vp_bytes)
        _set_u(self.prog_ground, "u_curve_x", self.CURVE_X)
        _set_u(self.prog_ground, "u_curve_y", self.CURVE_Y)
        _set_u(self.prog_ground, "u_shadow_map", 0)
        _set_u(self.prog_ground, "u_cam_pos", tuple(cam_pos))
        _set_u(self.prog_ground, "u_sun_dir", tuple(sun_dir))
        _set_u(self.prog_ground, "u_sun_color", light_cfg["sun_color"])
        _set_u(self.prog_ground, "u_sky_horizon", light_cfg["sky_horizon"])
        _set_u(self.prog_ground, "u_fog_color", light_cfg["fog_color"])
        _set_u(self.prog_ground, "u_fog_density", light_cfg["fog_density"])
        _set_u(self.prog_ground, "u_scroll_z", float(tel.distance))
        _set_u(self.prog_ground, "u_biome", int(self.current_biome))
        _set_u(self.prog_ground, "u_headlight_0", hl0)
        _set_u(self.prog_ground, "u_headlight_1", hl1)
        self.vao_ground.render()

        # 2C. Instanced Micro-Bump PBR World Meshes
        for prog in (self.prog_pbr_inst, self.prog_pbr_single):
            _write_u(prog, "u_vp", vp_bytes)
            _write_u(prog, "u_light_vp", light_vp_bytes)
            _set_u(prog, "u_curve_x", self.CURVE_X)
            _set_u(prog, "u_curve_y", self.CURVE_Y)
            _set_u(prog, "u_shadow_map", 0)
            _set_u(prog, "u_atlas", 1)
            _set_u(prog, "u_cam_pos", tuple(cam_pos))
            _set_u(prog, "u_sun_dir", tuple(sun_dir))
            _set_u(prog, "u_sun_color", light_cfg["sun_color"])
            _set_u(prog, "u_sky_zenith", light_cfg["sky_zenith"])
            _set_u(prog, "u_sky_horizon", light_cfg["sky_horizon"])
            _set_u(prog, "u_ground_bounce", light_cfg["ground_bounce"])
            _set_u(prog, "u_fog_color", light_cfg["fog_color"])
            _set_u(prog, "u_fog_density", light_cfg["fog_density"])
            _set_u(prog, "u_headlight_0", hl0)
            _set_u(prog, "u_headlight_1", hl1)
            _set_u(prog, "u_aura_pos", aura_pos)
            _set_u(prog, "u_aura_color", aura_col)

        for m in range(MESH_COUNT):
            if m == MESH_PROP_LIGHTBEAM:
                continue
            cnt = int(tel.mesh_counts[m])
            if cnt <= 0:
                continue
            off = int(tel.mesh_offsets[m])
            self.vbo_inst_slice.write(instances_np[off : off + cnt].tobytes())
            self.vao_inst_pbr[m].render(instances=cnt)

        # 2D. Articulated Sculpted Runner, Boombox, Hoverboard & Chaser
        for mesh_name, model_mat, tint_col, mat_params in char_draws:
            _write_u(self.prog_pbr_single, "u_model", _mat4_bytes(model_mat))
            _set_u(self.prog_pbr_single, "u_tint", tint_col)
            _set_u(self.prog_pbr_single, "u_mat_params", mat_params)
            self.char_vao_pbr[mesh_name].render()

        # 2E. Soft Ground / Train-Roof Contact Shadow Disc directly under Runner (anchors jump height!)
        if tel.jetpack_time <= 0.0:
            self.ctx.enable(moderngl.BLEND)
            self.ctx.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA)
            self.ctx.depth_mask = False
            h_above = max(0.0, tel.player_y - tel.support_y)
            rad_scale = max(0.38, 1.0 - h_above * 0.11)
            strength = max(0.16, 0.56 - h_above * 0.08)
            _write_u(self.prog_blob, "u_vp", vp_bytes)
            _set_u(self.prog_blob, "u_curve_x", self.CURVE_X)
            _set_u(self.prog_blob, "u_curve_y", self.CURVE_Y)
            _set_u(self.prog_blob, "u_center", (tel.player_x, tel.support_y + 0.032, tel.player_z))
            _set_u(self.prog_blob, "u_radii", (0.58 * rad_scale, 0.78 * rad_scale if tel.hoverboard_active else 0.58 * rad_scale))
            _set_u(self.prog_blob, "u_strength", float(strength))
            self.vao_blob.render()

        # 2F. Translucent Volumetric Sunbeams & 3D Particles (Additive Blend)
        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE)
        self.ctx.depth_mask = False

        beam_cnt = int(tel.mesh_counts[MESH_PROP_LIGHTBEAM])
        if beam_cnt > 0 and self.vao_beam is not None:
            beam_off = int(tel.mesh_offsets[MESH_PROP_LIGHTBEAM])
            self.vbo_inst_slice.write(instances_np[beam_off : beam_off + beam_cnt].tobytes())
            _write_u(self.prog_beam, "u_vp", vp_bytes)
            _set_u(self.prog_beam, "u_curve_x", self.CURVE_X)
            _set_u(self.prog_beam, "u_curve_y", self.CURVE_Y)
            self.vao_beam.render(instances=beam_cnt)

        part_cnt = int(tel.particle_count)
        if part_cnt > 0:
            self.vbo_particles.write(particles_np[:part_cnt].tobytes())
            _write_u(self.prog_particle, "u_vp", vp_bytes)
            _set_u(self.prog_particle, "u_curve_x", self.CURVE_X)
            _set_u(self.prog_particle, "u_curve_y", self.CURVE_Y)
            _set_u(self.prog_particle, "u_cam_right", tuple(cam_right))
            _set_u(self.prog_particle, "u_cam_up", tuple(cam_up))
            self.vao_particles.render(instances=part_cnt)

        self.ctx.depth_mask = True
        self.ctx.disable(moderngl.BLEND | moderngl.DEPTH_TEST)

        if self.fbo_msaa is not None:
            self.ctx.copy_framebuffer(self.fbo_hdr, self.fbo_msaa)

        # ===================================================================
        # PASS 3: HALF-RES HDR BLOOM + ACES FILMIC COMPOSITE
        # ===================================================================
        bw, bh = self.tex_bloom_a.size
        self.ctx.viewport = (0, 0, bw, bh)

        self.fbo_bloom_a.use()
        self.tex_hdr.use(location=0)
        _set_u(self.prog_bloom, "u_tex", 0)
        _set_u(self.prog_bloom, "u_extract", 1)
        _set_u(self.prog_bloom, "u_dir", (0.0, 0.0))
        self.vao_bloom.render(vertices=3)

        self.fbo_bloom_b.use()
        self.tex_bloom_a.use(location=0)
        _set_u(self.prog_bloom, "u_extract", 0)
        _set_u(self.prog_bloom, "u_dir", (1.0 / bw, 0.0))
        self.vao_bloom.render(vertices=3)

        self.fbo_bloom_a.use()
        self.tex_bloom_b.use(location=0)
        _set_u(self.prog_bloom, "u_dir", (0.0, 1.0 / bh))
        self.vao_bloom.render(vertices=3)

        (output_fbo if output_fbo is not None else self.ctx.screen).use()
        self.ctx.viewport = (0, 0, self.width, self.height)
        self.tex_hdr.use(location=0)
        self.tex_bloom_a.use(location=1)
        _set_u(self.prog_composite, "u_scene", 0)
        _set_u(self.prog_composite, "u_bloom", 1)

        speed_f = max(0.0, min(1.0, (tel.speed - 23.5) / 14.0))
        if tel.jetpack_time > 0.0:
            speed_f = 1.0
        dmg_flash = max(0.0, min(1.0, tel.screen_shake * 0.9)) if tel.stumble_timer > 3.8 or tel.state in (3, 4) else 0.0
        _set_u(self.prog_composite, "u_speed_factor", float(speed_f))
        _set_u(self.prog_composite, "u_damage_flash", float(dmg_flash))
        _set_u(self.prog_composite, "u_time", float(tel.world_time))
        self.vao_composite.render(vertices=3)
