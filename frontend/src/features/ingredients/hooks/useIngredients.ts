import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useEffect } from 'react'
import { getRequestErrorMessage } from '@/shared/api/api'
import { useNotificationStore } from '@/store/notificationStore'
import { createIngrediente, deleteIngrediente, getIngredientes, updateIngrediente } from '../services/ingrediente'

const ingredientesQueryKey = ['ingredientes'] as const

export const useIngredients = () => {
  const queryClient = useQueryClient()
  const showNotification = useNotificationStore((state) => state.showNotification)
  const ingredientesQuery = useQuery({ queryKey: ingredientesQueryKey, queryFn: getIngredientes })
  useEffect(() => {
    if (ingredientesQuery.isError) showNotification(getRequestErrorMessage(ingredientesQuery.error, 'No se pudieron cargar los ingredientes.'))
  }, [ingredientesQuery.error, ingredientesQuery.isError, showNotification])
  const invalidate = () => queryClient.invalidateQueries({ queryKey: ingredientesQueryKey })
  const createMutation = useMutation({ mutationFn: createIngrediente, onSuccess: () => { void invalidate(); showNotification('Ingrediente creado correctamente.') }, onError: (error) => showNotification(getRequestErrorMessage(error, 'No se pudo crear el ingrediente.')) })
  const updateMutation = useMutation({ mutationFn: updateIngrediente, onSuccess: () => { void invalidate(); showNotification('Ingrediente actualizado correctamente.') }, onError: (error) => showNotification(getRequestErrorMessage(error, 'No se pudo actualizar el ingrediente.')) })
  const deleteMutation = useMutation({ mutationFn: deleteIngrediente, onSuccess: () => { void invalidate(); showNotification('Ingrediente eliminado correctamente.') }, onError: (error) => showNotification(getRequestErrorMessage(error, 'No se pudo eliminar el ingrediente.')) })

  return {
    ingredientes: ingredientesQuery.data ?? [],
    isPending: ingredientesQuery.isPending,
    isError: ingredientesQuery.isError,
    error: ingredientesQuery.error,
    createIngrediente: createMutation.mutateAsync,
    updateIngrediente: updateMutation.mutateAsync,
    deleteIngrediente: deleteMutation.mutate,
    mutationError: createMutation.error ?? updateMutation.error ?? deleteMutation.error,
    formError: createMutation.error ?? updateMutation.error,
    resetMutations: () => { createMutation.reset(); updateMutation.reset() },
  }
}
