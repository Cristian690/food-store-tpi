import { useState } from 'react'
import { useForm } from '@tanstack/react-form'
import { Navigate, useNavigate } from 'react-router-dom'
import { useCartStore } from '@/features/carrito'
import { usePedidos } from '@/features/pedidos'
import type { FormaPago } from '@/features/pedidos'
import { getRequestErrorMessage } from '@/shared/api/api'

export const CheckoutPage = () => {
  const navigate = useNavigate()
  const items = useCartStore((state) => state.items)
  const clearCart = useCartStore((state) => state.clearCart)
  const { createPedido, createError } = usePedidos(0, 1)
  const [submitError, setSubmitError] = useState<string | null>(null)
  const total = items.reduce((sum, item) => sum + item.precio_unitario * item.cantidad, 0)
  const form = useForm({
    defaultValues: { direccion_entrega: '', forma_pago: 'EFECTIVO' as FormaPago, notas: '' },
    onSubmit: async ({ value }) => {
      setSubmitError(null)
      try {
        await createPedido({
          items: items.map((item) => ({ producto_id: item.producto_id, cantidad: item.cantidad })),
          direccion_entrega: value.direccion_entrega.trim(),
          forma_pago: value.forma_pago,
          notas: value.notas.trim() || undefined,
        })
        clearCart()
        navigate('/mis-pedidos', { replace: true })
      } catch (error) {
        setSubmitError(getRequestErrorMessage(error, 'No se pudo confirmar el pedido.'))
      }
    },
  })

  if (items.length === 0) return <Navigate to="/carrito" replace />

  return (
    <main className="mx-auto min-h-screen w-full max-w-2xl px-4 py-8 sm:px-6">
      <h1 className="text-3xl font-bold">Confirmar pedido</h1>
      <p className="mt-2 text-slate-600">Total estimado: {'$'}{total.toLocaleString('es-AR')}</p>
      <form className="mt-6 rounded-xl border bg-white p-6 shadow-sm" onSubmit={(event) => { event.preventDefault(); void form.handleSubmit() }}>
        {(submitError || createError) && <p className="mb-4 rounded bg-red-50 p-3 text-red-700">{submitError ?? getRequestErrorMessage(createError, 'No se pudo confirmar el pedido.')}</p>}
        <form.Field name="direccion_entrega" validators={{ onChange: ({ value }) => value.trim().length >= 5 && value.trim().length <= 200 ? undefined : 'La dirección debe tener entre 5 y 200 caracteres.' }}>
          {(field) => <label className="grid gap-1 font-medium">Dirección de entrega<textarea className="rounded border p-2" value={field.state.value} onChange={(event) => field.handleChange(event.target.value)} />{field.state.meta.errors.map((error) => <span className="text-sm text-red-700" key={String(error)}>{String(error)}</span>)}</label>}
        </form.Field>
        <form.Field name="forma_pago">
          {(field) => <label className="mt-4 grid gap-1 font-medium">Forma de pago<select className="rounded border border-slate-300 bg-white p-2 text-slate-900 dark:border-slate-600 dark:bg-slate-900 dark:text-slate-100" value={field.state.value} onChange={(event) => field.handleChange(event.target.value as FormaPago)}><option className="bg-white text-slate-900" value="EFECTIVO">Efectivo</option><option className="bg-white text-slate-900" value="TRANSFERENCIA">Transferencia</option></select></label>}
        </form.Field>
        <form.Field name="notas">
          {(field) => <label className="mt-4 grid gap-1 font-medium">Notas (opcional)<textarea className="rounded border p-2" value={field.state.value} onChange={(event) => field.handleChange(event.target.value)} /></label>}
        </form.Field>
        <form.Subscribe selector={(state) => state.isSubmitting}>
          {(isSubmitting) => <button className="mt-6 rounded bg-emerald-700 px-4 py-2 font-semibold text-white disabled:opacity-50" type="submit" disabled={isSubmitting}>{isSubmitting ? 'Confirmando...' : 'Confirmar pedido'}</button>}
        </form.Subscribe>
      </form>
    </main>
  )
}
