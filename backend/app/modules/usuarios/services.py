from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError

from app.core.security import hash_password, verify_password
from app.modules.usuarios.models import Usuario
from app.modules.usuarios.schemas import UserAdminPublic, UserCreate, UserPublic
from app.modules.usuarios.unit_of_work import UsuarioUnitOfWork


class UsuarioService:
    def __init__(self, uow_factory: type[UsuarioUnitOfWork] = UsuarioUnitOfWork):
        self.uow_factory = uow_factory

    def register(self, data: UserCreate) -> UserPublic:
        email = str(data.email).lower()
        username = data.username.strip()
        try:
            with self.uow_factory() as uow:
                if uow.usuarios.get_by_email(email) is not None:
                    raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="El email ya está registrado")
                if uow.usuarios.get_by_username(username) is not None:
                    raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="El username ya está registrado")
                usuario = Usuario(
                    username=username,
                    full_name=data.full_name.strip(),
                    email=email,
                    hashed_password=hash_password(data.password),
                    role="user",
                    disabled=False,
                )
                uow.usuarios.add(usuario)
                assert uow.session is not None
                uow.session.flush()
                uow.session.refresh(usuario)
                return self.to_public(usuario)
        except HTTPException:
            raise
        except IntegrityError as error:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="El username o email ya está registrado",
            ) from error

    def authenticate(self, username: str, password: str) -> Usuario:
        identifier = username.strip()
        # El contrato nuevo usa username. Como transición no destructiva, si un
        # usuario histórico aún inicia sesión con su email se lo acepta también.
        with self.uow_factory() as uow:
            usuario = uow.usuarios.get_by_username(identifier)
            if usuario is None:
                usuario = uow.usuarios.get_by_email(identifier.lower())
            if usuario is None or not verify_password(password, usuario.hashed_password):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Usuario o contraseña incorrectos",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            if usuario.disabled:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cuenta de usuario desactivada")
            return usuario

    def get(self, usuario_id: int) -> Usuario | None:
        with self.uow_factory() as uow:
            return uow.usuarios.get(usuario_id)

    def list_including_inactive(self) -> list[UserAdminPublic]:
        with self.uow_factory() as uow:
            return [self.to_admin_public(usuario) for usuario in uow.usuarios.list_including_inactive()]

    def activate(self, usuario_id: int) -> UserAdminPublic:
        with self.uow_factory() as uow:
            usuario = self._get_for_administration(uow, usuario_id)
            usuario.disabled = False
            assert uow.session is not None
            uow.session.flush()
            uow.session.refresh(usuario)
            return self.to_admin_public(usuario)

    def deactivate(self, usuario_id: int, administrador_id: int) -> UserAdminPublic:
        if usuario_id == administrador_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Un administrador no puede desactivarse a sí mismo",
            )
        with self.uow_factory() as uow:
            usuario = self._get_for_administration(uow, usuario_id)
            usuario.disabled = True
            assert uow.session is not None
            uow.session.flush()
            uow.session.refresh(usuario)
            return self.to_admin_public(usuario)

    def active_role_names(self, usuario_id: int) -> list[str]:
        with self.uow_factory() as uow:
            usuario = uow.usuarios.get(usuario_id)
            return [] if usuario is None else [usuario.role]

    def to_public(self, usuario: Usuario) -> UserPublic:
        return UserPublic(
            id=usuario.id,
            username=usuario.username,
            full_name=usuario.full_name,
            email=usuario.email,
            role=usuario.role,
            disabled=usuario.disabled,
            created_at=usuario.created_at,
        )

    def to_admin_public(self, usuario: Usuario) -> UserAdminPublic:
        return UserAdminPublic(**self.to_public(usuario).model_dump())

    @staticmethod
    def _get_for_administration(uow: UsuarioUnitOfWork, usuario_id: int) -> Usuario:
        usuario = uow.usuarios.get(usuario_id)
        if usuario is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado")
        return usuario
