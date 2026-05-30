import sqlite3
import json

DB_PATH = "session/democracia.db"


def init_db(db_path: str = DB_PATH) -> None:
    with sqlite3.connect(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS traducoes (
                id TEXT PRIMARY KEY,
                texto_original TEXT NOT NULL,
                resultado_json TEXT,
                status TEXT NOT NULL DEFAULT 'processing',
                criado_em TEXT DEFAULT (datetime('now'))
            )
        """)
        conn.commit()


def criar_traducao(id: str, texto_original: str, db_path: str = DB_PATH) -> None:
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            "INSERT INTO traducoes (id, texto_original, status) VALUES (?, ?, 'processing')",
            (id, texto_original),
        )
        conn.commit()


def atualizar_traducao(id: str, resultado_json: str, db_path: str = DB_PATH) -> None:
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            "UPDATE traducoes SET resultado_json = ?, status = 'completed' WHERE id = ?",
            (resultado_json, id),
        )
        conn.commit()


def atualizar_status(id: str, status: str, db_path: str = DB_PATH) -> None:
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            "UPDATE traducoes SET status = ? WHERE id = ?",
            (status, id),
        )
        conn.commit()


def obter_traducao(id: str, db_path: str = DB_PATH):
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT * FROM traducoes WHERE id = ?", (id,)
        ).fetchone()
        if row is None:
            return None
        return dict(row)
