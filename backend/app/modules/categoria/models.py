from typing import TYPE_CHECKING

from sqlalchemy import Column, String
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.modules.producto.models import Producto


class Categoria(SQLModel, table=True):
    __tablename__ = "categorias"

    id: int | None = Field(default=None, primary_key=True)
    nombre: str = Field(
        sa_column=Column(String(100), unique=True, index=True, nullable=False),
    )
    descripcion: str = Field(default="", nullable=False)
    activo: bool = Field(default=True, nullable=False)
    productos: list["Producto"] = Relationship(back_populates="categoria")
