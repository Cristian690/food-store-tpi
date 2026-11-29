from sqlmodel import Session, select

from app.core.base_repository import BaseRepository
from app.models.ingrediente import Ingrediente


class IngredienteRepository(BaseRepository[Ingrediente]):
    model = Ingrediente

    def list(self) -> list[Ingrediente]:
        return list(self.session.exec(select(Ingrediente)))

    def get(self, ingrediente_id: int) -> Ingrediente | None:
        return self.session.get(Ingrediente, ingrediente_id)
