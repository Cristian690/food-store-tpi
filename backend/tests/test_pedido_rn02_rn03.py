"""Pruebas de integración de las reglas RN-02 y RN-03 en food_store_tpi."""

import os
import sys
import threading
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
from app.modules.pedido.schemas import PedidoCreate, PedidoUpdate  # noqa: E402
from app.modules.pedido.services import PedidoService, TransicionInvalida  # noqa: E402
from app.modules.pedido.unit_of_work import PedidoUnitOfWork  # noqa: E402
from app.modules.usuarios.models import Usuario  # noqa: E402
from app.repositories.producto_repository import ProductoRepository  # noqa: E402


class FailingRestoreProductoRepository(ProductoRepository):
    def restore_stock(self, producto_id: int, cantidad: int) -> bool:
        raise RuntimeError("Fallo controlado durante la restitución")


class FailingRestoreUnitOfWork(PedidoUnitOfWork):
    def __enter__(self) -> "FailingRestoreUnitOfWork":
        super().__enter__()
        self.productos = FailingRestoreProductoRepository(self.session)
        return self


class FailingCommitUnitOfWork(PedidoUnitOfWork):
    """Simula un fallo al confirmar después de restituir stock y cambiar estado."""

    def __exit__(self, exc_type: object, exc_value: object, traceback: object) -> None:
        if exc_type is not None:
            return super().__exit__(exc_type, exc_value, traceback)
        try:
            self.session.rollback()
            raise RuntimeError("Fallo controlado al confirmar el cambio de estado")
        finally:
            self.session.close()


