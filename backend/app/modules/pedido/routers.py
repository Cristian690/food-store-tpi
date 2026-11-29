from fastapi import APIRouter, Depends, HTTPException, Path, Query, status

from app.modules.pedido.schemas import CambioEstado, EstadoPedido, PedidoCreate, PedidoRead, PedidosPaginados, ResumenPedidos
from app.modules.pedido.services import (
    CancelacionNoPermitida,
    PedidoAjeno,
    PedidoNoEncontrado,
    PedidoService,
    ProductoNoDisponible,
    ProductoNoEncontrado,
    StockInsuficiente,
    TransicionInvalida,
)
from app.core.deps import get_current_active_user, require_role
from app.modules.usuarios.models import Usuario
from app.modules.usuarios.services import UsuarioService

router = APIRouter(prefix="/pedidos", tags=["Pedidos"])


def get_service() -> PedidoService:
    return PedidoService()


def not_found(error: Exception) -> HTTPException:
    if isinstance(error, ProductoNoEncontrado):
        detail = "Producto no encontrado"
    else:
        detail = "Pedido no encontrado"
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=detail)


def business_error(error: Exception) -> HTTPException:
    details = {
        ProductoNoDisponible: "Producto no disponible",
        StockInsuficiente: "Stock insuficiente",
    }
    return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=details[type(error)])


def forbidden(error: Exception) -> HTTPException:
    if isinstance(error, PedidoAjeno):
        detail = "No tiene permisos sobre este pedido"
    else:
        detail = "Solo se puede cancelar un pedido en estado PENDIENTE"
    return HTTPException(status_code=status.HTTP_403_FORBIDDEN if isinstance(error, PedidoAjeno) else status.HTTP_400_BAD_REQUEST, detail=detail)


def is_admin(current_user: Usuario) -> bool:
    return "admin" in UsuarioService().active_role_names(current_user.id)


@router.get("/", response_model=PedidosPaginados)
def list_pedidos(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    estado: EstadoPedido | None = Query(default=None),
    service: PedidoService = Depends(get_service),
    current_user: Usuario = Depends(get_current_active_user),
) -> PedidosPaginados:
    return service.list(current_user.id, is_admin(current_user), skip, limit, estado)


@router.get("/resumen", response_model=ResumenPedidos)
def get_resumen_pedidos(
    service: PedidoService = Depends(get_service),
    _: Usuario = Depends(require_role(["admin"])),
) -> ResumenPedidos:
    return service.summary()


@router.get("/{pedido_id}", response_model=PedidoRead)
def get_pedido(
    pedido_id: int = Path(gt=0),
    service: PedidoService = Depends(get_service),
    current_user: Usuario = Depends(get_current_active_user),
) -> PedidoRead:
    try:
        return service.get(pedido_id, current_user.id, is_admin(current_user))
    except PedidoNoEncontrado as error:
        raise not_found(error) from error
    except PedidoAjeno as error:
        raise forbidden(error) from error


@router.post("/", response_model=PedidoRead, status_code=status.HTTP_201_CREATED)
def create_pedido(
    data: PedidoCreate,
    service: PedidoService = Depends(get_service),
    current_user: Usuario = Depends(get_current_active_user),
) -> PedidoRead:
    try:
        return service.create(data, current_user.id)
    except ProductoNoEncontrado as error:
        raise not_found(error) from error
    except (ProductoNoDisponible, StockInsuficiente) as error:
        raise business_error(error) from error


@router.patch("/{pedido_id}/estado", response_model=PedidoRead)
def change_pedido_status(
    data: CambioEstado,
    pedido_id: int = Path(gt=0),
    service: PedidoService = Depends(get_service),
    _: Usuario = Depends(require_role(["admin"])),
) -> PedidoRead:
    try:
        return service.change_status(pedido_id, data)
    except PedidoNoEncontrado as error:
        raise not_found(error) from error
    except TransicionInvalida as error:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Transición de estado inválida") from error


@router.patch("/{pedido_id}/cancelar", response_model=PedidoRead)
def cancel_own_pedido(
    pedido_id: int = Path(gt=0),
    service: PedidoService = Depends(get_service),
    current_user: Usuario = Depends(get_current_active_user),
) -> PedidoRead:
    try:
        return service.cancel_own(pedido_id, current_user.id)
    except PedidoNoEncontrado as error:
        raise not_found(error) from error
    except (PedidoAjeno, CancelacionNoPermitida) as error:
        raise forbidden(error) from error
