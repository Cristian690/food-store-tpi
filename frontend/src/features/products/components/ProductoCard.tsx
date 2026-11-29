import type { Producto } from '../types/producto'

interface ProductoCardProps {
  producto: Producto
}

export const ProductoCard = ({ producto }: ProductoCardProps) => (
  <article className="flex flex-col rounded-xl border border-slate-200 bg-white p-5 shadow-sm transition hover:-translate-y-1 hover:shadow-md">
    <h3 className="text-lg font-semibold text-slate-900">{producto.nombre}</h3>
    <p className="mt-2 flex-1 text-sm leading-6 text-slate-600">{producto.descripcion}</p>
    <p className="mt-5 text-xl font-bold text-emerald-700">
      ${producto.precio_base.toLocaleString('es-AR')}
    </p>
  </article>
)
