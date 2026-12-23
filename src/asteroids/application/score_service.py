from __future__ import annotations

from datetime import datetime

from asteroids.config.settings import MENU_OPTION
from asteroids.infrastructure.database.score_repository import ScoreRepository


class ScoreService:
    def __init__(self, repository: ScoreRepository | None = None):
        self.repository = repository or ScoreRepository()

    def calculate_score(self, game_mode: str, player_score: list[int]) -> tuple[str, int]:
        if game_mode == MENU_OPTION[0]:
            return "Enter your name (3 characters):", int(player_score[0])
        if game_mode == MENU_OPTION[1]:
            score = int((player_score[0] + player_score[1]) / 2)
            return "Enter team name (3 characters):", score
        if game_mode == MENU_OPTION[2]:
            score = max(player_score)
            if player_score[0] > player_score[1]:
                return "Player 1 enter your name (3 characters):", score
            if player_score[1] > player_score[0]:
                return "Player 2 enter your name(3 characters):", score
            return "Draw", score
        return "Enter your name (3 characters):", 0

    @staticmethod
    def get_formatted_date() -> str:
        now = datetime.now()
        current_time = now.strftime("%H:%M")
        current_date = now.strftime("%d/%m/%Y")
        return f"{current_time} - {current_date}"

    def save_score(self, name: str, score: int, date: str) -> None:
        self.repository.save(name=name, score=score, date=date)

    def get_top10(self):
        return self.repository.get_top10()

    def close(self):
        self.repository.close()
