#!/usr/bin/env python3
"""
SkillCraft: Immersive Typing Simulator
Pilot module — Speed Typing

Run:  python main.py
Deps: pip install pygame
"""

from __future__ import annotations

import os
import sys
import traceback

import pygame

ROOT_DIR = os.path.dirname(__file__)
SRC_DIR = os.path.join(ROOT_DIR, "src")
BIN_DIR = os.path.join(ROOT_DIR, "bin")

# Help Windows find the local DLLs and PYDs for this project.
os.environ["PATH"] = os.pathsep.join([BIN_DIR, os.environ.get("PATH", "")])

# Ensure local source modules and binary extensions are importable.
sys.path.insert(0, BIN_DIR)
sys.path.insert(0, SRC_DIR)

from config import BG, FPS, SCREEN_H, SCREEN_W, TITLE
from game_state import GameState
from i18n import i18n

# -- Lazy screen imports (avoids circular deps at startup) ---------------------


def _make_screen(name: str, surf: pygame.Surface, state: GameState, **kwargs):
    if name == "menu":
        from screens.menu import MenuScreen

        return MenuScreen(surf, state)
    if name == "mode_select":
        from screens.mode_select import ModeSelectScreen

        return ModeSelectScreen(surf, state)
    if name == "game":
        from screens.game import GameScreen

        return GameScreen(surf, state, kwargs["mode"], kwargs.get("mission_idx", 0))
    if name == "results":
        from screens.results import ResultsScreen

        return ResultsScreen(
            surf,
            state,
            kwargs["session"],
            kwargs.get("levelled", False),
            kwargs.get("achievements", []),
        )
    if name == "stats":
        from screens.stats import StatsScreen

        return StatsScreen(surf, state)
    if name == "achievements":
        from screens.achievements_screen import AchievementsScreen

        return AchievementsScreen(surf, state)
    raise ValueError(f"Unknown screen: {name}")


# -- Transition router ---------------------------------------------------------


def _route(transition: dict, surf: pygame.Surface, state: GameState):
    action = transition.get("action")

    if action == "quit":
        return None  # signal to exit

    if action == "menu":
        return _make_screen("menu", surf, state)

    if action == "mode_select":
        return _make_screen("mode_select", surf, state)

    if action == "play":
        return _make_screen(
            "game",
            surf,
            state,
            mode=transition["mode"],
            mission_idx=transition.get("mission_idx", 0),
        )

    if action == "results":
        return _make_screen(
            "results",
            surf,
            state,
            session=transition["session"],
            levelled=transition.get("levelled", False),
            achievements=transition.get("achievements", []),
        )

    if action == "stats":
        return _make_screen("stats", surf, state)

    if action == "achievements":
        return _make_screen("achievements", surf, state)

    return None


def _report_error(message: str) -> None:
    print(message)
    if sys.stdin and sys.stdin.isatty():
        try:
            input()
        except Exception:
            pass
    else:
        try:
            import ctypes

            ctypes.windll.user32.MessageBoxW(
                None, message, TITLE or "Ошибка", 0x00000010
            )
        except Exception:
            pass


def _handle_exception(exc_type, exc_value, exc_tb) -> None:
    traceback.print_exception(exc_type, exc_value, exc_tb)
    _report_error("\nПроизошла ошибка. Нажмите Enter для выхода...")


# -- Main loop -----------------------------------------------------------------


def _main() -> None:
    pygame.init()
    pygame.display.set_caption(TITLE)

    surf = pygame.display.set_mode((SCREEN_W, SCREEN_H))
    clock = pygame.time.Clock()
    state = GameState.load()

    # Загрузить язык из состояния
    if hasattr(state, "language") and state.language:
        i18n.set_language(state.language)

    current = _make_screen("menu", surf, state)

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        events = pygame.event.get()

        # Global quit
        for ev in events:
            if ev.type == pygame.QUIT:
                running = False

        if not running:
            break

        # Per-screen logic
        transition = current.handle_events(events)
        current.update(dt)
        current.draw()
        pygame.display.flip()

        # Handle screen transitions
        if transition:
            if transition.get("action") == "quit":
                running = False
            else:
                next_screen = _route(transition, surf, state)
                if next_screen is None:
                    running = False
                else:
                    current = next_screen

    state.save()
    pygame.quit()
    sys.exit(0)


def main() -> None:
    sys.excepthook = _handle_exception
    try:
        _main()
    except Exception:
        _handle_exception(*sys.exc_info())
        sys.exit(1)
    finally:
        try:
            pygame.quit()
        except Exception:
            pass


if __name__ == "__main__":
    main()
