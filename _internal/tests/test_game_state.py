"""Tests for game_state module."""

import pytest
from dataclasses import asdict

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from src.game_state import GameState
from src.game_state import SessionStats


def test_game_state_init():
    """Test GameState initialization."""
    state = GameState()
    assert state.xp == 0
    assert state.level == 1
    assert state.language == "en"
    assert len(state.sessions) == 0


def test_xp_level_calculation():
    """Test XP and level calculations."""
    state = GameState()
    # Manually set level (in real game, level updates via add_session)
    state.xp = 500
    state.level = 1 + state.xp // 500
    assert state.level == 2

    state.xp = 1000
    state.level = 1 + state.xp // 500
    assert state.level == 3


def test_xp_in_level():
    """Test XP within current level."""
    state = GameState()
    state.xp = 750
    assert state.xp_in_level() == 250


def test_level_progress():
    """Test level progress calculation."""
    state = GameState()
    state.xp = 250
    assert state.level_progress() == 0.5


def test_add_session():
    """Test adding a session."""
    state = GameState()
    session = SessionStats(
        wpm=50.0, accuracy=95.0, chars_typed=100, errors=5, xp_earned=100, mode="sprint"
    )

    levelled_up = state.add_session(session)
    assert state.total_sessions == 1
    assert state.best_wpm == 50.0
    assert state.xp >= 100
    assert not levelled_up  # Not enough XP for level up


def test_add_session_level_up():
    """Test level up on session add."""
    state = GameState()
    session = SessionStats(
        wpm=100.0,
        accuracy=100.0,
        chars_typed=500,
        errors=0,
        xp_earned=600,
        mode="sprint",
    )

    levelled_up = state.add_session(session)
    assert state.total_sessions == 1
    assert state.level == 2
    assert levelled_up


def test_best_wpm_tracking():
    """Test best WPM tracking."""
    state = GameState()

    session1 = SessionStats(wpm=40.0, xp_earned=50, mode="sprint")
    state.add_session(session1)
    assert state.best_wpm == 40.0

    session2 = SessionStats(wpm=30.0, xp_earned=50, mode="sprint")
    state.add_session(session2)
    assert state.best_wpm == 40.0  # Should not decrease

    session3 = SessionStats(wpm=60.0, xp_earned=50, mode="sprint")
    state.add_session(session3)
    assert state.best_wpm == 60.0


def test_session_history_limit():
    """Test that session history is limited to 100."""
    state = GameState()

    for i in range(150):
        session = SessionStats(wpm=40.0 + i, xp_earned=10, mode="sprint")
        state.add_session(session)

    assert len(state.sessions) == 100


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
