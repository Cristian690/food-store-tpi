"""Compatibilidad temporal: el repositorio canónico vive en ``modules.categoria``."""

from app.modules.categoria.repository import CategoriaRepository

__all__ = ["CategoriaRepository"]
