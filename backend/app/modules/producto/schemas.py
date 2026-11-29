from typing import Annotated

from pydantic import ConfigDict, Field, StringConstraints
from sqlmodel import SQLModel

from app.modules.categoria.schemas import CategoriaRead

NombreProducto = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class ProductoBase(SQLModel):
    model_config = ConfigDict(extra="forbid")

    categoria_id: int = Field(gt=0)
    nombre: NombreProducto = Field(examples=["Hamburguesa clásica"])
    descripcion: str = Field(min_length=1, examples=["Hamburguesa con carne y vegetales"])
    precio_base: float = Field(ge=0, examples=[150.50])
    imagen_url: str = Field(default="", max_length=2048)
    stock: int = Field(default=0, ge=0)
    disponible: bool = True


class ProductoCreate(ProductoBase):
    pass


class ProductoUpdate(SQLModel):
    model_config = ConfigDict(extra="forbid")

    categoria_id: int | None = Field(default=None, gt=0)
    nombre: NombreProducto | None = None
    descripcion: str | None = Field(default=None, min_length=1)
    precio_base: float | None = Field(default=None, ge=0)
    imagen_url: str | None = Field(default=None, max_length=2048)
    stock: int | None = Field(default=None, ge=0)
    disponible: bool | None = None


class ProductoStockUpdate(SQLModel):
    model_config = ConfigDict(extra="forbid")

    stock: int = Field(ge=0)
    disponible: bool


class ProductoRead(ProductoBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    activo: bool
    categoria: CategoriaRead


class ProductosPaginados(SQLModel):
    total: int
    items: list[ProductoRead]
