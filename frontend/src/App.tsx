import { useEffect, useRef } from 'react'
import { useAuth } from '@/features/auth'
import { AppRouter } from '@/routes/AppRouter'
import { Navbar, Toast } from '@/shared/components'
import { useThemeStore } from '@/store/themeStore'

const App = () => {
  const { checkAuth } = useAuth()
  const darkMode = useThemeStore((state) => state.darkMode)
  const initialized = useRef(false)

  useEffect(() => {
    if (!initialized.current) {
      initialized.current = true
      void checkAuth()
    }
  }, [checkAuth])

  useEffect(() => {
    document.documentElement.classList.toggle('dark', darkMode)
  }, [darkMode])

  return (
    <>
      <Navbar />
      <AppRouter />
      <Toast />
    </>
  )
}

export default App
