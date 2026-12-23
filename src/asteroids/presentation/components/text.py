from __future__ import annotations

import pygame
from pygame.font import Font
from pygame.rect import Rect
from pygame.surface import Surface


def draw_text(
    window: pygame.Surface,
    text: str,
    text_size: int,
    text_color: tuple,
    center_pos: tuple | None = None,
    left_top: tuple | None = None,
    bold: bool = False,
):
    text_font: Font = pygame.font.SysFont("Lucida Sans Typewriter", text_size, bold=bold)
    text_surf: Surface = text_font.render(text, True, text_color).convert_alpha()
    if center_pos is not None:
        text_rect: Rect = text_surf.get_rect(center=center_pos)
    elif left_top is not None:
        text_rect = text_surf.get_rect(left=left_top[0], top=left_top[1])
    else:
        text_rect = text_surf.get_rect()
    window.blit(text_surf, text_rect)
