"""Engine, creación de metadata y dependencia de sesión compartidos."""

from collections.abc import Generator

from sqlmodel import Session, SQLModel, create_engine

from app.core.config import settings
from app.models.ingrediente import Ingrediente  # noqa: F401
from app.models.proveedor import Proveedor  # noqa: F401
from app.modules.categoria.models import Categoria  # noqa: F401
from app.modules.pedido.models import DetallePedido, EstadoPedido, FormaPago, Pedido  # noqa: F401
from app.modules.producto.models import Producto  # noqa: F401
from app.modules.usuarios.models import Usuario  # noqa: F401

DATABASE_URL = settings.active_database_url
engine = create_engine(DATABASE_URL, echo=False)


def create_db_and_tables() -> None:
    """Crea tablas faltantes; los cambios de esquema requieren migraciones explícitas."""
    SQLModel.metadata.create_all(engine)


def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session
