# SkillCraft – keyboard_widget.py
from __future__ import annotations

import pygame

from config import BG_DARK, C_ERROR, C_TEXT, FINGER_COLORS
from constants import KEY_GAP, KEY_HEIGHT, KEY_UNIT, PRESSED_KEY_FADE_TIME, ROW_STRIDE
from i18n import i18n
from keyboard_layout import (
    KEY_FINGER,
    KEYBOARD_ROWS_EN,
    KEYBOARD_ROWS_RU,
    ROW_X_OFFSETS_UNITS,
    SPACE_ROW,
)
from ui_helpers import get_font, lerp_color

keyboards = {"en": KEYBOARD_ROWS_EN, "ru": KEYBOARD_ROWS_RU}


class KeyboardWidget:

    def __init__(
        self, x: int, y: int, error_counts: dict[str, int] | None = None
    ) -> None:
        self.origin_x = x
        self.origin_y = y
        self.error_counts: dict[str, int] = error_counts or {}

        self.pressed_key: str | None = None
        self.pressed_timer: float = 0.0

        self.target_key: str | None = None
        self.keyboard = keyboards[i18n.current_language]

        self._font_sm = get_font(11, mono=True)
        self._rects: dict[str, pygame.Rect] = {}
        self._build_rects()

    # -- Build key rects -------------------------------------------------------

    def _build_rects(self) -> None:
        x0, y0 = self.origin_x, self.origin_y
        for row_idx, row in enumerate(self.keyboard):
            x = x0 + int(ROW_X_OFFSETS_UNITS[row_idx] * KEY_UNIT)
            y = y0 + row_idx * ROW_STRIDE
            for kid, _disp, w_units in row:
                w = int(w_units * KEY_UNIT) - KEY_GAP
                self._rects[kid] = pygame.Rect(x, y, w, KEY_HEIGHT)
                x += int(w_units * KEY_UNIT)

        total_w = int(15 * KEY_UNIT)
        space_w = int(10 * KEY_UNIT) - KEY_GAP
        space_x = x0 + (total_w - space_w) // 2
        space_y = y0 + 4 * ROW_STRIDE
        self._rects["space"] = pygame.Rect(space_x, space_y, space_w, KEY_HEIGHT)

    # -- Public API ------------------------------------------------------------

    def set_target(self, char: str) -> None:
        """Highlight the next key to press."""
        self.target_key = self._char_to_kid(char)

    def flash_key(self, char: str) -> None:
        """Briefly flash a key as pressed."""
        self.pressed_key = self._char_to_kid(char)
        self.pressed_timer = PRESSED_KEY_FADE_TIME

    def update(self, dt: float) -> None:
        if self.pressed_timer > 0:
            self.pressed_timer = max(0.0, self.pressed_timer - dt)
            if self.pressed_timer <= 0:
                self.pressed_key = None

    # -- Drawing ---------------------------------------------------------------

    def draw(self, surf: pygame.Surface) -> None:
        max_errors = max(self.error_counts.values(), default=1)
        all_rows = self.keyboard + [SPACE_ROW]
        for row in all_rows:
            for kid, disp, _w in row:
                if kid not in self._rects:
                    continue
                rect = self._rects[kid]
                finger = KEY_FINGER.get(kid)
                f_color = (
                    FINGER_COLORS.get(finger, (100, 100, 120))
                    if finger
                    else (80, 80, 100)
                )

                # -- Base dim colour -------------------------------------------
                key_color = tuple(max(0, int(c * 0.22)) for c in f_color)

                # -- Error overlay ---------------------------------------------
                err = self.error_counts.get(kid, 0)
                if err > 0:
                    t = min(1.0, err / max(max_errors, 1))
                    err_col = (int(180 * t), int(20 * t), int(20 * t))
                    key_color = lerp_color(key_color, err_col, t * 0.7)

                border_color = tuple(int(c * 0.45) for c in f_color)
                border_w = 1

                # -- Target key ------------------------------------------------
                is_target = kid == self.target_key
                if is_target:
                    key_color = tuple(int(c * 0.75) for c in f_color)
                    border_color = (255, 255, 255)
                    border_w = 2

                # -- Pressed flash ---------------------------------------------
                is_pressed = kid == self.pressed_key and self.pressed_timer > 0
                if is_pressed:
                    alpha = self.pressed_timer / 0.25
                    key_color = lerp_color(key_color, f_color, alpha)
                    border_color = (255, 255, 255)
                    border_w = 2

                # -- Draw key body ---------------------------------------------
                pygame.draw.rect(surf, key_color, rect, border_radius=5)
                pygame.draw.rect(surf, border_color, rect, border_w, border_radius=5)

                # -- Glow for target --------------------------------------------
                if is_target:
                    glow = pygame.Surface(
                        (rect.width + 12, rect.height + 12), pygame.SRCALPHA
                    )
                    gc = (*f_color, 60)
                    pygame.draw.rect(glow, gc, glow.get_rect(), border_radius=8)
                    surf.blit(glow, (rect.x - 6, rect.y - 6))
                    # redraw on top
                    pygame.draw.rect(surf, key_color, rect, border_radius=5)
                    pygame.draw.rect(
                        surf, border_color, rect, border_w, border_radius=5
                    )

                # -- Label -----------------------------------------------------
                label_col = (
                    (255, 255, 255)
                    if (is_target or is_pressed)
                    else tuple(int(c * 0.9) for c in f_color)
                )
                label = self._font_sm.render(disp, True, label_col)
                lrect = label.get_rect(center=rect.center)
                surf.blit(label, lrect)

    # -- Heatmap legend --------------------------------------------------------

    def draw_legend(self, surf: pygame.Surface, x: int, y: int) -> None:
        font = get_font(12)
        text = font.render(i18n.get("game.error_heatmap"), True, (120, 140, 180))
        surf.blit(text, (x, y))
        # gradient bar
        bar_rect = pygame.Rect(x, y + 18, 80, 8)
        for i in range(80):
            t = i / 80
            c = lerp_color((30, 100, 50), (220, 40, 40), t)
            pygame.draw.line(surf, c, (x + i, y + 18), (x + i, y + 26))
        pygame.draw.rect(surf, (80, 90, 110), bar_rect, 1)
        lo = font.render("OK", True, (80, 160, 80))
        hi = font.render("!", True, (220, 50, 50))
        surf.blit(lo, (x, y + 30))
        surf.blit(hi, (x + 72, y + 30))

    # -- Internal helpers ------------------------------------------------------

    @staticmethod
    def _char_to_kid(char: str) -> str:
        if char == " ":
            return "space"
        if char == "\n":
            return "enter"
        if char == "\t":
            return "tab"
        return char.lower()

    @property
    def total_height(self) -> int:
        return 5 * ROW_STRIDE + KEY_HEIGHT

    @property
    def total_width(self) -> int:
        return int(15 * KEY_UNIT)
