from __future__ import annotations

import pygame

from asteroids.config.settings import C_CYAN_NEON, C_RED_NEON, C_WHITE, WIN_HEIGHT, WIN_WIDTH
from asteroids.game.entities.player import Player
from asteroids.presentation.components.text import draw_text


def draw_hud(window: pygame.Surface, entity_list, level_name: str, timeout_ms: int, fps: float) -> None:
    for ent in entity_list:
        if isinstance(ent, Player):
            if ent.name == "Player1":
                draw_text(
                    window,
                    f"Player1 - Health:{ent.health} | Score: {ent.score}",
                    30,
                    C_RED_NEON,
                    left_top=(10, WIN_HEIGHT - 50),
                )
            if ent.name == "Player2":
                draw_text(
                    window,
                    f"Player2 - Health:{ent.health} | Score: {ent.score}",
                    30,
                    C_CYAN_NEON,
                    left_top=(10, WIN_HEIGHT - 20),
                )

    draw_text(window, f"{level_name} - Timeout : {timeout_ms / 1000:.1f}s", 18, C_WHITE, left_top=(10, 10))
    draw_text(window, f"FPS: {fps:.0f}", 18, C_WHITE, left_top=(WIN_WIDTH / 2, 10))
    draw_text(window, f"Entidades: {len(entity_list)}", 18, C_WHITE, left_top=(WIN_WIDTH - 120, 10))
