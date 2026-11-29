export interface Ingrediente {
  id: number
  nombre: string
}

export type IngredientePayload = Omit<Ingrediente, 'id'>
