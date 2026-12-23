from __future__ import annotations

import sys

import pygame

from asteroids.config.settings import (
    C_CYAN_NEON,
    C_PURPLE_ELECTRIC,
    C_RED_NEON,
    MENU_OPTION,
    VOLUME,
    WIN_WIDTH,
    asset_path,
)
from asteroids.game.spawn_factory import EntityFactory
from asteroids.presentation.components.text import draw_text


class MenuScreen:
    def __init__(self, window: pygame.Surface):
        self.window = window
        self.entity_list = []
        listBgs = EntityFactory.get_entity("Background")
        if isinstance(listBgs, list):
            self.entity_list.extend(listBgs)

    def run(self):
        menu_option = 0
        pygame.mixer_music.load(asset_path("sondes", "Menu.mp3"))
        pygame.mixer_music.set_volume(VOLUME["music"])
        pygame.mixer_music.play(-1)

        while True:
            for bgEntity in self.entity_list:
                bgEntity.move()
                self.window.blit(bgEntity.surf, bgEntity.rect)

            draw_text(self.window, "X", 370, C_RED_NEON, center_pos=(WIN_WIDTH / 2, 230), bold=True)
            draw_text(self.window, "ASTEROIDS", 140, C_CYAN_NEON, center_pos=(WIN_WIDTH / 2, 270), bold=True)
            draw_text(self.window, "DEMO", 20, C_CYAN_NEON, center_pos=(WIN_WIDTH / 2, 320), bold=True)

            for i in range(len(MENU_OPTION)):
                if i == menu_option:
                    draw_text(self.window, MENU_OPTION[i], 32, C_PURPLE_ELECTRIC, center_pos=(WIN_WIDTH / 2, 450 + i * 30), bold=True)
                else:
                    draw_text(self.window, MENU_OPTION[i], 28, C_CYAN_NEON, center_pos=(WIN_WIDTH / 2, 450 + i * 30), bold=True)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        menu_option = (menu_option - 1) % len(MENU_OPTION)
                    elif event.key == pygame.K_DOWN:
                        menu_option = (menu_option + 1) % len(MENU_OPTION)
                    elif event.key == pygame.K_RETURN:
                        return MENU_OPTION[menu_option]

            pygame.display.flip()
