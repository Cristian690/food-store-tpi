"""Repositorio genérico para operaciones de persistencia sin reglas de negocio."""

from typing import Any, Generic, TypeVar

from sqlmodel import SQLModel, Session, select

ModelT = TypeVar("ModelT", bound=SQLModel)


class BaseRepository(Generic[ModelT]):
    """Operaciones comunes; las subclases agregan consultas propias del dominio."""

    model: type[ModelT]

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, identifier: Any) -> ModelT | None:
        return self.session.get(self.model, identifier)

    def get_all(self, skip: int = 0, limit: int = 100) -> list[ModelT]:
        statement = select(self.model).offset(skip).limit(limit)
        return list(self.session.exec(statement))

    def add(self, entity: ModelT) -> ModelT:
        self.session.add(entity)
        return entity

    def delete(self, entity: ModelT) -> None:
        self.session.delete(entity)
