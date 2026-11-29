from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from fastapi.security import OAuth2PasswordRequestForm

from app.core.deps import get_current_active_user
from app.core.security import create_access_token
from app.modules.auth.schemas import UserCreate, UserPublic
from app.modules.auth.services import AuthService
from app.modules.usuarios.models import Usuario

router = APIRouter(prefix="/api/v1", tags=["Autenticación"])


def get_service() -> AuthService:
    return AuthService()


@router.post("/auth/register", response_model=UserPublic, status_code=status.HTTP_201_CREATED)
def register(data: UserCreate, service: AuthService = Depends(get_service)) -> UserPublic:
    return service.register(data)


@router.post("/auth/token")
def login(
    response: Response,
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    service: AuthService = Depends(get_service),
) -> dict[str, str]:
    usuario = service.authenticate(form_data.username, form_data.password)
    token, max_age = create_access_token(usuario.id)
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        samesite="lax",
        secure=False,
        max_age=max_age,
    )
    return {"message": "Inicio de sesión exitoso"}


@router.post("/auth/logout", status_code=status.HTTP_200_OK)
def logout() -> Response:
    response = Response(status_code=status.HTTP_200_OK)
    response.delete_cookie(key="access_token", httponly=True, samesite="lax")
    return response


@router.get("/auth/me", response_model=UserPublic)
def me(
    current_user: Usuario = Depends(get_current_active_user),
    service: AuthService = Depends(get_service),
) -> UserPublic:
    return service.to_public(current_user)
