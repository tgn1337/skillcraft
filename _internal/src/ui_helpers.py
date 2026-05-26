# SkillCraft – ui_helpers.py
from __future__ import annotations

import pygame

from config import BG_CARD, C_DIM, C_ERROR, C_PRIMARY, C_SUCCESS, C_TEXT

# -- Font manager --------------------------------------------------------------

_fonts: dict[tuple, pygame.font.Font] = {}


def get_font(size: int, bold: bool = False, mono: bool = False) -> pygame.font.Font:
    key = (size, bold, mono)
    if key not in _fonts:
        if mono:
            candidates = [
                "consolas",
                "couriernew",
                "courier",
                "dejavusansmono",
                "liberationmono",
                "ubuntumono",
                "monospace",
            ]
        else:
            candidates = [
                "segoeui",
                "ubuntu",
                "arial",
                "dejavusans",
                "liberationsans",
                "helvetica",
                "freesans",
            ]
        font = None
        for name in candidates:
            try:
                font = pygame.font.SysFont(name, size, bold=bold)
                break
            except Exception:
                pass
        if font is None:
            font = pygame.font.Font(None, size + 4)
        _fonts[key] = font
    return _fonts[key]


# -- Primitive drawing helpers -------------------------------------------------


def draw_rounded_rect(
    surf: pygame.Surface,
    color: tuple,
    rect: pygame.Rect,
    radius: int = 8,
    border_color: tuple | None = None,
    border_width: int = 1,
) -> None:
    pygame.draw.rect(surf, color, rect, border_radius=radius)
    if border_color:
        pygame.draw.rect(surf, border_color, rect, border_width, border_radius=radius)


def draw_text(
    surf: pygame.Surface,
    text: str,
    x: int,
    y: int,
    color: tuple = C_TEXT,
    size: int = 18,
    bold: bool = False,
    mono: bool = False,
    anchor: str = "topleft",
) -> pygame.Rect:
    font = get_font(size, bold, mono)
    rendered = font.render(text, True, color)
    rect = rendered.get_rect(**{anchor: (x, y)})
    surf.blit(rendered, rect)
    return rect


def draw_bar(
    surf: pygame.Surface,
    rect: pygame.Rect,
    progress: float,
    fg: tuple,
    bg: tuple,
    radius: int = 4,
) -> None:
    """Draw a progress bar. progress in [0, 1]."""
    draw_rounded_rect(surf, bg, rect, radius)
    if progress > 0:
        fill = rect.copy()
        fill.width = max(radius * 2, int(rect.width * min(progress, 1)))
        draw_rounded_rect(surf, fg, fill, radius)


def lerp_color(a: tuple, b: tuple, t: float) -> tuple:
    t = max(0, min(1, t))
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def glow_surface(base_color: tuple, size: tuple, radius: int = 20) -> pygame.Surface:
    """Create a simple soft glow surface."""
    surf = pygame.Surface(size, pygame.SRCALPHA)
    cx, cy = size[0] // 2, size[1] // 2
    for r in range(radius, 0, -1):
        alpha = int(80 * (1 - r / radius))
        col = (*base_color, alpha)
        pygame.draw.circle(surf, col, (cx, cy), r)
    return surf


# -- Button --------------------------------------------------------------------


class Button:
    def __init__(
        self,
        rect: pygame.Rect,
        label: str,
        color: tuple = C_PRIMARY,
        text_color: tuple = (10, 14, 26),
        font_size: int = 18,
        radius: int = 8,
        icon: str = "",
    ) -> None:
        self.rect = rect
        self.label = label
        self.icon = icon
        self.color = color
        self.text_color = text_color
        self.font_size = font_size
        self.radius = radius
        self.hovered = False
        self.pressed = False
        self._hover_alpha = 0.0

    def handle_event(self, event: pygame.event.Event) -> bool:
        """Returns True on click."""
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.pressed = True
                return True
        if event.type == pygame.MOUSEBUTTONUP:
            self.pressed = False
        return False

    def draw(self, surf: pygame.Surface) -> None:
        target = 1.0 if self.hovered else 0.0
        self._hover_alpha += (target - self._hover_alpha) * 0.25

        base = self.color
        bright = tuple(min(255, int(c * 1.3)) for c in base)
        col = lerp_color(base, bright, self._hover_alpha)

        draw_rounded_rect(surf, col, self.rect, self.radius)
        if self.hovered:
            draw_rounded_rect(
                surf,
                (255, 255, 255),
                self.rect,
                self.radius,
                border_color=(255, 255, 255),
                border_width=1,
            )

        full_label = f"{self.icon}  {self.label}" if self.icon else self.label
        draw_text(
            surf,
            full_label,
            self.rect.centerx,
            self.rect.centery,
            color=self.text_color,
            size=self.font_size,
            bold=True,
            anchor="center",
        )


class IconButton:
    """Small square icon button."""

    def __init__(
        self,
        rect: pygame.Rect,
        icon: str,
        color: tuple = C_DIM,
        hover_color: tuple = C_PRIMARY,
    ) -> None:
        self.rect = rect
        self.icon = icon
        self.color = color
        self.hover_color = hover_color
        self.hovered = False

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(event.pos)
        return False

    def draw(self, surf: pygame.Surface) -> None:
        col = self.hover_color if self.hovered else self.color
        draw_rounded_rect(
            surf, (30, 40, 60), self.rect, 6, border_color=col, border_width=1
        )
        draw_text(
            surf,
            self.icon,
            self.rect.centerx,
            self.rect.centery,
            color=col,
            size=20,
            anchor="center",
        )


# -- WPM trend sparkline --------------------------------------------------------


def draw_sparkline(
    surf: pygame.Surface,
    rect: pygame.Rect,
    values: list[float],
    color: tuple = C_PRIMARY,
) -> None:
    if len(values) < 2:
        return
    lo, hi = min(values), max(values)
    span = hi - lo if hi > lo else 1
    pts = []
    for i, v in enumerate(values):
        x = rect.left + int(i / (len(values) - 1) * rect.width)
        y = rect.bottom - int((v - lo) / span * rect.height)
        pts.append((x, y))
    pygame.draw.lines(surf, color, False, pts, 2)
