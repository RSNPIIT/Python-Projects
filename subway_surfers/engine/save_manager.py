"""Persistent JSON Save Manager for High Scores, Coins, Keys, Crew, Worlds & Upgrades."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class SaveData:
    high_score: int = 12804
    total_coins: int = 350
    total_keys: int = 5
    hoverboards: int = 8
    star_multiplier: int = 9  # Starts at x9 just like the reference screenshot; upgradable to x30!
    selected_crew: int = 0
    selected_board: int = 0
    selected_biome: int = 0
    music_enabled: bool = True
    sfx_enabled: bool = True
    upgrades: dict[str, int] = field(
        default_factory=lambda: {
            "jetpack": 1,
            "magnet": 1,
            "sneakers": 1,
            "multiplier": 1,
        }
    )

    def duration_for(self, key: str) -> float:
        lvl = max(1, min(6, int(self.upgrades.get(key, 1))))
        base = {
            "jetpack": 8.0,
            "magnet": 9.5,
            "sneakers": 9.5,
            "multiplier": 9.5,
        }.get(key, 9.0)
        return base + (lvl - 1) * 2.5

    def upgrade_cost(self, key: str) -> int:
        lvl = max(1, int(self.upgrades.get(key, 1)))
        if lvl >= 6:
            return 0
        return 150 * lvl


class SaveManager:
    def __init__(self, save_path: Path | None = None) -> None:
        root = Path(__file__).resolve().parent.parent
        self.path = save_path or (root / "save_data.json")
        self.data = self._load()

    def _load(self) -> SaveData:
        if self.path.exists():
            try:
                raw = json.loads(self.path.read_text(encoding="utf-8"))
                defaults = SaveData()
                upgrades = dict(defaults.upgrades)
                if isinstance(raw.get("upgrades"), dict):
                    for k, v in raw["upgrades"].items():
                        if k in upgrades:
                            upgrades[k] = max(1, min(6, int(v)))
                return SaveData(
                    high_score=int(raw.get("high_score", defaults.high_score)),
                    total_coins=int(raw.get("total_coins", defaults.total_coins)),
                    total_keys=int(raw.get("total_keys", defaults.total_keys)),
                    hoverboards=int(raw.get("hoverboards", defaults.hoverboards)),
                    star_multiplier=max(1, min(30, int(raw.get("star_multiplier", defaults.star_multiplier)))),
                    selected_crew=int(raw.get("selected_crew", 0)) % 3,
                    selected_board=int(raw.get("selected_board", 0)) % 3,
                    selected_biome=int(raw.get("selected_biome", 0)) % 3,
                    music_enabled=bool(raw.get("music_enabled", True)),
                    sfx_enabled=bool(raw.get("sfx_enabled", True)),
                    upgrades=upgrades,
                )
            except Exception:
                pass
        sd = SaveData()
        self.data = sd
        self.save()
        return sd

    def save(self) -> None:
        try:
            self.path.write_text(json.dumps(asdict(self.data), indent=2), encoding="utf-8")
        except Exception:
            pass

    def record_run(self, score: int, coins: int, keys: int) -> bool:
        is_new_best = score > self.data.high_score
        if is_new_best:
            self.data.high_score = int(score)
        self.data.total_coins += max(0, int(coins))
        self.data.total_keys += max(0, int(keys))
        self.save()
        return is_new_best
