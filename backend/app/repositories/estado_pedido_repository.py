"""Compatibilidad temporal: el repositorio canónico vive en ``modules.pedido``."""

from app.modules.pedido.repository import EstadoPedidoRepository

__all__ = ["EstadoPedidoRepository"]
