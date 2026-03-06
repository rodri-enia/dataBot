# dataBot

Bot de Slack con Flask y Bolt, dockerizado. Incluye un endpoint de salud para verificar que el servicio está en marcha.

## Requisitos previos

- Crear una app en [api.slack.com/apps](https://api.slack.com/apps) (From scratch).
- En **OAuth & Permissions** agregar los scopes del bot (p. ej. `chat:write`, `files:write`, `files:read`).
- **Install to Workspace** y copiar el **Bot User OAuth Token** (`xoxb-...`).
- En **Basic Information** → **App Credentials** copiar el **Signing Secret**.

## Variables de entorno

Copia `.env.example` a `.env` y rellena los valores:

```bash
cp .env.example .env
```

- `SLACK_BOT_TOKEN`: Bot User OAuth Token de la app.
- `SLACK_SIGNING_SECRET`: Signing Secret de la app (para verificar peticiones de Slack).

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

Para que el bot reaccione a mensajes en Slack (p. ej. al escribir "hello" y que responda "¡Hola!"), hay que configurar **Event Subscriptions** en api.slack.com y apuntar la Request URL a tu instancia pública (p. ej. `https://tu-dominio/slack/events`). En desarrollo se puede usar un túnel como ngrok.
