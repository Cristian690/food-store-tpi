from pydantic import ConfigDict, Field
from sqlmodel import SQLModel


class ProveedorBase(SQLModel):
    codigo: str = Field(min_length=1)
    razon_social: str = Field(min_length=3)
    cuit: str = Field(min_length=11, max_length=15)
    email: str = ""
    telefono: str = ""
    activo: bool = True


class ProveedorCreate(ProveedorBase):
    pass


class ProveedorUpdate(ProveedorBase):
    pass


class ProveedorRead(ProveedorBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
