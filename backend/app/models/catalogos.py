"""Compatibilidad temporal: los catálogos del pedido viven en ``modules.pedido``."""

from app.modules.pedido.models import EstadoPedido, FormaPago

__all__ = ["EstadoPedido", "FormaPago"]
