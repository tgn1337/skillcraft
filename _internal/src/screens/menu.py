# SkillCraft – screens/menu.py
from __future__ import annotations

import math
import time

import pygame

from achievements import ACHIEVEMENTS, get_achievement
from config import (
    BG,
    BG_CARD,
    C_ACCENT,
    C_DIM,
    C_PRIMARY,
    C_SEC,
    C_SUCCESS,
    C_TEXT,
    C_WARN,
    FINGER_COLORS,
    SCREEN_H,
    SCREEN_W,
    XP_PER_LEVEL,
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


class MenuScreen(Screen):
    def __init__(self, surf: pygame.Surface, state) -> None:
        super().__init__(surf)
        self.state = state
        self.t = 0.0

        W, H = SCREEN_W, SCREEN_H

        # Кнопки основного меню
        self.btn_play = Button(
            pygame.Rect(W // 2 - 130, 340, 260, 52),
            i18n.get("btn.play"),
            C_PRIMARY,
            (10, 14, 26),
            20,
        )
        self.btn_stats = Button(
            pygame.Rect(W // 2 - 130, 404, 125, 44),
            i18n.get("btn.stats"),
            (40, 55, 90),
            C_TEXT,
            16,
        )
        self.btn_ach = Button(
            pygame.Rect(W // 2 + 5, 404, 125, 44),
            i18n.get("btn.achievements"),
            (40, 55, 90),
            C_TEXT,
            16,
        )
        self.btn_quit = Button(
            pygame.Rect(W - 110, H - 50, 90, 34),
            i18n.get("btn.quit"),
            (50, 30, 30),
            (220, 100, 100),
            14,
        )
        self.btn_lang = Button(
            pygame.Rect(W - 110, 20, 100, 36),
            i18n.get("btn.lang"),
            (40, 55, 90),
            C_TEXT,
            13,
        )

        self._last_achs = [
            get_achievement(aid) for aid in state.unlocked_achievements[-3:]
        ]

    # -- Events ----------------------------------------------------------------

    def handle_events(self, events):
        for ev in events:
            # Проверка кнопки смены языка
            if self.btn_lang.handle_event(ev):
                self._toggle_language()
                return None

            if self.btn_play.handle_event(ev):
                return {"action": "mode_select"}
            if self.btn_stats.handle_event(ev):
                return {"action": "stats"}
            if self.btn_ach.handle_event(ev):
                return {"action": "achievements"}
            if self.btn_quit.handle_event(ev):
                return {"action": "quit"}
        return None

    def _toggle_language(self):
        """Переключить язык и обновить кнопки"""
        current = i18n.get_language()
        new_lang = "ru" if current == "en" else "en"
        i18n.set_language(new_lang)

        # Сохраняем выбор языка в состояние игры
        if hasattr(self.state, "language"):
            self.state.language = new_lang
            self.state.save()

        # Обновляем текст кнопок
        self.btn_play.label = i18n.get("btn.play")
        self.btn_stats.label = i18n.get("btn.stats")
        self.btn_ach.label = i18n.get("btn.achievements")
        self.btn_quit.label = i18n.get("btn.quit")
        self.btn_lang.label = i18n.get("btn.lang")

    def update(self, dt):
        self.t += dt

    # -- Drawing ---------------------------------------------------------------

    def draw(self):
        surf = self.surf
        surf.fill(BG)
        self._draw_background_fx()
        self._draw_title()
        self._draw_player_card()
        self._draw_recent_achievements()
        self.btn_play.draw(surf)
        self.btn_stats.draw(surf)
        self.btn_ach.draw(surf)
        self.btn_lang.draw(surf)
        self.btn_quit.draw(surf)
        self._draw_version()

    # -- Private drawing helpers -----------------------------------------------

    def _draw_background_fx(self):
        surf = self.surf
        for col_i in range(20):
            x = col_i * 64
            alpha = int(20 + 10 * math.sin(self.t * 0.5 + col_i * 0.3))
            color = (0, int(alpha), int(alpha * 2))
            pygame.draw.line(surf, color, (x, 0), (x, SCREEN_H))
        for row_i in range(12):
            y = row_i * 60
            alpha = int(20 + 10 * math.sin(self.t * 0.4 + row_i * 0.5))
            color = (0, int(alpha), int(alpha * 2))
            pygame.draw.line(surf, color, (0, y), (SCREEN_W, y))

        for i in range(12):
            phase = self.t * 0.6 + i * 0.9
            x = int((math.sin(phase * 1.1) * 0.4 + 0.5) * SCREEN_W)
            y = int((math.sin(phase * 0.7 + 1) * 0.4 + 0.5) * SCREEN_H)
            r = int(2 + math.sin(phase * 1.3) * 1.5)
            alpha = int(60 + 40 * math.sin(phase))
            idx = i % len(FINGER_COLORS)
            c = list(FINGER_COLORS.values())[idx]
            s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*c, alpha), (r, r), r)
            surf.blit(s, (x - r, y - r))

    def _draw_title(self):
        surf = self.surf
        cx = SCREEN_W // 2

        glow = pygame.Surface((600, 100), pygame.SRCALPHA)
        for r in range(50, 0, -1):
            a = int(40 * (1 - r / 50) * (0.7 + 0.3 * math.sin(self.t * 1.5)))
            pygame.draw.ellipse(
                glow, (*C_PRIMARY, a), (300 - r * 3, 50 - r, r * 6, r * 2)
            )
        surf.blit(glow, (cx - 300, 80))

        f_big = get_font(56, bold=True)
        f_sub = get_font(18)

        title_surf = f_big.render("SKILLCRAFT", True, C_PRIMARY)
        surf.blit(title_surf, title_surf.get_rect(center=(cx, 130)))

        subtitle = i18n.get("menu.subtitle")
        sub = f_sub.render(subtitle, True, C_DIM)
        surf.blit(sub, sub.get_rect(center=(cx, 170)))

        uw = int(200 + 50 * math.sin(self.t * 1.2))
        y = 185
        pygame.draw.line(surf, C_SEC, (cx - uw // 2, y), (cx + uw // 2, y), 2)

    def _draw_player_card(self):
        surf = self.surf
        state = self.state

        card = pygame.Rect(SCREEN_W // 2 - 200, 210, 400, 110)
        draw_rounded_rect(surf, BG_CARD, card, 10, C_DIM, 1)

        badge = pygame.Rect(card.x + 14, card.y + 14, 52, 52)
        draw_rounded_rect(surf, C_SEC, badge, 8)
        draw_text(
            surf,
            str(state.level),
            badge.centerx,
            badge.centery,
            C_TEXT,
            24,
            bold=True,
            anchor="center",
        )
        draw_text(
            surf,
            i18n.get("menu.level"),
            badge.centerx,
            badge.bottom - 14,
            (180, 180, 220),
            9,
            anchor="center",
        )

        draw_text(surf, i18n.get("menu.agent"), card.x + 80, card.y + 16, C_DIM, 13)
        draw_text(
            surf,
            f"{i18n.get('menu.best_wpm')}: {state.best_wpm:.0f}  |  {i18n.get('menu.sessions')}: {state.total_sessions}",
            card.x + 80,
            card.y + 32,
            C_TEXT,
            14,
        )

        xp_bar = pygame.Rect(card.x + 80, card.y + 56, 300, 10)
        draw_bar(surf, xp_bar, state.level_progress(), C_SUCCESS, (30, 45, 60), 5)
        xp_txt = f"{i18n.get('menu.xp')} {state.xp_in_level()} / {XP_PER_LEVEL}"
        draw_text(surf, xp_txt, card.x + 80, card.y + 70, C_DIM, 12)

        chars_text = i18n.get("menu.chars_typed", state.total_chars)
        draw_text(surf, chars_text, card.x + 80, card.y + 88, C_DIM, 12)

    def _draw_recent_achievements(self):
        surf = self.surf
        if not self._last_achs:
            return
        draw_text(surf, i18n.get("menu.recent_achievements"), 60, 300, C_DIM, 13)
        for i, ach in enumerate(self._last_achs):
            if ach is None:
                continue
            y = 320 + i * 44
            box = pygame.Rect(52, y, 180, 36)
            draw_rounded_rect(surf, BG_CARD, box, 6, (50, 60, 80), 1)
            draw_text(surf, ach.icon, 70, y + 10, C_TEXT, 16)
            draw_text(
                surf, i18n.get(f"ach.{ach.id}"), 92, y + 11, C_TEXT, 13, bold=True
            )

    def _draw_version(self):
        draw_text(self.surf, i18n.get("menu.version"), 10, SCREEN_H - 20, C_DIM, 11)
