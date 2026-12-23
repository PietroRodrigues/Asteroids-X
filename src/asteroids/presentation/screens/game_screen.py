from __future__ import annotations

import random
import sys

import pygame

from asteroids.config.settings import EVENT_ASTEROIDS, EVENT_TIMEOUT, VOLUME, asset_path
from asteroids.game.level import LevelState
from asteroids.game.systems.collision_system import update_collisions, update_health_and_score
from asteroids.game.systems.movement_system import update_entities
from asteroids.input.input_handler import InputHandler
from asteroids.presentation.components.hud import draw_hud
from asteroids.presentation.renderer import Renderer


class LevelScreen:
    def __init__(self, window: pygame.Surface, name: str, game_mode: str, player_score: list[int]):
        self.window = window
        self.level = LevelState(name, game_mode, player_score)
        self.renderer = Renderer(window)
        self.input_handler = InputHandler()
        self.name = name

    def run(self, player_score: list[int]):
        # mantém referência de lista usada pelo jogo original
        self.level.state.player_score = player_score
        pygame.mixer_music.load(asset_path("sondes", f"{self.name}Song{random.randint(1, 2)}.mp3"))
        pygame.mixer_music.set_volume(VOLUME["music"])
        pygame.mixer_music.play(-1)
        clock = pygame.time.Clock()

        while True:
            clock.tick(60)
            controls = self.input_handler.collect_game_controls(["Player1", "Player2"])

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == EVENT_ASTEROIDS:
                    self.level.handle_spawn_event()
                if event.type == EVENT_TIMEOUT:
                    if self.level.tick_timeout():
                        self.level.sync_scores_from_players()
                        return True

            # aplica movimento/tiro conforme comandos (Player usa controles; demais ignoram)
            update_entities(self.level.entity_list, controls)
            self.level.sync_scores_from_players()

            # render
            for ent in self.level.entity_list:
                self.renderer.draw_entity(ent)
            draw_hud(self.window, self.level.entity_list, self.name, self.level.timeout, clock.get_fps())
            pygame.display.flip()

            # regras
            update_collisions(self.level.entity_list)
            update_health_and_score(self.level.entity_list)
            self.level.sync_scores_from_players()

            if not self.level.has_players():
                return False
