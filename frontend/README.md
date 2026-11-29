# Food Store — Trabajo Práctico Integrador

Frontend React del TPI de Programación IV. Se comunica con la API FastAPI versionada bajo `/api/v1` mediante Axios y cookies HttpOnly.

## Tecnologías

- React, TypeScript y Vite.
- React Router.
- TanStack Query, TanStack Form y TanStack Table.
- Zustand.
- Axios con cookies HttpOnly mediante `withCredentials`.
- Tailwind CSS.

## Estructura

```text
src/
├── features/
│   ├── auth/          # autenticación, usuarios y AuthStore
│   ├── categories/    # CRUD de categorías
│   ├── products/      # CRUD de productos
│   └── ingredients/   # CRUD de ingredientes
├── routes/            # AppRouter y ProtectedRoute
├── shared/            # Axios, Navbar, Toast y componentes reutilizables
└── store/             # themeStore y notificationStore
```

Cada feature expone su API pública mediante `index.ts`. Los hooks `useAuth`, `useCategories`, `useProducts` y `useIngredients` encapsulan la comunicación con la API y TanStack Query.

## Stores globales

- `AuthStore`: conserva únicamente el perfil público del usuario mediante `persist`; la sesión se confirma al iniciar con `GET /auth/me`. No persiste tokens ni credenciales.
- `themeStore`: persiste la preferencia de tema en `theme-storage`.
- `notificationStore`: gestiona las notificaciones mostradas por `Toast`.

## Instalación y ejecución

Requiere Node.js y pnpm.

```bash
cp .env.example .env
pnpm install
pnpm dev
```

La aplicación se inicia normalmente en `http://localhost:5173`. El archivo `.env` local debe contener la URL base versionada de la API:

```env
VITE_API_URL=http://localhost:8000/api/v1
```

El archivo `.env` es local y no debe incluirse en la entrega.

## Validación

```bash
pnpm exec tsc -b
pnpm run build
```
