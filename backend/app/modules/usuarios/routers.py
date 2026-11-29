from fastapi import APIRouter, Depends
from app.core.deps import get_current_active_user, require_role
from app.modules.usuarios.models import Usuario
from app.modules.usuarios.schemas import UserAdminPublic
from app.modules.usuarios.services import UsuarioService

router = APIRouter(prefix="/api/v1", tags=["Usuarios"])


def get_service() -> UsuarioService:
    return UsuarioService()


@router.get("/admin/usuarios", response_model=list[UserAdminPublic])
def list_usuarios(
    service: UsuarioService = Depends(get_service),
    _: Usuario = Depends(require_role(["admin"])),
) -> list[UserAdminPublic]:
    return service.list_including_inactive()


@router.post("/admin/usuarios/{usuario_id}/activar", response_model=UserAdminPublic)
def activate_usuario(
    usuario_id: int,
    service: UsuarioService = Depends(get_service),
    _: Usuario = Depends(require_role(["admin"])),
) -> UserAdminPublic:
    return service.activate(usuario_id)


@router.post("/admin/usuarios/{usuario_id}/desactivar", response_model=UserAdminPublic)
def deactivate_usuario(
    usuario_id: int,
    service: UsuarioService = Depends(get_service),
    current_user: Usuario = Depends(require_role(["admin"])),
) -> UserAdminPublic:
    return service.deactivate(usuario_id, current_user.id)
