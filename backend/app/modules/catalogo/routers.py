from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.core.database import get_session
from app.modules.catalogo.schemas import EstadoPedidoRead, FormaPagoRead
from app.modules.catalogo.services import CatalogoService
from app.core.deps import get_current_active_user

router = APIRouter(
    prefix="/catalogos",
    tags=["Catálogos"],
    dependencies=[Depends(get_current_active_user)],
)


def get_service(session: Session = Depends(get_session)) -> CatalogoService:
    return CatalogoService(session)


@router.get("/formas-pago", response_model=list[FormaPagoRead])
def list_formas_pago(service: CatalogoService = Depends(get_service)) -> list[FormaPagoRead]:
    return service.list_formas_pago()


@router.get("/estados-pedido", response_model=list[EstadoPedidoRead])
def list_estados_pedido(service: CatalogoService = Depends(get_service)) -> list[EstadoPedidoRead]:
    return service.list_estados_pedido()
