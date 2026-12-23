import os
import sys

# Permite executar `python main.py` sem instalacao do pacote.
ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)


def main() -> None:
    from asteroids.application.game_controller import Game

    game = Game()
    game.run()


if __name__ == "__main__":
    main()
