# SkillCraft – screens/stats.py
from __future__ import annotations

import math

import pygame

from base import Screen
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
)
from game_state import SessionStats
from i18n import i18n
from ui_helpers import (
    Button,
    draw_bar,
    draw_rounded_rect,
    draw_sparkline,
    draw_text,
    get_font,
    lerp_color,
)


class StatsScreen(Screen):
    def __init__(self, surf: pygame.Surface, state) -> None:
        super().__init__(surf)
        self.state = state
        self.t = 0.0
        self.scroll_y = 0

        self.btn_back = Button(
            pygame.Rect(20, 14, 90, 36), i18n.get("btn.back"), (40, 55, 90), C_TEXT, 14
        )

        self.sessions: list[SessionStats] = []
        for d in reversed(state.sessions[-30:]):
            try:
                s = SessionStats(
                    **{
                        k: v
                        for k, v in d.items()
                        if k in SessionStats.__dataclass_fields__
                    }
                )
                self.sessions.append(s)
                print(s)
            except Exception:
                pass

        self.total_finger_errors: dict[str, int] = {}
        for s in self.sessions:
            for f, c in s.finger_errors.items():
                self.total_finger_errors[f] = self.total_finger_errors.get(f, 0) + c

        self.all_wpm = [s.wpm for s in reversed(self.sessions)]

    # -- Events ----------------------------------------------------------------

    def handle_events(self, events):
        for ev in events:
            if self.btn_back.handle_event(ev):
                return {"action": "menu"}
            if ev.type == pygame.MOUSEWHEEL:
                self.scroll_y = max(0, self.scroll_y - ev.y * 25)
        return None

    def update(self, dt):
        self.t += dt

    # -- Drawing ---------------------------------------------------------------

    def draw(self):
        surf = self.surf
        surf.fill(BG)
        self._draw_header()
        self._draw_global_stats()
        self._draw_wpm_chart()
        self._draw_finger_breakdown()
        self._draw_session_history()
        self.btn_back.draw(surf)

    def _draw_header(self):
        draw_text(
            self.surf,
            i18n.get("stats"),
            SCREEN_W // 2,
            22,
            C_PRIMARY,
            24,
            bold=True,
            anchor="center",
        )

    # -- Global summary cards ---------------------------------------------------

    def _draw_global_stats(self):
        surf = self.surf
        state = self.state
        cards = [
            (i18n.get("stats.best_wpm"), f"{state.best_wpm:.0f}", C_PRIMARY),
            (i18n.get("stats.total_sessions"), str(state.total_sessions), C_TEXT),
            (i18n.get("stats.total_chars"), f"{state.total_chars:,}", C_SUCCESS),
            (i18n.get("stats.level"), str(state.level), C_ACCENT),
            (i18n.get("stats.total_xp"), f"{state.xp:,}", C_SEC),
            (
                i18n.get("stats.unlocked_achievements"),
                str(len(state.unlocked_achievements)),
                C_WARN,
            ),
        ]
        card_w = 150
        gap = 12
        total = len(cards) * card_w + (len(cards) - 1) * gap
        x0 = (SCREEN_W - total) // 2

        for i, (label, val, col) in enumerate(cards):
            x = x0 + i * (card_w + gap)
            r = pygame.Rect(x, 60, card_w, 62)
            draw_rounded_rect(surf, BG_CARD, r, 8, col, 1)
            draw_text(surf, label, r.centerx, r.y + 8, C_DIM, 10, anchor="center")
            draw_text(
                surf, val, r.centerx, r.centery + 6, col, 20, bold=True, anchor="center"
            )

    # -- WPM over sessions chart ------------------------------------------------

    def _draw_wpm_chart(self):
        surf = self.surf
        hist = self.all_wpm
        if len(hist) < 2:
            return

        panel = pygame.Rect(40, 140, 560, 110)
        draw_rounded_rect(surf, BG_CARD, panel, 8, (40, 55, 80), 1)
        draw_text(
            surf,
            i18n.get("stats.wpm_session_history"),
            panel.x + 12,
            panel.y + 8,
            C_DIM,
            12,
            bold=True,
        )

        inner = pygame.Rect(
            panel.x + 14, panel.y + 28, panel.width - 28, panel.height - 36
        )

        lo, hi = min(hist), max(hist)
        span = hi - lo if hi > lo else 10
        for pct in (0.25, 0.5, 0.75):
            gy = inner.bottom - int(pct * inner.height)
            pygame.draw.line(surf, (30, 45, 65), (inner.left, gy), (inner.right, gy))
            wpm_at = lo + pct * span
            draw_text(surf, f"{wpm_at:.0f}", inner.left - 28, gy - 6, C_DIM, 10)


        if len(hist) >= 2:
            pts = []
            for i, v in enumerate(hist):
                x = inner.left + int(i / (len(hist) - 1) * inner.width)
                y = inner.bottom - int((v - lo) / span * inner.height)
                pts.append((x, y))

            area_pts = [(pts[0][0], inner.bottom)] + pts + [(pts[-1][0], inner.bottom)]
            area_surf = pygame.Surface(inner.size, pygame.SRCALPHA)
            local = [(p[0] - inner.left, p[1] - inner.top) for p in area_pts]
            pygame.draw.polygon(area_surf, (*C_PRIMARY, 30), local)
            surf.blit(area_surf, inner.topleft)

            pygame.draw.lines(surf, C_PRIMARY, False, pts, 2)

            lx, ly = pts[-1]
            pygame.draw.circle(surf, C_SUCCESS, (lx, ly), 5)
            draw_text(surf, f"{hist[-1]:.0f}", lx + 8, ly - 8, C_SUCCESS, 11)

        draw_text(
            surf,
            f"← {len(hist)} sessions",
            inner.right - 80,
            inner.bottom + 4,
            C_DIM,
            10,
        )

    # -- Finger error breakdown -------------------------------------------------

    def _draw_finger_breakdown(self):
        surf = self.surf
        fe = self.total_finger_errors
        if not fe:
            return

        x0, y0 = 630, 140
        panel = pygame.Rect(x0, y0, 610, 110)
        draw_rounded_rect(surf, BG_CARD, panel, 8, (40, 55, 80), 1)
        draw_text(
            surf,
            i18n.get("stats.finger_error_distribution"),
            panel.x + 12,
            panel.y + 8,
            C_DIM,
            12,
            bold=True,
        )

        fingers = list(FINGER_COLORS.keys())
        max_e = max(fe.values(), default=1)
        col_w = panel.width // len(fingers)

        for i, finger in enumerate(fingers):
            err = fe.get(finger, 0)
            fc = FINGER_COLORS[finger]
            cx = panel.x + i * col_w + col_w // 2
            bar_h = int((err / max(max_e, 1)) * 55)
            bar_r = pygame.Rect(cx - 10, panel.bottom - 20 - bar_h, 20, bar_h)
            if bar_h > 0:
                draw_rounded_rect(surf, fc, bar_r, 3)
            draw_text(
                surf,
                i18n.get(f"fingers.{finger}"),
                cx,
                panel.bottom - 16,
                fc if err > 0 else C_DIM,
                9,
                anchor="center",
            )
            if err > 0:
                draw_text(
                    surf,
                    str(err),
                    cx,
                    panel.bottom - 28 - bar_h,
                    C_TEXT,
                    9,
                    anchor="center",
                )

    # -- Session history table -------------------------------------------------

    def _draw_session_history(self):
        surf = self.surf
        if not self.sessions:
            draw_text(
                surf,
                i18n.get("stats.no_sessions"),
                SCREEN_W // 2,
                340,
                C_DIM,
                15,
                anchor="center",
            )
            return

        list_top = 268
        list_h = SCREEN_H - list_top - 20
        list_rect = pygame.Rect(40, list_top, SCREEN_W - 80, list_h)

        draw_text(
            surf,
            i18n.get("stats.recent_sessions"),
            list_rect.x,
            list_rect.y - 20,
            C_DIM,
            13,
            bold=True,
        )

        hdr_cols = [
            (0.02, "#"),
            (0.06, i18n.get("stats.header_mode")),
            (0.22, i18n.get("stats.header_mission")),
            (0.55, i18n.get("stats.header_wpm")),
            (0.67, i18n.get("stats.header_accuracy")),
            (0.78, i18n.get("stats.header_errors")),
            (0.88, i18n.get("stats.header_chars")),
            (0.97, i18n.get("stats.header_xp")),
        ]
        hdr_y = list_rect.y
        for frac, label in hdr_cols:
            draw_text(
                surf,
                label,
                list_rect.x + int(frac * list_rect.width),
                hdr_y,
                C_DIM,
                11,
                bold=True,
            )

        surf.set_clip(pygame.Rect(40, list_top + 18, SCREEN_W - 80, list_h - 18))

        row_h = 30
        for idx, sess in enumerate(self.sessions):
            y = list_top + 20 + idx * row_h - self.scroll_y
            if y + row_h < list_top or y > list_top + list_h:
                continue

            row_r = pygame.Rect(list_rect.x, y, list_rect.width, row_h - 2)
            bg = (22, 32, 52) if idx % 2 == 0 else BG_CARD
            draw_rounded_rect(surf, bg, row_r, 4)

            mode_col = {
                "sprint": C_PRIMARY,
                "survival": C_ERROR,
                "mission": C_SUCCESS,
                "free": C_ACCENT,
            }.get(sess.mode, C_DIM)

            vals = [
                (0.02, str(idx + 1), C_DIM),
                (0.06, i18n.get(f"selector.{sess.mode}"), mode_col),
                (0.22, sess.mission_id, C_TEXT),
                (0.55, f"{sess.wpm:.0f}", C_PRIMARY),
                (
                    0.67,
                    f"{sess.accuracy:.1f}%",
                    C_SUCCESS if sess.accuracy >= 95 else C_WARN,
                ),
                (0.78, str(sess.errors), C_SUCCESS if sess.errors == 0 else C_ERROR),
                (0.88, str(sess.chars_typed), C_TEXT),
                (0.97, f"+{sess.xp_earned}", C_ACCENT),
            ]
            for frac, val, col in vals:
                draw_text(
                    surf, val, list_rect.x + int(frac * list_rect.width), y + 8, col, 12
                )

        surf.set_clip(None)

        total_h = len(self.sessions) * row_h
        if total_h > list_h:
            sb_h = max(24, int(list_h**2 / total_h))
            sb_y = list_top + 20 + int(self.scroll_y / total_h * list_h)
            sb = pygame.Rect(SCREEN_W - 12, sb_y, 5, sb_h)
            draw_rounded_rect(surf, (50, 70, 110), sb, 3)
