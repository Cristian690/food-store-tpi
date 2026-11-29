"""Modelos de roles de unidades previas conservados fuera del modelo activo del TPI.

El TPI representa el rol directamente en ``Usuario.role``. Estas tablas no se eliminan
ni se cargan durante el arranque: siguen disponibles únicamente para consultar o migrar
datos históricos si fuera necesario.
"""

from datetime import datetime, timezone

from sqlalchemy import Column, String
from sqlmodel import Field, SQLModel


class Rol(SQLModel, table=True):
    __tablename__ = "roles"

    id: int | None = Field(default=None, primary_key=True)
    nombre: str = Field(
        sa_column=Column(String(100), unique=True, index=True, nullable=False),
    )
    descripcion: str = Field(default="", nullable=False)


class UsuarioRol(SQLModel, table=True):
    __tablename__ = "usuario_roles"

    usuario_id: int = Field(foreign_key="usuarios.id", primary_key=True)
    rol_id: int = Field(foreign_key="roles.id", primary_key=True)
    asignado_por_id: int | None = Field(default=None, foreign_key="usuarios.id", nullable=True)
    expires_at: datetime | None = Field(default=None, nullable=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc), nullable=False)
