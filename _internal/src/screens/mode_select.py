# SkillCraft – screens/mode_select.py
from __future__ import annotations

import pygame

from config import (
    BG,
    BG_CARD,
    BG_DARK,
    C_ACCENT,
    C_DIM,
    C_ERROR,
    C_ORANGE,
    C_PRIMARY,
    C_SEC,
    C_SUCCESS,
    C_TEXT,
    C_WARN,
    SCREEN_H,
    SCREEN_W,
)
from i18n import i18n
from texts import CATEGORY_ICONS, MISSIONS
from ui_helpers import (
    Button,
    IconButton,
    draw_rounded_rect,
    draw_text,
    get_font,
    lerp_color,
)

from .base import Screen

MODE_COLORS = {
    "sprint": C_PRIMARY,
    "survival": C_ERROR,
    "mission": C_SUCCESS,
}
MODE_ICONS = {
    "sprint": "⚡",
    "survival": "☠",
    "mission": "🎯",
}

DIFF_STARS = {1: "★☆☆☆☆", 2: "★★☆☆☆", 3: "★★★☆☆", 4: "★★★★☆", 5: "★★★★★"}


class ModeSelectScreen(Screen):
    def __init__(self, surf: pygame.Surface, state) -> None:
        super().__init__(surf)
        self.state = state
        self.selected_mode: str | None = None
        self.hovered_mission: int = -1
        self.scroll_y: int = 0

        self.btn_back = Button(
            pygame.Rect(20, 16, 90, 36), i18n.get("btn.back"), (40, 55, 90), C_TEXT, 14
        )

        self.mode_btns: list[Button] = []
        modes = ["sprint", "survival", "mission"]
        for i, m in enumerate(modes):
            x = 60 + i * 280
            btn = Button(
                pygame.Rect(x, 90, 240, 80),
                MODE_ICONS[m] + "  " + i18n.get(f"selector.{m}"),
                (20, 28, 50),
                C_TEXT,
                17,
            )
            self.mode_btns.append(btn)

        self.btn_free = Button(
            pygame.Rect(SCREEN_W // 2 - 110, 185, 220, 40),
            i18n.get("selector.free"),
            (30, 70, 50),
            C_SUCCESS,
            15,
        )

        self._font = get_font(14)
        self._font_sm = get_font(12)

    # -- Events ----------------------------------------------------------------

    def handle_events(self, events):
        for ev in events:
            if self.btn_back.handle_event(ev):
                return {"action": "menu"}
            if self.btn_free.handle_event(ev):
                return {"action": "play", "mode": "free", "mission_idx": 0}

            for i, btn in enumerate(self.mode_btns):
                if btn.handle_event(ev):
                    self.selected_mode = ["sprint", "survival", "mission"][i]

            if ev.type == pygame.MOUSEMOTION:
                my = ev.pos[1]
                self.hovered_mission = -1
                for idx in range(len(MISSIONS)):
                    r = self._mission_rect(idx)
                    if r.collidepoint(ev.pos):
                        self.hovered_mission = idx

            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                for idx, m in enumerate(MISSIONS):
                    if self.selected_mode and m.mode != self.selected_mode:
                        continue
                    r = self._mission_rect(idx)
                    if r.collidepoint(ev.pos):
                        return {"action": "play", "mode": m.mode, "mission_idx": idx}

            if ev.type == pygame.MOUSEWHEEL:
                self.scroll_y = max(0, self.scroll_y - ev.y * 30)

        return None

    def update(self, dt):
        pass

    # -- Drawing ---------------------------------------------------------------

    def draw(self):
        surf = self.surf
        surf.fill(BG)

        draw_text(
            surf,
            i18n.get("selector"),
            SCREEN_W // 2,
            50,
            C_TEXT,
            26,
            bold=True,
            anchor="center",
        )

        modes = ["sprint", "survival", "mission"]
        for i, (btn, mode) in enumerate(zip(self.mode_btns, modes)):
            is_sel = self.selected_mode == mode
            col = MODE_COLORS[mode]
            btn.color = tuple(int(c * (0.9 if is_sel else 0.25)) for c in col)
            btn.text_color = (255, 255, 255)
            btn.draw(surf)

            desc_col = col if is_sel else C_DIM
            draw_text(
                surf,
                i18n.get(f"selector.{mode}_desc"),
                btn.rect.centerx,
                btn.rect.bottom - 18,
                desc_col,
                12,
                anchor="center",
            )

            if is_sel:
                pygame.draw.rect(surf, col, btn.rect, 2, border_radius=8)

        self.btn_free.draw(surf)
        self.btn_back.draw(surf)

        self._draw_mission_list()

    def _draw_mission_list(self):
        surf = self.surf
        list_rect = pygame.Rect(40, 240, SCREEN_W - 80, SCREEN_H - 260)
        surf.set_clip(list_rect)

        y_start = list_rect.top - self.scroll_y
        visible = [
            m
            for m in MISSIONS
            if self.selected_mode is None or m.mode == self.selected_mode
        ]

        if not visible:
            surf.set_clip(None)
            draw_text(
                surf,
                "Select a mode above to see missions",
                SCREEN_W // 2,
                380,
                C_DIM,
                15,
                anchor="center",
            )
            return

        for idx, m in enumerate(visible):
            real_idx = MISSIONS.index(m)
            r = self._mission_rect(real_idx)
            if r.bottom < list_rect.top or r.top > list_rect.bottom:
                continue

            hover = self.hovered_mission == real_idx
            bg = (25, 35, 60) if hover else BG_CARD
            mc = MODE_COLORS.get(m.mode, C_PRIMARY)
            draw_rounded_rect(
                surf, bg, r, 8, mc if hover else (40, 55, 80), 1 if not hover else 2
            )

            stripe = pygame.Rect(r.x, r.y, 4, r.height)
            pygame.draw.rect(surf, mc, stripe, border_radius=2)

            cat_icon = CATEGORY_ICONS.get(m.category, "•")
            draw_text(surf, cat_icon, r.x + 18, r.y + 14, mc, 18)
            
            draw_text(
                surf,
                i18n.get(f"mission.{m.id}.title"),
                r.x + 40,
                r.y + 10,
                C_TEXT,
                15,
                bold=True,
            )
            draw_text(
                surf,
                i18n.get(f"mission.{m.id}.subtitle"),
                r.x + 40,
                r.y + 30,
                C_DIM,
                12,
            )

            stars = DIFF_STARS.get(m.difficulty, "")
            star_col = [C_SUCCESS, C_SUCCESS, C_WARN, C_ORANGE, C_ERROR][
                m.difficulty - 1
            ]
            draw_text(surf, stars, r.right - 180, r.y + 10, star_col, 12)

            draw_text(
                surf,
                f"{i18n.get("selector.target")}: {m.target_wpm} {i18n.get("selector.wpm")}",
                r.right - 120,
                r.y + 30,
                C_DIM,
                11,
            )
            draw_text(
                surf,
                f"+{m.xp_reward} XP",
                r.right - 60,
                r.y + 10,
                C_ACCENT,
                12,
                bold=True,
            )

            if m.id in self.state.completed_missions:
                draw_text(surf, "✓", r.right - 22, r.y + 12, C_SUCCESS, 16, bold=True)

        surf.set_clip(None)

        total_h = len(visible) * 60
        if total_h > list_rect.height:
            sb_h = max(30, int(list_rect.height**2 / total_h))
            sb_y = list_rect.top + int(self.scroll_y / total_h * list_rect.height)
            sb = pygame.Rect(SCREEN_W - 14, sb_y, 6, sb_h)
            draw_rounded_rect(surf, (50, 70, 100), sb, 3)

    def _mission_rect(self, mission_idx: int) -> pygame.Rect:
        visible = [
            i
            for i, m in enumerate(MISSIONS)
            if self.selected_mode is None or m.mode == self.selected_mode
        ]
        if mission_idx not in visible:
            return pygame.Rect(-9999, -9999, 0, 0)
        pos = visible.index(mission_idx)
        x = 40
        y = 240 + pos * 60 - self.scroll_y
        return pygame.Rect(x, y, SCREEN_W - 80, 54)
