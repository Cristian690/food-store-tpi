from datetime import datetime
from typing import Literal

from pydantic import ConfigDict, Field, model_validator
from sqlmodel import SQLModel

EstadoPedido = Literal["PENDIENTE", "EN_PREPARACION", "ENTREGADO", "CANCELADO"]
FormaPago = Literal["EFECTIVO", "TRANSFERENCIA"]


class DetallePedidoCreate(SQLModel):
    model_config = ConfigDict(extra="forbid")

    producto_id: int = Field(gt=0)
    cantidad: int = Field(ge=1)


class PedidoCreate(SQLModel):
    model_config = ConfigDict(extra="forbid")

    items: list[DetallePedidoCreate] = Field(min_length=1)
    forma_pago: FormaPago
    direccion_entrega: str = Field(min_length=5, max_length=200)
    notas: str | None = None

    @model_validator(mode="after")
    def productos_no_repetidos(self) -> "PedidoCreate":
        producto_ids = [detalle.producto_id for detalle in self.items]
        if len(producto_ids) != len(set(producto_ids)):
            raise ValueError("Un producto no puede repetirse en los detalles del pedido")
        return self


class CambioEstado(SQLModel):
    model_config = ConfigDict(extra="forbid")

    estado: EstadoPedido


PedidoUpdate = CambioEstado


class DetallePedidoRead(SQLModel):
    model_config = ConfigDict(from_attributes=True)

    producto_id: int
    nombre_producto: str
    precio_unitario: float
    cantidad: int
    subtotal: float


class PedidoRead(SQLModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    usuario_id: int
    estado: EstadoPedido
    # Los pedidos nuevos siempre completan ambos campos en PedidoCreate. Se
    # permiten NULL solamente al leer registros históricos de unidades previas.
    forma_pago: FormaPago | None
    direccion_entrega: str | None
    notas: str | None
    total: float
    created_at: datetime
    updated_at: datetime
    items: list[DetallePedidoRead]


class PedidosPaginados(SQLModel):
    total: int
    items: list[PedidoRead]


class ResumenPedidos(SQLModel):
    pendientes: int
    en_preparacion: int
    entregados: int
    cancelados: int
    pedidos_hoy: int
    ingresos_entregados: float
