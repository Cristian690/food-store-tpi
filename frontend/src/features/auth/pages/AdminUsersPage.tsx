import { useState } from 'react'
import { getCoreRowModel, getPaginationRowModel, getSortedRowModel, useReactTable, type ColumnDef, type SortingState } from '@tanstack/react-table'
import { CrudTable } from '@/shared/components'
import { getRequestErrorMessage } from '@/shared/api/api'
import { useAdminUsers } from '../hooks/useAdminUsers'
import { useAuthStore } from '../store/authStore'
import type { UsuarioAdmin } from '../types/auth.types'

export const AdminUsersPage = () => {
  const { users, isPending, isError, error, mutationError, activateUser, deactivateUser } = useAdminUsers()
  const currentUserId = useAuthStore((state) => state.user?.id)
  const [sorting, setSorting] = useState<SortingState>([])

  const columns: ColumnDef<UsuarioAdmin>[] = [
    { accessorKey: 'username', header: 'Usuario' },
    { accessorKey: 'full_name', header: 'Nombre' },
    { accessorKey: 'email', header: 'Email' },
    { accessorKey: 'role', header: 'Rol' },
    { accessorKey: 'disabled', header: 'Estado', cell: ({ getValue }) => getValue<boolean>() ? 'Inactivo' : 'Activo' },
    { id: 'acciones', header: 'Acciones', cell: ({ row }) => row.original.id === currentUserId ? null : row.original.disabled ? <button className="rounded bg-emerald-700 px-3 py-1.5 text-sm font-semibold text-white" onClick={() => activateUser(row.original.id)}>Activar</button> : <button className="rounded bg-red-600 px-3 py-1.5 text-sm font-semibold text-white" onClick={() => deactivateUser(row.original.id)}>Desactivar</button> },
  ]
  const table = useReactTable({ data: users, columns, state: { sorting }, onSortingChange: setSorting, getCoreRowModel: getCoreRowModel(), getSortedRowModel: getSortedRowModel(), getPaginationRowModel: getPaginationRowModel() })

  return <main className="mx-auto min-h-screen w-full max-w-6xl px-4 py-8 sm:px-6"><p className="text-sm font-semibold uppercase tracking-wider text-emerald-700">Administración</p><h1 className="mt-1 text-3xl font-bold text-slate-900">Usuarios</h1>{isPending && <p className="mt-6 text-slate-600">Cargando usuarios...</p>}{isError && <p className="mt-6 text-red-600">{getRequestErrorMessage(error, 'No se pudieron cargar los usuarios.')}</p>}{mutationError && <p className="mt-4 text-red-600">{getRequestErrorMessage(mutationError, 'No se pudo actualizar el usuario.')}</p>}{!isPending && !isError && <div className="mt-6"><CrudTable table={table} /></div>}</main>
}
