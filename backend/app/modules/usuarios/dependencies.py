"""Compatibilidad para imports anteriores; dependencias centralizadas en ``app.core``."""

from app.core.deps import get_current_active_user, get_current_user, require_role

__all__ = ["get_current_active_user", "get_current_user", "require_role"]
