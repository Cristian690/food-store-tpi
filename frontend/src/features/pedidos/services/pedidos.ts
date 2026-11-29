import api from '@/shared/api/api'
import type { EstadoPedido, Pedido, PedidoCreatePayload, PedidosPaginados, ResumenPedidos } from '../types/pedido'

export const getPedidos = async (skip: number, limit: number, estado?: EstadoPedido): Promise<PedidosPaginados> => (
  await api.get<PedidosPaginados>('/pedidos/', { params: { skip, limit, estado } })
).data

export const getPedido = async (id: number): Promise<Pedido> => (await api.get<Pedido>('/pedidos/' + id)).data
export const createPedido = async (data: PedidoCreatePayload): Promise<Pedido> => (await api.post<Pedido>('/pedidos/', data)).data
export const cancelPedido = async (id: number): Promise<Pedido> => (await api.patch<Pedido>('/pedidos/' + id + '/cancelar')).data
export const changePedidoEstado = async ({ id, estado }: { id: number; estado: EstadoPedido }): Promise<Pedido> => (
  await api.patch<Pedido>('/pedidos/' + id + '/estado', { estado })
).data
export const getResumenPedidos = async (): Promise<ResumenPedidos> => (await api.get<ResumenPedidos>('/pedidos/resumen')).data
