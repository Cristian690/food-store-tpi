from fastapi import HTTPException, status
from sqlmodel import Session

from app.models.proveedor import Proveedor
from app.modules.proveedor.schemas import ProveedorCreate, ProveedorUpdate
from app.repositories.proveedor_repository import ProveedorRepository


class ProveedorService:
    def __init__(self, session: Session):
        self.session = session
        self.repository = ProveedorRepository(session)

    def list(self, skip: int, limit: int, activo: bool | None) -> list[Proveedor]:
        return self.repository.list(skip, limit, activo)

    def get(self, proveedor_id: int) -> Proveedor:
        proveedor = self.repository.get(proveedor_id)
        if proveedor is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Proveedor no encontrado")
        return proveedor

    def create(self, data: ProveedorCreate) -> Proveedor:
        self._validate_unique_code(data.codigo)
        return self._persist(Proveedor(**data.model_dump()))

    def update(self, proveedor_id: int, data: ProveedorUpdate) -> Proveedor:
        proveedor = self.get(proveedor_id)
        self._validate_unique_code(data.codigo, proveedor_id)
        for field, value in data.model_dump().items():
            setattr(proveedor, field, value)
        return self._persist(proveedor)

    def deactivate(self, proveedor_id: int) -> Proveedor:
        proveedor = self.get(proveedor_id)
        if not proveedor.activo:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="El proveedor ya está desactivado")
        proveedor.activo = False
        return self._persist(proveedor)

    def delete(self, proveedor_id: int) -> None:
        proveedor = self.get(proveedor_id)
        try:
            self.repository.delete(proveedor)
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise

    def _validate_unique_code(self, codigo: str, excluded_id: int | None = None) -> None:
        existing = self.repository.get_by_code(codigo)
        if existing is not None and existing.id != excluded_id:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Ya existe un proveedor con ese código")

    def _persist(self, proveedor: Proveedor) -> Proveedor:
        try:
            self.repository.add(proveedor)
            self.session.commit()
            self.session.refresh(proveedor)
            return proveedor
        except Exception:
            self.session.rollback()
            raise
