import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from asteroids.game.systems.collision_system import update_collisions, update_health_and_score  # noqa: E402


# Compatibilidade com API antiga
class EntityMediator:
    @staticmethod
    def verify_colision(entity_list):
        update_collisions(entity_list)

    @staticmethod
    def verify_health(entity_list):
        update_health_and_score(entity_list)
