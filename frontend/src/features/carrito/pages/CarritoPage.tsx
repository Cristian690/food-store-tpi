import { Link } from 'react-router-dom'
import { useCartStore } from '../store/cartStore'

export const CarritoPage = () => {
  const items = useCartStore((state) => state.items)
  const removeItem = useCartStore((state) => state.removeItem)
  const changeQuantity = useCartStore((state) => state.changeQuantity)
  const total = items.reduce((sum, item) => sum + item.precio_unitario * item.cantidad, 0)

  return <main className="mx-auto min-h-screen w-full max-w-4xl px-4 py-8 sm:px-6"><h1 className="text-3xl font-bold">Carrito</h1>{items.length === 0 ? <div className="mt-6 rounded-xl border border-dashed border-slate-300 bg-white p-10 text-center"><p className="text-slate-600">Tu carrito está vacío.</p><Link className="mt-4 inline-block rounded bg-emerald-700 px-4 py-2 font-semibold text-white" to="/">Ver catálogo</Link></div> : <><div className="mt-6 overflow-x-auto rounded-xl border bg-white"><table className="w-full text-left text-sm"><thead className="bg-slate-100"><tr><th className="px-4 py-3">Producto</th><th className="px-4 py-3">Precio</th><th className="px-4 py-3">Cantidad</th><th className="px-4 py-3">Subtotal</th><th className="px-4 py-3" /></tr></thead><tbody>{items.map((item) => <tr className="border-t" key={item.producto_id}><td className="px-4 py-3">{item.nombre}</td><td className="px-4 py-3">{'$'}{item.precio_unitario.toLocaleString('es-AR')}</td><td className="px-4 py-3"><input className="w-16 rounded border p-1" min="1" type="number" value={item.cantidad} onChange={(event) => changeQuantity(item.producto_id, Number(event.target.value))} /></td><td className="px-4 py-3">{'$'}{(item.precio_unitario * item.cantidad).toLocaleString('es-AR')}</td><td className="px-4 py-3"><button className="text-red-700" onClick={() => removeItem(item.producto_id)}>Quitar</button></td></tr>)}</tbody></table></div><div className="mt-6 flex flex-wrap items-center justify-between gap-4"><p className="text-2xl font-bold">Total: {'$'}{total.toLocaleString('es-AR')}</p><Link className="rounded bg-emerald-700 px-4 py-2 font-semibold text-white" to="/checkout">Continuar al checkout</Link></div></>}</main>
}
