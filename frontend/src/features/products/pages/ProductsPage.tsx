import { useState } from 'react'
import { useForm } from '@tanstack/react-form'
import { getCoreRowModel, getPaginationRowModel, getSortedRowModel, useReactTable, type ColumnDef, type SortingState } from '@tanstack/react-table'
import { useCategories } from '@/features/categories'
import { CrudTable } from '@/shared/components'
import { getRequestErrorMessage } from '@/shared/api/api'
import { useProducts } from '../hooks/useProducts'
import type { Producto, ProductoPayload } from '../types/producto'

type ProductFormValues = ProductoPayload

export const ProductsPage = () => {
  const [selected, setSelected] = useState<Producto | null>(null)
  const [modalOpen, setModalOpen] = useState(false)
  const [stockTarget, setStockTarget] = useState<Producto | null>(null)
  const [sorting, setSorting] = useState<SortingState>([])
  const { categorias } = useCategories()
  const { productos, isPending, isError, error, createProducto, updateProducto, updateProductoStock, deleteProducto, mutationError, resetMutations } = useProducts()

  const form = useForm({
    defaultValues: { categoria_id: 0, nombre: '', descripcion: '', precio_base: 0, imagen_url: '', stock: 0, disponible: true },
    onSubmit: async ({ value }) => {
      if (selected) await updateProducto({ id: selected.id, data: value })
      else await createProducto(value)
      setModalOpen(false)
    },
  })

  const stockForm = useForm({
    defaultValues: { stock: 0, disponible: true },
    onSubmit: async ({ value }) => {
      if (!stockTarget) return
      await updateProductoStock({ id: stockTarget.id, data: value })
      setStockTarget(null)
    },
  })

  const openCreate = () => {
    resetMutations()
    setSelected(null)
    form.reset({ categoria_id: categorias[0]?.id ?? 0, nombre: '', descripcion: '', precio_base: 0, imagen_url: '', stock: 0, disponible: true })
    setModalOpen(true)
  }

  const openEdit = (producto: Producto) => {
    resetMutations()
    setSelected(producto)
    form.reset({ categoria_id: producto.categoria_id, nombre: producto.nombre, descripcion: producto.descripcion, precio_base: producto.precio_base, imagen_url: producto.imagen_url, stock: producto.stock, disponible: producto.disponible })
    setModalOpen(true)
  }

  const openStockForm = (producto: Producto) => {
    resetMutations()
    stockForm.reset(
      { stock: producto.stock, disponible: producto.disponible },
      { keepDefaultValues: true },
    )
    setStockTarget(producto)
  }

  const columns: ColumnDef<Producto>[] = [
    { accessorKey: 'nombre', header: 'Nombre' },
    { accessorKey: 'categoria', header: 'Categoría', cell: ({ row }) => row.original.categoria.nombre },
    { accessorKey: 'precio_base', header: 'Precio', cell: ({ getValue }) => getValue<number>().toLocaleString('es-AR') },
    { accessorKey: 'stock', header: 'Stock' },
    { accessorKey: 'disponible', header: 'Disponible', cell: ({ getValue }) => getValue<boolean>() ? 'Sí' : 'No' },
    { id: 'acciones', header: 'Acciones', cell: ({ row }) => <div className="flex flex-wrap gap-2"><button className="rounded bg-slate-800 px-2 py-1 text-xs font-semibold text-white" onClick={() => openEdit(row.original)}>Editar</button><button className="rounded bg-amber-600 px-2 py-1 text-xs font-semibold text-white" onClick={() => openStockForm(row.original)}>Stock</button><button className="rounded bg-red-600 px-2 py-1 text-xs font-semibold text-white" onClick={() => { if (window.confirm('¿Dar de baja este producto?')) void deleteProducto(row.original.id) }}>Baja</button></div> },
  ]
  const table = useReactTable({ data: productos, columns, state: { sorting }, onSortingChange: setSorting, getCoreRowModel: getCoreRowModel(), getSortedRowModel: getSortedRowModel(), getPaginationRowModel: getPaginationRowModel() })

  return (
    <main className="mx-auto min-h-screen w-full max-w-6xl px-4 py-8 sm:px-6">
      <div className="mb-8 flex flex-wrap items-end justify-between gap-4"><div><p className="text-sm font-semibold uppercase tracking-wider text-emerald-700">Administración</p><h1 className="text-3xl font-bold">Productos</h1></div><button className="rounded bg-emerald-700 px-4 py-2 font-semibold text-white" onClick={openCreate}>Nuevo producto</button></div>
      {isPending && <p>Cargando productos...</p>}{isError && <p className="text-red-700">{getRequestErrorMessage(error, 'No se pudieron cargar los productos.')}</p>}{mutationError && <p className="mb-4 text-red-700">{getRequestErrorMessage(mutationError, 'No se pudo guardar el producto.')}</p>}
      {!isPending && !isError && <CrudTable table={table} />}
      {modalOpen && <div className="fixed inset-0 grid place-items-center bg-slate-950/50 p-4"><form className="w-full max-w-lg rounded-xl bg-white p-6 shadow-xl" onSubmit={(event) => { event.preventDefault(); void form.handleSubmit() }}><h2 className="text-xl font-bold">{selected ? 'Editar producto' : 'Nuevo producto'}</h2><form.Field name="nombre" validators={{ onChange: ({ value }) => value.trim() ? undefined : 'El nombre es obligatorio.' }}>{(field) => <label className="mt-4 grid gap-1">Nombre<input className="rounded border p-2" value={field.state.value} onChange={(event) => field.handleChange(event.target.value)} />{field.state.meta.errors.map((message) => <span className="text-sm text-red-700" key={String(message)}>{String(message)}</span>)}</label>}</form.Field><form.Field name="descripcion" validators={{ onChange: ({ value }) => value.trim() ? undefined : 'La descripción es obligatoria.' }}>{(field) => <label className="mt-4 grid gap-1">Descripción<textarea className="rounded border p-2" value={field.state.value} onChange={(event) => field.handleChange(event.target.value)} /></label>}</form.Field><div className="mt-4 grid gap-4 sm:grid-cols-2"><form.Field name="categoria_id" validators={{ onChange: ({ value }) => value > 0 ? undefined : 'Seleccioná una categoría.' }}>{(field) => <label className="grid gap-1">Categoría<select className="rounded border p-2" value={field.state.value} onChange={(event) => field.handleChange(Number(event.target.value))}><option value="0">Seleccionar</option>{categorias.map((categoria) => <option key={categoria.id} value={categoria.id}>{categoria.nombre}</option>)}</select></label>}</form.Field><form.Field name="precio_base" validators={{ onChange: ({ value }) => value >= 0 ? undefined : 'El precio no puede ser negativo.' }}>{(field) => <label className="grid gap-1">Precio<input className="rounded border p-2" min="0" type="number" value={field.state.value} onChange={(event) => field.handleChange(Number(event.target.value))} /></label>}</form.Field><form.Field name="stock" validators={{ onChange: ({ value }) => Number.isInteger(value) && value >= 0 ? undefined : 'El stock debe ser un entero no negativo.' }}>{(field) => <label className="grid gap-1">Stock<input className="rounded border p-2" min="0" type="number" value={field.state.value} onChange={(event) => field.handleChange(Number(event.target.value))} /></label>}</form.Field><form.Field name="disponible">{(field) => <label className="flex items-center gap-2 self-end"><input checked={field.state.value} type="checkbox" onChange={(event) => field.handleChange(event.target.checked)} />Disponible</label>}</form.Field></div><form.Field name="imagen_url">{(field) => <label className="mt-4 grid gap-1">URL de imagen<input className="rounded border p-2" value={field.state.value} onChange={(event) => field.handleChange(event.target.value)} /></label>}</form.Field><div className="mt-6 flex justify-end gap-3"><button type="button" onClick={() => setModalOpen(false)}>Cancelar</button><button className="rounded bg-emerald-700 px-4 py-2 font-semibold text-white" type="submit">Guardar</button></div></form></div>}
      {stockTarget && <div className="fixed inset-0 grid place-items-center bg-slate-950/50 p-4"><form className="w-full max-w-md rounded-xl bg-white p-6 shadow-xl" onSubmit={(event) => { event.preventDefault(); void stockForm.handleSubmit() }}><h2 className="text-xl font-bold">Stock y disponibilidad</h2><p className="mt-1 text-sm text-slate-600">{stockTarget.nombre}</p>{mutationError && <p className="mt-3 rounded bg-red-50 p-3 text-sm text-red-700">{getRequestErrorMessage(mutationError, 'No se pudo actualizar el stock.')}</p>}<stockForm.Field name="stock" validators={{ onChange: ({ value }) => Number.isInteger(value) && value >= 0 ? undefined : 'El stock debe ser un número entero mayor o igual a cero.' }}>{(field) => <label className="mt-4 grid gap-1 font-medium">Stock<input className="rounded border p-2" min="0" step="1" type="number" value={field.state.value} onChange={(event) => field.handleChange(Number(event.target.value))} />{field.state.meta.errors.map((message) => <span className="text-sm text-red-700" key={String(message)}>{String(message)}</span>)}</label>}</stockForm.Field><stockForm.Field name="disponible">{(field) => <label className="mt-4 flex items-center gap-2 font-medium"><input checked={field.state.value} type="checkbox" onChange={(event) => field.handleChange(event.target.checked)} />Disponible</label>}</stockForm.Field><div className="mt-6 flex justify-end gap-3"><button type="button" onClick={() => setStockTarget(null)}>Cancelar</button><stockForm.Subscribe selector={(state) => state.isSubmitting}>{(isSubmitting) => <button className="rounded bg-emerald-700 px-4 py-2 font-semibold text-white disabled:opacity-50" type="submit" disabled={isSubmitting}>{isSubmitting ? 'Guardando...' : 'Guardar'}</button>}</stockForm.Subscribe></div></form></div>}
    </main>
  )
}
