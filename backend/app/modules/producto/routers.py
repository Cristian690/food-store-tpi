from fastapi import APIRouter, Depends, HTTPException, Path, Query, Response, status

from app.modules.producto.schemas import (
    ProductoCreate,
    ProductoRead,
    ProductoStockUpdate,
    ProductoUpdate,
    ProductosPaginados,
)
from app.modules.producto.services import CategoriaNoEncontrada, ProductoNoEncontrado, ProductoService
from app.core.deps import require_role
from app.modules.usuarios.models import Usuario

router = APIRouter(prefix="/productos", tags=["Productos"])


def get_service() -> ProductoService:
    return ProductoService()


def not_found(error: Exception) -> HTTPException:
    detail = "Categoría no encontrada" if isinstance(error, CategoriaNoEncontrada) else "Producto no encontrado"
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=detail)


@router.get("/", response_model=ProductosPaginados)
def list_productos(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    search: str | None = Query(default=None),
    categoria_id: int | None = Query(default=None, gt=0),
    disponible: bool | None = Query(default=None),
    service: ProductoService = Depends(get_service),
) -> ProductosPaginados:
    return service.list(skip, limit, search, categoria_id, disponible)


@router.get("/{producto_id}", response_model=ProductoRead)
def get_producto(
    producto_id: int = Path(gt=0), service: ProductoService = Depends(get_service)
) -> ProductoRead:
    try:
        return service.get(producto_id)
    except ProductoNoEncontrado as error:
        raise not_found(error) from error


@router.post("/", response_model=ProductoRead, status_code=status.HTTP_201_CREATED)
def create_producto(
    data: ProductoCreate,
    service: ProductoService = Depends(get_service),
    _: Usuario = Depends(require_role(["admin"])),
) -> ProductoRead:
    try:
        return service.create(data)
    except CategoriaNoEncontrada as error:
        raise not_found(error) from error


@router.put("/{producto_id}", response_model=ProductoRead)
def update_producto(
    data: ProductoUpdate,
    producto_id: int = Path(gt=0),
    service: ProductoService = Depends(get_service),
    _: Usuario = Depends(require_role(["admin"])),
) -> ProductoRead:
    try:
        return service.update(producto_id, data)
    except (ProductoNoEncontrado, CategoriaNoEncontrada) as error:
        raise not_found(error) from error


@router.patch("/{producto_id}/stock", response_model=ProductoRead)
def update_producto_stock(
    data: ProductoStockUpdate,
    producto_id: int = Path(gt=0),
    service: ProductoService = Depends(get_service),
    _: Usuario = Depends(require_role(["admin"])),
) -> ProductoRead:
    try:
        return service.update_stock(producto_id, data)
    except ProductoNoEncontrado as error:
        raise not_found(error) from error


@router.delete("/{producto_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_producto(
    producto_id: int = Path(gt=0),
    service: ProductoService = Depends(get_service),
    _: Usuario = Depends(require_role(["admin"])),
) -> Response:
    try:
        service.delete(producto_id)
    except ProductoNoEncontrado as error:
        raise not_found(error) from error
    return Response(status_code=status.HTTP_204_NO_CONTENT)
