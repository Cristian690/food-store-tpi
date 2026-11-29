"""Hash de contraseñas y JWT de la infraestructura compartida."""

from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from app.core.config import settings


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


def _secret_key() -> str:
    if not settings.secret_key:
        raise RuntimeError("SECRET_KEY debe configurarse en el archivo .env")
    return settings.secret_key


def create_access_token(usuario_id: int) -> tuple[str, int]:
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {"sub": str(usuario_id), "exp": expires_at}
    return (
        jwt.encode(payload, _secret_key(), algorithm=settings.algorithm),
        settings.access_token_expire_minutes * 60,
    )


def decode_access_token(token: str) -> int:
    payload = jwt.decode(token, _secret_key(), algorithms=[settings.algorithm])
    subject = payload.get("sub")
    if subject is None:
        raise jwt.InvalidTokenError("Token sin sujeto")
    return int(subject)
