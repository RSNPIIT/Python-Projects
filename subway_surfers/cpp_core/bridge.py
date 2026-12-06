from __future__ import annotations

import ctypes
import platform
import subprocess
from pathlib import Path
import numpy as np

MESH_TRAIN_PASSENGER = 0
MESH_TRAIN_MOVING = 1
MESH_TRAIN_FREIGHT = 2
MESH_CARGO_CRATE = 3
MESH_TRAIN_RAMP = 4
MESH_BARRIER_LOW = 5
MESH_BARRIER_HIGH = 6
MESH_SIGNAL_PILLAR = 7
MESH_ARCH_SALOON = 8
MESH_BLDG_TRADE = 9
MESH_BLDG_WATCHTOWER = 10
MESH_PROP_CACTUS = 11
MESH_PROP_MESA_ROCK = 12
MESH_PROP_SPOTLIGHT = 13
MESH_PROP_LIGHTBEAM = 14
MESH_PROP_SLEEPER = 15
MESH_COIN = 16
MESH_POWER_JETPACK = 17
MESH_POWER_MAGNET = 18
MESH_POWER_SNEAKERS = 19
MESH_POWER_MULTIPLIER = 20
MESH_PICKUP_KEY = 21
MESH_PROP_TNT_BARREL = 22
MESH_COUNT = 23

STATE_MENU = 0
STATE_RUNNING = 1
STATE_PAUSED = 2
STATE_SAVE_ME = 3
STATE_GAME_OVER = 4

BIOME_SUNSET_CANYON = 0
BIOME_URBAN_METRO = 1
BIOME_NEON_TOKYO = 2

EVT_COIN = 1 << 0
EVT_LANE_SWITCH = 1 << 1
EVT_JUMP = 1 << 2
EVT_SUPER_JUMP = 1 << 3
EVT_ROLL_SLAM = 1 << 4
EVT_LAND_GROUND = 1 << 5
EVT_LAND_ROOF = 1 << 6
EVT_STUMBLE = 1 << 7
EVT_CRASH = 1 << 8
EVT_HOVERBOARD_ON = 1 << 9
EVT_HOVERBOARD_BREAK = 1 << 10
EVT_POWERUP_JETPACK = 1 << 11
EVT_POWERUP_MAGNET = 1 << 12
EVT_POWERUP_SNEAKERS = 1 << 13
EVT_POWERUP_MULT = 1 << 14
EVT_PICKUP_KEY = 1 << 15
EVT_NEAR_MISS = 1 << 16
EVT_MILESTONE = 1 << 17
EVT_RUN_START = 1 << 18
EVT_TRAIN_HORN = 1 << 19

MAX_INSTANCES = 4096
MAX_PARTICLES = 3072


class EngineTelemetry(ctypes.Structure):
    _fields_ = [
        ("state", ctypes.c_int32),
        ("biome", ctypes.c_int32),
        ("events", ctypes.c_uint32),
        ("current_lane", ctypes.c_int32),
        ("prev_lane", ctypes.c_int32),
        ("player_x", ctypes.c_float),
        ("player_y", ctypes.c_float),
        ("player_z", ctypes.c_float),
        ("player_vy", ctypes.c_float),
        ("player_tilt_z", ctypes.c_float),
        ("player_pitch_x", ctypes.c_float),
        ("player_yaw_y", ctypes.c_float),
        ("support_y", ctypes.c_float),
        ("is_grounded", ctypes.c_int32),
        ("is_on_roof", ctypes.c_int32),
        ("is_rolling", ctypes.c_int32),
        ("roll_progress", ctypes.c_float),
        ("run_phase", ctypes.c_float),
        ("stumble_timer", ctypes.c_float),
        ("chaser_x", ctypes.c_float),
        ("chaser_y", ctypes.c_float),
        ("chaser_z", ctypes.c_float),
        ("chaser_active", ctypes.c_float),
        ("speed", ctypes.c_float),
        ("distance", ctypes.c_float),
        ("score", ctypes.c_int32),
        ("run_coins", ctypes.c_int32),
        ("run_keys", ctypes.c_int32),
        ("base_multiplier", ctypes.c_int32),
        ("effective_multiplier", ctypes.c_int32),
        ("coin_combo", ctypes.c_int32),
        ("revives_used", ctypes.c_int32),
        ("jetpack_time", ctypes.c_float),
        ("jetpack_ratio", ctypes.c_float),
        ("magnet_time", ctypes.c_float),
        ("magnet_ratio", ctypes.c_float),
        ("sneakers_time", ctypes.c_float),
        ("sneakers_ratio", ctypes.c_float),
        ("mult_time", ctypes.c_float),
        ("mult_ratio", ctypes.c_float),
        ("hoverboard_time", ctypes.c_float),
        ("hoverboard_ratio", ctypes.c_float),
        ("hoverboard_cooldown", ctypes.c_float),
        ("hoverboard_active", ctypes.c_int32),
        ("invuln_timer", ctypes.c_float),
        ("cam_x", ctypes.c_float),
        ("cam_y", ctypes.c_float),
        ("cam_z", ctypes.c_float),
        ("look_x", ctypes.c_float),
        ("look_y", ctypes.c_float),
        ("look_z", ctypes.c_float),
        ("cam_fov", ctypes.c_float),
        ("screen_shake", ctypes.c_float),
        ("world_time", ctypes.c_float),
        ("headlight_0", ctypes.c_float * 4),
        ("headlight_1", ctypes.c_float * 4),
        ("instance_count", ctypes.c_int32),
        ("particle_count", ctypes.c_int32),
        ("mesh_offsets", ctypes.c_int32 * MESH_COUNT),
        ("mesh_counts", ctypes.c_int32 * MESH_COUNT),
    ]


