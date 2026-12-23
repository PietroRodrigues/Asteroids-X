from __future__ import annotations

from asteroids.config.settings import WIN_HEIGHT, WIN_WIDTH
from asteroids.game.entities.asteroid import Asteroid
from asteroids.game.entities.bullet import Bullet
from asteroids.game.entities.entity import Entity
from asteroids.game.entities.player import Player
from asteroids.game.spawn_factory import EntityFactory


def _outside_window(ent: Bullet) -> bool:
    return (
        ent.rect.right < 0
        or ent.rect.left > WIN_WIDTH
        or ent.rect.bottom < 0
        or ent.rect.top > WIN_HEIGHT
    )


def _wrap_position(ent: Entity) -> None:
    if isinstance(ent, (Player, Asteroid)):
        if ent.rect.right < 0:
            ent.pos_x = WIN_WIDTH
        elif ent.rect.left > WIN_WIDTH:
            ent.pos_x = -ent.rect.width

        if ent.rect.bottom < 0:
            ent.pos_y = WIN_HEIGHT
        elif ent.rect.top > WIN_HEIGHT:
            ent.pos_y = -ent.rect.height

        ent.rect.x = int(ent.pos_x)
        ent.rect.y = int(ent.pos_y)


def _is_valid_pair(ent: Entity, ent2: Entity) -> bool:
    return (
        (isinstance(ent, Asteroid) and isinstance(ent2, Bullet))
        or (isinstance(ent, Bullet) and isinstance(ent2, Asteroid))
        or (isinstance(ent, Player) and isinstance(ent2, Asteroid))
        or (isinstance(ent, Asteroid) and isinstance(ent2, Player))
    )


def _apply_collision(ent: Entity, ent2: Entity, to_remove: set[int]) -> None:
    if not _is_valid_pair(ent, ent2):
        return
    if not ent.rect.colliderect(ent2.rect):
        return
    offset = (ent2.rect.x - ent.rect.x, ent2.rect.y - ent.rect.y)
    if not ent.mask.overlap(ent2.mask, offset):
        return

    if isinstance(ent, (Player, Asteroid)) and isinstance(ent2, (Bullet, Asteroid)):
        ent.health -= ent2.damage
        to_remove.add(id(ent2))
        if isinstance(ent, Asteroid) and isinstance(ent2, Bullet):
            ent.last_damage = ent2.name


def _give_score(asteroid: Asteroid, entity_list: list[Entity]) -> None:
    for i in range(1, 3):
        if asteroid.last_damage == f"bulletPlayer{i}":
            for ent in entity_list:
                if ent.name == f"Player{i}" and isinstance(ent, Player):
                    ent.score += asteroid.score


def _split_asteroid(asteroid: Asteroid) -> list[Asteroid]:
    if asteroid.name == "AsteroidLarge":
        next_size = "Medium"
    elif asteroid.name == "AsteroidMedium":
        next_size = "Small"
    else:
        return []

    created: list[Asteroid] = []
    for dir45 in (45, -45):
        frag = EntityFactory.get_entity(
            "Asteroid",
            sizeAsteroid=next_size,
            position=(asteroid.rect.centerx, asteroid.rect.centery),
            dir45=dir45,
            direction=asteroid.direction,
        )
        if isinstance(frag, Asteroid):
            created.append(frag)
    return created


def update_collisions(entity_list: list[Entity]) -> None:
    # Wrap/bounds first (preserva comportamento), depois colisões.
    to_remove: set[int] = set()
    for ent in list(entity_list):
        _wrap_position(ent)
        if isinstance(ent, Bullet) and _outside_window(ent):
            to_remove.add(id(ent))

    snapshot = list(entity_list)
    for i, ent in enumerate(snapshot):
        if id(ent) in to_remove:
            continue
        for j, ent2 in enumerate(snapshot):
            if i == j or id(ent2) in to_remove or id(ent) in to_remove:
                continue
            _apply_collision(ent, ent2, to_remove)

    if to_remove:
        entity_list[:] = [e for e in entity_list if id(e) not in to_remove]


def update_health_and_score(entity_list: list[Entity]) -> None:
    survivors: list[Entity] = []
    spawned: list[Entity] = []
    for ent in entity_list:
        if isinstance(ent, (Player, Asteroid)) and ent.health <= 0:
            if isinstance(ent, Asteroid):
                spawned.extend(_split_asteroid(ent))
                _give_score(ent, entity_list)
            continue
        survivors.append(ent)
    entity_list[:] = survivors + spawned
