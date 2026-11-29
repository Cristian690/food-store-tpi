"""Compatibilidad temporal: el modelo canónico vive en ``modules.pedido``."""

from app.modules.pedido.models import Pedido

__all__ = ["Pedido"]
