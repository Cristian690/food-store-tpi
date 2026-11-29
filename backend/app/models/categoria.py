"""Compatibilidad temporal: el modelo canónico vive en ``modules.categoria``."""

from app.modules.categoria.models import Categoria

__all__ = ["Categoria"]
