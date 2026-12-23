from __future__ import annotations

import pygame

from asteroids.config.settings import (
    ASTEROIDS_LIMIT,
    ASTEROIDS_SPAWN_RATE,
    EVENT_ASTEROIDS,
    EVENT_TIMEOUT,
    MENU_OPTION,
    TIMEOUT_LEVEL,
    TIMEOUT_STAP,
)
from asteroids.game.entities.asteroid import Asteroid
from asteroids.game.entities.player import Player
from asteroids.game.game_state import GameState
from asteroids.game.spawn_factory import EntityFactory


class LevelState:
    def __init__(self, name: str, game_mode: str, player_score: list[int]):
        self.state = GameState(name=name, game_mode=game_mode, player_score=player_score, timeout=TIMEOUT_LEVEL)
        self._setup_entities()

    def _setup_entities(self) -> None:
        listBgs = EntityFactory.get_entity("Background", level_name=self.state.name)
        player1 = EntityFactory.get_entity("Player1")
        pygame.time.set_timer(EVENT_ASTEROIDS, ASTEROIDS_SPAWN_RATE)
        pygame.time.set_timer(EVENT_TIMEOUT, TIMEOUT_STAP)

        if isinstance(listBgs, list):
            self.state.entity_list.extend(listBgs)
        if isinstance(player1, Player):
            player1.score = self.state.player_score[0]
            self.state.entity_list.append(player1)

        if self.state.game_mode in (MENU_OPTION[1], MENU_OPTION[2]):
            player2 = EntityFactory.get_entity("Player2")
            if isinstance(player2, Player):
                player2.score = self.state.player_score[1]
                self.state.entity_list.append(player2)

    @property
    def entity_list(self):
        return self.state.entity_list

    @property
    def timeout(self):
        return self.state.timeout

    @timeout.setter
    def timeout(self, value):
        self.state.timeout = value

    def handle_spawn_event(self) -> None:
        self.state.asteroids_spawned += 1
        if self.state.asteroids_spawned <= ASTEROIDS_LIMIT[self.state.name]:
            asteroid = EntityFactory.get_entity("Asteroid", sizeAsteroid="Large")
            if isinstance(asteroid, Asteroid):
                self.state.entity_list.append(asteroid)

    def sync_scores_to_players(self) -> None:
        for ent in self.state.entity_list:
            if isinstance(ent, Player) and ent.name == "Player1":
                ent.score = self.state.player_score[0]
            if isinstance(ent, Player) and ent.name == "Player2":
                ent.score = self.state.player_score[1]

    def sync_scores_from_players(self) -> None:
        for ent in self.state.entity_list:
            if isinstance(ent, Player) and ent.name == "Player1":
                self.state.player_score[0] = ent.score
            if isinstance(ent, Player) and ent.name == "Player2":
                self.state.player_score[1] = ent.score

    def has_players(self) -> bool:
        return any(isinstance(ent, Player) for ent in self.state.entity_list)

    def tick_timeout(self) -> bool:
        self.state.timeout -= TIMEOUT_STAP
        return self.state.timeout <= 0
