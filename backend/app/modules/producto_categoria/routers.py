from fastapi import APIRouter, Depends, Path, Response, status
from sqlmodel import Session

from app.database import get_session
from app.modules.categoria.schemas import CategoriaRead
from app.modules.producto_categoria.schemas import (
    ProductoCategoriaAssign,
    ProductoCategoriaCreate,
    ProductoCategoriaRead,
)
from app.modules.producto_categoria.services import ProductoCategoriaService
from app.modules.usuarios.dependencies import get_current_active_user, require_role

router = APIRouter(tags=["ProductoCategorías"], dependencies=[Depends(get_current_active_user)])
admin_required = Depends(require_role(["admin"]))


def get_service(session: Session = Depends(get_session)) -> ProductoCategoriaService:
    return ProductoCategoriaService(session)


@router.get("/producto-categorias/", response_model=list[ProductoCategoriaRead])
def list_relations(service: ProductoCategoriaService = Depends(get_service)) -> list[ProductoCategoriaRead]:
    return service.list()


@router.post("/producto-categorias/", response_model=ProductoCategoriaRead, status_code=status.HTTP_201_CREATED)
def create_relation(
    data: ProductoCategoriaCreate,
    service: ProductoCategoriaService = Depends(get_service),
    _: object = admin_required,
) -> ProductoCategoriaRead:
    return service.create(data)


@router.delete("/producto-categorias/{producto_id}/{categoria_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_relation(
    producto_id: int,
    categoria_id: int,
    service: ProductoCategoriaService = Depends(get_service),
    _: object = admin_required,
) -> Response:
    service.delete(producto_id, categoria_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/productos/{producto_id}/categorias", response_model=ProductoCategoriaRead, status_code=status.HTTP_201_CREATED)
def assign_categoria(
    data: ProductoCategoriaAssign,
    producto_id: int = Path(gt=0),
    service: ProductoCategoriaService = Depends(get_service),
    _: object = admin_required,
) -> ProductoCategoriaRead:
    return service.create_for_producto(producto_id, data.categoria_id, data.es_principal)


@router.get("/productos/{producto_id}/categorias", response_model=list[CategoriaRead])
def list_categorias_by_producto(
    producto_id: int = Path(gt=0), service: ProductoCategoriaService = Depends(get_service)
) -> list[CategoriaRead]:
    return service.list_categorias_by_producto(producto_id)


@router.delete("/productos/{producto_id}/categorias/{categoria_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_categoria(
    producto_id: int = Path(gt=0),
    categoria_id: int = Path(gt=0),
    service: ProductoCategoriaService = Depends(get_service),
    _: object = admin_required,
) -> Response:
    service.delete(producto_id, categoria_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
