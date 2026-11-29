from datetime import datetime, timedelta, timezone

from sqlalchemy import func
from sqlmodel import select

from app.core.base_repository import BaseRepository
from app.modules.pedido.models import DetallePedido, EstadoPedido, FormaPago, Pedido


class PedidoRepository(BaseRepository[Pedido]):
    model = Pedido

    def list_paginated(
        self,
        skip: int,
        limit: int,
        estado: str | None = None,
        usuario_id: int | None = None,
    ) -> tuple[int, list[Pedido]]:
        filters = []
        if estado is not None:
            filters.append(Pedido.estado == estado)
        if usuario_id is not None:
            filters.append(Pedido.usuario_id == usuario_id)

        count_statement = select(func.count()).select_from(Pedido)
        items_statement = select(Pedido)
        if filters:
            count_statement = count_statement.where(*filters)
            items_statement = items_statement.where(*filters)

        total = int(self.session.exec(count_statement).one())
        pedidos = list(
            self.session.exec(
                items_statement.order_by(Pedido.created_at.desc(), Pedido.id.desc()).offset(skip).limit(limit)
            )
        )
        return total, pedidos

    def summary(self, now: datetime | None = None) -> dict[str, int | float]:
        reference = now or datetime.now(timezone.utc)
        start_of_day = reference.replace(hour=0, minute=0, second=0, microsecond=0)
        start_of_next_day = start_of_day + timedelta(days=1)
        statement = select(
            func.count().filter(Pedido.estado == "PENDIENTE"),
            func.count().filter(Pedido.estado == "EN_PREPARACION"),
            func.count().filter(Pedido.estado == "ENTREGADO"),
            func.count().filter(Pedido.estado == "CANCELADO"),
            func.count().filter((Pedido.created_at >= start_of_day) & (Pedido.created_at < start_of_next_day)),
            func.coalesce(func.sum(Pedido.total).filter(Pedido.estado == "ENTREGADO"), 0.0),
        )
        row = self.session.exec(statement).one()
        return {
            "pendientes": int(row[0]),
            "en_preparacion": int(row[1]),
            "entregados": int(row[2]),
            "cancelados": int(row[3]),
            "pedidos_hoy": int(row[4]),
            "ingresos_entregados": float(row[5]),
        }

    def get_active(self, pedido_id: int) -> Pedido | None:
        return self.session.get(Pedido, pedido_id)

    def get_for_update(self, pedido_id: int) -> Pedido | None:
        statement = select(Pedido).where(Pedido.id == pedido_id).with_for_update()
        return self.session.exec(statement).first()

    def add(self, pedido: Pedido) -> Pedido:
        self.session.add(pedido)
        self.session.flush()
        return pedido


class DetallePedidoRepository(BaseRepository[DetallePedido]):
    model = DetallePedido

    def list_by_pedido(self, pedido_id: int) -> list[DetallePedido]:
        return list(self.session.exec(select(DetallePedido).where(DetallePedido.pedido_id == pedido_id)))

    def exists_by_producto(self, producto_id: int) -> bool:
        statement = select(DetallePedido).where(DetallePedido.producto_id == producto_id)
        return self.session.exec(statement).first() is not None


class FormaPagoRepository(BaseRepository[FormaPago]):
    model = FormaPago

    def list_active(self) -> list[FormaPago]:
        return list(self.session.exec(select(FormaPago).where(FormaPago.activo.is_(True))))

    def get(self, codigo: str) -> FormaPago | None:
        return self.session.get(FormaPago, codigo)


class EstadoPedidoRepository(BaseRepository[EstadoPedido]):
    model = EstadoPedido

    def list(self) -> list[EstadoPedido]:
        return list(self.session.exec(select(EstadoPedido).order_by(EstadoPedido.orden)))

    def get(self, codigo: str) -> EstadoPedido | None:
        return self.session.get(EstadoPedido, codigo)
