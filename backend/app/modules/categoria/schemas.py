from typing import Annotated

from pydantic import ConfigDict, Field, StringConstraints
from sqlmodel import SQLModel

TextoRequerido = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=100)]


class CategoriaBase(SQLModel):
    model_config = ConfigDict(extra="forbid")

    nombre: TextoRequerido = Field(examples=["Bebidas"])
    descripcion: str = Field(default="", examples=["Productos para beber"])


class CategoriaCreate(CategoriaBase):
    pass


class CategoriaUpdate(SQLModel):
    model_config = ConfigDict(extra="forbid")

    nombre: TextoRequerido | None = None
    descripcion: str | None = None


class CategoriaRead(CategoriaBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    activo: bool
