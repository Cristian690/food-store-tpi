"""Pruebas HTTP de integración para Categorías y Productos del TPI."""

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
from app.models.producto import Producto  # noqa: E402
from app.modules.usuarios.models import Usuario  # noqa: E402
from app.modules.usuarios.security import hash_password  # noqa: E402
from main import app  # noqa: E402


class CatalogoTpiTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        with engine.connect() as connection:
            database = connection.exec_driver_sql("SELECT current_database()").scalar_one()
        if database != "food_store_tpi":
            raise RuntimeError(f"Las pruebas solo pueden ejecutarse en food_store_tpi, no en {database}")
        if not os.getenv("SECRET_KEY"):
            raise RuntimeError("SECRET_KEY debe estar configurada para las pruebas de catálogo")

        cls.prefix = f"CAT-{uuid4().hex[:10]}"
        cls.password = "PruebaCatalogoSegura123"
        cls.category_ids: set[int] = set()
        cls.product_ids: set[int] = set()
        with Session(engine) as session:
            users = []
            for suffix, role in (("admin", "admin"), ("user", "user")):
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
            cls.admin_id, cls.user_id = [user.id for user in users]
            session.commit()

        cls.anonymous = TestClient(app)
        cls.admin = TestClient(app)
        cls.user = TestClient(app)
        for client in (cls.anonymous, cls.admin, cls.user):
            client.__enter__()
        cls._login(cls.admin, f"{cls.prefix}-admin")
        cls._login(cls.user, f"{cls.prefix}-user")

    @classmethod
    def tearDownClass(cls) -> None:
        for client in (cls.anonymous, cls.admin, cls.user):
            client.__exit__(None, None, None)
        try:
            with Session(engine) as session:
                if cls.product_ids:
                    session.exec(Producto.__table__.delete().where(Producto.id.in_(cls.product_ids)))
                if cls.category_ids:
                    session.exec(Categoria.__table__.delete().where(Categoria.id.in_(cls.category_ids)))
                session.exec(Usuario.__table__.delete().where(Usuario.id.in_([cls.admin_id, cls.user_id])))
                session.commit()
        finally:
            engine.dispose()

    @classmethod
    def _login(cls, client: TestClient, username: str) -> None:
        response = client.post("/api/v1/auth/token", data={"username": username, "password": cls.password})
        if response.status_code != 200:
            raise RuntimeError(f"No se pudo iniciar sesión para pruebas de catálogo: {response.status_code}")

    def _create_category(self, suffix: str) -> dict[str, object]:
        response = self.admin.post(
            "/api/v1/categorias/",
            json={"nombre": f"{self.prefix}-{suffix}", "descripcion": "Categoría de prueba"},
        )
        self.assertEqual(response.status_code, 201, response.text)
        category = response.json()
        self.category_ids.add(category["id"])
        return category

    def _product_payload(self, category_id: int, suffix: str, **changes: object) -> dict[str, object]:
        payload: dict[str, object] = {
            "categoria_id": category_id,
            "nombre": f"{self.prefix}-{suffix}",
            "descripcion": "Producto de prueba",
            "precio_base": 25.5,
            "imagen_url": "https://example.test/producto.jpg",
            "stock": 8,
            "disponible": True,
        }
        payload.update(changes)
        return payload

    def _create_product(self, category_id: int, suffix: str, **changes: object) -> dict[str, object]:
        response = self.admin.post("/api/v1/productos/", json=self._product_payload(category_id, suffix, **changes))
        self.assertEqual(response.status_code, 201, response.text)
        product = response.json()
        self.product_ids.add(product["id"])
        return product

    def test_lecturas_son_publicas_y_escrituras_requieren_admin(self) -> None:
        self.assertEqual(self.anonymous.get("/api/v1/categorias/").status_code, 200)
        self.assertEqual(self.anonymous.get("/api/v1/productos/").status_code, 200)
        self.assertEqual(
            self.anonymous.post("/api/v1/categorias/", json={"nombre": "No autenticado", "descripcion": "Prueba"}).status_code,
            401,
        )
        self.assertEqual(
            self.user.post("/api/v1/categorias/", json={"nombre": "Sin permiso", "descripcion": "Prueba"}).status_code,
            403,
        )

    def test_categoria_crud_validaciones_y_baja_logica(self) -> None:
        category = self._create_category("categoria-crud")
        category_id = category["id"]

        duplicate = self.admin.post(
            "/api/v1/categorias/",
            json={"nombre": f"  {self.prefix.lower()}-CATEGORIA-CRUD  ", "descripcion": "Duplicada"},
        )
        self.assertEqual(duplicate.status_code, 409)
        self.assertEqual(self.admin.post("/api/v1/categorias/", json={"nombre": "X", "descripcion": "Corta"}).status_code, 422)

        updated = self.admin.put(f"/api/v1/categorias/{category_id}", json={"descripcion": "Descripción actualizada"})
        self.assertEqual(updated.status_code, 200, updated.text)
        self.assertEqual(updated.json()["nombre"], category["nombre"])
        self.assertEqual(updated.json()["descripcion"], "Descripción actualizada")

        self.assertEqual(self.admin.delete(f"/api/v1/categorias/{category_id}").status_code, 204)
        self.assertEqual(self.anonymous.get(f"/api/v1/categorias/{category_id}").status_code, 404)
        self.assertNotIn(category_id, {item["id"] for item in self.anonymous.get("/api/v1/categorias/").json()})
        self.assertEqual(
            self.admin.post(
                "/api/v1/categorias/", json={"nombre": category["nombre"], "descripcion": "No reutilizable"}
            ).status_code,
            409,
        )

    def test_producto_crud_parcial_stock_y_baja_logica(self) -> None:
        category = self._create_category("producto-crud")
        product = self._create_product(category["id"], "producto-crud")
        product_id = product["id"]
        self.assertEqual(product["categoria"]["id"], category["id"])

        updated = self.admin.put(f"/api/v1/productos/{product_id}", json={"nombre": f"{self.prefix}-producto-actualizado"})
        self.assertEqual(updated.status_code, 200, updated.text)
        self.assertEqual(updated.json()["precio_base"], product["precio_base"])
        self.assertEqual(updated.json()["stock"], product["stock"])

        self.assertEqual(self.user.put(f"/api/v1/productos/{product_id}", json={"stock": 2}).status_code, 403)
        stock = self.admin.patch(f"/api/v1/productos/{product_id}/stock", json={"stock": 3, "disponible": False})
        self.assertEqual(stock.status_code, 200, stock.text)
        self.assertEqual(stock.json()["stock"], 3)
        self.assertFalse(stock.json()["disponible"])
        self.assertEqual(
            self.admin.patch(f"/api/v1/productos/{product_id}/stock", json={"stock": -1, "disponible": True}).status_code,
            422,
        )

        self.assertEqual(self.admin.delete(f"/api/v1/productos/{product_id}").status_code, 204)
        self.assertEqual(self.anonymous.get(f"/api/v1/productos/{product_id}").status_code, 404)
        self.assertNotIn(
            product_id,
            {item["id"] for item in self.anonymous.get("/api/v1/productos/?limit=100").json()["items"]},
        )
        self.assertEqual(self.admin.delete(f"/api/v1/productos/{product_id}").status_code, 404)

    def test_listado_paginado_busqueda_y_filtros(self) -> None:
        category_a = self._create_category("filtro-a")
        category_b = self._create_category("filtro-b")
        product_a = self._create_product(category_a["id"], "CafeEspecial", disponible=True)
        product_b = self._create_product(category_b["id"], "CafeAgotado", disponible=False)

        searched = self.anonymous.get(f"/api/v1/productos/?search={self.prefix.lower()}-cafe&limit=1")
        self.assertEqual(searched.status_code, 200)
        self.assertEqual(searched.json()["total"], 2)
        self.assertEqual(len(searched.json()["items"]), 1)

        by_category = self.anonymous.get(f"/api/v1/productos/?categoria_id={category_a['id']}")
        self.assertEqual(by_category.status_code, 200)
        self.assertIn(product_a["id"], {item["id"] for item in by_category.json()["items"]})
        self.assertNotIn(product_b["id"], {item["id"] for item in by_category.json()["items"]})

        unavailable = self.anonymous.get("/api/v1/productos/?disponible=false")
        self.assertEqual(unavailable.status_code, 200)
        self.assertIn(product_b["id"], {item["id"] for item in unavailable.json()["items"]})

    def test_producto_con_categoria_inactiva_permanece_visible_pero_no_admite_esa_categoria(self) -> None:
        category = self._create_category("categoria-inactiva")
        product = self._create_product(category["id"], "producto-categoria-inactiva")
        self.assertEqual(self.admin.delete(f"/api/v1/categorias/{category['id']}").status_code, 204)

        detail = self.anonymous.get(f"/api/v1/productos/{product['id']}")
        self.assertEqual(detail.status_code, 200, detail.text)
        self.assertFalse(detail.json()["categoria"]["activo"])
        self.assertEqual(
            self.admin.post("/api/v1/productos/", json=self._product_payload(category["id"], "no-permitido")).status_code,
            404,
        )
        self.assertEqual(
            self.admin.put(f"/api/v1/productos/{product['id']}", json={"categoria_id": category["id"]}).status_code,
            404,
        )

    def test_validaciones_de_producto(self) -> None:
        category = self._create_category("validaciones")
        self.assertEqual(
            self.admin.post("/api/v1/productos/", json=self._product_payload(category["id"], "precio", precio_base=-1)).status_code,
            422,
        )
        self.assertEqual(
            self.admin.post("/api/v1/productos/", json=self._product_payload(category["id"], "stock", stock=-1)).status_code,
            422,
        )
        self.assertEqual(
            self.admin.post("/api/v1/productos/", json=self._product_payload(999999999, "categoria-inexistente")).status_code,
            404,
        )


if __name__ == "__main__":
    unittest.main()
