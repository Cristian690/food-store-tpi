# Food Store — Trabajo Práctico Integrador

Aplicación Full Stack para la gestión de un catálogo Food Store y pedidos. El backend expone una API REST versionada bajo `/api/v1`, aplica autenticación mediante JWT en cookie HttpOnly, roles `user` y `admin`, y reglas transaccionales para pedidos, stock y estados.

## Tecnologías

- **Backend:** Python, FastAPI, SQLModel, Pydantic v2 y PostgreSQL.
- **Seguridad:** JWT, `python-jose`, bcrypt y cookies HttpOnly.
- **Frontend:** React, TypeScript, Vite y Tailwind CSS.
- **Interfaz:** Axios, TanStack Query, TanStack Form, TanStack Table, React Router y Zustand.

## Requisitos previos

- Python entre 3.11 y 3.13.
- PostgreSQL 15 o superior. Para el entorno local aislado se incluye Docker Compose.
- Node.js y pnpm para el frontend.
- Docker y Docker Compose, únicamente si se utiliza el servicio PostgreSQL local incluido.

## Estructura

```text
.
├── backend/
│   ├── app/
│   │   ├── core/               # Configuración, seguridad, dependencias, UoW y repositorio base
│   │   ├── db/                 # Seed idempotente
│   │   └── modules/            # Dominios con models, repository, services, routers y UoW
│   │       ├── auth/
│   │       ├── catalogo/
│   │       ├── categoria/
│   │       ├── ingrediente/
│   │       ├── pedido/
│   │       ├── producto/
│   │       ├── producto_categoria/
│   │       ├── proveedor/
│   │       └── usuarios/
│   ├── tests/                  # Pruebas unittest y colecciones REST Client
│   ├── docker-compose.tpi.yml  # PostgreSQL aislado del TPI
│   ├── .env.example            # Configuración estándar de ejemplo
│   ├── .env.tpi.example        # Configuración de ejemplo para el entorno aislado
│   ├── main.py                 # Punto de entrada FastAPI
│   └── requirements.txt
├── frontend/
│   ├── src/
│   ├── package.json
│   └── pnpm-lock.yaml
└── README.md
```

## Backend: entorno local aislado del TPI

Los comandos siguientes trabajan con la base aislada `food_store_tpi` publicada en el puerto local `5437`. No usan ni modifican bases de datos de entregas anteriores.

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.tpi.example .env.tpi
docker compose --env-file .env.tpi -f docker-compose.tpi.yml up -d
```

Editá solamente el archivo local `backend/.env.tpi` antes de levantar Compose. Debe contener una `SECRET_KEY` propia, larga y aleatoria, y un `POSTGRES_PASSWORD` local. Ambos valores no se deben versionar. `DATABASE_URL_TPI` debe utilizar la misma contraseña y apunta a `localhost:5437/food_store_tpi`.

En la misma terminal del backend, cargá ese entorno, creá las tablas iniciales y ejecutá el seed:

```bash
set -a
source .env.tpi
set +a
python -m app.db.seed
```

El seed es idempotente: puede ejecutarse nuevamente sin duplicar los catálogos, las categorías, los productos ni el administrador inicial. Para iniciar la API:

```bash
uvicorn app.main:app
```

Con la API en ejecución:

- Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
- ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)
- Health check: [http://localhost:8000/health](http://localhost:8000/health)

### Configuración estándar

Como alternativa a Docker, se puede copiar `backend/.env.example` a `backend/.env` y adaptar `DATABASE_URL` a una instancia PostgreSQL propia. Las variables requeridas son:

```env
DATABASE_URL=postgresql+psycopg://USUARIO:CONTRASENA@HOST:PUERTO/food_store_tpi
SECRET_KEY=una-clave-larga-y-aleatoria
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
FRONTEND_ORIGIN=http://localhost:5173
ADMIN_USERNAME=admin
ADMIN_FULL_NAME=Administrador Inicial
ADMIN_EMAIL=admin@foodstore.local
ADMIN_PASSWORD=Cristian690
```

`ADMIN_*` se utiliza únicamente para el administrador creado por el seed. En el entorno de demostración, sus credenciales son **admin** / **Admin1234!**. Deben cambiarse fuera de un entorno local de práctica. No se deben incluir `.env` ni `.env.tpi` en un repositorio o entrega.

## Frontend

Desde otra terminal:

```bash
cd frontend
cp .env.example .env
pnpm install
pnpm dev
```

El archivo `frontend/.env` debe definir la URL versionada de la API:

```env
VITE_API_URL=http://localhost:8000/api/v1
```

No se incluye `frontend/.env` en la entrega. La sesión se mantiene mediante una cookie HttpOnly emitida por el backend; el frontend no guarda ni lee el JWT.

Vite inicia normalmente en [http://localhost:5173](http://localhost:5173). Para verificar TypeScript y generar el build de producción:

```bash
pnpm exec tsc -b
pnpm build
```

## Pruebas del backend

Con el entorno TPI cargado y PostgreSQL disponible:

```bash
cd backend
source .venv/bin/activate
set -a
source .env.tpi
set +a
python -m unittest discover -s tests -p 'test_*.py' -v
```

Las solicitudes manuales para REST Client están en `backend/tests/`. Usan los endpoints definitivos bajo `/api/v1` cuando corresponden al TPI.

## API y organización

La API activa del TPI se organiza en routers, servicios, Unit of Work, repositorios y modelos. La infraestructura compartida está en `app/core/`: configuración, seguridad, dependencias, `UnitOfWork` y `BaseRepository`. Las operaciones de escritura de categorías, productos, pedidos y usuarios se ejecutan dentro del Unit of Work correspondiente; el commit o rollback se concentra en su salida. Los pedidos asocian el usuario autenticado, descuentan o restituyen stock según su estado y preservan el nombre y precio de cada producto en el detalle.

## Entrega

- Repositorio GitHub: [food-store-tpi](https://github.com/Cristian690/food-store-tpi)
- Video de demostración: [YouTube — Food Store TPI](https://youtu.be/rIOXu0x8UKI)
