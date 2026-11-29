from datetime import datetime

from sqlalchemy import or_
from sqlmodel import Session, select

from app.core.base_repository import BaseRepository
from app.modules.usuarios.legacy_roles import Rol, UsuarioRol


class UsuarioRolRepository(BaseRepository[UsuarioRol]):
    model = UsuarioRol

    def get(self, usuario_id: int, rol_id: int) -> UsuarioRol | None:
        return self.session.get(UsuarioRol, (usuario_id, rol_id))

    def get_active_role_names(self, usuario_id: int, now: datetime) -> list[str]:
        statement = (
            select(Rol.nombre)
            .join(UsuarioRol, UsuarioRol.rol_id == Rol.id)
            .where(UsuarioRol.usuario_id == usuario_id)
            .where(or_(UsuarioRol.expires_at.is_(None), UsuarioRol.expires_at > now))
        )
        return list(self.session.exec(statement))
