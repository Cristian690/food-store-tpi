import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { cancelPedido, changePedidoEstado, createPedido, getPedido, getPedidos, getResumenPedidos } from '../services/pedidos'
import type { EstadoPedido, PedidoCreatePayload } from '../types/pedido'

export const usePedidos = (page: number, limit: number, estado?: EstadoPedido) => {
  const queryClient = useQueryClient()
  const pedidosQuery = useQuery({ queryKey: ['pedidos', page, limit, estado], queryFn: () => getPedidos(page * limit, limit, estado) })
  const createMutation = useMutation({
    mutationFn: (data: PedidoCreatePayload) => createPedido(data),
    onSuccess: () => { void queryClient.invalidateQueries({ queryKey: ['pedidos'] }) },
  })
  const cancelMutation = useMutation({
    mutationFn: cancelPedido,
    onSuccess: (_, id) => {
      void queryClient.invalidateQueries({ queryKey: ['pedidos'] })
      void queryClient.invalidateQueries({ queryKey: ['pedido', id] })
    },
  })
  const stateMutation = useMutation({
    mutationFn: changePedidoEstado,
    onSuccess: (_, values) => {
      void queryClient.invalidateQueries({ queryKey: ['pedidos'] })
      void queryClient.invalidateQueries({ queryKey: ['pedido', values.id] })
    },
  })
  return {
    ...pedidosQuery,
    pedidos: pedidosQuery.data?.items ?? [],
    total: pedidosQuery.data?.total ?? 0,
    createPedido: createMutation.mutateAsync,
    createError: createMutation.error,
    cancelPedido: cancelMutation.mutateAsync,
    cancelError: cancelMutation.error ?? stateMutation.error,
    changeEstado: stateMutation.mutateAsync,
  }
}

export const usePedido = (id: number | null) => useQuery({
  queryKey: ['pedido', id],
  queryFn: () => getPedido(id!),
  enabled: id !== null,
})

export const useResumenPedidos = () => useQuery({ queryKey: ['pedidos', 'resumen'], queryFn: getResumenPedidos })
