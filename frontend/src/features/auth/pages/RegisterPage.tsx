import { useForm } from '@tanstack/react-form'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'

export const RegisterPage = () => {
  const navigate = useNavigate()
  const { registerUser, error } = useAuth()
  const form = useForm({
    defaultValues: { username: '', full_name: '', email: '', password: '' },
    onSubmit: async ({ value }) => {
      try {
        await registerUser(value)
        navigate('/login', { replace: true })
      } catch {}
    },
  })
  return (
    <main className="grid min-h-screen place-items-center bg-slate-50 p-6">
      <form className="w-full max-w-md rounded-xl bg-white p-6 shadow-sm ring-1 ring-slate-200" onSubmit={(event) => { event.preventDefault(); void form.handleSubmit() }}>
        <p className="text-sm font-semibold uppercase tracking-wider text-emerald-700">Food Store</p><h1 className="mt-1 text-3xl font-bold text-slate-900">Crear cuenta</h1>
        {error && <p className="mt-4 rounded bg-red-50 p-3 text-sm text-red-700">{error.message}</p>}
        <form.Field name="username" validators={{ onChange: ({ value }) => value.trim() ? undefined : 'El usuario es obligatorio.' }}>{(field) => <label className="mt-4 grid gap-1 text-sm font-medium">Usuario<input className="rounded border p-2" autoComplete="username" value={field.state.value} onChange={(event) => field.handleChange(event.target.value)} />{field.state.meta.errors.map((fieldError) => <span className="text-red-600" key={String(fieldError)}>{String(fieldError)}</span>)}</label>}</form.Field>
        <form.Field name="full_name" validators={{ onChange: ({ value }) => value.trim() ? undefined : 'El nombre completo es obligatorio.' }}>{(field) => <label className="mt-4 grid gap-1 text-sm font-medium">Nombre completo<input className="rounded border p-2" autoComplete="name" value={field.state.value} onChange={(event) => field.handleChange(event.target.value)} />{field.state.meta.errors.map((fieldError) => <span className="text-red-600" key={String(fieldError)}>{String(fieldError)}</span>)}</label>}</form.Field>
        <form.Field name="email" validators={{ onChange: ({ value }) => value.includes('@') ? undefined : 'Ingresá un email válido.' }}>{(field) => <label className="mt-4 grid gap-1 text-sm font-medium">Email<input className="rounded border p-2" type="email" value={field.state.value} onChange={(event) => field.handleChange(event.target.value)} />{field.state.meta.errors.map((fieldError) => <span className="text-red-600" key={String(fieldError)}>{String(fieldError)}</span>)}</label>}</form.Field>
        <form.Field name="password" validators={{ onChange: ({ value }) => value.length >= 8 ? undefined : 'La contraseña debe tener al menos 8 caracteres.' }}>{(field) => <label className="mt-4 grid gap-1 text-sm font-medium">Contraseña<input className="rounded border p-2" type="password" autoComplete="new-password" value={field.state.value} onChange={(event) => field.handleChange(event.target.value)} />{field.state.meta.errors.map((fieldError) => <span className="text-red-600" key={String(fieldError)}>{String(fieldError)}</span>)}</label>}</form.Field>
        <div className="mt-6 flex items-center justify-between gap-4"><button className="rounded bg-emerald-700 px-4 py-2 font-semibold text-white" type="submit">Registrarme</button><button className="text-sm font-medium text-emerald-700" type="button" onClick={() => navigate('/login')}>Ya tengo cuenta</button></div>
      </form>
    </main>
  )
}
