import api from '@/shared/api/api'
import type { CatalogoFiltros, CategoriaCatalogo, ProductosPaginados } from '../types/catalogo'

export const getCategoriasCatalogo = async (): Promise<CategoriaCatalogo[]> => (
  await api.get<CategoriaCatalogo[]>('/categorias/')
).data

export const getProductosCatalogo = async (filtros: CatalogoFiltros): Promise<ProductosPaginados> => (
  await api.get<ProductosPaginados>('/productos/', {
    params: {
      skip: filtros.skip,
      limit: filtros.limit,
      disponible: true,
      search: filtros.search?.trim() || undefined,
      categoria_id: filtros.categoria_id,
    },
  })
).data
