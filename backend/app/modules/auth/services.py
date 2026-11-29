from app.modules.auth.schemas import UserCreate, UserPublic
from app.modules.usuarios.models import Usuario
from app.modules.usuarios.services import UsuarioService


class AuthService:
    """Fachada del dominio de autenticación sobre el servicio de usuarios."""

    def __init__(self, user_service_factory: type[UsuarioService] = UsuarioService):
        self._user_service_factory = user_service_factory

    def register(self, data: UserCreate) -> UserPublic:
        return self._user_service_factory().register(data)

    def authenticate(self, username: str, password: str) -> Usuario:
        return self._user_service_factory().authenticate(username, password)

    def to_public(self, usuario: Usuario) -> UserPublic:
        return self._user_service_factory().to_public(usuario)
