import type { FormAsyncValidateOrFn, FormValidateOrFn, ReactFormExtendedApi } from '@tanstack/react-form'
import type { Categoria } from '../types/categoria'

type CategoriaFormValues = { nombre: string; descripcion: string }
type CategoriaForm = ReactFormExtendedApi<CategoriaFormValues, FormValidateOrFn<CategoriaFormValues> | undefined, FormValidateOrFn<CategoriaFormValues> | undefined, FormAsyncValidateOrFn<CategoriaFormValues> | undefined, FormValidateOrFn<CategoriaFormValues> | undefined, FormAsyncValidateOrFn<CategoriaFormValues> | undefined, FormValidateOrFn<CategoriaFormValues> | undefined, FormAsyncValidateOrFn<CategoriaFormValues> | undefined, FormValidateOrFn<CategoriaFormValues> | undefined, FormAsyncValidateOrFn<CategoriaFormValues> | undefined, FormAsyncValidateOrFn<CategoriaFormValues> | undefined, unknown>

type CategoriaModalProps = {
  isOpen: boolean
  categoria: Categoria | null
  onClose: () => void
  form: CategoriaForm
  error?: Error | null
}

export const CategoriaModal = ({ isOpen, categoria, onClose, form, error }: CategoriaModalProps) => {
  if (!isOpen) return null

  return (
    <div className="fixed inset-0 grid place-items-center bg-slate-950/50 p-4">
      <form className="w-full max-w-md rounded-xl bg-white p-6 shadow-xl" onSubmit={(event) => { event.preventDefault(); void form.handleSubmit() }}>
        <h2 className="text-xl font-bold">{categoria ? 'Editar categoría' : 'Nueva categoría'}</h2>
        {error && <p className="mt-3 rounded bg-red-50 p-3 text-sm text-red-700">{error.message}</p>}
        <form.Field name="nombre" validators={{ onChange: ({ value }) => value.trim() ? undefined : 'El nombre es obligatorio' }}>
          {(field) => <label className="mt-4 grid gap-1 text-sm font-medium">Nombre<input className="rounded border p-2" value={field.state.value} onChange={(event) => field.handleChange(event.target.value)} />{field.state.meta.errors.map((error) => <span className="text-sm text-red-600" key={error}>{String(error)}</span>)}</label>}
        </form.Field>
        <form.Field name="descripcion">
          {(field) => <label className="mt-4 grid gap-1 text-sm font-medium">Descripción<textarea className="rounded border p-2" value={field.state.value} onChange={(event) => field.handleChange(event.target.value)} /></label>}
        </form.Field>
        <div className="mt-5 flex justify-end gap-3"><button type="button" className="rounded px-3 py-2" onClick={onClose}>Cancelar</button><button className="rounded bg-emerald-700 px-3 py-2 font-semibold text-white">Guardar</button></div>
      </form>
    </div>
  )
}
