# SkillCraft – screens/game.py
from __future__ import annotations

import math
import random
import time

import pygame

from achievements import check_achievements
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
from keyboard_layout import get_finger
from keyboard_widget import KeyboardWidget
from texts import MISSIONS, PRACTICE_TEXTS_EN, PRACTICE_TEXTS_RU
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

# -- Layout constants ----------------------------------------------------------
TEXT_BOX = pygame.Rect(40, 110, SCREEN_W - 80, 210)
STATS_Y = 330
KB_X = (SCREEN_W - int(15 * 46)) // 2
KB_Y = 390
WPM_SAMPLE = 20  # сколько последних символов учитывать для расчета текущего WPM

SCANCODE_TO_US: dict[int, str] = {
    4: "a",
    5: "b",
    6: "c",
    7: "d",
    8: "e",
    9: "f",
    10: "g",
    11: "h",
    12: "i",
    13: "j",
    14: "k",
    15: "l",
    16: "m",
    17: "n",
    18: "o",
    19: "p",
    20: "q",
    21: "r",
    22: "s",
    23: "t",
    24: "u",
    25: "v",
    26: "w",
    27: "x",
    28: "y",
    29: "z",
    30: "1",
    31: "2",
    32: "3",
    33: "4",
    34: "5",
    35: "6",
    36: "7",
    37: "8",
    38: "9",
    39: "0",
    40: "\n",
    44: " ",
    45: "-",
    46: "=",
    47: "[",
    48: "]",
    49: "\\",
    51: ";",
    52: "'",
    53: "`",
    54: ",",
    55: ".",
    56: "/",
}

SHIFTED_US: dict[str, str] = {
    "`": "~",
    "1": "!",
    "2": "@",
    "3": "#",
    "4": "$",
    "5": "%",
    "6": "^",
    "7": "&",
    "8": "*",
    "9": "(",
    "0": ")",
    "-": "_",
    "=": "+",
    "[": "{",
    "]": "}",
    "\\": "|",
    ";": ":",
    "'": '"',
    ",": "<",
    ".": ">",
    "/": "?",
}


def key_event_to_text_char(ev: pygame.event.Event, expected: str = "") -> str:
    mod = getattr(ev, "mod", 0)
    shortcut_mods = pygame.KMOD_CTRL | pygame.KMOD_ALT | getattr(pygame, "KMOD_META", 0)
    if mod & shortcut_mods:
        return ""

    unicode_char = getattr(ev, "unicode", "") or ""
    if unicode_char == "\r":
        unicode_char = "\n"

    candidates: list[str] = []
    if unicode_char:
        candidates.append(unicode_char)

    scancode = getattr(ev, "scancode", None)
    base = SCANCODE_TO_US.get(scancode)
    if base:
        shifted = bool(mod & pygame.KMOD_SHIFT)
        physical = (
            base.upper()
            if base.isalpha() and shifted
            else SHIFTED_US.get(base, base) if shifted else base
        )
        candidates.append(physical)
        candidates.append(base)
        if base.isalpha():
            candidates.append(base.upper())

    if expected:
        if expected in candidates:
            return expected
        if expected == "\n" and "\r" in candidates:
            return "\n"

    return candidates[0] if candidates else ""


