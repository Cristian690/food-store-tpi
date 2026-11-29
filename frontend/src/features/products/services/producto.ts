import api from '@/shared/api/api'
import type { Producto, ProductoPayload, ProductosPaginados, ProductoStockPayload } from '../types/producto'

export const getProductos = async (): Promise<Producto[]> => (
  await api.get<ProductosPaginados>('/productos/', { params: { skip: 0, limit: 100 } })
).data.items

export const createProducto = async (data: ProductoPayload): Promise<Producto> => (
  await api.post<Producto>('/productos/', data)
).data

export const updateProducto = async ({ id, data }: { id: number; data: ProductoPayload }): Promise<Producto> => (
  await api.put<Producto>('/productos/' + id, data)
).data

export const updateProductoStock = async ({ id, data }: { id: number; data: ProductoStockPayload }): Promise<Producto> => (
  await api.patch<Producto>('/productos/' + id + '/stock', data)
).data

export const deleteProducto = async (id: number): Promise<void> => {
  await api.delete('/productos/' + id)
}
