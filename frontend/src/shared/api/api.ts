import axios, { AxiosError } from 'axios'
import { useNotificationStore } from '@/store/notificationStore'

type ErrorResponse = { detail?: string }

export class ApiError extends Error {
  status: number

  constructor(message: string, status: number) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

export const getRequestErrorMessage = (error: unknown, fallback: string) => {
  if (error instanceof ApiError && error.status === 403) return 'Acceso denegado'
  return error instanceof Error ? error.message : fallback
}

let handleUnauthorized: (() => void) | undefined

export const setUnauthorizedHandler = (handler: () => void) => {
  handleUnauthorized = handler
}

const apiBaseUrl = (import.meta.env.VITE_API_URL ?? 'http://localhost:8000/api/v1').replace(/\/+$/, '')

const api = axios.create({
  // Todos los servicios usan rutas relativas a la única versión pública de la API.
  baseURL: apiBaseUrl,
  withCredentials: true,
})

// La cookie HttpOnly viaja automáticamente: JavaScript nunca lee ni adjunta el JWT.
api.interceptors.request.use((config) => config)

api.interceptors.response.use(
  (response) => response,
  (error: unknown) => {
    if (error instanceof AxiosError) {
      const status = error.response?.status ?? 0
      const url = error.config?.url ?? ''
      const detail = (error.response?.data as ErrorResponse | undefined)?.detail
      const isAuthCheck = url.includes('/auth/token') || url.includes('/auth/me')
      const disabledAccount = status === 400 && detail === 'Cuenta de usuario desactivada'

      if ((status === 401 && !isAuthCheck) || disabledAccount) {
        handleUnauthorized?.()
      }

      if (status === 403) {
        useNotificationStore.getState().showNotification('Acceso denegado')
      }

      return Promise.reject(new ApiError(detail ?? 'No se pudo completar la solicitud.', status))
    }

    return Promise.reject(error instanceof Error ? error : new ApiError('Error de red.', 0))
  },
)

export default api
