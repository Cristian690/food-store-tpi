from app.core.unit_of_work import UnitOfWork
from app.modules.pedido.repository import DetallePedidoRepository, FormaPagoRepository, PedidoRepository
from app.modules.producto.repository import ProductoRepository


class PedidoUnitOfWork(UnitOfWork):
    def _configure_repositories(self) -> None:
        assert self.session is not None
        self.pedidos = PedidoRepository(self.session)
        self.detalles = DetallePedidoRepository(self.session)
        self.productos = ProductoRepository(self.session)
        self.formas_pago = FormaPagoRepository(self.session)