def ensure_compiled() -> Path:
    here = Path(__file__).resolve().parent
    cpp_src = here / "surfer_engine.cpp"
    hpp_src = here / "surfer_engine.hpp"
    ext = ".dylib" if platform.system() == "Darwin" else (".dll" if platform.system() == "Windows" else ".so")
    lib_path = here / f"libsurfer_engine{ext}"

    needs_build = not lib_path.exists()
    if not needs_build:
        lib_mtime = lib_path.stat().st_mtime
        if cpp_src.stat().st_mtime > lib_mtime or hpp_src.stat().st_mtime > lib_mtime:
            needs_build = True

    if needs_build:
        cmd = [
            "clang++",
            "-O3",
            "-std=c++20",
            "-shared",
            "-fPIC",
            "-ffast-math",
            str(cpp_src),
            "-o",
            str(lib_path),
        ]
        subprocess.run(cmd, check=True)

    return lib_path


class NativeSurferCore:
    """Zero-copy Python <-> C++20 bridge for physics, track generation & instance buffers."""

    def __init__(self) -> None:
        lib_path = ensure_compiled()
        self._lib = ctypes.CDLL(str(lib_path))

        self._lib.engine_create.restype = ctypes.c_void_p
        self._lib.engine_destroy.argtypes = [ctypes.c_void_p]

        self._lib.engine_configure_upgrades.argtypes = [
            ctypes.c_void_p,
            ctypes.c_int32,
            ctypes.c_float,
            ctypes.c_float,
            ctypes.c_float,
            ctypes.c_float,
            ctypes.c_float,
        ]
        self._lib.engine_set_biome.argtypes = [ctypes.c_void_p, ctypes.c_int32]
        self._lib.engine_reset_to_menu.argtypes = [ctypes.c_void_p]
        self._lib.engine_start_run.argtypes = [ctypes.c_void_p]
        self._lib.engine_revive_run.argtypes = [ctypes.c_void_p]
        self._lib.engine_end_run_gameover.argtypes = [ctypes.c_void_p]
        self._lib.engine_set_paused.argtypes = [ctypes.c_void_p, ctypes.c_int32]

        self._lib.engine_action_left.argtypes = [ctypes.c_void_p]
        self._lib.engine_action_right.argtypes = [ctypes.c_void_p]
        self._lib.engine_action_jump.argtypes = [ctypes.c_void_p]
        self._lib.engine_action_roll.argtypes = [ctypes.c_void_p]
        self._lib.engine_action_hoverboard.argtypes = [ctypes.c_void_p]

        self._lib.engine_step.argtypes = [ctypes.c_void_p, ctypes.c_float]
        self._lib.engine_get_telemetry.argtypes = [ctypes.c_void_p]
        self._lib.engine_get_telemetry.restype = ctypes.POINTER(EngineTelemetry)

        self._lib.engine_get_instances.argtypes = [ctypes.c_void_p]
        self._lib.engine_get_instances.restype = ctypes.POINTER(ctypes.c_float)

        self._lib.engine_get_particles.argtypes = [ctypes.c_void_p]
        self._lib.engine_get_particles.restype = ctypes.POINTER(ctypes.c_float)

        self._handle = self._lib.engine_create()
        self._tel_ptr = self._lib.engine_get_telemetry(self._handle)

        inst_ptr = self._lib.engine_get_instances(self._handle)
        part_ptr = self._lib.engine_get_particles(self._handle)
        self.instances_view = np.ctypeslib.as_array(inst_ptr, shape=(MAX_INSTANCES, 16))
        self.particles_view = np.ctypeslib.as_array(part_ptr, shape=(MAX_PARTICLES, 12))

    @property
    def tel(self) -> EngineTelemetry:
        return self._tel_ptr.contents

    def configure_upgrades(
        self,
        base_mult: int,
        jetpack_dur: float,
        magnet_dur: float,
        sneakers_dur: float,
        mult_dur: float,
        board_dur: float,
    ) -> None:
        self._lib.engine_configure_upgrades(
            self._handle,
            int(base_mult),
            float(jetpack_dur),
            float(magnet_dur),
            float(sneakers_dur),
            float(mult_dur),
            float(board_dur),
        )

    def set_biome(self, biome: int) -> None:
        self._lib.engine_set_biome(self._handle, int(biome))

    def reset_to_menu(self) -> None:
        self._lib.engine_reset_to_menu(self._handle)

    def start_run(self) -> None:
        self._lib.engine_start_run(self._handle)

    def revive_run(self) -> None:
        self._lib.engine_revive_run(self._handle)

    def end_run_gameover(self) -> None:
        self._lib.engine_end_run_gameover(self._handle)

    def set_paused(self, paused: bool) -> None:
        self._lib.engine_set_paused(self._handle, 1 if paused else 0)

    def move_left(self) -> None:
        self._lib.engine_action_left(self._handle)

    def move_right(self) -> None:
        self._lib.engine_action_right(self._handle)

    def jump(self) -> None:
        self._lib.engine_action_jump(self._handle)

    def roll(self) -> None:
        self._lib.engine_action_roll(self._handle)

    def activate_hoverboard(self) -> None:
        self._lib.engine_action_hoverboard(self._handle)

    def step(self, dt: float) -> EngineTelemetry:
        self._lib.engine_step(self._handle, float(dt))
        return self._tel_ptr.contents

    def close(self) -> None:
        if getattr(self, "_handle", None):
            self._lib.engine_destroy(self._handle)
            self._handle = None

    def __del__(self) -> None:
        self.close()
