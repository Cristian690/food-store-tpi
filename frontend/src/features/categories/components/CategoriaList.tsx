import type { Categoria } from '../types/categoria'
import { CrudTable } from '@/shared/components'
import type { ColumnDef, Table } from '@tanstack/react-table'

type CategoriaListProps = { table: Table<Categoria> }

export const categoriaColumns: ColumnDef<Categoria>[] = [
  { accessorKey: 'nombre', header: 'Nombre' },
  { accessorKey: 'descripcion', header: 'Descripción' },
  { accessorKey: 'activo', header: 'Activa', cell: ({ getValue }) => getValue<boolean>() ? 'Sí' : 'No' },
]

export const CategoriaList = ({ table }: CategoriaListProps) => (
  <CrudTable table={table} />
)