class PedidoRN02RN03TestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        with engine.connect() as connection:
            database = connection.exec_driver_sql("SELECT current_database()").scalar_one()
        if database != "food_store_tpi":
            raise RuntimeError(f"Las pruebas solo pueden ejecutarse en food_store_tpi, no en {database}")

        cls.prefix = f"RN02-{uuid4().hex[:10]}"
        with Session(engine) as session:
            cls.user_id = session.exec(
                select(Usuario.id).where(Usuario.disabled.is_(False)).limit(1)
            ).one()
            category = Categoria(nombre=f"{cls.prefix}-categoria", descripcion="Prueba RN-02/RN-03")
            session.add(category)
            session.flush()
            cls.category_id = category.id
            product = Producto(
                categoria_id=category.id,
                nombre=f"{cls.prefix}-producto",
                descripcion="Producto de prueba",
                precio_base=10.0,
                imagen_url="",
                stock=50,
                activo=True,
                disponible=True,
            )
            session.add(product)
            session.flush()
            cls.product_id = product.id
            cls.order_ids: list[int] = []
            session.commit()

    @classmethod
    def tearDownClass(cls) -> None:
        with Session(engine) as session:
            if cls.order_ids:
                session.exec(DetallePedido.__table__.delete().where(DetallePedido.pedido_id.in_(cls.order_ids)))
                session.exec(Pedido.__table__.delete().where(Pedido.id.in_(cls.order_ids)))
            session.exec(Producto.__table__.delete().where(Producto.id == cls.product_id))
            session.exec(Categoria.__table__.delete().where(Categoria.id == cls.category_id))
            session.commit()

    def _create_order(self, quantity: int = 2) -> int:
        pedido = PedidoService().create(
            PedidoCreate(
                items=[{"producto_id": self.product_id, "cantidad": quantity}],
                forma_pago="EFECTIVO",
                direccion_entrega="Calle de prueba 123",
            ),
            self.user_id,
        )
        self.order_ids.append(pedido.id)
        return pedido.id

    def _stock(self) -> int:
        with Session(engine) as session:
            return session.get(Producto, self.product_id).stock

    def _state(self, pedido_id: int) -> str:
        with Session(engine) as session:
            return session.get(Pedido, pedido_id).estado

    def _transition(self, pedido_id: int, state: str) -> None:
        PedidoService().change_status(pedido_id, PedidoUpdate(estado=state))

    def test_pendiente_a_en_preparacion(self) -> None:
        pedido_id = self._create_order()
        self._transition(pedido_id, "EN_PREPARACION")
        self.assertEqual(self._state(pedido_id), "EN_PREPARACION")

    def test_pendiente_a_cancelado_restituye_stock(self) -> None:
        initial = self._stock()
        pedido_id = self._create_order(3)
        self.assertEqual(self._stock(), initial - 3)
        self._transition(pedido_id, "CANCELADO")
        self.assertEqual(self._state(pedido_id), "CANCELADO")
        self.assertEqual(self._stock(), initial)

    def test_en_preparacion_a_entregado(self) -> None:
        pedido_id = self._create_order()
        self._transition(pedido_id, "EN_PREPARACION")
        self._transition(pedido_id, "ENTREGADO")
        self.assertEqual(self._state(pedido_id), "ENTREGADO")

    def test_en_preparacion_a_cancelado_restituye_stock(self) -> None:
        initial = self._stock()
        pedido_id = self._create_order(4)
        self._transition(pedido_id, "EN_PREPARACION")
        self._transition(pedido_id, "CANCELADO")
        self.assertEqual(self._state(pedido_id), "CANCELADO")
        self.assertEqual(self._stock(), initial)

    def test_transiciones_invalidas_y_estados_terminales_son_rechazados(self) -> None:
        pedido_id = self._create_order()
        with self.assertRaises(TransicionInvalida):
            self._transition(pedido_id, "ENTREGADO")
        self.assertEqual(self._state(pedido_id), "PENDIENTE")
        self._transition(pedido_id, "CANCELADO")
        with self.assertRaises(TransicionInvalida):
            self._transition(pedido_id, "EN_PREPARACION")
        self.assertEqual(self._state(pedido_id), "CANCELADO")

        pedido_entregado_id = self._create_order()
        self._transition(pedido_entregado_id, "EN_PREPARACION")
        self._transition(pedido_entregado_id, "ENTREGADO")
        with self.assertRaises(TransicionInvalida):
            self._transition(pedido_entregado_id, "CANCELADO")
        self.assertEqual(self._state(pedido_entregado_id), "ENTREGADO")

    def test_doble_cancelacion_no_restituye_dos_veces(self) -> None:
        initial = self._stock()
        pedido_id = self._create_order(5)
        self._transition(pedido_id, "CANCELADO")
        self.assertEqual(self._stock(), initial)
        with self.assertRaises(TransicionInvalida):
            self._transition(pedido_id, "CANCELADO")
        self.assertEqual(self._stock(), initial)

    def test_fallo_en_restitucion_revierte_estado_y_stock(self) -> None:
        initial = self._stock()
        pedido_id = self._create_order(2)
        self.assertEqual(self._stock(), initial - 2)
        with self.assertRaisesRegex(RuntimeError, "Fallo controlado"):
            PedidoService(FailingRestoreUnitOfWork).change_status(pedido_id, PedidoUpdate(estado="CANCELADO"))
        self.assertEqual(self._state(pedido_id), "PENDIENTE")
        self.assertEqual(self._stock(), initial - 2)

    def test_fallo_al_confirmar_revierte_restitucion_y_estado(self) -> None:
        initial = self._stock()
        pedido_id = self._create_order(2)
        with self.assertRaisesRegex(RuntimeError, "Fallo controlado al confirmar"):
            PedidoService(FailingCommitUnitOfWork).change_status(pedido_id, PedidoUpdate(estado="CANCELADO"))
        self.assertEqual(self._state(pedido_id), "PENDIENTE")
        self.assertEqual(self._stock(), initial - 2)

    def test_cancelaciones_concurrentes_restituyen_stock_una_sola_vez(self) -> None:
        initial = self._stock()
        pedido_id = self._create_order(3)
        start = threading.Barrier(2)
        outcomes: list[object] = []

        def cancel() -> None:
            try:
                start.wait(timeout=5)
                PedidoService().change_status(pedido_id, PedidoUpdate(estado="CANCELADO"))
                outcomes.append("ok")
            except Exception as error:  # La segunda transacción debe ver CANCELADO.
                outcomes.append(error)

        workers = [threading.Thread(target=cancel), threading.Thread(target=cancel)]
        for worker in workers:
            worker.start()
        for worker in workers:
            worker.join(timeout=10)

        self.assertFalse(any(worker.is_alive() for worker in workers))
        self.assertEqual(outcomes.count("ok"), 1)
        self.assertEqual(sum(isinstance(item, TransicionInvalida) for item in outcomes), 1)
        self.assertEqual(self._state(pedido_id), "CANCELADO")
        self.assertEqual(self._stock(), initial)


if __name__ == "__main__":
    unittest.main()
