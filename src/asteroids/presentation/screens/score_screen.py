from __future__ import annotations

import sys

import pygame

from asteroids.application.score_service import ScoreService
from asteroids.config.settings import (
    C_CYAN_NEON,
    C_PURPLE_ELECTRIC,
    C_RED_NEON,
    SCORE_POS,
    VOLUME,
    asset_path,
)
from asteroids.game.spawn_factory import EntityFactory
from asteroids.presentation.components.text import draw_text


class ScoreScreen:
    def __init__(self, window: pygame.Surface, score_service: ScoreService | None = None):
        self.window = window
        self.entity_list = []
        listBgs = EntityFactory.get_entity("Background")
        if isinstance(listBgs, list):
            self.entity_list.extend(listBgs)
        self.score_service = score_service or ScoreService()

    def save(self, game_mode: str, player_score: list[int]):
        pygame.mixer_music.load(asset_path("sondes", "Menu.mp3"))
        pygame.mixer_music.set_volume(VOLUME["music"])
        pygame.mixer_music.play(-1)
        name = ""
        text, score = self.score_service.calculate_score(game_mode, player_score)

        while True:
            for bgEntity in self.entity_list:
                bgEntity.move()
                self.window.blit(bgEntity.surf, bgEntity.rect)

            draw_text(self.window, "YOU WIN!!", 120, C_CYAN_NEON, center_pos=SCORE_POS["title"])
            if text != "Draw":
                draw_text(self.window, f"Score: {str(score)}", 62, C_RED_NEON, center_pos=SCORE_POS["score"])
            draw_text(self.window, text, 42, C_PURPLE_ELECTRIC, center_pos=SCORE_POS["label"])

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN and len(name) >= 1:
                        if score > 0 and text != "Draw":
                            self.score_service.save_score(name, score, self.score_service.get_formatted_date())
                            self.show()
                        return
                    elif event.key == pygame.K_BACKSPACE:
                        name = name[:-1]
                    else:
                        if len(name) < 3 and event.unicode.isalpha():
                            name += event.unicode

            draw_text(self.window, name, 120, C_CYAN_NEON, center_pos=SCORE_POS["name"])
            pygame.display.flip()

    def show(self):
        pygame.mixer_music.load(asset_path("sondes", "Menu.mp3"))
        pygame.mixer_music.set_volume(VOLUME["music"])
        pygame.mixer_music.play(-1)
        list_scores = self.score_service.get_top10()

        while True:
            for bgEntity in self.entity_list:
                bgEntity.move()
                self.window.blit(bgEntity.surf, bgEntity.rect)

            draw_text(self.window, "TOP 10 SCORE", 80, C_RED_NEON, center_pos=SCORE_POS["title"])
            draw_text(
                self.window,
                "        Name         SCORE          DATE            ",
                50,
                C_PURPLE_ELECTRIC,
                center_pos=SCORE_POS["label"],
            )

            for index, player_score in enumerate(list_scores):
                _, name, score, date = player_score
                text = f"    {index + 1:02d} - {name.ljust(3, '_')}               {int(score):08d}           {date}"
                draw_text(self.window, text, 32, C_CYAN_NEON, center_pos=SCORE_POS[index])

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    return

            pygame.display.flip()
