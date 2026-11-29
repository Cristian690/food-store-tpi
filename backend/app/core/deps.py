"""Dependencias reutilizables de sesión y autorización."""

from collections.abc import Callable

import jwt
from fastapi import Depends, HTTPException, Request, status

from app.core.security import decode_access_token
from app.modules.usuarios.models import Usuario
from app.modules.usuarios.services import UsuarioService


def _credentials_exception() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No se pudieron validar las credenciales",
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user(request: Request) -> Usuario:
    token = request.cookies.get("access_token")
    if token is None:
        raise _credentials_exception()
    try:
        usuario_id = decode_access_token(token)
    except (jwt.InvalidTokenError, ValueError, RuntimeError):
        raise _credentials_exception() from None

    usuario = UsuarioService().get(usuario_id)
    if usuario is None:
        raise _credentials_exception()
    return usuario


def get_current_active_user(current_user: Usuario = Depends(get_current_user)) -> Usuario:
    if current_user.disabled:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cuenta de usuario desactivada")
    return current_user


def require_role(roles: list[str]) -> Callable[..., Usuario]:
    def role_dependency(current_user: Usuario = Depends(get_current_active_user)) -> Usuario:
        if current_user.role not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No tiene permisos suficientes")
        return current_user

    return role_dependency
