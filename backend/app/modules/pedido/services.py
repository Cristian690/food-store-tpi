from __future__ import annotations

from app.modules.pedido.models import DetallePedido, Pedido
from app.modules.pedido.schemas import (
    DetallePedidoRead,
    PedidoCreate,
    PedidoRead,
    PedidosPaginados,
    PedidoUpdate,
    ResumenPedidos,
)
from app.modules.pedido.unit_of_work import PedidoUnitOfWork


class PedidoNoEncontrado(Exception):
    pass


class ProductoNoEncontrado(Exception):
    pass


class ProductoNoDisponible(Exception):
    pass


class StockInsuficiente(Exception):
    pass


class TransicionInvalida(Exception):
    pass


class PedidoAjeno(Exception):
    pass


class CancelacionNoPermitida(Exception):
    pass


class PedidoService:
    TRANSICIONES_PERMITIDAS = {
        "PENDIENTE": {"EN_PREPARACION", "CANCELADO"},
        "EN_PREPARACION": {"ENTREGADO", "CANCELADO"},
        "ENTREGADO": set(),
        "CANCELADO": set(),
    }

    def __init__(self, uow_factory: type[PedidoUnitOfWork] = PedidoUnitOfWork):
        self.uow_factory = uow_factory

    def list(
        self,
        usuario_id: int,
        is_admin: bool,
        skip: int,
        limit: int,
        estado: str | None,
    ) -> PedidosPaginados:
        with self.uow_factory() as uow:
            total, pedidos = uow.pedidos.list_paginated(
                skip=skip,
                limit=limit,
                estado=estado,
                usuario_id=None if is_admin else usuario_id,
            )
            return PedidosPaginados(
                total=total,
                items=[self._to_read(pedido, uow.detalles.list_by_pedido(pedido.id)) for pedido in pedidos],
            )

    def summary(self) -> ResumenPedidos:
        with self.uow_factory() as uow:
            return ResumenPedidos(**uow.pedidos.summary())

    def get(self, pedido_id: int, usuario_id: int, is_admin: bool) -> PedidoRead:
        with self.uow_factory() as uow:
            pedido = uow.pedidos.get_active(pedido_id)
            if pedido is None:
                raise PedidoNoEncontrado
            if not is_admin and pedido.usuario_id != usuario_id:
                raise PedidoAjeno
            return self._to_read(pedido, uow.detalles.list_by_pedido(pedido.id))

    def create(self, data: PedidoCreate, usuario_id: int) -> PedidoRead:
        with self.uow_factory() as uow:
            pedido = uow.pedidos.add(
                Pedido(
                    usuario_id=usuario_id,
                    forma_pago=data.forma_pago,
                    direccion_entrega=data.direccion_entrega,
                    notas=data.notas,
                    estado="PENDIENTE",
                    total=0,
                )
            )
            detalles: list[DetallePedido] = []
            total = 0.0
            for item in data.items:
                producto = uow.productos.reserve_stock(item.producto_id, item.cantidad)
                if producto is None:
                    self._raise_reservation_error(uow, item.producto_id)
                detalle = DetallePedido(
                    pedido_id=pedido.id,
                    producto_id=producto.id,
                    cantidad=item.cantidad,
                    nombre_producto=producto.nombre,
                    precio_unitario=producto.precio_base,
                    subtotal=item.cantidad * producto.precio_base,
                )
                uow.detalles.add(detalle)
                detalles.append(detalle)
                total += item.cantidad * producto.precio_base
            pedido.total = total
            return self._to_read(pedido, detalles)

    @staticmethod
    def _raise_reservation_error(uow: PedidoUnitOfWork, producto_id: int) -> None:
        """Clasifica un UPDATE condicional fallido sin hacer cambios adicionales."""
        producto = uow.productos.get_including_inactive(producto_id)
        if producto is None or not producto.activo:
            raise ProductoNoEncontrado
        if not producto.disponible:
            raise ProductoNoDisponible
        raise StockInsuficiente

    def change_status(self, pedido_id: int, data: PedidoUpdate) -> PedidoRead:
        with self.uow_factory() as uow:
            pedido = uow.pedidos.get_for_update(pedido_id)
            if pedido is None:
                raise PedidoNoEncontrado
            return self._transition(pedido, data.estado, uow)

    def cancel_own(self, pedido_id: int, usuario_id: int) -> PedidoRead:
        with self.uow_factory() as uow:
            pedido = uow.pedidos.get_for_update(pedido_id)
            if pedido is None:
                raise PedidoNoEncontrado
            if pedido.usuario_id != usuario_id:
                raise PedidoAjeno
            if pedido.estado != "PENDIENTE":
                raise CancelacionNoPermitida
            return self._transition(pedido, "CANCELADO", uow)

    def _transition(self, pedido: Pedido, nuevo_estado: str, uow: PedidoUnitOfWork) -> PedidoRead:
        permitidos = self.TRANSICIONES_PERMITIDAS.get(pedido.estado, set())
        if nuevo_estado not in permitidos:
            raise TransicionInvalida
        detalles = uow.detalles.list_by_pedido(pedido.id)
        if nuevo_estado == "CANCELADO":
            for detalle in detalles:
                if not uow.productos.restore_stock(detalle.producto_id, detalle.cantidad):
                    raise ProductoNoEncontrado
        pedido.estado = nuevo_estado
        return self._to_read(pedido, detalles)

    @staticmethod
    def _to_read(pedido: Pedido, detalles: list[DetallePedido]) -> PedidoRead:
        return PedidoRead(
            id=pedido.id,
            usuario_id=pedido.usuario_id,
            estado=pedido.estado,
            forma_pago=pedido.forma_pago,
            direccion_entrega=pedido.direccion_entrega,
            notas=pedido.notas,
            total=pedido.total,
            created_at=pedido.created_at,
            updated_at=pedido.updated_at,
            items=[DetallePedidoRead.model_validate(detalle) for detalle in detalles],
        )
