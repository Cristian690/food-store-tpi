from sqlmodel import Session, select

from app.core.base_repository import BaseRepository
from app.modules.usuarios.legacy_roles import Rol


class RolRepository(BaseRepository[Rol]):
    model = Rol

    def get_by_name(self, nombre: str) -> Rol | None:
        statement = select(Rol).where(Rol.nombre == nombre)
        return self.session.exec(statement).first()
