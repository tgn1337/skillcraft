# SkillCraft – game_state.py
from __future__ import annotations

import json
import logging
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Dict, List

logger = logging.getLogger(__name__)

SAVE_FILE = Path(__file__).parent.parent / "data" / "skillcraft_save.json"
XP_PER_LEVEL = 500


@dataclass
class SessionStats:
    wpm: float = 0.0
    accuracy: float = 0.0
    mode: str = ""
    mission_id: str = ""
    mission_name: str = ""
    chars_typed: int = 0
    errors: int = 0
    duration: float = 0.0
    timestamp: float = field(default_factory=time.time)
    key_errors: Dict[str, int] = field(default_factory=dict)
    finger_errors: Dict[str, int] = field(default_factory=dict)
    xp_earned: int = 0
    wpm_history: List[float] = field(default_factory=list)


@dataclass
class GameState:
    xp: int = 0
    level: int = 1
    total_chars: int = 0
    total_sessions: int = 0
    best_wpm: float = 0.0
    language: str = "en"  # текущий язык игры
    unlocked_achievements: List[str] = field(default_factory=list)
    sessions: List[dict] = field(default_factory=list)
    completed_missions: List[str] = field(default_factory=list)

    # -- XP helpers ------------------------------------------------------------
    def xp_in_level(self) -> int:
        return self.xp % XP_PER_LEVEL

    def xp_for_next(self) -> int:
        return XP_PER_LEVEL

    def level_progress(self) -> float:
        return self.xp_in_level() / XP_PER_LEVEL

    # -- Add session result -----------------------------------------------------
    def add_session(self, sess: SessionStats) -> bool:
        """Returns True if player levelled up."""
        old_level = self.level
        self.xp += sess.xp_earned
        self.level = 1 + self.xp // XP_PER_LEVEL
        self.total_chars += sess.chars_typed
        self.total_sessions += 1
        if sess.wpm > self.best_wpm:
            self.best_wpm = sess.wpm
        self.sessions.append(asdict(sess))
        if len(self.sessions) > 100:
            self.sessions = self.sessions[-100:]
        return self.level > old_level

    # -- Persistence -----------------------------------------------------------
    def save(self) -> None:
        """Save game state to JSON file."""
        try:
            SAVE_FILE.parent.mkdir(parents=True, exist_ok=True)
            with open(SAVE_FILE, "w", encoding="utf-8") as f:
                json.dump(asdict(self), f, indent=2, ensure_ascii=False)
        except IOError as e:
            logger.error(f"Failed to save game state: {e}")
        except (TypeError, ValueError) as e:
            logger.error(f"JSON serialization error: {e}")

    @classmethod
    def load(cls) -> "GameState":
        """Load game state from JSON file or return default."""
        if not SAVE_FILE.exists():
            return cls()
        try:
            with open(SAVE_FILE, encoding="utf-8") as f:
                data = json.load(f)
            obj = cls()
            for k, v in data.items():
                if hasattr(obj, k):
                    setattr(obj, k, v)
            return obj
        except IOError as e:
            logger.error(f"Failed to load game state: {e}")
            return cls()
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing error: {e}")
            return cls()
