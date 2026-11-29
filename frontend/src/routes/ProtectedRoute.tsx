import { Navigate, Outlet } from 'react-router-dom'
import { useAuthStore } from '@/features/auth'

type ProtectedRouteProps = {
  allowedRoles?: string[]
}

export const ProtectedRoute = ({ allowedRoles }: ProtectedRouteProps) => {
  const user = useAuthStore((state) => state.user)
  const checking = useAuthStore((state) => state.checking)

  if (checking) {
    return <main className="grid min-h-screen place-items-center text-slate-600">Verificando sesión...</main>
  }

  if (!user) return <Navigate to="/login" replace />
  if (allowedRoles && !allowedRoles.includes(user.role)) {
    return <Navigate to="/unauthorized" replace />
  }

  return <Outlet />
}
