from fastapi import APIRouter, Depends, Path, Response, status
from sqlmodel import Session

from app.database import get_session
from app.modules.ingrediente.schemas import IngredienteCreate, IngredienteRead, IngredienteUpdate
from app.modules.ingrediente.services import IngredienteService

router = APIRouter(prefix="/ingredientes", tags=["Ingredientes"])


def get_service(session: Session = Depends(get_session)) -> IngredienteService:
    return IngredienteService(session)


@router.get("/", response_model=list[IngredienteRead])
def list_ingredientes(service: IngredienteService = Depends(get_service)) -> list[IngredienteRead]:
    return service.list()


@router.get("/{ingrediente_id}", response_model=IngredienteRead)
def get_ingrediente(ingrediente_id: int = Path(gt=0), service: IngredienteService = Depends(get_service)) -> IngredienteRead:
    return service.get(ingrediente_id)


@router.post("/", response_model=IngredienteRead, status_code=status.HTTP_201_CREATED)
def create_ingrediente(data: IngredienteCreate, service: IngredienteService = Depends(get_service)) -> IngredienteRead:
    return service.create(data)


@router.put("/{ingrediente_id}", response_model=IngredienteRead)
def update_ingrediente(
    data: IngredienteUpdate,
    ingrediente_id: int = Path(gt=0),
    service: IngredienteService = Depends(get_service),
) -> IngredienteRead:
    return service.update(ingrediente_id, data)


@router.delete("/{ingrediente_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ingrediente(ingrediente_id: int = Path(gt=0), service: IngredienteService = Depends(get_service)) -> Response:
    service.delete(ingrediente_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
