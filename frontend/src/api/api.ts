import type { Api } from './api.type'
import { converGraphResponse } from './graph'
import { sendRequest } from './httpClient'
import { convertSearchProductsResponse } from './product'

export default {
    products: {
        async getSearchProducts(query: string, page: number) {
            try {
                const response = await sendRequest(
                    `products/search/?query=${query}&page=${page}`
                )

                return convertSearchProductsResponse(response)
            } catch (e) {
                console.error(e)
                return null
            }
        },

        async getAvgPricePerChainGraph(
            productId: string,
            startDate: Date,
            endDate: Date
        ) {
            const response = await sendRequest(
                `products/graphs/price/${productId}/?startDate=${startDate.getTime()}&endDate=${endDate.getTime()}`
            )

            console.log(response)

            return converGraphResponse(response)
        },
    },
} as Api
