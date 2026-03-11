"""Capa aplicación: parser de intención y comandos (guardar, listar, enviar)."""
from .parser import parse_intent
from .actions import run_guardar, run_listar, run_enviar

__all__ = ["parse_intent", "run_guardar", "run_listar", "run_enviar"]
