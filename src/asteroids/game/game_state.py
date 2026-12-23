from __future__ import annotations

from dataclasses import dataclass, field

from asteroids.game.entities.entity import Entity


@dataclass
class GameState:
    name: str
    game_mode: str
    player_score: list[int]
    entity_list: list[Entity] = field(default_factory=list)
    timeout: int = 0
    asteroids_spawned: int = 0
