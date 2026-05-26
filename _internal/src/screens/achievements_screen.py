# SkillCraft – screens/achievements_screen.py
from __future__ import annotations

import math

import pygame

from achievements import ACHIEVEMENTS
from config import (
    BG,
    BG_CARD,
    C_ACCENT,
    C_DIM,
    C_ERROR,
    C_PRIMARY,
    C_SUCCESS,
    C_TEXT,
    C_WARN,
    SCREEN_H,
    SCREEN_W,
)
from i18n import i18n
from ui_helpers import (
    Button,
    draw_bar,
    draw_rounded_rect,
    draw_text,
    get_font,
    lerp_color,
)

from .base import Screen

COLS = 3
CARD_W = 370
CARD_H = 76
GAP_X = 20
GAP_Y = 14
GRID_X = (SCREEN_W - (COLS * CARD_W + (COLS - 1) * GAP_X)) // 2
GRID_Y = 90


class AchievementsScreen(Screen):
    def __init__(self, surf: pygame.Surface, state) -> None:
        super().__init__(surf)
        self.state = state
        self.t = 0.0
        self.scroll = 0

        self.btn_back = Button(
            pygame.Rect(20, 14, 90, 36), i18n.get("btn.back"), (40, 55, 90), C_TEXT, 14
        )

        unlocked = set(state.unlocked_achievements)
        self.unlocked_count = len(unlocked)
        self.total_count = len(ACHIEVEMENTS)

        # Сортируем достижения так, чтобы открытые были в начале списка, а закрытые – в конце
        self.ordered = [a for a in ACHIEVEMENTS if a.id in unlocked] + [
            a for a in ACHIEVEMENTS if a.id not in unlocked
        ]

    # -- Events ----------------------------------------------------------------

    def handle_events(self, events):
        for ev in events:
            if self.btn_back.handle_event(ev):
                return {"action": "menu"}
            if ev.type == pygame.MOUSEWHEEL:
                rows = math.ceil(len(self.ordered) / COLS)
                max_scroll = max(0, rows * (CARD_H + GAP_Y) - (SCREEN_H - GRID_Y - 20))
                self.scroll = max(0, min(max_scroll, self.scroll - ev.y * 30))
        return None

    def update(self, dt):
        self.t += dt

    # -- Drawing ---------------------------------------------------------------

    def draw(self):
        surf = self.surf
        surf.fill(BG)

        # Header
        draw_text(
            surf,
            i18n.get("ach"),
            SCREEN_W // 2,
            20,
            C_ACCENT,
            24,
            bold=True,
            anchor="center",
        )

        prog_bar = pygame.Rect(SCREEN_W // 2 - 180, 50, 360, 12)
        draw_bar(
            surf,
            prog_bar,
            self.unlocked_count / max(self.total_count, 1),
            C_ACCENT,
            (30, 40, 60),
            6,
        )
        draw_text(
            surf,
            f"{self.unlocked_count} / {self.total_count} {i18n.get('ach.opened')}",
            SCREEN_W // 2,
            70,
            C_DIM,
            12,
            anchor="center",
        )

        self.btn_back.draw(surf)

        # Grid clip
        clip = pygame.Rect(0, GRID_Y, SCREEN_W, SCREEN_H - GRID_Y)
        surf.set_clip(clip)

        unlocked_set = set(self.state.unlocked_achievements)
        for i, ach in enumerate(self.ordered):
            col_i = i % COLS
            row_i = i // COLS
            x = GRID_X + col_i * (CARD_W + GAP_X)
            y = GRID_Y + row_i * (CARD_H + GAP_Y) - self.scroll

            if y + CARD_H < GRID_Y or y > SCREEN_H:
                continue

            is_unlocked = ach.id in unlocked_set
            self._draw_card(surf, ach, x, y, is_unlocked)

        surf.set_clip(None)

    def _draw_card(self, surf, ach, x, y, is_unlocked):
        r = pygame.Rect(x, y, CARD_W, CARD_H)

        if is_unlocked:
            bg = (22, 36, 58)
            border = C_ACCENT
            text_c = C_TEXT
            xp_c = C_ACCENT
        else:
            bg = (12, 18, 32)
            border = (40, 50, 70)
            text_c = C_DIM
            xp_c = (60, 70, 90)

        draw_rounded_rect(surf, bg, r, 8, border, 1)

        # Icon box
        icon_r = pygame.Rect(r.x + 10, r.y + 10, 54, 54)
        icon_bg = (30, 45, 70) if is_unlocked else (18, 25, 40)
        draw_rounded_rect(
            surf, icon_bg, icon_r, 6, (C_ACCENT if is_unlocked else (40, 50, 70)), 1
        )
        # Icon (emoji or text)
        draw_text(
            surf,
            ach.icon,
            icon_r.centerx,
            icon_r.centery,
            C_TEXT if is_unlocked else (60, 70, 90),
            22,
            anchor="center",
        )

        # Name & description
        draw_text(
            surf, i18n.get(f"ach.{ach.id}"), r.x + 76, r.y + 14, text_c, 15, bold=True
        )
        draw_text(
            surf,
            i18n.get(f"ach.{ach.id}_desc"),
            r.x + 76,
            r.y + 34,
            C_DIM if not is_unlocked else (150, 170, 210),
            12,
        )

        # XP reward
        draw_text(
            surf,
            f"+{ach.xp_reward} {i18n.get('general.xp')}",
            r.right - 12,
            r.y + 14,
            xp_c,
            12,
            bold=True,
            anchor="topright",
        )

        # Иконка замка для закрытых достижений, галочка для открытых
        if not is_unlocked:
            draw_text(
                surf,
                "🔒",
                r.right - 14,
                r.bottom - 22,
                (60, 70, 90),
                14,
                anchor="topright",
            )
        else:
            draw_text(
                surf,
                "✓",
                r.right - 14,
                r.bottom - 22,
                C_SUCCESS,
                16,
                bold=True,
                anchor="topright",
            )
