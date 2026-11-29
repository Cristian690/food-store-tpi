from fastapi import APIRouter, Depends, Path, Query, Response, status
from sqlmodel import Session

from app.database import get_session
from app.modules.proveedor.schemas import ProveedorCreate, ProveedorRead, ProveedorUpdate
from app.modules.proveedor.services import ProveedorService

router = APIRouter(prefix="/proveedores", tags=["Proveedores"])


def get_service(session: Session = Depends(get_session)) -> ProveedorService:
    return ProveedorService(session)


@router.post("/", response_model=ProveedorRead, status_code=status.HTTP_201_CREATED)
def create_proveedor(data: ProveedorCreate, service: ProveedorService = Depends(get_service)) -> ProveedorRead:
    return service.create(data)


@router.get("/", response_model=list[ProveedorRead])
def list_proveedores(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=50),
    activo: bool | None = None,
    service: ProveedorService = Depends(get_service),
) -> list[ProveedorRead]:
    return service.list(skip, limit, activo)


@router.get("/{proveedor_id}", response_model=ProveedorRead)
def get_proveedor(
    proveedor_id: int = Path(gt=0), service: ProveedorService = Depends(get_service)
) -> ProveedorRead:
    return service.get(proveedor_id)


@router.put("/{proveedor_id}", response_model=ProveedorRead)
def update_proveedor(
    data: ProveedorUpdate,
    proveedor_id: int = Path(gt=0),
    service: ProveedorService = Depends(get_service),
) -> ProveedorRead:
    return service.update(proveedor_id, data)


@router.put("/{proveedor_id}/desactivar", response_model=ProveedorRead)
def deactivate_proveedor(
    proveedor_id: int = Path(gt=0), service: ProveedorService = Depends(get_service)
) -> ProveedorRead:
    return service.deactivate(proveedor_id)


@router.delete("/{proveedor_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_proveedor(
    proveedor_id: int = Path(gt=0), service: ProveedorService = Depends(get_service)
) -> Response:
    service.delete(proveedor_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
