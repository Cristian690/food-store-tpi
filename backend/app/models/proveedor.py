from sqlmodel import Field, SQLModel


class Proveedor(SQLModel, table=True):
    __tablename__ = "proveedores"

    id: int | None = Field(default=None, primary_key=True)
    codigo: str = Field(index=True, nullable=False)
    razon_social: str = Field(nullable=False)
    cuit: str = Field(nullable=False)
    email: str = Field(default="", nullable=False)
    telefono: str = Field(default="", nullable=False)
    activo: bool = Field(default=True, nullable=False)
