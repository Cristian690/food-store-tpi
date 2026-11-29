from pydantic import ConfigDict
from sqlmodel import SQLModel


class ProductoCategoriaCreate(SQLModel):
    producto_id: int
    categoria_id: int
    es_principal: bool = False


class ProductoCategoriaAssign(SQLModel):
    categoria_id: int
    es_principal: bool = False


class ProductoCategoriaRead(ProductoCategoriaCreate):
    model_config = ConfigDict(from_attributes=True)
