"""Guardado a disco e índice SQLite para archivos."""
from __future__ import annotations

import os
import sqlite3
import uuid
from datetime import datetime

from config import STORAGE_ROOT, DATABASE_PATH

_TABLE = """
CREATE TABLE IF NOT EXISTS files (
    id TEXT PRIMARY KEY,
    slack_file_id TEXT NOT NULL,
    original_name TEXT NOT NULL,
    saved_path TEXT NOT NULL,
    channel_id TEXT NOT NULL,
    user_id TEXT NOT NULL,
    uploaded_at TEXT NOT NULL
)
"""
_INDEX_CHANNEL = "CREATE INDEX IF NOT EXISTS idx_files_channel ON files(channel_id)"
_INDEX_UPLOADED = "CREATE INDEX IF NOT EXISTS idx_files_uploaded ON files(uploaded_at)"


def init_storage():
    """Crea la carpeta de almacenamiento y la base SQLite con su esquema."""
    os.makedirs(STORAGE_ROOT, exist_ok=True)
    with sqlite3.connect(DATABASE_PATH) as conn:
        conn.execute(_TABLE)
        conn.execute(_INDEX_CHANNEL)
        conn.execute(_INDEX_UPLOADED)
        conn.commit()


def _slug():
    return uuid.uuid4().hex[:12]


def save_file(
    *,
    content: bytes,
    original_name: str,
    slack_file_id: str,
    channel_id: str,
    user_id: str,
) -> str:
    """
    Guarda el archivo en disco bajo storage/{channel_id}/{date}/{slug}_{original_name}
    y registra la entrada en SQLite. Devuelve el id interno del registro.
    """
    init_storage()
    date_str = datetime.utcnow().strftime("%Y-%m-%d")
    dir_path = os.path.join(STORAGE_ROOT, channel_id, date_str)
    os.makedirs(dir_path, exist_ok=True)
    safe_name = original_name.replace("/", "_").replace("\\", "_")
    if not safe_name.strip():
        safe_name = "file"
    slug = _slug()
    filename = f"{slug}_{safe_name}"
    full_path = os.path.join(dir_path, filename)
    with open(full_path, "wb") as f:
        f.write(content)
    rel_path = os.path.join(channel_id, date_str, filename)
    row_id = _slug()
    uploaded_at = datetime.utcnow().isoformat() + "Z"
    with sqlite3.connect(DATABASE_PATH) as conn:
        conn.execute(
            "INSERT INTO files (id, slack_file_id, original_name, saved_path, channel_id, user_id, uploaded_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (row_id, slack_file_id, original_name, rel_path, channel_id, user_id, uploaded_at),
        )
        conn.commit()
    return row_id


def list_files(
    channel_id: str | None = None,
    user_id: str | None = None,
    since: str | None = None,
    limit: int = 50,
):
    """
    Lista archivos del índice. Filtros opcionales: channel_id, user_id, since (ISO date).
    Devuelve lista de dicts con id, original_name, saved_path, channel_id, user_id, uploaded_at.
    """
    init_storage()
    query = "SELECT id, original_name, saved_path, channel_id, user_id, uploaded_at FROM files WHERE 1=1"
    params = []
    if channel_id:
        query += " AND channel_id = ?"
        params.append(channel_id)
    if user_id:
        query += " AND user_id = ?"
        params.append(user_id)
    if since:
        query += " AND uploaded_at >= ?"
        params.append(since)
    query += " ORDER BY uploaded_at DESC LIMIT ?"
    params.append(limit)
    with sqlite3.connect(DATABASE_PATH) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(query, params).fetchall()
    return [dict(r) for r in rows]


def get_file_path(
    file_id: str | None = None,
    channel_id: str | None = None,
    name_substring: str | None = None,
) -> str | None:
    """
    Resuelve a una ruta absoluta en disco.
    - Por file_id: id interno del registro.
    - Por channel_id + name_substring: primer archivo cuyo original_name contenga el substring.
    Devuelve None si no hay match.
    """
    init_storage()
    with sqlite3.connect(DATABASE_PATH) as conn:
        if file_id:
            row = conn.execute("SELECT saved_path FROM files WHERE id = ?", (file_id,)).fetchone()
        elif channel_id and name_substring:
            row = conn.execute(
                "SELECT saved_path FROM files WHERE channel_id = ? AND original_name LIKE ? ORDER BY uploaded_at DESC LIMIT 1",
                (channel_id, f"%{name_substring}%"),
            ).fetchone()
        else:
            return None
    if not row:
        return None
    return os.path.join(STORAGE_ROOT, row[0])
