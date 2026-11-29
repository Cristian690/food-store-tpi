from app.core.unit_of_work import UnitOfWork
from app.modules.usuarios.repository import UsuarioRepository


class UsuarioUnitOfWork(UnitOfWork):
    """UoW del dominio usuario; mantiene la sesión fuera de routers y services."""

    def _configure_repositories(self) -> None:
        assert self.session is not None
        self.usuarios = UsuarioRepository(self.session)
