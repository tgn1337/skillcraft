# SkillCraft – screens/base.py
from __future__ import annotations

import pygame


class Screen:
    def __init__(self, surf: pygame.Surface) -> None:
        self.surf = surf

    def handle_events(self, events: list[pygame.event.Event]) -> dict | None:
        return None

    def update(self, dt: float) -> None:
        pass

    def draw(self) -> None:
        pass
