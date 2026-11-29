import { useQuery } from '@tanstack/react-query'
import { getCategoriasCatalogo, getProductosCatalogo } from '../services/catalogo'
import type { CatalogoFiltros } from '../types/catalogo'

export const useCatalogo = (filtros: CatalogoFiltros) => {
  const productosQuery = useQuery({
    queryKey: ['productos', filtros],
    queryFn: () => getProductosCatalogo(filtros),
  })
  const categoriasQuery = useQuery({
    queryKey: ['categorias'],
    queryFn: getCategoriasCatalogo,
  })

  return {
    productos: productosQuery.data?.items ?? [],
    total: productosQuery.data?.total ?? 0,
    categorias: categoriasQuery.data ?? [],
    isLoading: productosQuery.isPending || categoriasQuery.isPending,
    isError: productosQuery.isError || categoriasQuery.isError,
    error: productosQuery.error ?? categoriasQuery.error,
  }
}
