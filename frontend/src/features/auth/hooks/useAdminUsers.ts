import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { activateUser, deactivateUser, getUsers } from '../services/auth'

const usersQueryKey = ['admin-users'] as const

export const useAdminUsers = () => {
  const queryClient = useQueryClient()
  const usersQuery = useQuery({ queryKey: usersQueryKey, queryFn: getUsers })
  const invalidate = () => queryClient.invalidateQueries({ queryKey: usersQueryKey })
  const activateMutation = useMutation({ mutationFn: activateUser, onSuccess: () => { void invalidate() } })
  const deactivateMutation = useMutation({ mutationFn: deactivateUser, onSuccess: () => { void invalidate() } })

  return {
    users: usersQuery.data ?? [],
    isPending: usersQuery.isPending,
    isError: usersQuery.isError,
    error: usersQuery.error,
    activateUser: activateMutation.mutate,
    deactivateUser: deactivateMutation.mutate,
    mutationError: activateMutation.error ?? deactivateMutation.error,
  }
}
