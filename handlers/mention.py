"""Handler de app_mention: parsea intención y ejecuta guardar/listar/enviar."""
from __future__ import annotations

import os

import requests

from commands import parse_intent, run_guardar, run_listar, run_enviar


def _extract_file_ids_from_event(event: dict) -> list[str]:
    """Extrae ids de archivos del mensaje (event.files) o de bloque de mensaje."""
    file_ids = []
    files = event.get("files") or []
    for f in files:
        fid = f.get("id") if isinstance(f, dict) else getattr(f, "id", None)
        if fid:
            file_ids.append(fid)
    return file_ids


def _collect_file_ids_from_thread(client, channel_id: str, thread_ts: str) -> list[str]:
    """Opcional: recorre mensajes del hilo y recoge file ids. Por ahora devolvemos [] si no hay files en event."""
    return []


def _download_slack_file(client, file_id: str, token: str) -> tuple[bytes, str] | None:
    """Obtiene url_private vía files_info y descarga el contenido. Devuelve (content, original_name) o None."""
    try:
        info = client.files_info(file=file_id)
        f = info.get("file") or {}
        url = f.get("url_private")
        name = f.get("name") or f.get("title") or "file"
        if not url:
            return None
        resp = requests.get(url, headers={"Authorization": f"Bearer {token}"}, timeout=30)
        resp.raise_for_status()
        return resp.content, name
    except Exception:
        return None


def register_mention_handlers(bolt_app):
    """Registra el handler de app_mention en la app de Bolt."""

    @bolt_app.event("app_mention")
    def handle_app_mention(event, client, say, logger):
        text = event.get("text") or ""
        channel_id = event.get("channel", "")
        user_id = event.get("user", "")
        thread_ts = event.get("thread_ts") or event.get("ts")

        intent, payload = parse_intent(text)

        if intent == "guardar":
            file_ids = _extract_file_ids_from_event(event)
            if not file_ids:
                file_ids = _collect_file_ids_from_thread(client, channel_id, thread_ts)
            token = os.environ.get("SLACK_BOT_TOKEN", "")
            if not token:
                say(text="No puedo descargar archivos ahora (falta configuración).", thread_ts=thread_ts)
                return
            saved_names = []
            for fid in file_ids:
                result = _download_slack_file(client, fid, token)
                if result:
                    content, original_name = result
                    run_guardar(
                        content=content,
                        original_name=original_name,
                        slack_file_id=fid,
                        channel_id=channel_id,
                        user_id=user_id,
                    )
                    saved_names.append(original_name)
            if saved_names:
                say(text=f"Guardé {len(saved_names)} archivo(s): {', '.join(saved_names)}", thread_ts=thread_ts)
            else:
                say(text="No encontré archivos en este mensaje. Adjuntá uno y decime «guardá esto».", thread_ts=thread_ts)

        elif intent == "listar":
            files = run_listar(channel_id=channel_id, limit=20)
            if not files:
                say(text="No hay archivos guardados en este canal.", thread_ts=thread_ts)
                return
            lines = [f"• {f['original_name']} ({f['uploaded_at'][:10]})" for f in files]
            say(text="Archivos guardados:\n" + "\n".join(lines), thread_ts=thread_ts)

        elif intent == "enviar":
            name_substring = (payload.get("name_substring") or "").strip()
            if not name_substring:
                say(text="Decime qué archivo querés (ej: «mandame el informe.pdf»).", thread_ts=thread_ts)
                return
            path = run_enviar(channel_id=channel_id, name_substring=name_substring)
            if not path or not os.path.isfile(path):
                say(text=f"No encontré ningún archivo que coincida con «{name_substring}».", thread_ts=thread_ts)
                return
            try:
                with open(path, "rb") as f:
                    content = f.read()
                filename = os.path.basename(path)
                if "_" in filename:
                    filename = filename.split("_", 1)[-1]
                client.files_upload_v2(
                    channel=channel_id,
                    content=content,
                    filename=filename,
                    thread_ts=thread_ts,
                )
                say(text="Listo, te lo envié.", thread_ts=thread_ts)
            except Exception as e:
                logger.exception("Error subiendo archivo a Slack")
                say(text=f"No pude enviar el archivo: {e}", thread_ts=thread_ts)

        else:
            say(
                text="Podés pedirme: guardar archivos (adjuntá y decime «guardá esto»), listar («qué tenés») o que te mande uno («mandame el nombre»).",
                thread_ts=thread_ts,
            )