class GameScreen(Screen):
    def __init__(
        self, surf: pygame.Surface, state, mode: str, mission_idx: int = 0
    ) -> None:
        super().__init__(surf)
        self.state = state
        self.mode = mode

        # -- Select text / mission ---------------------------------------------
        if mode in ("sprint", "survival", "mission") and mission_idx < len(MISSIONS):
            self.mission = MISSIONS[mission_idx]
            self.id = self.mission.id
            if i18n.current_language == "ru":
                self.text = self.mission.ru_text
                self.title = i18n.get(f"mission.{self.id}.title")
            else:
                self.text = self.mission.en_text
            self.xp_base = self.mission.xp_reward
        else:
            self.mission = None
            if i18n.current_language == "ru":
                self.text = random.choice(PRACTICE_TEXTS_RU)
            else:
                self.text = random.choice(PRACTICE_TEXTS_EN)
            self.title = "Free Practice"
            self.id = ""
            self.xp_base = 60

        # -- Typing state ------------------------------------------------------
        self.typed_pos = 0
        self.errors = 0
        self.start_time: float | None = None
        self.end_time: float | None = None
        self.is_done = False

        self.key_error_map: dict[str, int] = {}
        self.finger_error_map: dict[str, int] = {}
        self.char_times: list[float] = []

        # -- Live stats --------------------------------------------------------
        self.live_wpm = 0.0
        self.accuracy = 100.0
        self.wpm_history: list[float] = []

        # -- Mode-specific state -----------------------------------------------
        self.opponent_pos = 0.0
        self.survival_timer = 0.0
        self.survival_gone = 0
        self.story_shown = True 
        self.story_timer = 3.5
        self.paused = False

        # -- UI helpers --------------------------------------------------------
        self.error_flash = 0.0
        self.pressed_char: str | None = None
        self.newly_unlocked: list = []
        self.notif_timer = 0.0

        self.kb = KeyboardWidget(KB_X, KB_Y, self.key_error_map)
        self._update_kb_target()

        self.btn_esc = Button(
            pygame.Rect(20, 14, 90, 34), i18n.get("game.menu"), (40, 55, 90), C_TEXT, 13
        )

        # Font cache
        self._f_mono_lg = get_font(22, mono=True)
        self._f_mono_sm = get_font(16, mono=True)
        self._f_ui = get_font(15)
        self._f_ui_sm = get_font(12)
        self._f_big = get_font(32, bold=True)

        self._seg_surface_cache: dict = {}

    # -- Events ----------------------------------------------------------------

    def handle_events(self, events):
        for ev in events:
            if self.btn_esc.handle_event(ev):
                return {"action": "mode_select"}

            if ev.type == pygame.KEYDOWN:
                if self.story_timer > 0:
                    self.story_timer = 0
                    continue

                if ev.key == pygame.K_ESCAPE:
                    return {"action": "mode_select"}

                if self.is_done:
                    continue

                self._handle_key(ev)

        if self.is_done and self.end_time is not None:
            elapsed = time.time() - self.end_time
            if elapsed > 1.8:
                sess = self._build_session()
                levelled = self.state.add_session(sess)
                self.newly_unlocked = check_achievements(self.state, sess)
                self.state.save()
                return {
                    "action": "results",
                    "session": sess,
                    "levelled": levelled,
                    "achievements": self.newly_unlocked,
                }

        return None

    def _handle_key(self, ev: pygame.event.Event) -> None:
        if ev.key == pygame.K_BACKSPACE:
            return

        expected = self.text[self.typed_pos] if self.typed_pos < len(self.text) else ""
        char = key_event_to_text_char(ev, expected)
        if not char or ord(char) < 32 and char not in ("\n", "\t"):
            return

        if self.start_time is None:
            self.start_time = time.time()

        if char == expected:
            self.typed_pos += 1
            self.char_times.append(time.time())
            self.pressed_char = char
            self.kb.flash_key(char)

            if self.typed_pos >= len(self.text):
                self._complete()
        else:
            self.errors += 1
            self.error_flash = 0.28
            ek = expected.lower() if expected else "?"
            self.key_error_map[ek] = self.key_error_map.get(ek, 0) + 1
            f = get_finger(expected)
            if f:
                self.finger_error_map[f] = self.finger_error_map.get(f, 0) + 1

        self._update_kb_target()

    # -- Update ----------------------------------------------------------------

    def update(self, dt: float) -> None:
        self.error_flash = max(0.0, self.error_flash - dt)
        self.notif_timer = max(0.0, self.notif_timer - dt)

        if self.story_timer > 0:
            self.story_timer -= dt
            return

        if self.start_time and not self.is_done:
            elapsed = time.time() - self.start_time

            if len(self.char_times) >= 2:
                recent = self.char_times[-WPM_SAMPLE:]
                span = recent[-1] - recent[0]
                if span > 0.05:
                    self.live_wpm = (len(recent) / 5) / (span / 60)
            elif self.typed_pos > 0 and elapsed > 0:
                self.live_wpm = (self.typed_pos / 5) / (elapsed / 60)

            total = self.typed_pos + self.errors
            self.accuracy = (self.typed_pos / total * 100) if total > 0 else 100

            if len(self.wpm_history) == 0 or self.live_wpm != self.wpm_history[-1]:
                self.wpm_history.append(self.live_wpm)
                if len(self.wpm_history) > 120:
                    self.wpm_history = self.wpm_history[-120:]

            if self.mode == "sprint":
                tgt = self.mission.target_wpm if self.mission else 45
                self.opponent_pos += (tgt * 5 / 60) * dt

            if self.mode == "survival":
                self.survival_timer += dt
                rate = 4.0
                new_gone = min(int(self.survival_timer / rate), self.typed_pos)
                self.survival_gone = new_gone

        self.kb.update(dt)

    # -- Drawing ---------------------------------------------------------------

    def draw(self) -> None:
        surf = self.surf
        surf.fill(BG)
        self._draw_header()
        self._draw_text_box()
        self._draw_live_stats()
        self.kb.draw(surf)
        self._draw_finger_hint()
        self.kb.draw_legend(surf, SCREEN_W - 140, KB_Y + 10)
        self.btn_esc.draw(surf)

        if self.story_timer > 0:
            self._draw_story_overlay()
        if self.is_done:
            self._draw_done_overlay()
        if self.notif_timer > 0 and self.newly_unlocked:
            self._draw_achievement_notif()

    # -- Header ----------------------------------------------------------------

    def _draw_header(self):
        surf = self.surf
        mode_color = {
            "sprint": C_PRIMARY,
            "survival": C_ERROR,
            "mission": C_SUCCESS,
            "free": C_ACCENT,
        }.get(self.mode, C_PRIMARY)

        draw_text(
            surf,
            i18n.get(f"selector.{self.mode}"),
            SCREEN_W // 2,
            20,
            C_TEXT,
            18,
            bold=True,
            anchor="center",
        )

        tag = self.mode.upper()
        tw = get_font(12, bold=True).size(tag)[0] + 16
        tag_rect = pygame.Rect(SCREEN_W // 2 - tw // 2, 42, tw, 20)
        draw_rounded_rect(
            surf, tuple(int(c * 0.3) for c in mode_color), tag_rect, 4, mode_color, 1
        )
        draw_text(
            surf,
            tag,
            tag_rect.centerx,
            tag_rect.centery,
            mode_color,
            12,
            bold=True,
            anchor="center",
        )

        if self.start_time and not self.is_done:
            elapsed = time.time() - self.start_time
            draw_text(surf, f"{elapsed:.1f}s", SCREEN_W - 80, 20, C_DIM, 14)

        if self.mode == "sprint":
            self._draw_opponent_bar()

    # -- Text box --------------------------------------------------------------

    def _draw_text_box(self):
        surf = self.surf
        r = TEXT_BOX
        draw_rounded_rect(surf, BG_CARD, r, 10, (40, 55, 80), 1)

        if self.error_flash > 0:
            a = int(self.error_flash / 0.28 * 70)
            ov = pygame.Surface(r.size, pygame.SRCALPHA)
            ov.fill((*C_ERROR, a))
            surf.blit(ov, r.topleft)

        self._render_text_chars(r)

    def _render_text_chars(self, box: pygame.Rect):
        surf = self.surf
        font = self._f_mono_lg
        line_h = font.get_linesize() + 2
        pad_x, pad_y = 16, 12

        lines = self._wrap_text(self.text, font, box.width - pad_x * 2)

        cur_line, cur_in_line = self._find_cursor_line(lines)
        visible_lines = (box.height - pad_y * 2) // line_h
        scroll_start = max(0, cur_line - visible_lines + 2)

        global_pos = 0
        for line_idx, line in enumerate(lines):
            if line_idx < scroll_start:
                global_pos += len(line)
                continue
            if line_idx >= scroll_start + visible_lines:
                break

            y = box.top + pad_y + (line_idx - scroll_start) * line_h
            x = box.left + pad_x

            for ci, ch in enumerate(line):
                gp = global_pos + ci
                if self.mode == "survival" and gp < self.survival_gone:
                    disp = "_"
                    color = (40, 45, 60)
                elif gp < self.typed_pos:
                    disp = ch
                    color = C_SUCCESS
                elif gp == self.typed_pos:
                    cw, ch_h = font.size(ch if ch != " " else "M")[0], line_h
                    cur_rect = pygame.Rect(x, y, max(cw, 10), ch_h - 2)
                    draw_rounded_rect(surf, C_PRIMARY, cur_rect, 2)
                    disp = ch
                    color = BG_DARK
                else:
                    disp = ch
                    color = C_DIM

                rendered = font.render(disp if disp != "\n" else " ", True, color)
                surf.blit(rendered, (x, y))
                if ch == "\n":
                    x = box.left + pad_x
                else:
                    x += font.size(disp)[0]

            global_pos += len(line)

        if self.is_done:
            return
        prog = self.typed_pos / max(len(self.text), 1)
        pb = pygame.Rect(box.x + 8, box.bottom - 8, box.width - 16, 4)
        draw_bar(surf, pb, prog, C_PRIMARY, (30, 40, 60), 2)

    def _wrap_text(self, text: str, font, max_w: int) -> list[str]:
        """Wrap text into lines preserving \n."""
        paragraphs = text.split("\n")
        lines = []
        for para in paragraphs:
            if not para:
                lines.append("\n")
                continue
            words = para.split(" ")
            current = ""
            for word in words:
                test = current + (" " if current else "") + word
                if font.size(test)[0] <= max_w:
                    current = test
                else:
                    if current:
                        lines.append(current + " ")
                    current = word
            if current:
                lines.append(current + "\n")
        return lines

    def _find_cursor_line(self, lines: list[str]) -> tuple[int, int]:
        gp = 0
        for li, line in enumerate(lines):
            if gp + len(line) > self.typed_pos:
                return li, self.typed_pos - gp
            gp += len(line)
        return len(lines) - 1, 0

    # -- Live stats row --------------------------------------------------------

    def _draw_live_stats(self):
        surf = self.surf
        y = STATS_Y
        
        self._stat_box(
            surf,
            40,
            y,
            120,
            48,
            i18n.get("game.wpm"),
            f"{self.live_wpm:.0f}",
            C_PRIMARY,
        )

        acc_col = (
            C_SUCCESS
            if self.accuracy >= 95
            else C_WARN if self.accuracy >= 85 else C_ERROR
        )
        self._stat_box(
            surf,
            172,
            y,
            120,
            48,
            i18n.get("game.accuracy"),
            f"{self.accuracy:.1f}%",
            acc_col,
        )

        self._stat_box(
            surf,
            304,
            y,
            120,
            48,
            i18n.get("game.chars"),
            f"{self.typed_pos}/{len(self.text)}",
            C_TEXT,
        )

        err_col = C_SUCCESS if self.errors == 0 else C_ERROR
        self._stat_box(
            surf, 436, y, 100, 48, i18n.get("game.errors"), str(self.errors), err_col
        )

        if len(self.wpm_history) >= 4:
            sp_rect = pygame.Rect(560, y, 180, 48)
            draw_rounded_rect(surf, BG_CARD, sp_rect, 6, (40, 55, 80), 1)
            inner = sp_rect.inflate(-12, -12)
            draw_sparkline(surf, inner, self.wpm_history, C_PRIMARY)
            draw_text(surf, "WPM trend", sp_rect.x + 6, sp_rect.y + 2, C_DIM, 10)

    @staticmethod
    def _stat_box(surf, x, y, w, h, label, value, color):
        r = pygame.Rect(x, y, w, h)
        draw_rounded_rect(surf, BG_CARD, r, 6, (40, 55, 80), 1)
        draw_text(surf, label, r.centerx, r.y + 6, C_DIM, 10, anchor="center")
        draw_text(
            surf, value, r.centerx, r.centery + 4, color, 20, bold=True, anchor="center"
        )

    # -- Finger hint -----------------------------------------------------------

    def _draw_finger_hint(self):
        if self.typed_pos >= len(self.text):
            return
        surf = self.surf
        next_char = self.text[self.typed_pos]
        finger = get_finger(next_char)
        if not finger:
            return
        f_color = FINGER_COLORS.get(finger, (180, 180, 200))

        hint_x = KB_X
        hint_y = KB_Y + self.kb.total_height + 8

        draw_text(
            surf,
            f"{i18n.get('game.use')} {i18n.get(f'game.{finger}')}",
            hint_x,
            hint_y,
            f_color,
            14,
            bold=True,
        )

    # -- Opponent bar (Sprint mode) --------------------------------------------

    def _draw_opponent_bar(self):
        surf = self.surf
        total = len(self.text)

        bar_rect = pygame.Rect(40, 80, SCREEN_W - 80, 18)
        draw_rounded_rect(surf, BG_CARD, bar_rect, 4, (40, 55, 80), 1)

        pp = self.typed_pos / max(total, 1)
        pbar = bar_rect.copy()
        pbar.width = int(bar_rect.width * pp)
        if pbar.width > 0:
            draw_rounded_rect(surf, C_SUCCESS, pbar, 4)

        op = min(self.opponent_pos / max(total, 1), 1.0)
        ox = bar_rect.x + int(bar_rect.width * op)
        if 0 <= ox <= bar_rect.right:
            obar = pygame.Rect(bar_rect.x, bar_rect.y + 3, int(bar_rect.width * op), 12)
            draw_rounded_rect(
                surf,
                (200, 60, 60, 120),
                pygame.Rect(
                    bar_rect.x, bar_rect.y, int(bar_rect.width * op), bar_rect.height
                ),
                4,
            )
            pygame.draw.rect(
                surf,
                C_ERROR,
                pygame.Rect(ox - 2, bar_rect.y - 2, 4, bar_rect.height + 4),
            )

        tgt_wpm = self.mission.target_wpm if self.mission else 45
        draw_text(
            surf,
            f"You",
            bar_rect.x + int(bar_rect.width * pp) + 4,
            bar_rect.y - 1,
            C_SUCCESS,
            11,
        )
        draw_text(
            surf,
            f"AI ({tgt_wpm} WPM)",
            bar_rect.x + int(bar_rect.width * op) + 4,
            bar_rect.bottom - 12,
            C_ERROR,
            11,
        )

    # -- Overlays --------------------------------------------------------------

    def _draw_story_overlay(self):
        surf = self.surf
        ov = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        alpha = min(220, int(220 * self.story_timer / 3.5))
        ov.fill((5, 8, 18, alpha))
        surf.blit(ov, (0, 0))

        if self.mission:
            draw_text(
                surf,
                i18n.get(f"mission.{self.mission.id}.title"),
                SCREEN_W // 2,
                220,
                C_PRIMARY,
                28,
                bold=True,
                anchor="center",
            )
            draw_text(
                surf,
                i18n.get(f"mission.{self.mission.id}.story")[0:80]
                + (
                    "…"
                    if len(i18n.get(f"missions.{self.mission.id}.story")) > 80
                    else ""
                ),
                SCREEN_W // 2,
                280,
                C_TEXT,
                16,
                anchor="center",
            )
            draw_text(
                surf,
                (
                    i18n.get(f"mission.{self.mission.id}.story")[80:160]
                    if len(i18n.get(f"missions.{self.mission.id}.story")) > 80
                    else ""
                ),
                SCREEN_W // 2,
                304,
                C_TEXT,
                16,
                anchor="center",
            )

        draw_text(
            surf,
            i18n.get("game.key_to_start"),
            SCREEN_W // 2,
            400,
            C_DIM,
            14,
            anchor="center",
        )

    def _draw_done_overlay(self):
        surf = self.surf
        elapsed = time.time() - (self.end_time or time.time())
        alpha = min(180, int(elapsed * 200))

        ov = pygame.Surface((SCREEN_W, SCREEN_H), pygame.SRCALPHA)
        ov.fill((5, 8, 18, alpha))
        surf.blit(ov, (0, 0))

        pulse = abs(math.sin(elapsed * 3)) * 20
        draw_text(
            surf,
            i18n.get("game.complete"),
            SCREEN_W // 2,
            SCREEN_H // 2 - 30,
            C_SUCCESS,
            int(36 + pulse),
            bold=True,
            anchor="center",
        )
        draw_text(
            surf,
            f"{self.live_wpm:.0f} {i18n.get('game.wpm')}  ·  {self.accuracy:.1f}% {i18n.get("game.accuracy")}",
            SCREEN_W // 2,
            SCREEN_H // 2 + 20,
            C_TEXT,
            18,
            anchor="center",
        )
        draw_text(
            surf,
            i18n.get("game.loading_results"),
            SCREEN_W // 2,
            SCREEN_H // 2 + 60,
            C_DIM,
            14,
            anchor="center",
        )

    def _draw_achievement_notif(self):
        ach = self.newly_unlocked[-1]
        surf = self.surf
        a = min(255, int(self.notif_timer / 2.5 * 255))
        box = pygame.Rect(SCREEN_W - 280, 60, 260, 54)
        s = pygame.Surface(box.size, pygame.SRCALPHA)
        s.fill((20, 30, 55, a))
        surf.blit(s, box.topleft)
        pygame.draw.rect(surf, (*C_ACCENT, a), box, 1, border_radius=8)
        draw_text(
            surf,
            "Achievement Unlocked!",
            box.x + 10,
            box.y + 6,
            C_ACCENT,
            12,
            bold=True,
        )
        draw_text(surf, f"{ach.icon}  {ach.name}", box.x + 10, box.y + 24, C_TEXT, 14)

    # -- Internal helpers ------------------------------------------------------

    def _complete(self):
        self.is_done = True
        self.end_time = time.time()
        self.live_wpm = self._final_wpm()

    def _final_wpm(self) -> float:
        if not self.start_time:
            return 0.0
        elapsed = (self.end_time or time.time()) - self.start_time
        return (self.typed_pos / 5) / (elapsed / 60) if elapsed > 0 else 0.0

    def _build_session(self) -> SessionStats:
        elapsed = (self.end_time or time.time()) - (self.start_time or time.time())
        total_keys = self.typed_pos + self.errors
        acc = (self.typed_pos / total_keys * 100) if total_keys > 0 else 100

        xp = int(
            self.xp_base
            * (acc / 100)
            * min(
                2.0,
                max(
                    0.5,
                    self.live_wpm
                    / max((self.mission.target_wpm if self.mission else 40), 1),
                ),
            )
        )

        return SessionStats(
            wpm=round(self.live_wpm, 1),
            accuracy=round(acc, 1),
            mode=self.mode,
            mission_id=self.id,
            mission_name=self.title,
            chars_typed=self.typed_pos,
            errors=self.errors,
            duration=round(elapsed, 1),
            key_errors=dict(self.key_error_map),
            finger_errors=dict(self.finger_error_map),
            xp_earned=xp,
            wpm_history=self.wpm_history[-60:],
        )

    def _update_kb_target(self):
        if self.typed_pos < len(self.text):
            self.kb.set_target(self.text[self.typed_pos])
        else:
            self.kb.target_key = None
