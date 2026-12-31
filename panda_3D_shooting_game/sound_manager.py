"""
sound_manager.py - Native crash-proof audio engine with master/SFX/voice volume
routing, instant global mute toggle, per-sound cooldowns, and JSON settings persistence.
Bypasses buggy OpenAL Soft on macOS via native afplay with Linux/Windows fallbacks.
"""

from __future__ import annotations

import atexit
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

SETTINGS_PATH = Path(__file__).resolve().parent / "settings.json"

DEFAULT_SETTINGS = {
    "muted": False,
    "master_volume": 0.85,
    "sfx_volume": 0.90,
    "voice_volume": 0.80,
    "ui_volume": 0.70,
    "sens_idx": 1,
    "fov_idx": 1,
}


def load_game_settings() -> dict:
    data = dict(DEFAULT_SETTINGS)
    if SETTINGS_PATH.exists():
        try:
            loaded = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                data.update({k: loaded[k] for k in DEFAULT_SETTINGS if k in loaded})
        except Exception:
            pass
    return data


def save_game_settings(settings: dict) -> None:
    try:
        payload = {k: settings.get(k, DEFAULT_SETTINGS[k]) for k in DEFAULT_SETTINGS}
        SETTINGS_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    except Exception:
        pass


class SoundEffect:
    """Single audio clip routed through a SoundManager for live mute & volume scaling."""

    def __init__(self, filepath: str, manager: SoundManager, category: str = "sfx", base_volume: float = 0.85, cooldown: float = 0.03):
        self.filepath = os.path.abspath(filepath)
        self.manager = manager
        self.category = category
        self.volume = max(0.0, min(1.0, float(base_volume)))
        self.cooldown = cooldown
        self._last_play_ts = 0.0
        self.procs: list[subprocess.Popen] = []

    def set_volume(self, vol: float) -> None:
        self.volume = max(0.0, min(1.0, float(vol)))

    def effective_volume(self) -> float:
        return self.manager.compute_effective_volume(self.category, self.volume)

    def play(self) -> None:
        eff_vol = self.effective_volume()
        if eff_vol <= 0.001 or not os.path.exists(self.filepath):
            return

        now = time.monotonic()
        if (now - self._last_play_ts) < self.cooldown:
            return
        self._last_play_ts = now

        # Clean finished processes
        self.procs = [p for p in self.procs if p.poll() is None]

        # Cap concurrent polyphony per clip
        if len(self.procs) >= 4:
            old = self.procs.pop(0)
            try:
                old.terminate()
            except Exception:
                pass

        try:
            if sys.platform == "darwin" and os.path.exists("/usr/bin/afplay"):
                p = subprocess.Popen(
                    ["/usr/bin/afplay", "-v", f"{eff_vol:.3f}", self.filepath],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                self.procs.append(p)
            elif shutil.which("paplay"):
                p = subprocess.Popen(
                    ["paplay", self.filepath],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                self.procs.append(p)
            elif shutil.which("aplay"):
                p = subprocess.Popen(
                    ["aplay", "-q", self.filepath],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                self.procs.append(p)
        except Exception:
            pass

    def stop(self) -> None:
        for p in self.procs:
            if p.poll() is None:
                try:
                    p.terminate()
                except Exception:
                    pass
        self.procs.clear()


class SoundManager(dict):
    """
    Dict-compatible SoundManager supporting:
    - Instant global mute/unmute (kills active playback immediately)
    - Master, SFX, Voice, and UI channel volumes
    - Persistent settings via settings.json
    """

    VOLUME_STEPS = (0.0, 0.25, 0.50, 0.75, 1.0)

    def __init__(self, settings: dict | None = None):
        super().__init__()
        cfg = settings if settings is not None else load_game_settings()
        self.muted: bool = bool(cfg.get("muted", False))
        self.master_volume: float = float(cfg.get("master_volume", 0.85))
        self.sfx_volume: float = float(cfg.get("sfx_volume", 0.90))
        self.voice_volume: float = float(cfg.get("voice_volume", 0.80))
        self.ui_volume: float = float(cfg.get("ui_volume", 0.70))
        atexit.register(self.stop_all)

    def compute_effective_volume(self, category: str, clip_volume: float) -> float:
        if self.muted or self.master_volume <= 0.0:
            return 0.0
        cat_vol = {
            "sfx": self.sfx_volume,
            "voice": self.voice_volume,
            "ui": self.ui_volume,
        }.get(category, self.sfx_volume)
        return max(0.0, min(1.0, self.master_volume * cat_vol * clip_volume))

    def set_muted(self, muted: bool) -> bool:
        self.muted = bool(muted)
        if self.muted:
            self.stop_all()
        self.persist()
        return self.muted

    def toggle_mute(self) -> bool:
        return self.set_muted(not self.muted)

    def _next_step(self, current: float) -> float:
        for step in self.VOLUME_STEPS:
            if step > current + 0.02:
                return step
        return self.VOLUME_STEPS[0]

    def cycle_master_volume(self) -> float:
        self.master_volume = self._next_step(self.master_volume)
        if self.master_volume <= 0.0:
            self.stop_all()
        else:
            self.muted = False
        self.persist()
        return self.master_volume

    def cycle_sfx_volume(self) -> float:
        self.sfx_volume = self._next_step(self.sfx_volume)
        self.persist()
        return self.sfx_volume

    def cycle_voice_volume(self) -> float:
        self.voice_volume = self._next_step(self.voice_volume)
        self.persist()
        return self.voice_volume

    def status_label(self) -> str:
        if self.muted or self.master_volume <= 0.0:
            return "MUTED"
        return f"ON ({int(round(self.master_volume * 100))}%)"

    def play(self, key: str) -> None:
        snd = self.get(key)
        if snd is not None:
            snd.play()

    def stop_all(self) -> None:
        for snd in self.values():
            snd.stop()

    def persist(self) -> None:
        cfg = load_game_settings()
        cfg["muted"] = self.muted
        cfg["master_volume"] = round(self.master_volume, 2)
        cfg["sfx_volume"] = round(self.sfx_volume, 2)
        cfg["voice_volume"] = round(self.voice_volume, 2)
        cfg["ui_volume"] = round(self.ui_volume, 2)
        save_game_settings(cfg)


def load_sound_catalog(sound_dir: str, settings: dict | None = None) -> SoundManager:
    """Loads all game sound effects into a SoundManager with channel categories."""
    sound_specs = {
        "pistol": ("pistol.wav", "sfx", 0.85, 0.05),
        "ar": ("ar.wav", "sfx", 0.82, 0.04),
        "shotgun": ("shotgun.wav", "sfx", 0.92, 0.08),
        "sniper": ("sniper.wav", "sfx", 0.95, 0.10),
        "railgun": ("railgun.wav", "sfx", 0.92, 0.10),
        "reload": ("reload.wav", "sfx", 0.80, 0.15),
        "inspect": ("inspect.wav", "sfx", 0.65, 0.20),
        "hitmarker": ("hitmarker.wav", "sfx", 0.78, 0.03),
        "crit_hit": ("crit_hit.wav", "sfx", 0.90, 0.03),
        "explosion": ("explosion.wav", "sfx", 1.00, 0.08),
        "footstep": ("footstep.wav", "sfx", 0.42, 0.14),
        "pickup": ("pickup.wav", "sfx", 0.85, 0.10),
        "jumppad": ("jumppad.wav", "sfx", 0.88, 0.15),
        "voice_kill": ("voice_kill.wav", "voice", 0.85, 0.40),
        "voice_wave": ("voice_wave.wav", "voice", 0.90, 0.50),
        "voice_reload": ("voice_reload.wav", "voice", 0.80, 0.50),
        "enemy_death": ("enemy_death.wav", "sfx", 0.82, 0.08),
        "ui_click": ("ui_click.wav", "ui", 0.75, 0.05),
        "ui_hover": ("ui_hover.wav", "ui", 0.45, 0.06),
    }
    manager = SoundManager(settings=settings)
    for key, (fname, category, base_vol, cd) in sound_specs.items():
        fpath = os.path.join(sound_dir, fname)
        if os.path.exists(fpath):
            manager[key] = SoundEffect(fpath, manager, category=category, base_volume=base_vol, cooldown=cd)
    return manager
