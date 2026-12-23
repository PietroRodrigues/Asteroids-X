from __future__ import annotations

import pygame

from asteroids.game.entities.bullet import Bullet
from asteroids.game.entities.player import Player


class Renderer:
    def __init__(self, window: pygame.Surface):
        self.window = window

    def draw_entity(self, ent) -> None:
        if isinstance(ent, (Player, Bullet)):
            ent.draw(self.window)
        else:
            self.window.blit(ent.surf, ent.rect)

    def draw_entities(self, entity_list) -> None:
        for ent in entity_list:
            self.draw_entity(ent)
