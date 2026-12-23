from __future__ import annotations

import sqlite3
from pathlib import Path

from asteroids.config.settings import DB_PATH


def get_connection(db_path: str | Path | None = None) -> sqlite3.Connection:
    path = Path(db_path) if db_path is not None else Path(DB_PATH)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    _ensure_schema(conn)
    return conn


def _ensure_schema(conn: sqlite3.Connection) -> None:
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='dados'")
    exists = cur.fetchone() is not None
    if not exists:
        cur.execute(
            """
            CREATE TABLE dados (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                score INTEGER NOT NULL,
                date TEXT NOT NULL
            )
            """
        )
        conn.commit()
        return

    cur.execute("PRAGMA table_info(dados)")
    cols = {row[1]: (row[2] or "").upper() for row in cur.fetchall()}
    score_type = cols.get("score", "")
    if score_type != "INTEGER":
        # Migração segura para ordenar score numericamente, preservando dados.
        cur.execute("ALTER TABLE dados RENAME TO dados_old")
        cur.execute(
            """
            CREATE TABLE dados (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                score INTEGER NOT NULL,
                date TEXT NOT NULL
            )
            """
        )
        cur.execute(
            """
            INSERT INTO dados(id, name, score, date)
            SELECT id, name, CAST(score AS INTEGER), date FROM dados_old
            """
        )
        cur.execute("DROP TABLE dados_old")
        conn.commit()
