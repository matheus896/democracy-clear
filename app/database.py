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
                video_status TEXT,
                video_url TEXT,
                criado_em TEXT DEFAULT (datetime('now'))
            )
        """)
        existentes = {row[1] for row in conn.execute("PRAGMA table_info(traducoes)")}
        if "video_status" not in existentes:
            conn.execute("ALTER TABLE traducoes ADD COLUMN video_status TEXT")
        if "video_url" not in existentes:
            conn.execute("ALTER TABLE traducoes ADD COLUMN video_url TEXT")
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


def iniciar_video(id: str, db_path: str = DB_PATH) -> bool:
    with sqlite3.connect(db_path) as conn:
        cur = conn.execute(
            "UPDATE traducoes SET video_status = 'processing', video_url = NULL "
            "WHERE id = ? AND (video_status IS NULL OR video_status != 'processing')",
            (id,),
        )
        conn.commit()
        return cur.rowcount > 0


def atualizar_video(
    id: str, status: str, url: str | None = None, db_path: str = DB_PATH
) -> None:
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            "UPDATE traducoes SET video_status = ?, video_url = ? WHERE id = ?",
            (status, url, id),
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
