import {
  flexRender,
  type ColumnDef,
  type Table,
} from '@tanstack/react-table'

type Identifiable = { id: number }

type CrudTableProps<T extends Identifiable> = {
  table: Table<T>
}

export const withCrudActions = <T extends Identifiable>(columns: ColumnDef<T>[], onEdit: (item: T) => void, onDelete: (id: number) => void): ColumnDef<T>[] => [
  ...columns,
  {
    id: 'acciones',
    header: 'Acciones',
    cell: ({ row }) => <div className="flex gap-2"><button className="rounded bg-slate-800 px-3 py-1.5 text-sm font-semibold text-white" onClick={() => onEdit(row.original)}>Editar</button><button className="rounded bg-red-600 px-3 py-1.5 text-sm font-semibold text-white" onClick={() => onDelete(row.original.id)}>Eliminar</button></div>,
  },
]

export const CrudTable = <T extends Identifiable>({ table }: CrudTableProps<T>) => {
  if (table.options.data.length === 0) return <p className="rounded-lg border border-dashed border-slate-300 bg-white p-8 text-center text-slate-600">No hay registros para mostrar.</p>

  return (
    <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-100 text-slate-700">
            {table.getHeaderGroups().map((headerGroup) => <tr key={headerGroup.id}>{headerGroup.headers.map((header) => (
              <th className="px-4 py-3 font-semibold" key={header.id}>
                {header.isPlaceholder ? null : <button className="font-semibold" onClick={header.column.getToggleSortingHandler()}>{flexRender(header.column.columnDef.header, header.getContext())}{header.column.getIsSorted() === 'asc' ? ' ↑' : header.column.getIsSorted() === 'desc' ? ' ↓' : ''}</button>}
              </th>
            ))}</tr>)}
          </thead>
          <tbody>{table.getRowModel().rows.map((row) => <tr className="border-t border-slate-100" key={row.id}>{row.getVisibleCells().map((cell) => <td className="px-4 py-3 text-slate-700" key={cell.id}>{flexRender(cell.column.columnDef.cell, cell.getContext())}</td>)}</tr>)}</tbody>
        </table>
      </div>
      <div className="flex items-center justify-end gap-3 border-t border-slate-100 px-4 py-3">
        <button className="rounded border px-3 py-1 disabled:opacity-50" disabled={!table.getCanPreviousPage()} onClick={() => table.previousPage()}>Anterior</button>
        <span className="text-sm text-slate-600">Página {table.getState().pagination.pageIndex + 1} de {table.getPageCount()}</span>
        <button className="rounded border px-3 py-1 disabled:opacity-50" disabled={!table.getCanNextPage()} onClick={() => table.nextPage()}>Siguiente</button>
      </div>
    </div>
  )
}
