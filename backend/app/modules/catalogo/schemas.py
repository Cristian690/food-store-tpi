from pydantic import ConfigDict
from sqlmodel import SQLModel


class FormaPagoRead(SQLModel):
    model_config = ConfigDict(from_attributes=True)

    codigo: str
    descripcion: str
    activo: bool


class EstadoPedidoRead(SQLModel):
    model_config = ConfigDict(from_attributes=True)

    codigo: str
    descripcion: str
    orden: int
    es_terminal: bool
