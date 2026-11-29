import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect } from 'react'
import { getRequestErrorMessage } from '@/shared/api/api'
import { useNotificationStore } from '@/store/notificationStore'
import { createProducto, deleteProducto, getProductos, updateProducto, updateProductoStock } from '../services/producto'

const productosQueryKey = ['productos', 'admin'] as const

export const useProducts = () => {
  const queryClient = useQueryClient()
  const showNotification = useNotificationStore((state) => state.showNotification)
  const productosQuery = useQuery({ queryKey: productosQueryKey, queryFn: getProductos })
  const invalidate = () => queryClient.invalidateQueries({ queryKey: ['productos'] })
  useEffect(() => {
    if (productosQuery.isError) showNotification(getRequestErrorMessage(productosQuery.error, 'No se pudieron cargar los productos.'))
  }, [productosQuery.error, productosQuery.isError, showNotification])

  const createMutation = useMutation({ mutationFn: createProducto, onSuccess: () => { void invalidate(); showNotification('Producto creado correctamente.') } })
  const updateMutation = useMutation({ mutationFn: updateProducto, onSuccess: () => { void invalidate(); showNotification('Producto actualizado correctamente.') } })
  const stockMutation = useMutation({ mutationFn: updateProductoStock, onSuccess: () => { void invalidate(); showNotification('Stock actualizado correctamente.') } })
  const deleteMutation = useMutation({ mutationFn: deleteProducto, onSuccess: () => { void invalidate(); showNotification('Producto dado de baja correctamente.') } })

  return {
    productos: productosQuery.data ?? [],
    isPending: productosQuery.isPending,
    isError: productosQuery.isError,
    error: productosQuery.error,
    createProducto: createMutation.mutateAsync,
    updateProducto: updateMutation.mutateAsync,
    updateProductoStock: stockMutation.mutateAsync,
    deleteProducto: deleteMutation.mutateAsync,
    mutationError: createMutation.error ?? updateMutation.error ?? stockMutation.error ?? deleteMutation.error,
    resetMutations: () => { createMutation.reset(); updateMutation.reset(); stockMutation.reset() },
  }
}
