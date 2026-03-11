"""Acciones de comandos: guardar, listar, enviar (usan storage y opcionalmente Slack client)."""
from __future__ import annotations

from storage import save_file as storage_save, list_files, get_file_path


def run_guardar(*, content: bytes, original_name: str, slack_file_id: str, channel_id: str, user_id: str) -> str:
    """Guarda un archivo en disco e índice. Devuelve el id interno."""
    return storage_save(
        content=content,
        original_name=original_name,
        slack_file_id=slack_file_id,
        channel_id=channel_id,
        user_id=user_id,
    )


def run_listar(channel_id: str | None = None, user_id: str | None = None, limit: int = 20):
    """Lista archivos; devuelve lista de dicts con original_name, uploaded_at, id, etc."""
    return list_files(channel_id=channel_id, user_id=user_id, limit=limit)


def run_enviar(channel_id: str, name_substring: str):
    """
    Resuelve el archivo por nombre (substring) en el canal y devuelve la ruta absoluta.
    Si no hay match, devuelve None. El upload a Slack lo hace el handler (necesita client).
    """
    return get_file_path(channel_id=channel_id, name_substring=name_substring)
