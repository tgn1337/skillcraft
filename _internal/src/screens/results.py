# SkillCraft – screens/results.py
from __future__ import annotations

import math
import time

import pygame

from achievements import Achievement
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
    FINGER_COLORS,
    SCREEN_H,
    SCREEN_W,
    XP_PER_LEVEL,
)
from game_state import SessionStats
from i18n import i18n
from keyboard_layout import KEYBOARD_ROWS_EN  # Английская клавиаутра
from keyboard_layout import KEYBOARD_ROWS_RU  # Русская клавиатура
from keyboard_layout import (
    KEY_FINGER,
    ROW_X_OFFSETS_UNITS,
    SPACE_ROW,
)
from ui_helpers import (
    Button,
    draw_bar,
    draw_rounded_rect,
    draw_sparkline,
    draw_text,
    get_font,
    lerp_color,
)

from .base import Screen

keyboards = {"en": KEYBOARD_ROWS_EN, "ru": KEYBOARD_ROWS_RU}

KEY_UNIT = 30
KEY_H = 24
KEY_GAP = 3
ROW_H = KEY_H + KEY_GAP
HEATMAP_W = int(15 * KEY_UNIT)


class ResultsScreen(Screen):
    def __init__(
        self,
        surf: pygame.Surface,
        state,
        session: SessionStats,
        levelled: bool = False,
        achievements: list[Achievement] | None = None,
    ) -> None:
        super().__init__(surf)
        self.state = state
        self.session = session
        self.levelled = levelled
        self.achievements = achievements or []
        self.t = 0.0
        self.reveal_t = 0.0

        self.btn_again = Button(
            pygame.Rect(60, SCREEN_H - 60, 180, 42),
            i18n.get("results.play_again"),
            C_SUCCESS,
            BG_DARK,
            16,
        )
        self.btn_menu = Button(
            pygame.Rect(260, SCREEN_H - 60, 180, 42),
            i18n.get("results.main_menu"),
            (40, 55, 90),
            C_TEXT,
            16,
        )
        self.btn_modes = Button(
            pygame.Rect(460, SCREEN_H - 60, 180, 42),
            i18n.get("results.missions"),
            (50, 35, 80),
            C_TEXT,
            16,
        )

        self._key_rects: dict[str, pygame.Rect] = {}
        self._hm_x = (SCREEN_W - HEATMAP_W) // 2
        self._hm_y = 315
        self._build_hm_rects()

    # -- Events ----------------------------------------------------------------

    def handle_events(self, events):
        for ev in events:
            if self.btn_again.handle_event(ev):
                return {"action": "mode_select"}
            if self.btn_menu.handle_event(ev):
                return {"action": "menu"}
            if self.btn_modes.handle_event(ev):
                return {"action": "mode_select"}
        return None

    def update(self, dt: float):
        self.t += dt
        self.reveal_t = min(1.0, self.reveal_t + dt * 0.6)

    # -- Drawing ---------------------------------------------------------------

    def draw(self):
        surf = self.surf
        surf.fill(BG)

        self._draw_header()
        self._draw_main_stats()
        self._draw_finger_breakdown()
        self._draw_heatmap()
        self._draw_sparkline_panel()
        self._draw_xp_bar()
        self._draw_achievements()

        self.btn_again.draw(surf)
        self.btn_menu.draw(surf)
        self.btn_modes.draw(surf)

        if self.levelled:
            self._draw_level_up_banner()

    # -- Header ----------------------------------------------------------------

    def _draw_header(self):
        surf = self.surf
        sess = self.session

        draw_text(
            surf,
            (
                i18n.get("results.mission_complete")
                if sess.mode != "free"
                else i18n.get("results.session_complete")
            ),
            SCREEN_W // 2,
            22,
            C_SUCCESS,
            22,
            bold=True,
            anchor="center",
        )
        draw_text(
            surf, sess.mission_name, SCREEN_W // 2, 50, C_DIM, 14, anchor="center"
        )

        grade, g_color = self._grade(sess.wpm, sess.accuracy)
        gf = get_font(52, bold=True)
        gs = gf.render(grade, True, g_color)
        surf.blit(gs, gs.get_rect(center=(SCREEN_W // 2, 85)))

    # -- Main stats ------------------------------------------------------------

    def _draw_main_stats(self):
        surf = self.surf
        sess = self.session
        stats = [
            (i18n.get("results.wpm"), f"{sess.wpm:.1f}", C_PRIMARY),
            (
                i18n.get("results.accuracy"),
                f"{sess.accuracy:.1f}%",
                C_SUCCESS if sess.accuracy >= 95 else C_WARN,
            ),
            (
                i18n.get("results.errors"),
                str(sess.errors),
                C_SUCCESS if sess.errors == 0 else C_ERROR,
            ),
            (i18n.get("results.duration"), f"{sess.duration:.0f}s", C_TEXT),
            (i18n.get("results.chars"), str(sess.chars_typed), C_TEXT),
            (i18n.get("results.xp_earned"), f"+{sess.xp_earned}", C_ACCENT),
        ]
        box_w = 120
        gap = 14
        total_w = len(stats) * box_w + (len(stats) - 1) * gap
        x0 = (SCREEN_W - total_w) // 2

        for i, (label, val, col) in enumerate(stats):
            reveal = min(1.0, max(0.0, self.reveal_t * 3 - i * 0.3))
            alpha = int(reveal * 255)
            x = x0 + i * (box_w + gap)
            r = pygame.Rect(x, 116, box_w, 64)

            s = pygame.Surface(r.size, pygame.SRCALPHA)
            s.fill((*BG_CARD, alpha))
            surf.blit(s, r.topleft)

            if reveal > 0:
                pygame.draw.rect(surf, (*col, alpha), r, 1, border_radius=7)
                draw_text(
                    surf, label, r.centerx, r.y + 8, (*C_DIM[:3],), 10, anchor="center"
                )
                draw_text(
                    surf,
                    val,
                    r.centerx,
                    r.centery + 6,
                    col,
                    18,
                    bold=True,
                    anchor="center",
                )

    # -- Finger breakdown ------------------------------------------------------

    def _draw_finger_breakdown(self):
        surf = self.surf
        sess = self.session
        if not sess.finger_errors:
            return

        x0, y0 = 40, 210
        draw_text(
            surf,
            i18n.get("results.finger_error_breakdown"),
            x0,
            y0,
            C_DIM,
            13,
            bold=True,
        )

        fingers = list(FINGER_COLORS.keys())
        max_err = max(sess.finger_errors.values(), default=1)

        for i, finger in enumerate(fingers):
            err = sess.finger_errors.get(finger, 0)
            fc = FINGER_COLORS[finger]
            fy = y0 + 22 + i * 22
            draw_text(surf, i18n.get(f"game.{finger}"), x0, fy, fc, 12)
            bar = pygame.Rect(x0 + 120, fy + 2, 140, 14)
            draw_bar(surf, bar, err / max(max_err, 1), fc, (25, 35, 55), 4)
            draw_text(surf, str(err), x0 + 266, fy, C_TEXT if err > 0 else C_DIM, 12)

    # -- Error heatmap ---------------------------------------------------------

    def _build_hm_rects(self):
        x0, y0 = self._hm_x, self._hm_y
        for ri, row in enumerate(keyboards[i18n.current_language]):
            x = x0 + int(ROW_X_OFFSETS_UNITS[ri] * KEY_UNIT)
            y = y0 + ri * ROW_H
            for kid, _disp, wu in row:
                w = int(wu * KEY_UNIT) - KEY_GAP
                self._key_rects[kid] = pygame.Rect(x, y, w, KEY_H)
                x += int(wu * KEY_UNIT)
        sw = int(10 * KEY_UNIT) - KEY_GAP
        sx = x0 + (int(15 * KEY_UNIT) - sw) // 2
        sy = y0 + 4 * ROW_H
        self._key_rects["space"] = pygame.Rect(sx, sy, sw, KEY_H)

    def _draw_heatmap(self):
        surf = self.surf
        sess = self.session
        errs = sess.key_errors
        max_e = max(errs.values(), default=1)

        draw_text(
            surf,
            i18n.get("game.error_heatmap"),
            self._hm_x,
            self._hm_y - 20,
            C_DIM,
            13,
            bold=True,
        )

        all_rows = keyboards[i18n.current_language] + [SPACE_ROW]
        f_sm = get_font(8, mono=True)
        for row in all_rows:
            for kid, disp, _ in row:
                if kid not in self._key_rects:
                    continue
                r = self._key_rects[kid]
                e = errs.get(kid, 0)
                t = min(1.0, e / max(max_e, 1))
                base = lerp_color((25, 60, 35), (180, 30, 30), t)
                border = lerp_color((40, 80, 50), (220, 50, 50), t)
                pygame.draw.rect(surf, base, r, border_radius=4)
                pygame.draw.rect(surf, border, r, 1, border_radius=4)

                lc = (255, 255, 255) if t > 0.5 else (120, 180, 120)
                label = f_sm.render(disp.upper(), True, lc)
                surf.blit(label, label.get_rect(center=r.center))

                if e > 0:
                    ec = f_sm.render(str(e), True, (255, 220, 100))
                    surf.blit(ec, (r.x + 2, r.y + 1))

    # -- WPM sparkline ---------------------------------------------------------

    def _draw_sparkline_panel(self):
        surf = self.surf
        hist = self.session.wpm_history
        if len(hist) < 4:
            return

        panel = pygame.Rect(40, 428, 340, 90)
        draw_rounded_rect(surf, BG_CARD, panel, 8, (40, 55, 80), 1)
        draw_text(surf, "Speed over time", panel.x + 10, panel.y + 6, C_DIM, 11)
        inner = panel.inflate(-20, -24)
        inner.y += 10
        draw_sparkline(surf, inner, hist, C_PRIMARY)

        lo, hi = min(hist), max(hist)
        draw_text(surf, f"{lo:.0f}", panel.x + 6, panel.bottom - 16, C_DIM, 10)
        draw_text(surf, f"{hi:.0f}", panel.x + 6, panel.y + 16, C_PRIMARY, 10)

    # -- XP bar ----------------------------------------------------------------

    def _draw_xp_bar(self):
        surf = self.surf
        state = self.state
        bar = pygame.Rect(40, SCREEN_H - 98, SCREEN_W - 80, 18)
        draw_rounded_rect(surf, BG_CARD, bar, 5, (40, 55, 80), 1)

        prog = min(state.level_progress() * self.reveal_t, 1.0)
        draw_bar(surf, bar, prog, C_ACCENT, (25, 35, 60), 5)

        draw_text(
            surf,
            f"Level {state.level}  ·  {state.xp_in_level()} / {XP_PER_LEVEL} XP",
            bar.centerx,
            bar.y - 14,
            C_DIM,
            12,
            anchor="center",
        )

    # -- Achievements ----------------------------------------------------------

    def _draw_achievements(self):
        if not self.achievements:
            return
        surf = self.surf
        y = 432
        draw_text(
            surf,
            i18n.get("results.achievements_unlocked"),
            SCREEN_W - 340,
            y,
            C_ACCENT,
            13,
            bold=True,
        )
        for i, ach in enumerate(self.achievements[:4]):
            ay = y + 22 + i * 30
            draw_text(
                surf,
                f"{ach.icon} {i18n.get(f"ach.{ach.id}")} ",
                SCREEN_W - 340,
                ay,
                C_TEXT,
                13,
            )
            draw_text(surf, f"+{ach.xp_reward} XP", SCREEN_W - 120, ay, C_ACCENT, 12)

    # -- Level up banner -------------------------------------------------------

    def _draw_level_up_banner(self):
        surf = self.surf
        pulse = abs(math.sin(self.t * 2))
        a = int(180 + 75 * pulse)
        ov = pygame.Surface((SCREEN_W, 70), pygame.SRCALPHA)
        ov.fill((20, 0, 50, 160))
        surf.blit(ov, (0, SCREEN_H // 2 - 35))
        draw_text(
            surf,
            f"⭐  LEVEL UP!  Now Level {self.state.level}  ⭐",
            SCREEN_W // 2,
            SCREEN_H // 2,
            (*C_WARN[:3],),
            26,
            bold=True,
            anchor="center",
        )

    # -- Grade -----------------------------------------------------------------

    @staticmethod
    def _grade(wpm: float, acc: float) -> tuple[str, tuple]:
        if acc >= 99 and wpm >= 80:
            return "S+", C_ACCENT
        if acc >= 97 and wpm >= 60:
            return "S", C_SUCCESS
        if acc >= 94 and wpm >= 45:
            return "A", C_PRIMARY
        if acc >= 90 and wpm >= 30:
            return "B", C_WARN
        if acc >= 85:
            return "C", C_ORANGE
        return "D", C_ERROR
