from __future__ import annotations

from asteroids.game.entities.asteroid import Asteroid
from asteroids.game.entities.entity import Entity
from asteroids.game.entities.player import Player


def apply_asteroid_score(asteroid: Asteroid, entity_list: list[Entity]) -> None:
    for i in range(1, 3):
        if asteroid.last_damage == f"bulletPlayer{i}":
            for ent in entity_list:
                if ent.name == f"Player{i}" and isinstance(ent, Player):
                    ent.score += asteroid.score
