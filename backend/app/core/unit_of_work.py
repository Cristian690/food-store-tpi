"""Unidad de trabajo base: una sesión y una transacción por operación de dominio."""

from collections.abc import Callable
from types import TracebackType

from sqlmodel import Session

from app.core.database import engine


class UnitOfWork:
    """Abre sesión, confirma al salir sin error y revierte ante cualquier excepción."""

    def __init__(self, session_factory: Callable[[], Session] | None = None):
        self._session_factory = session_factory or (lambda: Session(engine, expire_on_commit=False))
        self.session: Session | None = None

    def __enter__(self) -> "UnitOfWork":
        self.session = self._session_factory()
        self._configure_repositories()
        return self

    def _configure_repositories(self) -> None:
        """Las subclases instalan aquí repositorios que comparten ``self.session``."""

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> bool:
        if self.session is None:
            return False
        try:
            if exc_type is not None:
                self.session.rollback()
                return False
            try:
                self.session.commit()
            except Exception:
                self.session.rollback()
                raise
        finally:
            self.session.close()
