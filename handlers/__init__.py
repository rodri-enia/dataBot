"""Handlers de Slack: app_mention y flujos por comando."""
from .mention import register_mention_handlers

__all__ = ["register_mention_handlers"]
