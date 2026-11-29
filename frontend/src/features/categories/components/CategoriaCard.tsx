import type { Categoria } from '../types/categoria'

type CategoriaCardProps = {
  categoria: Categoria
  onEdit: (categoria: Categoria) => void
  onDelete: (id: number) => void
}

export const CategoriaCard = ({ categoria, onEdit, onDelete }: CategoriaCardProps) => (
  <article className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
    <h2 className="text-lg font-semibold text-slate-900">{categoria.nombre}</h2>
    <p className="mt-2 text-sm text-slate-600">{categoria.descripcion}</p>
    <div className="mt-5 flex gap-3">
      <button className="rounded-md bg-slate-800 px-3 py-2 text-sm font-semibold text-white" onClick={() => onEdit(categoria)}>Editar</button>
      <button className="rounded-md bg-red-600 px-3 py-2 text-sm font-semibold text-white" onClick={() => onDelete(categoria.id)}>Eliminar</button>
    </div>
  </article>
)
