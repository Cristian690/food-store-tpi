from __future__ import annotations

from sqlmodel import Session, delete, select

from app.core.base_repository import BaseRepository
from app.models.categoria import Categoria
from app.models.producto_categoria import ProductoCategoria


class ProductoCategoriaRepository(BaseRepository[ProductoCategoria]):
    model = ProductoCategoria

    def list(self) -> list[ProductoCategoria]:
        return list(self.session.exec(select(ProductoCategoria)))

    def get(self, producto_id: int, categoria_id: int) -> ProductoCategoria | None:
        return self.session.get(ProductoCategoria, (producto_id, categoria_id))

    def list_categorias_by_producto(self, producto_id: int) -> list[Categoria]:
        statement = (
            select(Categoria)
            .join(ProductoCategoria, Categoria.id == ProductoCategoria.categoria_id)
            .where(ProductoCategoria.producto_id == producto_id)
            .where(Categoria.activo.is_(True))
        )
        return list(self.session.exec(statement))

    def delete_by_producto(self, producto_id: int) -> None:
        self.session.exec(delete(ProductoCategoria).where(ProductoCategoria.producto_id == producto_id))

    def delete_by_categoria(self, categoria_id: int) -> None:
        self.session.exec(delete(ProductoCategoria).where(ProductoCategoria.categoria_id == categoria_id))
