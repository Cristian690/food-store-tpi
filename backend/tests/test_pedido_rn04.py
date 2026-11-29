"""Pruebas HTTP de integración para los permisos de pedidos (RN-04)."""

import os
import sys
import unittest
from pathlib import Path
from uuid import uuid4

if not os.getenv("DATABASE_URL_TPI"):
    raise RuntimeError("Estas pruebas requieren DATABASE_URL_TPI apuntando a food_store_tpi")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient  # noqa: E402
from sqlmodel import Session, select  # noqa: E402

from app.database import engine  # noqa: E402
from app.models.categoria import Categoria  # noqa: E402
from app.models.detalle_pedido import DetallePedido  # noqa: E402
from app.models.pedido import Pedido  # noqa: E402
from app.models.producto import Producto  # noqa: E402
from app.modules.usuarios.models import Usuario  # noqa: E402
from app.modules.usuarios.security import hash_password  # noqa: E402
from main import app  # noqa: E402


class PedidoRN04TestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        with engine.connect() as connection:
            database = connection.exec_driver_sql("SELECT current_database()").scalar_one()
        if database != "food_store_tpi":
            raise RuntimeError(f"Las pruebas solo pueden ejecutarse en food_store_tpi, no en {database}")
        if not os.getenv("SECRET_KEY"):
            raise RuntimeError("SECRET_KEY debe estar configurada para las pruebas HTTP de RN-04")

        cls.prefix = f"RN04-{uuid4().hex[:10]}"
        cls.password = "PruebaRN04Segura123"
        cls.order_ids: set[int] = set()
        with Session(engine) as session:
            category = Categoria(nombre=f"{cls.prefix}-categoria", descripcion="Prueba RN-04")
            session.add(category)
            session.flush()
            cls.category_id = category.id
            product = Producto(
                categoria_id=category.id,
                nombre=f"{cls.prefix}-producto",
                descripcion="Producto de prueba",
                precio_base=10.0,
                imagen_url="",
                stock=100,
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
                if cls.order_ids:
                    session.exec(DetallePedido.__table__.delete().where(DetallePedido.pedido_id.in_(cls.order_ids)))
                    session.exec(Pedido.__table__.delete().where(Pedido.id.in_(cls.order_ids)))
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

    @classmethod
    def _login(cls, client: TestClient, username: str) -> None:
        response = client.post("/api/v1/auth/token", data={"username": username, "password": cls.password})
        if response.status_code != 200:
            raise RuntimeError(f"No se pudo iniciar sesión para la prueba RN-04: {response.status_code}")

    def _create_order(self, client: TestClient) -> int:
        response = client.post(
            "/api/v1/pedidos/",
            json={
                "items": [{"producto_id": self.product_id, "cantidad": 1}],
                "forma_pago": "EFECTIVO",
                "direccion_entrega": "Calle de prueba 123",
            },
        )
        self.assertEqual(response.status_code, 201, response.text)
        pedido_id = response.json()["id"]
        self.order_ids.add(pedido_id)
        return pedido_id

    def test_sin_autenticacion_no_accede_a_pedidos(self) -> None:
        self.assertEqual(self.anonymous.get("/api/v1/pedidos/").status_code, 401)

    def test_cliente_ve_solo_sus_pedidos_y_no_consulta_ajenos(self) -> None:
        own_id = self._create_order(self.user)
        other_id = self._create_order(self.other_user)

        response = self.user.get("/api/v1/pedidos/")
        self.assertEqual(response.status_code, 200)
        visible_ids = {pedido["id"] for pedido in response.json()["items"]}
        self.assertIn(own_id, visible_ids)
        self.assertNotIn(other_id, visible_ids)
        self.assertEqual(self.user.get(f"/api/v1/pedidos/{own_id}").status_code, 200)
        self.assertEqual(self.user.get(f"/api/v1/pedidos/{other_id}").status_code, 403)

    def test_cliente_no_puede_cancelar_ajeno_ni_cambiar_estados(self) -> None:
        own_id = self._create_order(self.user)
        other_id = self._create_order(self.other_user)

        self.assertEqual(self.user.patch(f"/api/v1/pedidos/{other_id}/cancelar").status_code, 403)
        self.assertEqual(
            self.user.patch(f"/api/v1/pedidos/{own_id}/estado", json={"estado": "EN_PREPARACION"}).status_code,
            403,
        )

    def test_cliente_solo_cancela_sus_pendientes(self) -> None:
        pending_id = self._create_order(self.user)
        cancellation = self.user.patch(f"/api/v1/pedidos/{pending_id}/cancelar")
        self.assertEqual(cancellation.status_code, 200, cancellation.text)
        self.assertEqual(cancellation.json()["estado"], "CANCELADO")

        preparing_id = self._create_order(self.user)
        advance = self.admin.patch(f"/api/v1/pedidos/{preparing_id}/estado", json={"estado": "EN_PREPARACION"})
        self.assertEqual(advance.status_code, 200, advance.text)
        self.assertEqual(self.user.patch(f"/api/v1/pedidos/{preparing_id}/cancelar").status_code, 400)

    def test_admin_ve_todos_y_avanza_o_cancela_no_terminales(self) -> None:
        order_id = self._create_order(self.other_user)
        listed = self.admin.get("/api/v1/pedidos/")
        self.assertEqual(listed.status_code, 200)
        self.assertIn(order_id, {pedido["id"] for pedido in listed.json()["items"]})
        self.assertEqual(self.admin.get(f"/api/v1/pedidos/{order_id}").status_code, 200)

        advance = self.admin.patch(f"/api/v1/pedidos/{order_id}/estado", json={"estado": "EN_PREPARACION"})
        self.assertEqual(advance.status_code, 200, advance.text)
        self.assertEqual(advance.json()["estado"], "EN_PREPARACION")
        cancellation = self.admin.patch(f"/api/v1/pedidos/{order_id}/estado", json={"estado": "CANCELADO"})
        self.assertEqual(cancellation.status_code, 200, cancellation.text)
        self.assertEqual(cancellation.json()["estado"], "CANCELADO")

    def test_admin_no_modifica_estados_terminales(self) -> None:
        order_id = self._create_order(self.other_user)
        self.assertEqual(
            self.admin.patch(f"/api/v1/pedidos/{order_id}/estado", json={"estado": "EN_PREPARACION"}).status_code,
            200,
        )
        self.assertEqual(
            self.admin.patch(f"/api/v1/pedidos/{order_id}/estado", json={"estado": "ENTREGADO"}).status_code,
            200,
        )
        self.assertEqual(
            self.admin.patch(f"/api/v1/pedidos/{order_id}/estado", json={"estado": "CANCELADO"}).status_code,
            400,
        )


if __name__ == "__main__":
    unittest.main()
