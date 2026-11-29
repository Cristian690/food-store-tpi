from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import create_db_and_tables
from app.modules.auth.routers import router as auth_router
from app.modules.catalogo.routers import router as catalogo_router
from app.modules.categoria.routers import router as categoria_router
from app.modules.pedido.routers import router as pedido_router
from app.modules.producto.routers import router as producto_router
from app.modules.usuarios.routers import router as usuarios_router

app = FastAPI(title="API Categorías y Productos", version="3.0.0")
API_V1_PREFIX = "/api/v1"
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(producto_router, prefix=API_V1_PREFIX)
app.include_router(categoria_router, prefix=API_V1_PREFIX)
app.include_router(pedido_router, prefix=API_V1_PREFIX)
app.include_router(auth_router)
app.include_router(usuarios_router)
app.include_router(catalogo_router, prefix=API_V1_PREFIX)


@app.on_event("startup")
def on_startup() -> None:
    create_db_and_tables()


@app.get("/health", tags=["Health"])
def health() -> dict[str, str]:
    return {"status": "ok"}
