"""Pruebas de integración del módulo de autenticación y usuarios del TPI."""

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
from app.modules.usuarios.models import Usuario  # noqa: E402
from app.modules.usuarios.security import hash_password  # noqa: E402
from main import app  # noqa: E402


class UsuariosTpiTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        with engine.connect() as connection:
            database = connection.exec_driver_sql("SELECT current_database()").scalar_one()
        if database != "food_store_tpi":
            raise RuntimeError(f"Las pruebas solo pueden ejecutarse en food_store_tpi, no en {database}")
        if not os.getenv("SECRET_KEY"):
            raise RuntimeError("SECRET_KEY debe estar configurada para las pruebas de usuarios")

        cls.prefix = f"USR-{uuid4().hex[:10]}"
        cls.password = "PruebaUsuariosSegura123"
        cls.created_ids: set[int] = set()
        with Session(engine) as session:
            admin = Usuario(
                username=f"{cls.prefix}-admin",
                full_name="Administrador de prueba",
                email=f"{cls.prefix.lower()}-admin@example.com",
                hashed_password=hash_password(cls.password),
                role="admin",
                disabled=False,
            )
            user = Usuario(
                username=f"{cls.prefix}-user",
                full_name="Usuario de prueba",
                email=f"{cls.prefix.lower()}-user@example.com",
                hashed_password=hash_password(cls.password),
                role="user",
                disabled=False,
            )
            session.add_all([admin, user])
            session.flush()
            cls.admin_id, cls.user_id = admin.id, user.id
            cls.created_ids.update((admin.id, user.id))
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
                session.exec(Usuario.__table__.delete().where(Usuario.id.in_(cls.created_ids)))
                session.commit()
        finally:
            engine.dispose()

    @classmethod
    def _login(cls, client: TestClient, username: str) -> None:
        response = client.post("/api/v1/auth/token", data={"username": username, "password": cls.password})
        if response.status_code != 200:
            raise RuntimeError(f"No se pudo iniciar sesión para la prueba de usuarios: {response.text}")

    def _registration_payload(self, suffix: str) -> dict[str, str]:
        return {
            "username": f"{self.prefix}-{suffix}",
            "full_name": "Registro público",
            "email": f"{self.prefix.lower()}-{suffix}@example.com",
            "password": self.password,
        }

    def test_registro_publico_asigna_user_y_no_expone_hash(self) -> None:
        response = self.anonymous.post("/api/v1/auth/register", json=self._registration_payload("registro"))
        self.assertEqual(response.status_code, 201, response.text)
        body = response.json()
        self.created_ids.add(body["id"])
        self.assertEqual(body["role"], "user")
        self.assertFalse(body["disabled"])
        self.assertNotIn("hashed_password", body)

        privilege_attempt = self.anonymous.post(
            "/api/v1/auth/register",
            json={**self._registration_payload("sin-privilegios"), "role": "admin"},
        )
        self.assertEqual(privilege_attempt.status_code, 422)

    def test_validaciones_y_duplicados_de_registro(self) -> None:
        payload = self._registration_payload("duplicado")
        created = self.anonymous.post("/api/v1/auth/register", json=payload)
        self.assertEqual(created.status_code, 201, created.text)
        self.created_ids.add(created.json()["id"])
        self.assertEqual(self.anonymous.post("/api/v1/auth/register", json=payload).status_code, 409)

        duplicate_email = self.anonymous.post(
            "/api/v1/auth/register",
            json={**self._registration_payload("otro-username"), "email": payload["email"]},
        )
        self.assertEqual(duplicate_email.status_code, 409)
        self.assertEqual(
            self.anonymous.post("/api/v1/auth/register", json={**self._registration_payload("corta"), "password": "corta"}).status_code,
            422,
        )
        self.assertEqual(
            self.anonymous.post("/api/v1/auth/register", json={**self._registration_payload("vacio"), "username": "   "}).status_code,
            422,
        )

    def test_login_cookie_http_only_sesion_y_logout(self) -> None:
        client = TestClient(app)
        with client:
            login = client.post(
                "/api/v1/auth/token",
                data={"username": f"{self.prefix}-user", "password": self.password},
            )
            self.assertEqual(login.status_code, 200, login.text)
            self.assertEqual(login.json(), {"message": "Inicio de sesión exitoso"})
            cookie = login.headers.get("set-cookie", "").lower()
            self.assertIn("access_token=", cookie)
            self.assertIn("httponly", cookie)
            self.assertNotIn("access_token", login.json())

            me = client.get("/api/v1/auth/me")
            self.assertEqual(me.status_code, 200)
            self.assertEqual(me.json()["id"], self.user_id)

            logout = client.post("/api/v1/auth/logout")
            self.assertEqual(logout.status_code, 200)
            self.assertEqual(client.get("/api/v1/auth/me").status_code, 401)

        self.assertEqual(
            self.anonymous.post(
                "/api/v1/auth/token",
                data={"username": f"{self.prefix}-user", "password": "contraseña-incorrecta"},
            ).status_code,
            401,
        )

    def test_endpoints_administrativos_requieren_admin(self) -> None:
        self.assertEqual(self.anonymous.get("/api/v1/admin/usuarios").status_code, 401)
        self.assertEqual(self.user.get("/api/v1/admin/usuarios").status_code, 403)

        listed = self.admin.get("/api/v1/admin/usuarios")
        self.assertEqual(listed.status_code, 200, listed.text)
        listed_ids = {usuario["id"] for usuario in listed.json()}
        self.assertTrue({self.admin_id, self.user_id}.issubset(listed_ids))

    def test_desactivacion_activacion_idempotente_y_proteccion_del_admin(self) -> None:
        self.assertEqual(
            self.admin.post(f"/api/v1/admin/usuarios/{self.admin_id}/desactivar").status_code,
            400,
        )
        disabled = self.admin.post(f"/api/v1/admin/usuarios/{self.user_id}/desactivar")
        self.assertEqual(disabled.status_code, 200, disabled.text)
        self.assertTrue(disabled.json()["disabled"])
        self.assertEqual(self.user.get("/api/v1/auth/me").status_code, 400)
        self.assertEqual(
            self.anonymous.post(
                "/api/v1/auth/token",
                data={"username": f"{self.prefix}-user", "password": self.password},
            ).status_code,
            400,
        )
        reactivated = self.admin.post(f"/api/v1/admin/usuarios/{self.user_id}/activar")
        self.assertEqual(reactivated.status_code, 200, reactivated.text)
        self.assertFalse(reactivated.json()["disabled"])
        self.assertEqual(self.admin.post(f"/api/v1/admin/usuarios/{self.user_id}/activar").status_code, 200)
        self.assertEqual(self.admin.post("/api/v1/admin/usuarios/999999999/activar").status_code, 404)


if __name__ == "__main__":
    unittest.main()
