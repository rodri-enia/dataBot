"""Capa de almacenamiento: disco + índice SQLite."""
from .store import save_file, list_files, get_file_path, init_storage

__all__ = ["save_file", "list_files", "get_file_path", "init_storage"]
