import { useState } from 'react'
import { getCoreRowModel, getPaginationRowModel, getSortedRowModel, useReactTable, type ColumnDef, type SortingState } from '@tanstack/react-table'
import { CrudTable } from '@/shared/components'
import { getRequestErrorMessage } from '@/shared/api/api'
import { usePedido, usePedidos } from '../hooks/usePedidos'
import type { EstadoPedido, Pedido } from '../types/pedido'

const PAGE_SIZE = 10
const estados: EstadoPedido[] = ['PENDIENTE', 'EN_PREPARACION', 'ENTREGADO', 'CANCELADO']

export const AdminPedidosPage = () => {
  const [page, setPage] = useState(0)
  const [estado, setEstado] = useState<EstadoPedido | undefined>()
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const [sorting, setSorting] = useState<SortingState>([])
  const { pedidos, total, isPending, isError, error, changeEstado, cancelError } = usePedidos(page, PAGE_SIZE, estado)
  const detailQuery = usePedido(selectedId)
  const totalPages = Math.max(1, Math.ceil(total / PAGE_SIZE))

  const actions = (pedido: Pedido) => {
    if (pedido.estado === 'PENDIENTE') return <><button className="rounded bg-amber-600 px-2 py-1 text-xs text-white" onClick={() => { void changeEstado({ id: pedido.id, estado: 'EN_PREPARACION' }) }}>Preparar</button><button className="rounded bg-red-600 px-2 py-1 text-xs text-white" onClick={() => { void changeEstado({ id: pedido.id, estado: 'CANCELADO' }) }}>Cancelar</button></>
    if (pedido.estado === 'EN_PREPARACION') return <><button className="rounded bg-emerald-700 px-2 py-1 text-xs text-white" onClick={() => { void changeEstado({ id: pedido.id, estado: 'ENTREGADO' }) }}>Entregar</button><button className="rounded bg-red-600 px-2 py-1 text-xs text-white" onClick={() => { void changeEstado({ id: pedido.id, estado: 'CANCELADO' }) }}>Cancelar</button></>
    return null
  }

  const columns: ColumnDef<Pedido>[] = [
    { accessorKey: 'id', header: 'Pedido' },
    { accessorKey: 'usuario_id', header: 'Usuario' },
    { accessorKey: 'estado', header: 'Estado' },
    { accessorKey: 'total', header: 'Total', cell: ({ getValue }) => '$' + getValue<number>().toLocaleString('es-AR') },
    { accessorKey: 'created_at', header: 'Fecha', cell: ({ getValue }) => new Date(getValue<string>()).toLocaleString('es-AR') },
    { id: 'acciones', header: 'Acciones', cell: ({ row }) => <div className="flex flex-wrap gap-2"><button className="rounded border px-2 py-1 text-xs" onClick={() => setSelectedId(row.original.id)}>Detalle</button>{actions(row.original)}</div> },
  ]
  const table = useReactTable({ data: pedidos, columns, state: { sorting }, onSortingChange: setSorting, getCoreRowModel: getCoreRowModel(), getSortedRowModel: getSortedRowModel(), getPaginationRowModel: getPaginationRowModel() })

  return <main className="mx-auto min-h-screen w-full max-w-6xl px-4 py-8 sm:px-6"><p className="text-sm font-semibold uppercase tracking-wider text-emerald-700">Administración</p><h1 className="mt-1 text-3xl font-bold">Pedidos</h1><label className="mt-6 block max-w-xs">Estado<select className="mt-1 w-full rounded border p-2" value={estado ?? ''} onChange={(event) => { setEstado(event.target.value ? event.target.value as EstadoPedido : undefined); setPage(0) }}><option value="">Todos</option>{estados.map((item) => <option key={item} value={item}>{item}</option>)}</select></label>{isPending && <p className="mt-6">Cargando pedidos...</p>}{isError && <p className="mt-6 text-red-700">{getRequestErrorMessage(error, 'No se pudieron cargar los pedidos.')}</p>}{cancelError && <p className="mt-4 text-red-700">{getRequestErrorMessage(cancelError, 'No se pudo actualizar el pedido.')}</p>}{!isPending && !isError && <><div className="mt-6"><CrudTable table={table} /></div><div className="mt-6 flex justify-center gap-4"><button className="rounded border px-3 py-2 disabled:opacity-50" disabled={page === 0} onClick={() => setPage((value) => value - 1)}>Anterior</button><span className="py-2">Página {page + 1} de {totalPages}</span><button className="rounded border px-3 py-2 disabled:opacity-50" disabled={page + 1 >= totalPages} onClick={() => setPage((value) => value + 1)}>Siguiente</button></div></>}{detailQuery.data && <section className="mt-6 rounded-xl border bg-white p-5"><div className="flex justify-between"><h2 className="text-xl font-bold">Detalle pedido #{detailQuery.data.id}</h2><button onClick={() => setSelectedId(null)}>Cerrar</button></div><p className="mt-3">Entrega: {detailQuery.data.direccion_entrega}</p><p>Pago: {detailQuery.data.forma_pago}</p><ul className="mt-4 divide-y">{detailQuery.data.items.map((item) => <li className="py-2" key={item.producto_id}>{item.nombre_producto} — {item.cantidad} × {'$'}{item.precio_unitario.toLocaleString('es-AR')} = {'$'}{item.subtotal.toLocaleString('es-AR')}</li>)}</ul></section>}</main>
}
