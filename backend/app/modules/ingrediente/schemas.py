from typing import Annotated

from pydantic import ConfigDict, StringConstraints
from sqlmodel import SQLModel

NombreIngrediente = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class IngredienteBase(SQLModel):
    nombre: NombreIngrediente


class IngredienteCreate(IngredienteBase):
    pass


class IngredienteUpdate(IngredienteBase):
    pass


class IngredienteRead(IngredienteBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
