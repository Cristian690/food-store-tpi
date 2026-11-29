import { useEffect } from 'react'
import { useNotificationStore } from '@/store/notificationStore'

export const Toast = () => {
  const message = useNotificationStore((state) => state.message)
  const visible = useNotificationStore((state) => state.visible)
  const hideNotification = useNotificationStore((state) => state.hideNotification)

  useEffect(() => {
    if (!visible) return undefined
    const timeoutId = window.setTimeout(hideNotification, 3000)
    return () => window.clearTimeout(timeoutId)
  }, [hideNotification, visible])

  if (!visible || !message) return null

  return (
    <div className="fixed right-4 top-4 z-50 max-w-sm rounded-lg bg-slate-900 px-4 py-3 text-sm font-medium text-white shadow-xl dark:bg-emerald-700" role="status">
      {message}
    </div>
  )
}
