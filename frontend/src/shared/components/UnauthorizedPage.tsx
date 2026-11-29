import { Link } from 'react-router-dom'

export const UnauthorizedPage = () => (
  <main className="grid min-h-screen place-items-center bg-slate-50 p-6">
    <section className="max-w-md rounded-xl bg-white p-8 text-center shadow-sm ring-1 ring-slate-200">
      <h1 className="text-2xl font-bold text-slate-900">Acceso denegado</h1>
      <p className="mt-3 text-slate-600">No tenés permisos para acceder a esta sección.</p>
      <Link className="mt-5 inline-block rounded bg-emerald-700 px-4 py-2 font-semibold text-white no-underline" to="/categories">Volver al catálogo</Link>
    </section>
  </main>
)
