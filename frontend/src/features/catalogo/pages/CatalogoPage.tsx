import { useState } from 'react'
import { useCartStore } from '@/features/carrito'
import { getRequestErrorMessage } from '@/shared/api/api'
import { useCatalogo } from '../hooks/useCatalogo'

const PAGE_SIZE = 8

export const CatalogoPage = () => {
  const [search, setSearch] = useState('')
  const [categoriaId, setCategoriaId] = useState<number | undefined>()
  const [page, setPage] = useState(0)
  const addItem = useCartStore((state) => state.addItem)
  const { productos, total, categorias, isLoading, isError, error } = useCatalogo({
    skip: page * PAGE_SIZE,
    limit: PAGE_SIZE,
    search,
    categoria_id: categoriaId,
  })
  const totalPages = Math.max(1, Math.ceil(total / PAGE_SIZE))

  const updateSearch = (value: string) => {
    setSearch(value)
    setPage(0)
  }

  const updateCategory = (value: string) => {
    setCategoriaId(value ? Number(value) : undefined)
    setPage(0)
  }

  return (
    <main className="mx-auto min-h-screen w-full max-w-6xl px-4 py-8 sm:px-6">
      <div className="mb-8 flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div><p className="text-sm font-semibold uppercase tracking-wider text-emerald-700">Food Store</p><h1 className="text-3xl font-bold">Catálogo</h1></div>
        <div className="grid gap-3 sm:grid-cols-2">
          <input className="rounded-md border border-slate-300 bg-white px-3 py-2" placeholder="Buscar productos" value={search} onChange={(event) => updateSearch(event.target.value)} />
          <select className="rounded-md border border-slate-300 bg-white px-3 py-2" value={categoriaId ?? ''} onChange={(event) => updateCategory(event.target.value)}>
            <option value="">Todas las categorías</option>
            {categorias.map((categoria) => <option key={categoria.id} value={categoria.id}>{categoria.nombre}</option>)}
          </select>
        </div>
      </div>

      {isLoading && <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4" aria-label="Cargando catálogo">{Array.from({ length: PAGE_SIZE }, (_, index) => <div className="h-64 animate-pulse rounded-xl bg-slate-200" key={index} />)}</section>}
      {isError && <p className="rounded-md bg-red-50 p-4 text-red-700">{getRequestErrorMessage(error, 'No se pudo cargar el catálogo.')}</p>}
      {!isLoading && !isError && productos.length === 0 && <p className="rounded-xl border border-dashed border-slate-300 bg-white p-10 text-center text-slate-600">No hay productos disponibles para los filtros seleccionados.</p>}
      {!isLoading && !isError && productos.length > 0 && <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">{productos.map((producto) => (
        <article className="flex flex-col rounded-xl border border-slate-200 bg-white p-4 shadow-sm" key={producto.id}>
          {producto.imagen_url ? <img className="mb-3 h-36 w-full rounded-lg object-cover" src={producto.imagen_url} alt={producto.nombre} /> : <div className="mb-3 h-36 rounded-lg bg-slate-100" aria-hidden="true" />}
          <p className="text-xs font-semibold uppercase tracking-wide text-emerald-700">{producto.categoria.nombre}</p><h2 className="mt-1 text-lg font-bold">{producto.nombre}</h2><p className="mt-2 flex-1 text-sm text-slate-600">{producto.descripcion}</p><p className="mt-4 text-xl font-bold text-emerald-700">{'$'}{producto.precio_base.toLocaleString('es-AR')}</p>
          <button className="mt-4 rounded-md bg-emerald-700 px-3 py-2 font-semibold text-white disabled:cursor-not-allowed disabled:bg-slate-400" disabled={producto.stock < 1} onClick={() => addItem({ producto_id: producto.id, nombre: producto.nombre, precio_unitario: producto.precio_base, cantidad: 1 })}>{producto.stock > 0 ? 'Agregar al carrito' : 'Sin stock'}</button>
        </article>
      ))}</section>}
      {!isLoading && !isError && total > 0 && <div className="mt-8 flex items-center justify-center gap-4"><button className="rounded border px-3 py-2 disabled:opacity-50" disabled={page === 0} onClick={() => setPage((current) => current - 1)}>Anterior</button><span className="text-sm text-slate-600">Página {page + 1} de {totalPages}</span><button className="rounded border px-3 py-2 disabled:opacity-50" disabled={page + 1 >= totalPages} onClick={() => setPage((current) => current + 1)}>Siguiente</button></div>}
    </main>
  )
}
