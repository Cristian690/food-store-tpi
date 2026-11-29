import type { Categoria, CategoriaPayload } from '../types/categoria'
import api from '@/shared/api/api'

export const getCategorias = async (): Promise<Categoria[]> => (await api.get<Categoria[]>('/categorias/')).data

export const createCategoria = async (data: CategoriaPayload): Promise<Categoria> => (
  await api.post<Categoria>('/categorias/', data)
).data

export const updateCategoria = async ({ id, data }: { id: number; data: CategoriaPayload }): Promise<Categoria> => (
  await api.put<Categoria>(`/categorias/${id}`, data)
).data

export const deleteCategoria = async (id: number): Promise<void> => {
  await api.delete(`/categorias/${id}`)
}
