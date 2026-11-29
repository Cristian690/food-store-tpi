from sqlmodel import Session, select

from app.core.base_repository import BaseRepository
from app.models.proveedor import Proveedor


class ProveedorRepository(BaseRepository[Proveedor]):
    model = Proveedor

    def list(self, skip: int, limit: int, activo: bool | None) -> list[Proveedor]:
        statement = select(Proveedor)
        if activo is not None:
            statement = statement.where(Proveedor.activo == activo)
        return list(self.session.exec(statement.offset(skip).limit(limit)))

    def get(self, proveedor_id: int) -> Proveedor | None:
        return self.session.get(Proveedor, proveedor_id)

    def get_by_code(self, codigo: str) -> Proveedor | None:
        return self.session.exec(select(Proveedor).where(Proveedor.codigo == codigo)).first()
