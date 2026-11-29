import { Navigate, Route, Routes } from 'react-router-dom'
import { AdminUsersPage, LoginPage, RegisterPage } from '@/features/auth'
import { CarritoPage } from '@/features/carrito'
import { CategoriasPage } from '@/features/categories'
import { CatalogoPage } from '@/features/catalogo'
import { CheckoutPage } from '@/features/checkout'
import { AdminPedidosPage, AdminResumenPage, MisPedidosPage } from '@/features/pedidos'
import { ProductsPage } from '@/features/products'
import { UnauthorizedPage } from '@/shared/components'
import { ProtectedRoute } from './ProtectedRoute'

export const AppRouter = () => (
  <Routes>
    <Route path="/" element={<CatalogoPage />} />
    <Route path="/carrito" element={<CarritoPage />} />
    <Route path="/login" element={<LoginPage />} />
    <Route path="/register" element={<RegisterPage />} />
    <Route path="/unauthorized" element={<UnauthorizedPage />} />

    <Route element={<ProtectedRoute />}>
      <Route path="/checkout" element={<CheckoutPage />} />
      <Route path="/mis-pedidos" element={<MisPedidosPage />} />
      <Route element={<ProtectedRoute allowedRoles={['admin']} />}>
        <Route path="/admin/resumen" element={<AdminResumenPage />} />
        <Route path="/admin/categorias" element={<CategoriasPage />} />
        <Route path="/admin/productos" element={<ProductsPage />} />
        <Route path="/admin/pedidos" element={<AdminPedidosPage />} />
        <Route path="/admin/usuarios" element={<AdminUsersPage />} />
        <Route path="/admin/users" element={<Navigate to="/admin/usuarios" replace />} />
        <Route path="/categories" element={<Navigate to="/admin/categorias" replace />} />
        <Route path="/categorias" element={<Navigate to="/admin/categorias" replace />} />
        <Route path="/products" element={<Navigate to="/admin/productos" replace />} />
        <Route path="/productos" element={<Navigate to="/admin/productos" replace />} />
      </Route>
    </Route>
  </Routes>
)
