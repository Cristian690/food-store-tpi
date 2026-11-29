import { useCallback, useState } from 'react'
import { getCurrentUser, loginRequest, logoutRequest, register } from '../services/auth'
import { useAuthStore } from '../store/authStore'
import type { RegisterPayload } from '../types/auth.types'

export const useAuth = () => {
  const user = useAuthStore((state) => state.user)
  const checking = useAuthStore((state) => state.checking)
  const setUser = useAuthStore((state) => state.setUser)
  const setChecking = useAuthStore((state) => state.setChecking)
  const clearSession = useAuthStore((state) => state.clearSession)
  const [error, setError] = useState<Error | null>(null)

  const login = useCallback(async (username: string, password: string) => {
    setError(null)
    setChecking(true)
    try {
      await loginRequest(username, password)
      setUser(await getCurrentUser())
    } catch (requestError) {
      clearSession()
      const authError = requestError instanceof Error ? requestError : new Error('No se pudo iniciar sesión.')
      setError(authError)
      throw authError
    } finally {
      setChecking(false)
    }
  }, [clearSession, setChecking, setUser])

  const logout = useCallback(async () => {
    setError(null)
    try {
      await logoutRequest()
    } catch (requestError) {
      const authError = requestError instanceof Error ? requestError : new Error('No se pudo cerrar la sesión.')
      setError(authError)
      throw authError
    } finally {
      clearSession()
    }
  }, [clearSession])

  const checkAuth = useCallback(async () => {
    setChecking(true)
    try {
      setUser(await getCurrentUser())
    } catch {
      clearSession()
    } finally {
      setChecking(false)
    }
  }, [clearSession, setChecking, setUser])

  const registerUser = useCallback(async (payload: RegisterPayload) => {
    setError(null)
    try {
      return await register(payload)
    } catch (requestError) {
      const authError = requestError instanceof Error ? requestError : new Error('No se pudo crear la cuenta.')
      setError(authError)
      throw authError
    }
  }, [])

  return { user, checking, error, login, logout, checkAuth, registerUser }
}
