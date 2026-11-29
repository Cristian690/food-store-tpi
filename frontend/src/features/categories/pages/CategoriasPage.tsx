import { getCoreRowModel, getPaginationRowModel, getSortedRowModel, useReactTable, type SortingState } from '@tanstack/react-table'
import { useForm } from '@tanstack/react-form'
import { useState } from 'react'
import { CategoriaList, categoriaColumns } from '../components/CategoriaList'
import { CategoriaModal } from '../components/CategoriaModal'
import { Footer, withCrudActions } from '@/shared/components'
import type { Categoria, CategoriaPayload } from '../types/categoria'
import { useAuthStore } from '@/features/auth'
import { useCategories } from '../hooks/useCategories'

export const CategoriasPage = () => {
  const [modalOpen, setModalOpen] = useState(false)
  const [selectedCategoria, setSelectedCategoria] = useState<Categoria | null>(null)
  const [sorting, setSorting] = useState<SortingState>([])
  const isAdmin = useAuthStore((state) => state.user?.role === 'admin')
  const {
    categorias,
    isPending,
    isError,
    createCategoria,
    updateCategoria,
    deleteCategoria,
    mutationError,
    formError,
    resetMutations,
  } = useCategories()

  const closeModal = () => setModalOpen(false)

  const handleSubmit = async (data: CategoriaPayload) => {
    if (selectedCategoria) {
      await updateCategoria({ id: selectedCategoria.id, data })
      closeModal()
      return
    }
    await createCategoria(data)
    closeModal()
  }

  const form = useForm({
    defaultValues: { nombre: '', descripcion: '' },
    onSubmit: async ({ value }) => handleSubmit(value),
  })

  const openCreate = () => {
    resetMutations()
    setSelectedCategoria(null)
    form.reset({ nombre: '', descripcion: '' })
    setModalOpen(true)
  }

  const openEdit = (categoria: Categoria) => {
    resetMutations()
    setSelectedCategoria(categoria)
    form.reset(
      { nombre: categoria.nombre, descripcion: categoria.descripcion },
      { keepDefaultValues: true },
    )
    setModalOpen(true)
  }

  const requestDeleteCategoria = (id: number) => { if (window.confirm('¿Eliminar categoría?')) deleteCategoria(id) }
  const table = useReactTable({
    data: categorias,
    columns: isAdmin ? withCrudActions(categoriaColumns, openEdit, requestDeleteCategoria) : categoriaColumns,
    state: { sorting },
    onSortingChange: setSorting,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
    getPaginationRowModel: getPaginationRowModel(),
  })

  return (
    <div className="flex min-h-screen flex-col bg-slate-50">
      <main className="mx-auto w-full max-w-6xl flex-1 px-6 py-10">
        <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
          <div>
            <p className="text-sm font-semibold uppercase tracking-wider text-emerald-700">Gestión</p>
            <h1 className="text-3xl font-bold text-slate-900">Categorías</h1>
          </div>
          {isAdmin && <button className="rounded-md bg-emerald-700 px-4 py-2 font-semibold text-white" onClick={openCreate}>
            Nueva categoría
          </button>}
        </div>

        {isPending && <p className="text-slate-600">Cargando categorías...</p>}
        {isError && <p className="text-red-600">No se pudieron cargar las categorías.</p>}
        {mutationError && <p className="mb-3 text-red-600">{mutationError.message}</p>}
        {!isPending && !isError && (
          <CategoriaList table={table} />
        )}
      </main>
      <Footer />
      <CategoriaModal
        isOpen={modalOpen}
        categoria={selectedCategoria}
        onClose={closeModal}
        form={form}
        error={formError}
      />
    </div>
  )
}
