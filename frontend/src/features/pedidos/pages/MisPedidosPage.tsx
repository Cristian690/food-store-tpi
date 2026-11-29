import { useState } from 'react'
import { getRequestErrorMessage } from '@/shared/api/api'
import { usePedido, usePedidos } from '../hooks/usePedidos'

const PAGE_SIZE = 10

export const MisPedidosPage = () => {
  const [page, setPage] = useState(0)
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const { pedidos, total, isPending, isError, error, cancelPedido, cancelError } = usePedidos(page, PAGE_SIZE)
  const detailQuery = usePedido(selectedId)
  const totalPages = Math.max(1, Math.ceil(total / PAGE_SIZE))

  return (
    <main className="mx-auto min-h-screen w-full max-w-5xl px-4 py-8 sm:px-6">
      <h1 className="text-3xl font-bold">Mis pedidos</h1>
      {isPending && <p className="mt-6">Cargando pedidos...</p>}
      {isError && <p className="mt-6 text-red-700">{getRequestErrorMessage(error, 'No se pudieron cargar los pedidos.')}</p>}
      {cancelError && <p className="mt-4 text-red-700">{getRequestErrorMessage(cancelError, 'No se pudo cancelar el pedido.')}</p>}
      {!isPending && !isError && (pedidos.length === 0 ? <p className="mt-6 rounded-xl border border-dashed p-8 text-center text-slate-600">Todavía no realizaste pedidos.</p> : <div className="mt-6 grid gap-4">{pedidos.map((pedido) => <article className="rounded-xl border bg-white p-5 shadow-sm" key={pedido.id}>
        <div className="flex flex-wrap justify-between gap-3"><div><h2 className="font-bold">Pedido #{pedido.id}</h2><p className="text-sm text-slate-600">{new Date(pedido.created_at).toLocaleString('es-AR')}</p></div><span className="rounded bg-slate-100 px-3 py-1 text-sm font-semibold">{pedido.estado}</span></div>
        <p className="mt-3">Entrega: {pedido.direccion_entrega ?? 'Sin dirección'}</p><p>Pago: {pedido.forma_pago ?? 'Sin forma de pago'}</p><p className="mt-3 text-lg font-bold">Total: {'$'}{pedido.total.toLocaleString('es-AR')}</p>
        <div className="mt-4 flex flex-wrap gap-3"><button className="rounded border px-3 py-2" onClick={() => setSelectedId(pedido.id)}>Ver detalle</button>{pedido.estado === 'PENDIENTE' && <button className="rounded bg-red-600 px-3 py-2 font-semibold text-white" onClick={() => { void cancelPedido(pedido.id) }}>Cancelar</button>}</div>
      </article>)}</div>)}
      {detailQuery.isPending && <p className="mt-4">Cargando detalle...</p>}
      {detailQuery.data && <section className="mt-6 rounded-xl border bg-white p-5"><div className="flex justify-between gap-4"><h2 className="text-xl font-bold">Detalle #{detailQuery.data.id}</h2><button onClick={() => setSelectedId(null)}>Cerrar</button></div><ul className="mt-4 divide-y">{detailQuery.data.items.map((item) => <li className="py-3" key={item.producto_id}>{item.nombre_producto} — {item.cantidad} × {'$'}{item.precio_unitario.toLocaleString('es-AR')} = {'$'}{item.subtotal.toLocaleString('es-AR')}</li>)}</ul></section>}
      {!isPending && !isError && <div className="mt-8 flex justify-center gap-4"><button className="rounded border px-3 py-2 disabled:opacity-50" disabled={page === 0} onClick={() => setPage((value) => value - 1)}>Anterior</button><span className="py-2 text-sm text-slate-600">Página {page + 1} de {totalPages}</span><button className="rounded border px-3 py-2 disabled:opacity-50" disabled={page + 1 >= totalPages} onClick={() => setPage((value) => value + 1)}>Siguiente</button></div>}
    </main>
  )
}
