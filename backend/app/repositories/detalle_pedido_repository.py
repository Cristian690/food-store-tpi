"""Compatibilidad temporal: el repositorio canónico vive en ``modules.pedido``."""

from app.modules.pedido.repository import DetallePedidoRepository

__all__ = ["DetallePedidoRepository"]
