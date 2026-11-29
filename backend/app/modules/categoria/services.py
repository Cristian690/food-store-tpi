from __future__ import annotations

from app.modules.categoria.models import Categoria
from app.modules.categoria.schemas import CategoriaCreate, CategoriaRead, CategoriaUpdate
from app.modules.categoria.unit_of_work import CategoriaUnitOfWork


class CategoriaNoEncontrada(Exception):
    pass


class CategoriaDuplicada(Exception):
    pass


class CategoriaService:
    def __init__(self, uow_factory: type[CategoriaUnitOfWork] = CategoriaUnitOfWork):
        self.uow_factory = uow_factory

    def list(self, skip: int = 0, limit: int = 1000) -> list[CategoriaRead]:
        with self.uow_factory() as uow:
            return [CategoriaRead.model_validate(categoria) for categoria in uow.categorias.list(skip, limit)]

    def get(self, categoria_id: int) -> CategoriaRead:
        with self.uow_factory() as uow:
            categoria = self._get_active(uow, categoria_id)
            return CategoriaRead.model_validate(categoria)

    def create(self, data: CategoriaCreate) -> CategoriaRead:
        with self.uow_factory() as uow:
            self._validate_unique_name(uow, data.nombre)
            categoria = Categoria(**data.model_dump())
            uow.categorias.add(categoria)
            uow.session.flush()
            return CategoriaRead.model_validate(categoria)

    def update(self, categoria_id: int, data: CategoriaUpdate) -> CategoriaRead:
        with self.uow_factory() as uow:
            categoria = self._get_active(uow, categoria_id)
            changes = data.model_dump(exclude_unset=True)
            if "nombre" in changes:
                self._validate_unique_name(uow, changes["nombre"], categoria_id)
            for field, value in changes.items():
                setattr(categoria, field, value)
            uow.session.flush()
            return CategoriaRead.model_validate(categoria)

    def delete(self, categoria_id: int) -> None:
        with self.uow_factory() as uow:
            categoria = self._get_active(uow, categoria_id)
            categoria.activo = False

    @staticmethod
    def _get_active(uow: CategoriaUnitOfWork, categoria_id: int) -> Categoria:
        categoria = uow.categorias.get(categoria_id)
        if categoria is None:
            raise CategoriaNoEncontrada
        return categoria

    @staticmethod
    def _validate_unique_name(
        uow: CategoriaUnitOfWork, nombre: str, excluded_id: int | None = None
    ) -> None:
        existing = uow.categorias.get_by_normalized_name(nombre)
        if existing is not None and existing.id != excluded_id:
            raise CategoriaDuplicada
