import os

from flask import Flask, request, jsonify
from slack_bolt import App as BoltApp
from slack_bolt.adapter.flask import SlackRequestHandler

from handlers import register_mention_handlers
from storage import init_storage

flask_app = Flask(__name__)

bolt_app = BoltApp(
    token=os.environ.get("SLACK_BOT_TOKEN", ""),
    signing_secret=os.environ.get("SLACK_SIGNING_SECRET", ""),
)

init_storage()
register_mention_handlers(bolt_app)

handler = SlackRequestHandler(bolt_app)


@flask_app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "dataBot"}), 200


@flask_app.route("/slack/events", methods=["POST"])
def slack_events():
    return handler.handle(request)


if __name__ == "__main__":
    flask_app.run(host="0.0.0.0", port=8080)
