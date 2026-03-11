"""Configuración de dataBot: rutas de almacenamiento e índice."""
import os

# Raíz donde se guardan los archivos: storage/{channel_id}/{date}/{filename}
STORAGE_ROOT = os.environ.get("DATABOT_STORAGE_ROOT", os.path.join(os.path.dirname(__file__), "storage_data"))

# Base de datos SQLite para el índice de archivos (misma carpeta que los datos o al lado)
DATABASE_PATH = os.environ.get("DATABOT_DATABASE_PATH", os.path.join(STORAGE_ROOT, "index.db"))
