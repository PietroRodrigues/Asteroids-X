import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from asteroids.infrastructure.database.score_repository import ScoreRepository  # noqa: E402


class DBProxy:
    """Shim de compatibilidade para a API legada."""

    def __init__(self, db_name):
        self._repo = ScoreRepository(db_name)
        self.db_name = db_name
        self.conection = self._repo.conn

    def save(self, score_dict: dict):
        self._repo.save(score_dict["name"], score_dict["score"], score_dict["date"])

    def relative_top10(self):
        return self._repo.get_top10()

    def close(self):
        return self._repo.close()
