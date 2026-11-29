export interface Categoria {
  id: number
  nombre: string
  descripcion: string
  activo: boolean
}

export type CategoriaPayload = Pick<Categoria, 'nombre' | 'descripcion'>
