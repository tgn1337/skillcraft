# SkillCraft – achievements.py
from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Callable

from i18n import i18n

if TYPE_CHECKING:
    from game_state import GameState, SessionStats


@dataclass
class Achievement:
    id: str
    icon: str
    xp_reward: int = 50
    check: Callable[["GameState", "SessionStats | None"], bool] | None = None


def _wpm_check(target: float) -> Callable[["GameState", "SessionStats | None"], bool]:
    """Check if target WPM is achieved."""

    def _c(state: "GameState", sess: "SessionStats | None" = None) -> bool:
        if sess and sess.wpm >= target:
            return True
        return state.best_wpm >= target

    return _c


ACHIEVEMENTS: list[Achievement] = [
    Achievement("first_steps", "🎯a", 25, lambda s, ss=None: s.total_sessions >= 1),
    Achievement("speed_20", "🐢", 30, _wpm_check(20)),
    Achievement("speed_30", "⚡", 50, _wpm_check(30)),
    Achievement("speed_50", "💼", 100, _wpm_check(50)),
    Achievement("speed_70", "🎹", 150, _wpm_check(70)),
    Achievement("speed_80", "🚀", 200, _wpm_check(80)),
    Achievement("speed_100", "🥷", 400, _wpm_check(100)),
    Achievement(
        "accuracy_100",
        "🎯",
        150,
        lambda s, ss=None: ss is not None and ss.accuracy >= 100,
    ),
    Achievement(
        "accuracy_99", "✨", 75, lambda s, ss=None: ss is not None and ss.accuracy >= 99
    ),
    Achievement("level_3", "⭐", 100, lambda s, ss=None: s.level >= 3),
    Achievement("level_5", "🌟", 200, lambda s, ss=None: s.level >= 5),
    Achievement("level_10", "💎", 500, lambda s, ss=None: s.level >= 10),
    Achievement("sessions_5", "📚", 60, lambda s, ss=None: s.total_sessions >= 5),
    Achievement("sessions_20", "🔥", 150, lambda s, ss=None: s.total_sessions >= 20),
    Achievement("sessions_50", "💪", 300, lambda s, ss=None: s.total_sessions >= 50),
    Achievement("chars_1k", "✍️", 40, lambda s, ss=None: s.total_chars >= 1000),
    Achievement("chars_10k", "📝", 150, lambda s, ss=None: s.total_chars >= 10000),
    Achievement("chars_100k", "🏆", 500, lambda s, ss=None: s.total_chars >= 100000),
    Achievement(
        "sprint_win",
        "🏎️",
        120,
        lambda s, ss=None: ss is not None and ss.mode == "sprint",
    ),
    Achievement(
        "survival_fin",
        "🛡️",
        120,
        lambda s, ss=None: ss is not None and ss.mode == "survival",
    ),
]


def check_achievements(
    state: "GameState", session: "SessionStats | None" = None
) -> list[Achievement]:
    """Return list of newly unlocked achievements."""
    newly: list[Achievement] = []
    for ach in ACHIEVEMENTS:
        if ach.id in state.unlocked_achievements:
            continue
        try:
            if ach.check and ach.check(state, session):
                state.unlocked_achievements.append(ach.id)
                newly.append(ach)
        except Exception:
            pass
    return newly


def get_achievement(ach_id: str) -> Achievement | None:
    for a in ACHIEVEMENTS:
        if a.id == ach_id:
            return a
    return None
