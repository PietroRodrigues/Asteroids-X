import pygame

from asteroids.config import settings
from asteroids.input.controls import PlayerControls


def read_player_controls(player_name: str, pressed_keys=None) -> PlayerControls:
    pressed = pressed_keys if pressed_keys is not None else pygame.key.get_pressed()
    return PlayerControls(
        rotate_left=bool(pressed[settings.PLAYER_KEY_LEFT[player_name]]),
        rotate_right=bool(pressed[settings.PLAYER_KEY_RIGHT[player_name]]),
        accelerate=bool(pressed[settings.PLAYER_KEY_UP[player_name]]),
        reverse=bool(pressed[settings.PLAYER_KEY_DOWN[player_name]]),
        shoot=bool(pressed[settings.PLAYER_KEY_SHOOT[player_name]]),
    )
