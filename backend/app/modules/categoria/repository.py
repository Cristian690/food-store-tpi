from sqlmodel import select

from app.core.base_repository import BaseRepository
from app.modules.categoria.models import Categoria


class CategoriaRepository(BaseRepository[Categoria]):
    model = Categoria

    def list(self, skip: int, limit: int) -> list[Categoria]:
        statement = select(Categoria).where(Categoria.activo.is_(True)).offset(skip).limit(limit)
        return list(self.session.exec(statement))

    def get(self, categoria_id: int) -> Categoria | None:
        statement = select(Categoria).where(Categoria.id == categoria_id, Categoria.activo.is_(True))
        return self.session.exec(statement).first()

    def get_by_normalized_name(self, nombre: str) -> Categoria | None:
        categorias = self.session.exec(select(Categoria)).all()
        normalizado = nombre.strip().casefold()
        return next((c for c in categorias if c.nombre.strip().casefold() == normalizado), None)
