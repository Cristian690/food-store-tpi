import api from '@/shared/api/api'
import type { RegisterPayload, UsuarioAdmin, UsuarioAuth } from '../types/auth.types'

const authBasePath = '/auth'

export const register = async (payload: RegisterPayload): Promise<UsuarioAuth> => (
  await api.post<UsuarioAuth>(`${authBasePath}/register`, payload)
).data

export const loginRequest = async (username: string, password: string): Promise<void> => {
  await api.post(
    `${authBasePath}/token`,
    new URLSearchParams({ username, password }),
    { headers: { 'Content-Type': 'application/x-www-form-urlencoded' } },
  )
}

export const getCurrentUser = async (): Promise<UsuarioAuth> => (
  await api.get<UsuarioAuth>(`${authBasePath}/me`)
).data

export const logoutRequest = async (): Promise<void> => {
  await api.post(`${authBasePath}/logout`)
}

export const getUsers = async (): Promise<UsuarioAdmin[]> => (
  await api.get<UsuarioAdmin[]>('/admin/usuarios')
).data

export const activateUser = async (id: number): Promise<UsuarioAdmin> => (
  await api.post<UsuarioAdmin>(`/admin/usuarios/${id}/activar`)
).data

export const deactivateUser = async (id: number): Promise<UsuarioAdmin> => (
  await api.post<UsuarioAdmin>(`/admin/usuarios/${id}/desactivar`)
).data
