import { create } from 'zustand'

type NotificationStore = {
  message: string | null
  visible: boolean
  showNotification: (message: string) => void
  hideNotification: () => void
}

export const useNotificationStore = create<NotificationStore>((set) => ({
  message: null,
  visible: false,
  showNotification: (message) => set({ message, visible: true }),
  hideNotification: () => set({ message: null, visible: false }),
}))
