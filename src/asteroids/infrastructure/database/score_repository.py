from __future__ import annotations

from typing import Any

from asteroids.infrastructure.database.connection import get_connection


class ScoreRepository:
    def __init__(self, db_path=None):
        self.conn = get_connection(db_path)

    def save(self, name: str, score: int, date: str) -> None:
        self.conn.execute(
            "INSERT INTO dados(name, score, date) VALUES(?, ?, ?)",
            (name, int(score), date),
        )
        self.conn.commit()

    def get_top10(self) -> list[tuple[Any, ...]]:
        rows = self.conn.execute(
            "SELECT * FROM dados ORDER BY CAST(score AS INTEGER) DESC, id ASC LIMIT 10"
        ).fetchall()
        return list(rows)

    def close(self) -> None:
        self.conn.close()
