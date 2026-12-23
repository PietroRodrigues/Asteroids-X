from __future__ import annotations

from asteroids.game.entities.bullet import Bullet
from asteroids.game.entities.entity import Entity
from asteroids.game.entities.player import Player
from asteroids.input.controls import PlayerControls


def update_entities(entity_list: list[Entity], controls_by_player: dict[str, PlayerControls]) -> list[Bullet]:
    new_bullets: list[Bullet] = []
    for ent in list(entity_list):
        if isinstance(ent, Player):
            controls = controls_by_player.get(ent.name, PlayerControls())
            ent.move(controls)
            shot = ent.shoot(controls)
            if isinstance(shot, Bullet):
                new_bullets.append(shot)
        else:
            ent.move()
    if new_bullets:
        entity_list.extend(new_bullets)
    return new_bullets
