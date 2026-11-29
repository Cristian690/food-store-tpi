"""Pruebas HTTP de integración para listado paginado y resumen de pedidos."""

import os
import sys
import unittest
from datetime import datetime, timedelta, timezone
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


class PedidoListadoResumenTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        with engine.connect() as connection:
            database = connection.exec_driver_sql("SELECT current_database()").scalar_one()
        if database != "food_store_tpi":
            raise RuntimeError(f"Las pruebas solo pueden ejecutarse en food_store_tpi, no en {database}")
        if not os.getenv("SECRET_KEY"):
            raise RuntimeError("SECRET_KEY debe estar configurada para las pruebas de pedidos")

        cls.prefix = f"RES-{uuid4().hex[:10]}"
        cls.password = "PruebaResumenSegura123"
        with Session(engine) as session:
            category = Categoria(nombre=f"{cls.prefix}-categoria", descripcion="Prueba de resumen")
            session.add(category)
            session.flush()
            cls.category_id = category.id

            product = Producto(
                categoria_id=category.id,
                nombre=f"{cls.prefix}-producto",
                descripcion="Producto para pruebas de resumen",
                precio_base=10.0,
                imagen_url="",
                stock=200,
                activo=True,
                disponible=True,
            )
            session.add(product)
            session.flush()
            cls.product_id = product.id

            users = []
            for suffix, role in (("cliente", "user"), ("otro", "user"), ("admin", "admin")):
                user = Usuario(
                    username=f"{cls.prefix}-{suffix}",
                    full_name=f"Prueba {suffix}",
                    email=f"{cls.prefix.lower()}-{suffix}@example.test",
                    hashed_password=hash_password(cls.password),
                    role=role,
                    disabled=False,
                )
                session.add(user)
                users.append(user)
            session.flush()
            cls.user_id, cls.other_user_id, cls.admin_id = [user.id for user in users]
            session.commit()

        cls.anonymous = TestClient(app)
        cls.user = TestClient(app)
        cls.other_user = TestClient(app)
        cls.admin = TestClient(app)
        for client in (cls.anonymous, cls.user, cls.other_user, cls.admin):
            client.__enter__()
        cls._login(cls.user, f"{cls.prefix}-cliente")
        cls._login(cls.other_user, f"{cls.prefix}-otro")
        cls._login(cls.admin, f"{cls.prefix}-admin")

    @classmethod
    def tearDownClass(cls) -> None:
        for client in (cls.anonymous, cls.user, cls.other_user, cls.admin):
            client.__exit__(None, None, None)
        try:
            with Session(engine) as session:
                session.exec(Producto.__table__.delete().where(Producto.id == cls.product_id))
                session.exec(Categoria.__table__.delete().where(Categoria.id == cls.category_id))
                session.exec(
                    Usuario.__table__.delete().where(
                        Usuario.id.in_([cls.user_id, cls.other_user_id, cls.admin_id])
                    )
                )
                session.commit()
        finally:
            engine.dispose()

    def setUp(self) -> None:
        self.order_ids: set[int] = set()

    def tearDown(self) -> None:
        with Session(engine) as session:
            if self.order_ids:
                session.exec(DetallePedido.__table__.delete().where(DetallePedido.pedido_id.in_(self.order_ids)))
                session.exec(Pedido.__table__.delete().where(Pedido.id.in_(self.order_ids)))
            product = session.get(Producto, self.product_id)
            if product is not None:
                product.stock = 200
            session.commit()

    @classmethod
    def _login(cls, client: TestClient, username: str) -> None:
        response = client.post("/api/v1/auth/token", data={"username": username, "password": cls.password})
        if response.status_code != 200:
            raise RuntimeError(f"No se pudo iniciar sesión para prueba de resumen: {response.status_code}")

    def _create_order(self, client: TestClient) -> dict[str, object]:
        response = client.post(
            "/api/v1/pedidos/",
            json={
                "items": [{"producto_id": self.product_id, "cantidad": 1}],
                "forma_pago": "EFECTIVO",
                "direccion_entrega": "Calle de prueba 123",
            },
        )
        self.assertEqual(response.status_code, 201, response.text)
        pedido = response.json()
        self.order_ids.add(pedido["id"])
        return pedido

    def _change_status(self, pedido_id: int, estado: str) -> None:
        response = self.admin.patch(f"/api/v1/pedidos/{pedido_id}/estado", json={"estado": estado})
        self.assertEqual(response.status_code, 200, response.text)

    def _set_created_at(self, pedido_id: int, value: datetime) -> None:
        with Session(engine) as session:
            pedido = session.get(Pedido, pedido_id)
            self.assertIsNotNone(pedido)
            pedido.created_at = value
            session.commit()

    def test_listado_paginado_respeta_limites_y_aisla_los_pedidos_del_cliente(self) -> None:
        own_ids = [self._create_order(self.user)["id"] for _ in range(3)]
        other_id = self._create_order(self.other_user)["id"]

        first_page = self.user.get("/api/v1/pedidos/?skip=0&limit=2")
        self.assertEqual(first_page.status_code, 200, first_page.text)
        first_data = first_page.json()
        self.assertEqual(first_data["total"], 3)
        self.assertEqual(len(first_data["items"]), 2)
        self.assertNotIn(other_id, {pedido["id"] for pedido in first_data["items"]})
        self.assertEqual([pedido["id"] for pedido in first_data["items"]], list(reversed(own_ids[-2:])))

        second_page = self.user.get("/api/v1/pedidos/?skip=2&limit=2")
        self.assertEqual(second_page.status_code, 200)
        self.assertEqual(second_page.json()["total"], 3)
        self.assertEqual([pedido["id"] for pedido in second_page.json()["items"]], [own_ids[0]])
        self.assertEqual(self.user.get("/api/v1/pedidos/?limit=101").status_code, 422)
        self.assertEqual(self.user.get("/api/v1/pedidos/?skip=-1").status_code, 422)

    def test_filtro_por_estado_y_listado_administrativo(self) -> None:
        pending = self._create_order(self.user)
        preparing = self._create_order(self.user)
        other = self._create_order(self.other_user)
        self._change_status(preparing["id"], "EN_PREPARACION")

        filtered = self.user.get("/api/v1/pedidos/?estado=EN_PREPARACION")
        self.assertEqual(filtered.status_code, 200, filtered.text)
        self.assertEqual(filtered.json()["total"], 1)
        self.assertEqual([pedido["id"] for pedido in filtered.json()["items"]], [preparing["id"]])

        admin_list = self.admin.get("/api/v1/pedidos/?skip=0&limit=100")
        self.assertEqual(admin_list.status_code, 200)
        self.assertEqual(admin_list.json()["total"], 3)
        self.assertEqual(
            {pedido["id"] for pedido in admin_list.json()["items"]},
            {pending["id"], preparing["id"], other["id"]},
        )

    def test_resumen_requiere_admin_y_sin_pedidos_es_cero(self) -> None:
        self.assertEqual(self.anonymous.get("/api/v1/pedidos/resumen").status_code, 401)
        self.assertEqual(self.user.get("/api/v1/pedidos/resumen").status_code, 403)

        summary = self.admin.get("/api/v1/pedidos/resumen")
        self.assertEqual(summary.status_code, 200, summary.text)
        self.assertEqual(
            summary.json(),
            {
                "pendientes": 0,
                "en_preparacion": 0,
                "entregados": 0,
                "cancelados": 0,
                "pedidos_hoy": 0,
                "ingresos_entregados": 0.0,
            },
        )

    def test_resumen_agrega_estados_ingresos_y_pedidos_hoy_en_utc(self) -> None:
        pending = self._create_order(self.user)
        preparing = self._create_order(self.user)
        delivered = self._create_order(self.other_user)
        cancelled = self._create_order(self.other_user)
        self._change_status(preparing["id"], "EN_PREPARACION")
        self._change_status(delivered["id"], "EN_PREPARACION")
        self._change_status(delivered["id"], "ENTREGADO")
        self._change_status(cancelled["id"], "CANCELADO")
        self._set_created_at(pending["id"], datetime.now(timezone.utc) - timedelta(days=1))

        summary = self.admin.get("/api/v1/pedidos/resumen")
        self.assertEqual(summary.status_code, 200, summary.text)
        self.assertEqual(
            summary.json(),
            {
                "pendientes": 1,
                "en_preparacion": 1,
                "entregados": 1,
                "cancelados": 1,
                "pedidos_hoy": 3,
                "ingresos_entregados": 10.0,
            },
        )


if __name__ == "__main__":
    unittest.main()
