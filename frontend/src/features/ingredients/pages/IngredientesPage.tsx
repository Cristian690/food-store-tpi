import { getCoreRowModel, getPaginationRowModel, getSortedRowModel, useReactTable, type ColumnDef, type SortingState } from '@tanstack/react-table'
import { useForm } from '@tanstack/react-form'
import { useState } from 'react'
import { Footer, CrudTable, withCrudActions } from '@/shared/components'
import { IngredienteModal } from '../components/IngredienteModal'
import type { Ingrediente, IngredientePayload } from '../types/ingrediente'
import { useAuthStore } from '@/features/auth'
import { useIngredients } from '../hooks/useIngredients'

const columns: ColumnDef<Ingrediente>[] = [{ accessorKey: 'nombre', header: 'Nombre' }]

export const IngredientesPage = () => {
  const [modalOpen, setModalOpen] = useState(false)
  const [selected, setSelected] = useState<Ingrediente | null>(null)
  const [sorting, setSorting] = useState<SortingState>([])
  const isAdmin = useAuthStore((state) => state.user?.role === 'admin')
  const { ingredientes, isPending, isError, createIngrediente, updateIngrediente, deleteIngrediente, mutationError: error, formError, resetMutations } = useIngredients()
  const submit = async (payload: IngredientePayload) => {
    if (selected) await updateIngrediente({ id: selected.id, data: payload })
    else await createIngrediente(payload)
    setModalOpen(false)
  }
  const form = useForm({ defaultValues: { nombre: '' }, onSubmit: async ({ value }) => submit(value) })
  const openCreate = () => { resetMutations(); setSelected(null); form.reset({ nombre: '' }); setModalOpen(true) }
  const openEdit = (item: Ingrediente) => { resetMutations(); setSelected(item); form.reset({ nombre: item.nombre }); setModalOpen(true) }
  const requestDeleteIngrediente = (id: number) => { if (window.confirm('¿Eliminar ingrediente?')) deleteIngrediente(id) }
  const table = useReactTable({ data: ingredientes, columns: isAdmin ? withCrudActions(columns, openEdit, requestDeleteIngrediente) : columns, state: { sorting }, onSortingChange: setSorting, getCoreRowModel: getCoreRowModel(), getSortedRowModel: getSortedRowModel(), getPaginationRowModel: getPaginationRowModel() })
  return <div className="flex min-h-screen flex-col bg-slate-50"><main className="mx-auto w-full max-w-6xl flex-1 px-6 py-10"><div className="mb-8 flex items-end justify-between"><div><p className="text-sm font-semibold uppercase tracking-wider text-emerald-700">Catálogo</p><h1 className="text-3xl font-bold">Ingredientes</h1></div>{isAdmin && <button className="rounded-md bg-emerald-700 px-4 py-2 font-semibold text-white" onClick={openCreate}>Nuevo ingrediente</button>}</div>{isPending && <p>Cargando ingredientes...</p>}{isError && <p className="text-red-600">No se pudieron cargar los ingredientes.</p>}{error && <p className="mb-3 text-red-600">{error.message}</p>}{!isPending && !isError && <CrudTable table={table} />}</main><Footer />{isAdmin && <IngredienteModal isOpen={modalOpen} ingrediente={selected} onClose={() => setModalOpen(false)} form={form} error={formError} />}</div>
}
