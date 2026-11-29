"""Compatibilidad temporal: el repositorio canónico vive en ``modules.usuarios``."""

from app.modules.usuarios.repository import UsuarioRepository

__all__ = ["UsuarioRepository"]
