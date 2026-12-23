from __future__ import annotations

import pygame

from asteroids.input.controls import PlayerControls
from asteroids.input.keyboard import read_player_controls


class InputHandler:
    def collect_game_controls(self, player_names: list[str]) -> dict[str, PlayerControls]:
        pressed = pygame.key.get_pressed()
        return {name: read_player_controls(name, pressed) for name in player_names}
