"""Compatibilidad temporal: el repositorio canónico vive en ``modules.producto``."""

from app.modules.producto.repository import ProductoRepository, ProductoReservado

__all__ = ["ProductoRepository", "ProductoReservado"]
