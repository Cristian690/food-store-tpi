"""Pruebas de integración de RN-01 contra la base aislada food_store_tpi."""

import os
import sys
import unittest
from pathlib import Path
from uuid import uuid4

if not os.getenv("DATABASE_URL_TPI"):
    raise RuntimeError("Estas pruebas requieren DATABASE_URL_TPI apuntando a food_store_tpi")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlmodel import Session, select  # noqa: E402

from app.database import engine  # noqa: E402
from app.models.categoria import Categoria  # noqa: E402
from app.models.detalle_pedido import DetallePedido  # noqa: E402
from app.models.pedido import Pedido  # noqa: E402
from app.models.producto import Producto  # noqa: E402
from app.modules.pedido.schemas import PedidoCreate  # noqa: E402
from app.modules.pedido.services import (  # noqa: E402
    PedidoService,
    ProductoNoDisponible,
    ProductoNoEncontrado,
    StockInsuficiente,
)
from app.modules.pedido.unit_of_work import PedidoUnitOfWork  # noqa: E402
from app.modules.usuarios.models import Usuario  # noqa: E402
from app.repositories.detalle_pedido_repository import DetallePedidoRepository  # noqa: E402


class FailingDetalleRepository(DetallePedidoRepository):
    def add(self, detalle: DetallePedido) -> DetallePedido:
        raise RuntimeError("Fallo controlado al persistir un detalle")


class FailingDetalleUnitOfWork(PedidoUnitOfWork):
    def __enter__(self) -> "FailingDetalleUnitOfWork":
        super().__enter__()
        self.detalles = FailingDetalleRepository(self.session)
        return self


class PedidoRN01TestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        with engine.connect() as connection:
            database = connection.exec_driver_sql("SELECT current_database()").scalar_one()
        if database != "food_store_tpi":
            raise RuntimeError(f"Las pruebas solo pueden ejecutarse en food_store_tpi, no en {database}")

        cls.prefix = f"RN01-{uuid4().hex[:10]}"
        with Session(engine) as session:
            cls.user_id = session.exec(
                select(Usuario.id).where(Usuario.disabled.is_(False)).limit(1)
            ).one()
            category = Categoria(nombre=f"{cls.prefix}-categoria", descripcion="Prueba RN-01")
            session.add(category)
            session.flush()
            cls.category_id = category.id
            cls.products = {}
            cls.order_ids: list[int] = []
            for key, stock, activo, disponible, precio in (
                ("valid", 10, True, True, 12.5),
                ("rollback", 8, True, True, 9.0),
                ("inactive", 5, False, True, 3.0),
                ("unavailable", 5, True, False, 4.0),
                ("low_stock", 1, True, True, 5.0),
                ("detail_failure", 6, True, True, 7.0),
            ):
                product = Producto(
                    categoria_id=category.id,
                    nombre=f"{cls.prefix}-{key}",
                    descripcion="Producto de prueba RN-01",
                    precio_base=precio,
                    imagen_url="",
                    stock=stock,
                    activo=activo,
                    disponible=disponible,
                )
                session.add(product)
                session.flush()
                cls.products[key] = product.id
            session.commit()

    @classmethod
    def tearDownClass(cls) -> None:
        with Session(engine) as session:
            if cls.order_ids:
                session.exec(DetallePedido.__table__.delete().where(DetallePedido.pedido_id.in_(cls.order_ids)))
                session.exec(Pedido.__table__.delete().where(Pedido.id.in_(cls.order_ids)))
            product_ids = list(cls.products.values())
            session.exec(Producto.__table__.delete().where(Producto.id.in_(product_ids)))
            session.exec(Categoria.__table__.delete().where(Categoria.id == cls.category_id))
            session.commit()

    def _request(self, product_id: int, cantidad: int = 1) -> PedidoCreate:
        return PedidoCreate(
            items=[{"producto_id": product_id, "cantidad": cantidad}],
            forma_pago="EFECTIVO",
            direccion_entrega="Calle de prueba 123",
        )

    def _stock(self, product_id: int) -> int:
        with Session(engine) as session:
            return session.get(Producto, product_id).stock

    def _order_count(self) -> int:
        with Session(engine) as session:
            return len(list(session.exec(select(Pedido.id).where(Pedido.usuario_id == self.user_id))))

    def test_pedido_valido_descuenta_stock_y_guarda_snapshots(self) -> None:
        pedido = PedidoService().create(self._request(self.products["valid"], 3), self.user_id)
        self.order_ids.append(pedido.id)
        self.assertEqual(pedido.estado, "PENDIENTE")
        self.assertEqual(pedido.total, 37.5)
        self.assertEqual(len(pedido.items), 1)
        self.assertEqual(pedido.items[0].nombre_producto, f"{self.prefix}-valid")
        self.assertEqual(pedido.items[0].precio_unitario, 12.5)
        self.assertEqual(pedido.items[0].subtotal, 37.5)
        self.assertEqual(self._stock(self.products["valid"]), 7)

    def test_schema_rechaza_sin_items_y_productos_repetidos(self) -> None:
        with self.assertRaises(ValueError):
            PedidoCreate(items=[], forma_pago="EFECTIVO", direccion_entrega="Calle de prueba 123")
        with self.assertRaises(ValueError):
            PedidoCreate(
                items=[
                    {"producto_id": self.products["valid"], "cantidad": 1},
                    {"producto_id": self.products["valid"], "cantidad": 2},
                ],
                forma_pago="EFECTIVO",
                direccion_entrega="Calle de prueba 123",
            )

    def test_producto_inexistente_revierte_pedido_y_stock_previo(self) -> None:
        before_stock = self._stock(self.products["rollback"])
        before_orders = self._order_count()
        with self.assertRaises(ProductoNoEncontrado):
            PedidoService().create(
                PedidoCreate(
                    items=[
                        {"producto_id": self.products["rollback"], "cantidad": 2},
                        {"producto_id": 999999999, "cantidad": 1},
                    ],
                    forma_pago="TRANSFERENCIA",
                    direccion_entrega="Calle de prueba 123",
                ),
                self.user_id,
            )
        self.assertEqual(self._stock(self.products["rollback"]), before_stock)
        self.assertEqual(self._order_count(), before_orders)

    def test_producto_inactivo_no_puede_comprarse(self) -> None:
        with self.assertRaises(ProductoNoEncontrado):
            PedidoService().create(self._request(self.products["inactive"]), self.user_id)

    def test_producto_no_disponible_y_stock_insuficiente(self) -> None:
        with self.assertRaises(ProductoNoDisponible):
            PedidoService().create(self._request(self.products["unavailable"]), self.user_id)
        with self.assertRaises(StockInsuficiente):
            PedidoService().create(self._request(self.products["low_stock"], 2), self.user_id)
        self.assertEqual(self._stock(self.products["low_stock"]), 1)

    def test_fallo_al_crear_detalle_hace_rollback_completo(self) -> None:
        before_stock = self._stock(self.products["detail_failure"])
        before_orders = self._order_count()
        with self.assertRaisesRegex(RuntimeError, "Fallo controlado"):
            PedidoService(FailingDetalleUnitOfWork).create(
                self._request(self.products["detail_failure"], 2), self.user_id
            )
        self.assertEqual(self._stock(self.products["detail_failure"]), before_stock)
        self.assertEqual(self._order_count(), before_orders)


if __name__ == "__main__":
    unittest.main()
