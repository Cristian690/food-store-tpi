import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '@/features/auth'
import { useThemeStore } from '@/store/themeStore'

export const Navbar = () => {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const darkMode = useThemeStore((state) => state.darkMode)
  const toggleTheme = useThemeStore((state) => state.toggleTheme)
  const isAdmin = user?.role === 'admin'

  const handleLogout = async () => {
    await logout()
    navigate('/login', { replace: true })
  }

  return (
    <header className="bg-slate-900 text-white shadow-sm">
      <nav className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 px-6 py-4">
        <Link className="text-xl font-bold tracking-tight no-underline" to="/">Food Store</Link>
        <div className="flex flex-wrap items-center gap-4"><Link className="text-sm text-slate-300 no-underline" to="/carrito">Carrito</Link><button className="rounded border border-slate-500 px-3 py-1.5 text-sm font-semibold" onClick={toggleTheme}>{darkMode ? 'Modo claro' : 'Modo oscuro'}</button>{user ? <><Link className="text-sm text-slate-300 no-underline" to="/mis-pedidos">Mis pedidos</Link>{isAdmin && <><Link className="text-sm text-slate-300 no-underline" to="/admin/resumen">Resumen</Link><Link className="text-sm text-slate-300 no-underline" to="/admin/categorias">Categorías</Link><Link className="text-sm text-slate-300 no-underline" to="/admin/productos">Productos</Link><Link className="text-sm text-slate-300 no-underline" to="/admin/pedidos">Pedidos</Link><Link className="text-sm text-slate-300 no-underline" to="/admin/usuarios">Usuarios</Link></>}<span className="text-sm text-slate-300">{user.full_name} ({user.role})</span><button className="rounded border border-slate-500 px-3 py-1.5 text-sm font-semibold" onClick={() => { void handleLogout() }}>Cerrar sesión</button></> : <Link className="text-sm font-semibold text-white no-underline" to="/login">Ingresar</Link>}</div>
      </nav>
    </header>
  )
}
