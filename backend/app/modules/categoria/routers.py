from fastapi import APIRouter, Depends, HTTPException, Path, Response, status

from app.modules.categoria.schemas import CategoriaCreate, CategoriaRead, CategoriaUpdate
from app.modules.categoria.services import CategoriaDuplicada, CategoriaNoEncontrada, CategoriaService
from app.core.deps import require_role
from app.modules.usuarios.models import Usuario

router = APIRouter(prefix="/categorias", tags=["Categorías"])


def get_service() -> CategoriaService:
    return CategoriaService()


def not_found(error: Exception) -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Categoría no encontrada")


def duplicate(error: Exception) -> HTTPException:
    return HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Ya existe una categoría con ese nombre")


@router.post("/", response_model=CategoriaRead, status_code=status.HTTP_201_CREATED)
def create_categoria(
    data: CategoriaCreate,
    service: CategoriaService = Depends(get_service),
    _: Usuario = Depends(require_role(["admin"])),
) -> CategoriaRead:
    try:
        return service.create(data)
    except CategoriaDuplicada as error:
        raise duplicate(error) from error


@router.get("/", response_model=list[CategoriaRead])
def list_categorias(service: CategoriaService = Depends(get_service)) -> list[CategoriaRead]:
    return service.list()


@router.get("/{categoria_id}", response_model=CategoriaRead)
def get_categoria(
    categoria_id: int = Path(gt=0), service: CategoriaService = Depends(get_service)
) -> CategoriaRead:
    try:
        return service.get(categoria_id)
    except CategoriaNoEncontrada as error:
        raise not_found(error) from error


@router.put("/{categoria_id}", response_model=CategoriaRead)
def update_categoria(
    data: CategoriaUpdate,
    categoria_id: int = Path(gt=0),
    service: CategoriaService = Depends(get_service),
    _: Usuario = Depends(require_role(["admin"])),
) -> CategoriaRead:
    try:
        return service.update(categoria_id, data)
    except CategoriaNoEncontrada as error:
        raise not_found(error) from error
    except CategoriaDuplicada as error:
        raise duplicate(error) from error


@router.delete("/{categoria_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_categoria(
    categoria_id: int = Path(gt=0),
    service: CategoriaService = Depends(get_service),
    _: Usuario = Depends(require_role(["admin"])),
) -> Response:
    try:
        service.delete(categoria_id)
    except CategoriaNoEncontrada as error:
        raise not_found(error) from error
    return Response(status_code=status.HTTP_204_NO_CONTENT)
