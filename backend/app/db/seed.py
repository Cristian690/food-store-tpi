"""Seed idempotente del entorno Food Store TPI."""

from __future__ import annotations

import os

from sqlmodel import Session, select

from app.core.database import create_db_and_tables, engine
from app.modules.categoria.models import Categoria
from app.modules.pedido.models import EstadoPedido, FormaPago
from app.modules.producto.models import Producto
from app.modules.usuarios.models import Usuario
from app.core.security import hash_password


CATEGORIAS_INICIALES = (
    ("Bebidas", "Bebidas frías y calientes."),
    ("Comidas", "Platos y comidas preparadas."),
    ("Postres", "Postres y opciones dulces."),
)

PRODUCTOS_INICIALES = (
    ("Bebidas", "Agua mineral", "Botella de agua mineral de 500 ml.", 1200.0, 30),
    ("Bebidas", "Gaseosa cola", "Gaseosa cola de 500 ml.", 1800.0, 25),
    ("Bebidas", "Limonada casera", "Limonada natural preparada en el día.", 2000.0, 20),
    ("Comidas", "Hamburguesa clásica", "Hamburguesa con carne, vegetales y pan.", 6500.0, 20),
    ("Comidas", "Pizza mozzarella", "Pizza individual con mozzarella.", 7500.0, 15),
    ("Comidas", "Empanada de carne", "Empanada horneada rellena de carne.", 1800.0, 40),
    ("Postres", "Flan casero", "Flan casero con caramelo.", 2500.0, 12),
    ("Postres", "Brownie con helado", "Brownie tibio acompañado de helado.", 3500.0, 10),
)

FORMAS_PAGO_INICIALES = (
    ("EFECTIVO", "Pago en efectivo"),
    ("TRANSFERENCIA", "Transferencia bancaria"),
)

ESTADOS_PEDIDO_INICIALES = (
    ("PENDIENTE", "Pedido pendiente", 1, False),
    ("EN_PREPARACION", "Pedido en preparación", 2, False),
    ("ENTREGADO", "Pedido entregado", 3, True),
    ("CANCELADO", "Pedido cancelado", 4, True),
)


def _seed_catalogos(session: Session) -> None:
    for codigo, descripcion in FORMAS_PAGO_INICIALES:
        forma_pago = session.get(FormaPago, codigo)
        if forma_pago is None:
            session.add(FormaPago(codigo=codigo, descripcion=descripcion, activo=True))

    for codigo, descripcion, orden, es_terminal in ESTADOS_PEDIDO_INICIALES:
        estado = session.get(EstadoPedido, codigo)
        if estado is None:
            session.add(
                EstadoPedido(
                    codigo=codigo,
                    descripcion=descripcion,
                    orden=orden,
                    es_terminal=es_terminal,
                )
            )


def _seed_catalogo_productos(session: Session) -> None:
    categorias: dict[str, Categoria] = {}
    for nombre, descripcion in CATEGORIAS_INICIALES:
        categoria = session.exec(select(Categoria).where(Categoria.nombre == nombre)).first()
        if categoria is None:
            categoria = Categoria(nombre=nombre, descripcion=descripcion, activo=True)
            session.add(categoria)
            session.flush()
        categorias[nombre] = categoria

    for categoria_nombre, nombre, descripcion, precio_base, stock in PRODUCTOS_INICIALES:
        categoria = categorias[categoria_nombre]
        producto = session.exec(
            select(Producto).where(
                Producto.categoria_id == categoria.id,
                Producto.nombre == nombre,
            )
        ).first()
        if producto is None:
            session.add(
                Producto(
                    categoria_id=categoria.id,
                    nombre=nombre,
                    descripcion=descripcion,
                    precio_base=precio_base,
                    imagen_url="",
                    stock=stock,
                    disponible=True,
                    activo=True,
                )
            )


def _seed_admin(session: Session) -> None:
    username = os.getenv("ADMIN_USERNAME", "admin").strip()
    full_name = os.getenv("ADMIN_FULL_NAME", "Administrador Inicial").strip()
    email = os.getenv("ADMIN_EMAIL", "admin@foodstore.local").strip().lower()
    password = os.getenv("ADMIN_PASSWORD", "Admin1234!")

    if not username or not full_name or not email or not password:
        raise RuntimeError("Las variables ADMIN_USERNAME, ADMIN_FULL_NAME, ADMIN_EMAIL y ADMIN_PASSWORD son obligatorias")

    by_username = session.exec(select(Usuario).where(Usuario.username == username)).first()
    by_email = session.exec(select(Usuario).where(Usuario.email == email)).first()
    if by_username is not None and by_email is not None and by_username.id != by_email.id:
        raise RuntimeError("ADMIN_USERNAME y ADMIN_EMAIL corresponden a usuarios distintos")

    admin = by_username or by_email
    if admin is None:
        session.add(
            Usuario(
                username=username,
                full_name=full_name,
                email=email,
                hashed_password=hash_password(password),
                role="admin",
                disabled=False,
            )
        )
        return

    admin.role = "admin"
    admin.disabled = False


def seed() -> None:
    """Crea datos iniciales sin duplicar los registros ya existentes."""
    create_db_and_tables()
    with Session(engine) as session:
        _seed_catalogos(session)
        _seed_catalogo_productos(session)
        _seed_admin(session)
        session.commit()


if __name__ == "__main__":
    seed()
