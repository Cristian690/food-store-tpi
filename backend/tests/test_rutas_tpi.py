"""Contrato de rutas públicas del backend TPI."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from main import app  # noqa: E402


class RutasTpiTestCase(unittest.TestCase):
    def test_openapi_expone_las_rutas_tpi_bajo_api_v1(self) -> None:
        schema = app.openapi()
        paths = set(schema["paths"])

        expected = {
            "/api/v1/categorias/",
            "/api/v1/categorias/{categoria_id}",
            "/api/v1/productos/",
            "/api/v1/productos/{producto_id}",
            "/api/v1/productos/{producto_id}/stock",
            "/api/v1/pedidos/",
            "/api/v1/pedidos/resumen",
            "/api/v1/pedidos/{pedido_id}",
            "/api/v1/pedidos/{pedido_id}/estado",
            "/api/v1/pedidos/{pedido_id}/cancelar",
            "/api/v1/catalogos/formas-pago",
            "/api/v1/catalogos/estados-pedido",
            "/api/v1/auth/register",
            "/api/v1/auth/token",
            "/api/v1/auth/logout",
            "/api/v1/auth/me",
            "/api/v1/admin/usuarios",
        }
        self.assertTrue(expected.issubset(paths))

        for legacy_path in {
            "/categorias/",
            "/categorias/{categoria_id}",
            "/productos/",
            "/productos/{producto_id}",
            "/productos/{producto_id}/stock",
            "/pedidos/",
            "/pedidos/resumen",
            "/pedidos/{pedido_id}",
            "/pedidos/{pedido_id}/estado",
            "/pedidos/{pedido_id}/cancelar",
            "/catalogos/formas-pago",
            "/catalogos/estados-pedido",
        }:
            self.assertNotIn(legacy_path, paths)

        self.assertEqual(app.docs_url, "/docs")
        self.assertEqual(app.redoc_url, "/redoc")


if __name__ == "__main__":
    unittest.main()
