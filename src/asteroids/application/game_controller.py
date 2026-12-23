from __future__ import annotations

import sys

import pygame

from asteroids.application.score_service import ScoreService
from asteroids.config.settings import MENU_OPTION, WIN_HEIGHT, WIN_WIDTH
from asteroids.presentation.screens.game_screen import LevelScreen
from asteroids.presentation.screens.menu_screen import MenuScreen
from asteroids.presentation.screens.score_screen import ScoreScreen


class GameController:
    def __init__(self):
        pygame.init()
        self.window = pygame.display.set_mode((WIN_WIDTH, WIN_HEIGHT))
        self.score_service = ScoreService()

    def run(self):
        while True:
            score_screen = ScoreScreen(self.window, self.score_service)
            menu = MenuScreen(self.window)
            menu_return = menu.run()

            if menu_return in (MENU_OPTION[0], MENU_OPTION[1], MENU_OPTION[2]):
                player_score = [0, 0]
                level = LevelScreen(self.window, "Level1", menu_return, player_score)
                level_return = level.run(player_score)
                if level_return:
                    level = LevelScreen(self.window, "Level2", menu_return, player_score)
                    level_return = level.run(player_score)

                # Preserva comportamento atual: abre tela de score ao final da partida.
                score_screen.save(menu_return, player_score)

            elif menu_return == MENU_OPTION[3]:
                score_screen.show()
            elif menu_return == MENU_OPTION[4]:
                pygame.quit()
                sys.exit()


# Compatibilidade de nome
Game = GameController
