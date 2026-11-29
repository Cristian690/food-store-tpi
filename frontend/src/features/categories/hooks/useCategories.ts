import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect } from 'react'
import { getRequestErrorMessage } from '@/shared/api/api'
import { useNotificationStore } from '@/store/notificationStore'
import { createCategoria, deleteCategoria, getCategorias, updateCategoria } from '../services/categoria'

const categoriasQueryKey = ['categorias'] as const

export const useCategories = () => {
  const queryClient = useQueryClient()
  const showNotification = useNotificationStore((state) => state.showNotification)
  const categoriasQuery = useQuery({ queryKey: categoriasQueryKey, queryFn: getCategorias })
  useEffect(() => {
    if (categoriasQuery.isError) showNotification(getRequestErrorMessage(categoriasQuery.error, 'No se pudieron cargar las categorías.'))
  }, [categoriasQuery.error, categoriasQuery.isError, showNotification])
  const invalidate = () => queryClient.invalidateQueries({ queryKey: categoriasQueryKey })
  const createMutation = useMutation({ mutationFn: createCategoria, onSuccess: () => { void invalidate(); showNotification('Categoría creada correctamente.') }, onError: (error) => showNotification(getRequestErrorMessage(error, 'No se pudo crear la categoría.')) })
  const updateMutation = useMutation({ mutationFn: updateCategoria, onSuccess: () => { void invalidate(); showNotification('Categoría actualizada correctamente.') }, onError: (error) => showNotification(getRequestErrorMessage(error, 'No se pudo actualizar la categoría.')) })
  const deleteMutation = useMutation({ mutationFn: deleteCategoria, onSuccess: () => { void invalidate(); showNotification('Categoría eliminada correctamente.') }, onError: (error) => showNotification(getRequestErrorMessage(error, 'No se pudo eliminar la categoría.')) })

  return {
    categorias: categoriasQuery.data ?? [],
    isPending: categoriasQuery.isPending,
    isError: categoriasQuery.isError,
    error: categoriasQuery.error,
    createCategoria: createMutation.mutateAsync,
    updateCategoria: updateMutation.mutateAsync,
    deleteCategoria: deleteMutation.mutate,
    mutationError: createMutation.error ?? updateMutation.error ?? deleteMutation.error,
    formError: createMutation.error ?? updateMutation.error,
    resetMutations: () => { createMutation.reset(); updateMutation.reset() },
  }
}
