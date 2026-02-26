import type { SearchProduct } from './product'

export type Api = {
    products: {
        getSearchProducts(query: string, page: number): Promise<SearchProduct[]>
    }
}
