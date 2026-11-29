"""Compatibilidad temporal: el modelo canónico vive en ``modules.pedido``."""

from app.modules.pedido.models import DetallePedido

__all__ = ["DetallePedido"]
