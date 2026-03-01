import type { PriceGraphResponse } from './graph'
import type { SearchProduct } from './product'

export type Api = {
    products: {
        getSearchProducts(query: string, page: number): Promise<SearchProduct[]>
        getAvgPricePerChainGraph(
            productId: string,
            startDate: Date,
            endDate: Date
        ): Promise<PriceGraphResponse>
    }
}
