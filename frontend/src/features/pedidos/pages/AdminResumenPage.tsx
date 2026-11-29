import { useResumenPedidos } from '../hooks/usePedidos'
import { getRequestErrorMessage } from '@/shared/api/api'

export const AdminResumenPage = () => {
  const { data, isPending, isError, error } = useResumenPedidos()
  const indicadores = data ? [
    ['Pendientes', data.pendientes],
    ['En preparación', data.en_preparacion],
    ['Entregados', data.entregados],
    ['Cancelados', data.cancelados],
    ['Pedidos hoy', data.pedidos_hoy],
    ['Ingresos entregados', '$' + data.ingresos_entregados.toLocaleString('es-AR')],
  ] : []

  return <main className="mx-auto min-h-screen w-full max-w-6xl px-4 py-8 sm:px-6"><p className="text-sm font-semibold uppercase tracking-wider text-emerald-700">Administración</p><h1 className="mt-1 text-3xl font-bold">Resumen de pedidos</h1>{isPending && <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">{Array.from({ length: 6 }, (_, index) => <div className="h-28 animate-pulse rounded-xl bg-slate-200" key={index} />)}</div>}{isError && <p className="mt-6 text-red-700">{getRequestErrorMessage(error, 'No se pudo cargar el resumen.')}</p>}{data && <section className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">{indicadores.map(([label, value]) => <article className="rounded-xl border bg-white p-5 shadow-sm" key={label}><p className="text-sm text-slate-600">{label}</p><p className="mt-2 text-3xl font-bold text-emerald-700">{value}</p></article>)}</section>}</main>
}
