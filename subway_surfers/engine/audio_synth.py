"""Procedural 44.1kHz Stereo SFX & Upbeat Surf-Funk Groove Synthesizer."""

from __future__ import annotations

import math
import numpy as np
import pygame


SAMPLE_RATE = 44100


def _make_sound(left: np.ndarray, right: np.ndarray | None = None, gain: float = 0.45) -> pygame.mixer.Sound:
    if right is None:
        right = left
    stereo = np.column_stack((left, right))
    peak = max(1e-5, float(np.max(np.abs(stereo))))
    norm = np.clip(stereo * (gain / peak), -1.0, 1.0)
    pcm = (norm * 32767.0).astype(np.int16)
    return pygame.mixer.Sound(buffer=pcm.tobytes())


class AudioEngine:
    """Zero-asset low-latency procedural audio synthesizer for crisp game feel."""

    def __init__(self, sfx_enabled: bool = True, music_enabled: bool = True) -> None:
        self.available = False
        self.sfx_enabled = sfx_enabled
        self.music_enabled = music_enabled
        self.sounds: dict[str, pygame.mixer.Sound] = {}
        self.coin_notes: list[pygame.mixer.Sound] = []
        self._music_channel: pygame.mixer.Channel | None = None
        self._music_loop: pygame.mixer.Sound | None = None

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=2, buffer=512)
            pygame.mixer.set_num_channels(16)
            self._synthesize_bank()
            self.available = True
            if self.music_enabled:
                self._start_music()
        except Exception:
            self.available = False

    def _synthesize_bank(self) -> None:
        # 1. Musical Rising Coin Chimes (12 steps along bright Lydian/Major arpeggio!)
        semitones = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24, 26]
        for st in semitones:
            dur = 0.14
            t = np.linspace(0.0, dur, int(SAMPLE_RATE * dur), endpoint=False)
            freq = 987.77 * (2.0 ** (st / 12.0))  # B5 base
            env = np.exp(-t * 26.0)
            wave = (np.sin(2 * math.pi * freq * t) * 0.72 + np.sin(2 * math.pi * freq * 2.0 * t) * 0.28) * env
            self.coin_notes.append(_make_sound(wave, wave, gain=0.30))

        # 2. Snappy Lane Swipe Whoosh (stereo-ready crisp air zip)
        for tag, pan_l, pan_r in (("swipe_l", 0.9, 0.35), ("swipe_r", 0.35, 0.9)):
            dur = 0.085
            t = np.linspace(0.0, dur, int(SAMPLE_RATE * dur), endpoint=False)
            rng = np.random.default_rng(42)
            noise = rng.normal(0.0, 1.0, len(t))
            sweep = np.sin(2 * math.pi * (280.0 + 950.0 * (t / dur)) * t)
            env = np.sin(math.pi * (t / dur)) ** 1.4
            sig = (sweep * 0.55 + noise * 0.25) * env
            self.sounds[tag] = _make_sound(sig * pan_l, sig * pan_r, gain=0.28)

        # 3. Jump & Super Sneaker Spring Jump
        t = np.linspace(0.0, 0.14, int(SAMPLE_RATE * 0.14), endpoint=False)
        f_curve = 210.0 + 480.0 * (t / 0.14) ** 0.7
        sig = np.sin(2 * math.pi * f_curve * t) * np.exp(-t * 14.0)
        self.sounds["jump"] = _make_sound(sig, gain=0.32)

        t_s = np.linspace(0.0, 0.24, int(SAMPLE_RATE * 0.24), endpoint=False)
        boing = np.sin(2 * math.pi * (260.0 + 780.0 * (t_s / 0.24) + 60.0 * np.sin(55.0 * t_s)) * t_s) * np.exp(-t_s * 9.0)
        self.sounds["super_jump"] = _make_sound(boing, gain=0.36)

        # 4. Fast-Fall Roll Slam
        t_r = np.linspace(0.0, 0.13, int(SAMPLE_RATE * 0.13), endpoint=False)
        slam = np.sin(2 * math.pi * (560.0 - 410.0 * (t_r / 0.13)) * t_r) * np.exp(-t_r * 16.0)
        self.sounds["roll"] = _make_sound(slam, gain=0.30)

        # 5. Roof Clank vs Ground Land
        t_l = np.linspace(0.0, 0.08, int(SAMPLE_RATE * 0.08), endpoint=False)
        roof_sig = (np.sin(2 * math.pi * 190.0 * t_l) + 0.4 * np.sin(2 * math.pi * 520.0 * t_l)) * np.exp(-t_l * 36.0)
        gnd_sig = np.sin(2 * math.pi * 115.0 * t_l) * np.exp(-t_l * 34.0)
        self.sounds["land_roof"] = _make_sound(roof_sig, gain=0.24)
        self.sounds["land_ground"] = _make_sound(gnd_sig, gain=0.20)

        # 6. Inspector Whistle + Bark (Start & Stumble!)
        t_w = np.linspace(0.0, 0.36, int(SAMPLE_RATE * 0.36), endpoint=False)
        trill = 2680.0 + 140.0 * np.sin(2 * math.pi * 34.0 * t_w)
        whistle = np.sin(2 * math.pi * trill * t_w) * np.exp(-t_w * 5.0) * (t_w < 0.28)
        bark_env = np.exp(-np.maximum(0.0, t_w - 0.18) * 24.0) * (t_w >= 0.18)
        bark = np.tanh(np.sin(2 * math.pi * 240.0 * t_w) * 3.0) * bark_env
        self.sounds["whistle"] = _make_sound(whistle * 0.55 + bark * 0.65, gain=0.30)

        # 7. Powerup Fanfare Arpeggio
        t_p = np.linspace(0.0, 0.34, int(SAMPLE_RATE * 0.34), endpoint=False)
        freqs = np.select(
            [t_p < 0.08, t_p < 0.16, t_p < 0.24, t_p >= 0.24],
            [523.25, 659.25, 783.99, 1046.50],
        )
        arp = (np.sin(2 * math.pi * freqs * t_p) + 0.35 * np.sin(4 * math.pi * freqs * t_p)) * np.exp(-t_p * 4.2)
        self.sounds["powerup"] = _make_sound(arp, gain=0.36)

        # 8. Oncoming Express Train Horn (Rich dual-chime chord)
        t_h = np.linspace(0.0, 0.48, int(SAMPLE_RATE * 0.48), endpoint=False)
        env_h = np.minimum(1.0, t_h * 25.0) * np.exp(-np.maximum(0.0, t_h - 0.22) * 7.5)
        horn = (
            np.sin(2 * math.pi * 311.13 * t_h)
            + 0.85 * np.sin(2 * math.pi * 392.00 * t_h)
            + 0.65 * np.sin(2 * math.pi * 466.16 * t_h)
        ) * env_h
        self.sounds["horn"] = _make_sound(np.tanh(horn * 0.9), gain=0.25)

        # 9. Hoverboard Activate & Shield Shatter
        t_b = np.linspace(0.0, 0.28, int(SAMPLE_RATE * 0.28), endpoint=False)
        h_on = np.sin(2 * math.pi * (180.0 + 720.0 * (t_b / 0.28) ** 1.3) * t_b) * np.exp(-t_b * 6.5)
        self.sounds["board_on"] = _make_sound(h_on, gain=0.34)

        t_sh = np.linspace(0.0, 0.42, int(SAMPLE_RATE * 0.42), endpoint=False)
        rng = np.random.default_rng(7)
        boom = (np.sin(2 * math.pi * (160.0 * np.exp(-t_sh * 8.0)) * t_sh) * 1.2 + rng.normal(0, 0.45, len(t_sh))) * np.exp(-t_sh * 7.5)
        self.sounds["shield_break"] = _make_sound(boom, gain=0.44)

        # 10. Crash Impact
        t_c = np.linspace(0.0, 0.38, int(SAMPLE_RATE * 0.38), endpoint=False)
        crash = (np.sin(2 * math.pi * (135.0 * np.exp(-t_c * 9.0)) * t_c) + rng.normal(0, 0.55, len(t_c)) * np.exp(-t_c * 14.0)) * np.exp(-t_c * 6.0)
        self.sounds["crash"] = _make_sound(crash, gain=0.45)

        # 11. Snappy Tactile UI Click & Hover Tick
        t_ui = np.linspace(0.0, 0.022, int(SAMPLE_RATE * 0.022), endpoint=False)
        click = np.sin(2 * math.pi * 1420.0 * t_ui) * np.exp(-t_ui * 160.0)
        self.sounds["ui_click"] = _make_sound(click, gain=0.24)
        hover = np.sin(2 * math.pi * 2100.0 * t_ui) * np.exp(-t_ui * 240.0)
        self.sounds["ui_hover"] = _make_sound(hover, gain=0.11)

        # 12. Upbeat 124-BPM Surf-Funk Bass & Drum Groove Loop (8 beats = ~3.87s seamless!)
        bpm = 124.0
        beat_s = 60.0 / bpm
        bars_dur = beat_s * 8.0
        n_samples = int(SAMPLE_RATE * bars_dur)
        tm = np.linspace(0.0, bars_dur, n_samples, endpoint=False)

        bass_notes = [110.0, 110.0, 130.81, 146.83, 164.81, 146.83, 130.81, 164.81,
                      110.0, 110.0, 130.81, 146.83, 196.00, 164.81, 146.83, 130.81]
        step_dur = bars_dur / 16.0
        step_idx = np.clip((tm / step_dur).astype(int), 0, 15)
        step_local = np.mod(tm, step_dur)
        bfreq = np.array(bass_notes)[step_idx]
        bass = np.tanh(np.sin(2 * math.pi * bfreq * tm) * 1.8 + 0.4 * np.sin(4 * math.pi * bfreq * tm)) * np.exp(-step_local * 9.5) * 0.42

        # Kick on every beat, crisp snare on off-beats, hi-hat 16ths
        beat_local = np.mod(tm, beat_s)
        kick = np.sin(2 * math.pi * (125.0 * np.exp(-beat_local * 26.0) + 46.0) * beat_local) * np.exp(-beat_local * 18.0) * 0.52
        rng_m = np.random.default_rng(108)
        w_noise = rng_m.normal(0.0, 1.0, n_samples)
        snare_gate = ((np.floor(tm / beat_s).astype(int) % 2) == 1).astype(np.float32)
        snare = w_noise * np.exp(-beat_local * 28.0) * snare_gate * 0.22
        hat = w_noise * np.exp(-step_local * 65.0) * 0.08

        groove_l = bass + kick + snare * 0.9 + hat * 1.1
        groove_r = bass + kick + snare * 1.1 + hat * 0.85
        self._music_loop = _make_sound(groove_l, groove_r, gain=0.17)

    def _start_music(self) -> None:
        if not self.available or self._music_loop is None:
            return
        if self._music_channel is None:
            self._music_channel = pygame.mixer.Channel(0)
        if not self._music_channel.get_busy():
            self._music_channel.play(self._music_loop, loops=-1)

    def set_music_enabled(self, enabled: bool) -> None:
        self.music_enabled = enabled
        if not self.available:
            return
        if enabled:
            self._start_music()
        elif self._music_channel is not None:
            self._music_channel.stop()

    def play(self, name: str) -> None:
        if not self.available or not self.sfx_enabled:
            return
        snd = self.sounds.get(name)
        if snd is not None:
            snd.play()

    def play_coin(self, combo: int) -> None:
        if not self.available or not self.sfx_enabled or not self.coin_notes:
            return
        idx = max(0, min(len(self.coin_notes) - 1, combo - 1))
        self.coin_notes[idx].play()
