import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import { setUnauthorizedHandler } from '@/shared/api/api'
import type { UsuarioAuth } from '../types/auth.types'

type AuthStore = {
  user: UsuarioAuth | null
  checking: boolean
  setUser: (user: UsuarioAuth | null) => void
  setChecking: (checking: boolean) => void
  clearSession: () => void
}

export const useAuthStore = create<AuthStore>()(
  persist(
    (set) => ({
      user: null,
      checking: true,
      setUser: (user) => set({ user }),
      setChecking: (checking) => set({ checking }),
      clearSession: () => set({ user: null, checking: false }),
    }),
    {
      name: 'food-store-auth',
      // La cookie HttpOnly conserva la sesión; el navegador nunca persiste el JWT.
      partialize: (state) => ({ user: state.user }),
    },
  ),
)

setUnauthorizedHandler(() => useAuthStore.getState().clearSession())
