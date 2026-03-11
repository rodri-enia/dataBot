# dataBot

Bot de Slack (Flask + Bolt) que actúa como compañero de trabajo: recibe y guarda archivos por mención, lista lo guardado y envía archivos cuando se los piden. Todas las interacciones son por **@dataBot** + petición.

## Requisitos previos

- Crear una app en [api.slack.com/apps](https://api.slack.com/apps) (From scratch).
- En **OAuth & Permissions** agregar los scopes del bot:
  - `chat:write`
  - `files:write`
  - `files:read`
  - `channels:history` (canales públicos donde está el bot)
  - `groups:history` (canales privados donde está el bot)
- **Install to Workspace** y copiar el **Bot User OAuth Token** (`xoxb-...`).
- En **Basic Information** → **App Credentials** copiar el **Signing Secret**.
- En **Event Subscriptions**: activar y suscribir **Bot Events** a `app_mention`. Request URL: `https://tu-dominio/slack/events` (en desarrollo usar ngrok).

## Variables de entorno

Copia `.env.example` a `.env` y rellena los valores:

```bash
cp .env.example .env
```

- `SLACK_BOT_TOKEN`: Bot User OAuth Token de la app.
- `SLACK_SIGNING_SECRET`: Signing Secret de la app (para verificar peticiones de Slack).
- `DATABOT_STORAGE_ROOT`: (opcional) Carpeta donde se guardan los archivos. Por defecto: `dataBot/storage_data`.
- `DATABOT_DATABASE_PATH`: (opcional) Ruta del SQLite de índice. Por defecto: `{STORAGE_ROOT}/index.db`.

## Ejecución local

```bash
cd dataBot
pip install -r requirements.txt
python app.py
```

El servidor escucha en `http://0.0.0.0:8080`.

## Ejecución con Docker

```bash
cd dataBot
docker build -t databot .
docker run -p 8080:8080 --env-file .env databot
```

## Verificación

Comprobar que el servicio responde:

```bash
curl http://localhost:8080/health
```

Respuesta esperada (200):

```json
{"status":"ok","service":"dataBot"}
```

## Uso en Slack

Todas las interacciones son por mención **@dataBot** y luego la petición:

- **Guardar:** Adjuntá un archivo (PDF, DOCX, DOC, XLSX, XLS, imágenes) y escribí por ejemplo: *@dataBot guardá esto*.
- **Listar:** *@dataBot qué tenés* o *@dataBot listar archivos*.
- **Recibir un archivo:** *@dataBot mandame el informe.pdf* (o parte del nombre).

Los archivos se guardan en disco por canal y fecha; el índice es SQLite.
