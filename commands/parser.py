"""Parser de intención por palabras clave (sin NLU)."""
from __future__ import annotations

import re

GUARDAR_KEYWORDS = ("guardá", "guarda", "guardar", "guardalo", "guardala", "guardalo", "save", "saved")
LISTAR_KEYWORDS = ("qué tenés", "que tenes", "qué tienes", "que tienes", "listar", "lista", "archivos", "listado", "qué archivos", "que archivos")
ENVIAR_KEYWORDS = ("mandame", "mándame", "envíame", "envia", "dame", "mandá", "manda")


def parse_intent(text: str) -> tuple[str, dict]:
    """
    Limpia el texto (quita mención al bot) y detecta intención.
    Devuelve ("guardar" | "listar" | "enviar" | "unknown", payload).
    payload para "enviar" incluye "name_substring" con el resto del mensaje.
    """
    if not text or not isinstance(text, str):
        return "unknown", {}
    clean = text.strip().lower()
    # Quitar mención tipo <@U123> o "databot"
    clean = re.sub(r"<@[a-z0-9]+>", "", clean, flags=re.IGNORECASE).strip()
    clean = re.sub(r"databot\s*", "", clean, flags=re.IGNORECASE).strip()
    clean = " ".join(clean.split())

    if any(k in clean for k in GUARDAR_KEYWORDS):
        return "guardar", {}
    if any(k in clean for k in LISTAR_KEYWORDS):
        return "listar", {}
    for k in ENVIAR_KEYWORDS:
        if k in clean:
            rest = clean.split(k, 1)[-1].strip()
            return "enviar", {"name_substring": rest or ""}
    return "unknown", {}
