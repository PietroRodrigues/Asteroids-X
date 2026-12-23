from __future__ import annotations

import sys
from pathlib import Path

try:
    import pygame
except Exception:  # pragma: no cover - permite importar settings sem pygame (testes/CI)
    class _K:
        K_w = 119
        K_s = 115
        K_a = 97
        K_d = 100
        K_UP = 273
        K_DOWN = 274
        K_LEFT = 276
        K_RIGHT = 275
        K_SPACE = 32
        K_RETURN = 13
        USEREVENT = 24

    pygame = _K()  # type: ignore


def _base_dir() -> Path:
    # Suporta execução normal e build cx_Freeze (sys.executable).
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    # src/asteroids/config/settings.py -> raiz do projeto
    return Path(__file__).resolve().parents[3]


BASE_DIR = _base_dir()
ASSETS_DIR = BASE_DIR / "Assets"
DB_PATH = BASE_DIR / "DBScore.db"


def asset_path(*parts: str) -> str:
    return str(ASSETS_DIR.joinpath(*parts))


# Window
WIN_WIDTH = 720
WIN_HEIGHT = 720

# Colors
C_WHITE = (255, 255, 255)
C_RED_NEON = (255, 46, 99)
C_CYAN_NEON = (102, 252, 241)
C_PURPLE_ELECTRIC = (157, 0, 255)

# Menu
MENU_OPTION = (
    "NEW GAME 1P",
    "NEW GAME 2P - COOPERATIVE",
    "NEW GAME 2P - COMPETITIVE",
    "SCORE",
    "EXIT",
)

ENTITY_SPEED = {
    "bkgd_0": 0.3,
    "bkgd_1": 0.4,
    "bkgd_2": 0.6,
    "Player1": 3,
    "Player2": 3,
    "bulletPlayer1": 8,
    "bulletPlayer2": 8,
    "AsteroidLarge": 1,
    "AsteroidMedium": 2,
    "AsteroidSmall": 3,
}
ENTITY_HEALTH = {
    "Player1": 500,
    "Player2": 500,
    "AsteroidLarge": 10,
    "AsteroidMedium": 10,
    "AsteroidSmall": 10,
}

TIMEOUT_LEVEL = 100000  # 100 seconds
EVENT_TIMEOUT = pygame.USEREVENT + 2
TIMEOUT_STAP = 100
EVENT_ASTEROIDS = pygame.USEREVENT + 1
ASTEROIDS_SPAWN_RATE = 6000  # milliseconds

ASTEROIDS_LIMIT = {"Level1": 10, "Level2": 15}

PLAYER_KEY_UP = {"Player1": pygame.K_w, "Player2": pygame.K_UP}
PLAYER_KEY_DOWN = {"Player1": pygame.K_s, "Player2": pygame.K_DOWN}
PLAYER_KEY_LEFT = {"Player1": pygame.K_a, "Player2": pygame.K_LEFT}
PLAYER_KEY_RIGHT = {"Player1": pygame.K_d, "Player2": pygame.K_RIGHT}
PLAYER_KEY_SHOOT = {"Player1": pygame.K_SPACE, "Player2": pygame.K_RETURN}

ENTITY_SHOOT_DELAY = {"Player1": 30, "Player2": 30}

ENTITY_DAMAGE = {
    "bulletPlayer1": 10,
    "bulletPlayer2": 10,
    "AsteroidLarge": 500,
    "AsteroidMedium": 100,
    "AsteroidSmall": 20,
}

ENTITY_SCORE = {"AsteroidLarge": 100, "AsteroidMedium": 100, "AsteroidSmall": 100}

VOLUME = {"music": 0.07, "sound": 0.1}

SCORE_POS = {
    "title": (WIN_WIDTH / 2, 100),
    "score": (WIN_WIDTH / 2, 200),
    "label": (WIN_WIDTH / 2, 260),
    "name": (WIN_WIDTH / 2, WIN_HEIGHT / 2 + 100),
    0: (WIN_WIDTH / 2, 320),
    1: (WIN_WIDTH / 2, 350),
    2: (WIN_WIDTH / 2, 380),
    3: (WIN_WIDTH / 2, 410),
    4: (WIN_WIDTH / 2, 440),
    5: (WIN_WIDTH / 2, 470),
    6: (WIN_WIDTH / 2, 500),
    7: (WIN_WIDTH / 2, 530),
    8: (WIN_WIDTH / 2, 560),
    9: (WIN_WIDTH / 2, 590),
}
