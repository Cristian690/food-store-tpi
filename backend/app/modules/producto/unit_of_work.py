from app.core.unit_of_work import UnitOfWork
from app.modules.categoria.repository import CategoriaRepository
from app.modules.producto.repository import ProductoRepository


class ProductoUnitOfWork(UnitOfWork):
    def _configure_repositories(self) -> None:
        assert self.session is not None
        self.productos = ProductoRepository(self.session)
        self.categorias = CategoriaRepository(self.session)
