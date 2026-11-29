"""Compatibilidad temporal: el repositorio canónico vive en ``modules.pedido``."""

from app.modules.pedido.repository import PedidoRepository

__all__ = ["PedidoRepository"]
