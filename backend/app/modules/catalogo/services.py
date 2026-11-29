from sqlmodel import Session

from app.modules.pedido.models import EstadoPedido, FormaPago
from app.modules.pedido.repository import EstadoPedidoRepository, FormaPagoRepository


class CatalogoService:
    def __init__(self, session: Session):
        self.formas_pago = FormaPagoRepository(session)
        self.estados_pedido = EstadoPedidoRepository(session)

    def list_formas_pago(self) -> list[FormaPago]:
        return self.formas_pago.list_active()

    def list_estados_pedido(self) -> list[EstadoPedido]:
        return self.estados_pedido.list()
