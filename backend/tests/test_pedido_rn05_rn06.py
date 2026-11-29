"""Pruebas HTTP de integración para inmutabilidad y datos de pedidos."""

import os
import sys
import unittest
from pathlib import Path
from uuid import uuid4

if not os.getenv("DATABASE_URL_TPI"):
    raise RuntimeError("Estas pruebas requieren DATABASE_URL_TPI apuntando a food_store_tpi")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient  # noqa: E402
from sqlmodel import Session  # noqa: E402

from app.database import engine  # noqa: E402
from app.models.categoria import Categoria  # noqa: E402
from app.models.detalle_pedido import DetallePedido  # noqa: E402
from app.models.pedido import Pedido  # noqa: E402
from app.models.producto import Producto  # noqa: E402
from app.modules.usuarios.models import Usuario  # noqa: E402
from app.modules.usuarios.security import hash_password  # noqa: E402
from main import app  # noqa: E402


class PedidoRN05RN06TestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        with engine.connect() as connection:
            database = connection.exec_driver_sql("SELECT current_database()").scalar_one()
        if database != "food_store_tpi":
            raise RuntimeError(f"Las pruebas solo pueden ejecutarse en food_store_tpi, no en {database}")
        if not os.getenv("SECRET_KEY"):
            raise RuntimeError("SECRET_KEY debe estar configurada para las pruebas HTTP de RN-05/RN-06")

        cls.prefix = f"RN05-{uuid4().hex[:10]}"
        cls.password = "PruebaRN05Segura123"
        cls.order_ids: set[int] = set()
        with Session(engine) as session:
            category = Categoria(nombre=f"{cls.prefix}-categoria", descripcion="Prueba RN-05/RN-06")
            session.add(category)
            session.flush()
            cls.category_id = category.id
            product = Producto(
                categoria_id=category.id,
                nombre=f"{cls.prefix}-producto",
                descripcion="Producto de prueba",
                precio_base=10.0,
                imagen_url="",
                stock=20,
                activo=True,
                disponible=True,
            )
            session.add(product)
            session.flush()
            cls.product_id = product.id
            user = Usuario(
                username=f"{cls.prefix}-cliente",
                full_name="Cliente de prueba",
                email=f"{cls.prefix.lower()}@example.test",
                hashed_password=hash_password(cls.password),
                role="user",
                disabled=False,
            )
            session.add(user)
            session.flush()
            cls.user_id = user.id
            session.commit()

        cls.client = TestClient(app)
        cls.client.__enter__()
        login = cls.client.post(
            "/api/v1/auth/token",
            data={"username": f"{cls.prefix}-cliente", "password": cls.password},
        )
        if login.status_code != 200:
            raise RuntimeError(f"No se pudo iniciar sesión para RN-05/RN-06: {login.status_code}")

    @classmethod
    def tearDownClass(cls) -> None:
        cls.client.__exit__(None, None, None)
        try:
            with Session(engine) as session:
                if cls.order_ids:
                    session.exec(DetallePedido.__table__.delete().where(DetallePedido.pedido_id.in_(cls.order_ids)))
                    session.exec(Pedido.__table__.delete().where(Pedido.id.in_(cls.order_ids)))
                session.exec(Producto.__table__.delete().where(Producto.id == cls.product_id))
                session.exec(Categoria.__table__.delete().where(Categoria.id == cls.category_id))
                session.exec(Usuario.__table__.delete().where(Usuario.id == cls.user_id))
                session.commit()
        finally:
            engine.dispose()

    def _payload(self, forma_pago: str = "EFECTIVO", direccion: str = "Calle de prueba 123") -> dict[str, object]:
        return {
            "items": [{"producto_id": self.product_id, "cantidad": 1}],
            "forma_pago": forma_pago,
            "direccion_entrega": direccion,
        }

    def _create_order(self, forma_pago: str = "EFECTIVO", direccion: str = "Calle de prueba 123") -> dict[str, object]:
        response = self.client.post("/api/v1/pedidos/", json=self._payload(forma_pago, direccion))
        self.assertEqual(response.status_code, 201, response.text)
        pedido = response.json()
        self.order_ids.add(pedido["id"])
        return pedido

    def test_formas_de_pago_y_limites_de_direccion_validos(self) -> None:
        efectivo = self._create_order("EFECTIVO", "A" * 5)
        transferencia = self._create_order("TRANSFERENCIA", "B" * 200)
        self.assertEqual(efectivo["forma_pago"], "EFECTIVO")
        self.assertEqual(len(efectivo["direccion_entrega"]), 5)
        self.assertEqual(transferencia["forma_pago"], "TRANSFERENCIA")
        self.assertEqual(len(transferencia["direccion_entrega"]), 200)

    def test_forma_pago_y_direccion_invalidas_devuelven_422(self) -> None:
        self.assertEqual(self.client.post("/api/v1/pedidos/", json=self._payload("TARJETA")).status_code, 422)
        self.assertEqual(self.client.post("/api/v1/pedidos/", json=self._payload("efectivo")).status_code, 422)
        self.assertEqual(self.client.post("/api/v1/pedidos/", json=self._payload(direccion="A" * 4)).status_code, 422)
        self.assertEqual(self.client.post("/api/v1/pedidos/", json=self._payload(direccion="A" * 201)).status_code, 422)

    def test_datos_obligatorios_de_pedido_son_validados(self) -> None:
        payload = self._payload()
        del payload["forma_pago"]
        self.assertEqual(self.client.post("/api/v1/pedidos/", json=payload).status_code, 422)

    def test_cliente_no_puede_inyectar_total_usuario_ni_snapshot_de_detalle(self) -> None:
        with_total = self._payload()
        with_total["total"] = 0
        self.assertEqual(self.client.post("/api/v1/pedidos/", json=with_total).status_code, 422)

        with_user = self._payload()
        with_user["usuario_id"] = 999999
        self.assertEqual(self.client.post("/api/v1/pedidos/", json=with_user).status_code, 422)

        with_snapshot = self._payload()
        with_snapshot["items"] = [
            {"producto_id": self.product_id, "cantidad": 1, "precio_unitario": 0, "subtotal": 0}
        ]
        self.assertEqual(self.client.post("/api/v1/pedidos/", json=with_snapshot).status_code, 422)

    def test_lineas_y_total_son_inmutables_y_no_hay_edicion_o_borrado(self) -> None:
        created = self._create_order()
        pedido_id = created["id"]
        original_total = created["total"]
        original_item = created["items"][0]

        self.assertEqual(self.client.put(f"/api/v1/pedidos/{pedido_id}", json={"total": 0}).status_code, 405)
        self.assertEqual(self.client.delete(f"/api/v1/pedidos/{pedido_id}").status_code, 405)
        self.assertEqual(self.client.patch(f"/api/v1/pedidos/{pedido_id}", json={"total": 0}).status_code, 405)

        stored = self.client.get(f"/api/v1/pedidos/{pedido_id}")
        self.assertEqual(stored.status_code, 200)
        self.assertEqual(stored.json()["total"], original_total)
        self.assertEqual(stored.json()["items"], [original_item])


if __name__ == "__main__":
    unittest.main()
