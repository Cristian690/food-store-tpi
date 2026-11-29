from fastapi import HTTPException, status
from sqlmodel import Session

from app.models.ingrediente import Ingrediente
from app.modules.ingrediente.schemas import IngredienteCreate, IngredienteUpdate
from app.repositories.ingrediente_repository import IngredienteRepository


class IngredienteService:
    def __init__(self, session: Session):
        self.session = session
        self.repository = IngredienteRepository(session)

    def list(self) -> list[Ingrediente]:
        return self.repository.list()

    def get(self, ingrediente_id: int) -> Ingrediente:
        ingrediente = self.repository.get(ingrediente_id)
        if ingrediente is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ingrediente no encontrado")
        return ingrediente

    def create(self, data: IngredienteCreate) -> Ingrediente:
        return self._persist(Ingrediente(**data.model_dump()))

    def update(self, ingrediente_id: int, data: IngredienteUpdate) -> Ingrediente:
        ingrediente = self.get(ingrediente_id)
        ingrediente.nombre = data.nombre
        return self._persist(ingrediente)

    def delete(self, ingrediente_id: int) -> None:
        ingrediente = self.get(ingrediente_id)
        try:
            self.repository.delete(ingrediente)
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise

    def _persist(self, ingrediente: Ingrediente) -> Ingrediente:
        try:
            self.repository.add(ingrediente)
            self.session.commit()
            self.session.refresh(ingrediente)
            return ingrediente
        except Exception:
            self.session.rollback()
            raise
