export interface CategoriaCatalogo {
  id: number
  nombre: string
  descripcion: string
  activo: boolean
}

export interface ProductoCatalogo {
  id: number
  categoria_id: number
  nombre: string
  descripcion: string
  precio_base: number
  imagen_url: string
  stock: number
  disponible: boolean
  activo: boolean
  categoria: CategoriaCatalogo
}

export interface ProductosPaginados {
  total: number
  items: ProductoCatalogo[]
}

export interface CatalogoFiltros {
  skip: number
  limit: number
  search?: string
  categoria_id?: number
}
