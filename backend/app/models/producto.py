"""Compatibilidad temporal: el modelo canónico vive en ``modules.producto``."""

from app.modules.producto.models import Producto

__all__ = ["Producto"]
