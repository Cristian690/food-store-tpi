import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import type { CartItem } from '../types/carrito'

type CartStore = {
  items: CartItem[]
  addItem: (item: CartItem) => void
  removeItem: (productoId: number) => void
  changeQuantity: (productoId: number, cantidad: number) => void
  clearCart: () => void
}

export const useCartStore = create<CartStore>()(
  persist(
    (set) => ({
      items: [],
      addItem: (item) => set((state) => {
        const existing = state.items.find((current) => current.producto_id === item.producto_id)
        if (existing) return { items: state.items.map((current) => current.producto_id === item.producto_id ? { ...current, cantidad: current.cantidad + item.cantidad } : current) }
        return { items: [...state.items, item] }
      }),
      removeItem: (productoId) => set((state) => ({ items: state.items.filter((item) => item.producto_id !== productoId) })),
      changeQuantity: (productoId, cantidad) => set((state) => ({ items: state.items.map((item) => item.producto_id === productoId ? { ...item, cantidad: Math.max(1, cantidad) } : item) })),
      clearCart: () => set({ items: [] }),
    }),
    { name: 'food-store-cart', partialize: (state) => ({ items: state.items }) },
  ),
)
