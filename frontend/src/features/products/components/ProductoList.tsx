import type { Producto } from '../types/producto'
import { ProductoCard } from './ProductoCard'

interface ProductoListProps {
  productos: Producto[]
}

export const ProductoList = ({ productos }: ProductoListProps) => (
  <section className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
    {productos.map((producto) => (
      <ProductoCard key={producto.id} producto={producto} />
    ))}
  </section>
)
