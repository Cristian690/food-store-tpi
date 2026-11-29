import type { Ingrediente, IngredientePayload } from '../types/ingrediente'
import api from '@/shared/api/api'

export const getIngredientes = async (): Promise<Ingrediente[]> => (await api.get<Ingrediente[]>('/ingredientes/')).data

export const createIngrediente = async (data: IngredientePayload): Promise<Ingrediente> => (
  await api.post<Ingrediente>('/ingredientes/', data)
).data

export const updateIngrediente = async ({ id, data }: { id: number; data: IngredientePayload }): Promise<Ingrediente> => (
  await api.put<Ingrediente>(`/ingredientes/${id}`, data)
).data

export const deleteIngrediente = async (id: number): Promise<void> => {
  await api.delete(`/ingredientes/${id}`)
}
