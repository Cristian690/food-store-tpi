from __future__ import annotations

from app.modules.producto.models import Producto
from app.modules.categoria.schemas import CategoriaRead
from app.modules.producto.schemas import ProductoCreate, ProductoRead, ProductoStockUpdate, ProductoUpdate, ProductosPaginados
from app.modules.producto.unit_of_work import ProductoUnitOfWork


class ProductoNoEncontrado(Exception):
    pass


class CategoriaNoEncontrada(Exception):
    pass


class ProductoService:
    def __init__(self, uow_factory: type[ProductoUnitOfWork] = ProductoUnitOfWork):
        self.uow_factory = uow_factory

    def list(
        self,
        skip: int,
        limit: int,
        search: str | None = None,
        categoria_id: int | None = None,
        disponible: bool | None = None,
    ) -> ProductosPaginados:
        with self.uow_factory() as uow:
            total, productos = uow.productos.list_filtered(skip, limit, search, categoria_id, disponible)
            return ProductosPaginados(total=total, items=[self._to_read(producto) for producto in productos])

    def get(self, producto_id: int) -> ProductoRead:
        with self.uow_factory() as uow:
            return self._to_read(self._get_active(uow, producto_id))

    def create(self, data: ProductoCreate) -> ProductoRead:
        with self.uow_factory() as uow:
            self._validate_categoria(uow, data.categoria_id)
            producto = Producto(**data.model_dump())
            uow.productos.add(producto)
            uow.session.flush()
            uow.session.refresh(producto)
            return self._to_read(producto)

    def update(self, producto_id: int, data: ProductoUpdate) -> ProductoRead:
        with self.uow_factory() as uow:
            producto = self._get_active(uow, producto_id)
            changes = data.model_dump(exclude_unset=True)
            if "categoria_id" in changes:
                self._validate_categoria(uow, changes["categoria_id"])
            for field, value in changes.items():
                setattr(producto, field, value)
            uow.session.flush()
            uow.session.refresh(producto)
            return self._to_read(producto)

    def update_stock(self, producto_id: int, data: ProductoStockUpdate) -> ProductoRead:
        with self.uow_factory() as uow:
            producto = self._get_active(uow, producto_id)
            producto.stock = data.stock
            producto.disponible = data.disponible
            uow.session.flush()
            return self._to_read(producto)

    def delete(self, producto_id: int) -> None:
        with self.uow_factory() as uow:
            producto = self._get_active(uow, producto_id)
            producto.activo = False

    @staticmethod
    def _get_active(uow: ProductoUnitOfWork, producto_id: int) -> Producto:
        producto = uow.productos.get(producto_id)
        if producto is None:
            raise ProductoNoEncontrado
        return producto

    @staticmethod
    def _validate_categoria(uow: ProductoUnitOfWork, categoria_id: int) -> None:
        if uow.categorias.get(categoria_id) is None:
            raise CategoriaNoEncontrada

    @staticmethod
    def _to_read(producto: Producto) -> ProductoRead:
        return ProductoRead(
            id=producto.id,
            categoria_id=producto.categoria_id,
            nombre=producto.nombre,
            descripcion=producto.descripcion,
            precio_base=producto.precio_base,
            imagen_url=producto.imagen_url,
            stock=producto.stock,
            disponible=producto.disponible,
            activo=producto.activo,
            categoria=CategoriaRead.model_validate(producto.categoria),
        )
