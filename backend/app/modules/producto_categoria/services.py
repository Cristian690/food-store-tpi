from __future__ import annotations

from fastapi import HTTPException, status
from sqlmodel import Session

from app.models.categoria import Categoria
from app.models.producto_categoria import ProductoCategoria
from app.modules.producto_categoria.schemas import ProductoCategoriaCreate
from app.repositories.categoria_repository import CategoriaRepository
from app.repositories.producto_categoria_repository import ProductoCategoriaRepository
from app.repositories.producto_repository import ProductoRepository


class ProductoCategoriaService:
    def __init__(self, session: Session):
        self.session = session
        self.repository = ProductoCategoriaRepository(session)
        self.productos = ProductoRepository(session)
        self.categorias = CategoriaRepository(session)

    def list(self) -> list[ProductoCategoria]:
        return self.repository.list()

    def create(self, data: ProductoCategoriaCreate) -> ProductoCategoria:
        return self.create_for_producto(data.producto_id, data.categoria_id, data.es_principal)

    def create_for_producto(
        self, producto_id: int, categoria_id: int, es_principal: bool = False
    ) -> ProductoCategoria:
        if self.productos.get(producto_id) is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Producto no encontrado")
        if self.categorias.get(categoria_id) is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Categoría no encontrada")
        relation = self.repository.get(producto_id, categoria_id)
        if relation is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="La relación ya existe")
        relation = ProductoCategoria(
            producto_id=producto_id,
            categoria_id=categoria_id,
            es_principal=es_principal,
        )
        try:
            self.repository.add(relation)
            self.session.commit()
            self.session.refresh(relation)
            return relation
        except Exception:
            self.session.rollback()
            raise

    def list_categorias_by_producto(self, producto_id: int) -> list[Categoria]:
        if self.productos.get(producto_id) is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Producto no encontrado")
        return self.repository.list_categorias_by_producto(producto_id)

    def delete(self, producto_id: int, categoria_id: int) -> None:
        relation = self.repository.get(producto_id, categoria_id)
        if relation is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Relación no encontrada")
        try:
            self.repository.delete(relation)
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise
