import type { Api } from './api.type'
import { sendRequest } from './httpClient'
import { convertSearchProductsResponse } from './product'

export default {
    products: {
        async getSearchProducts(query: string, page: number) {
            try {
                const response = await sendRequest(
                    `search?query=${query}&page=${page}`
                )

                return convertSearchProductsResponse(response)
            } catch (e) {
                console.error(e)
                return null
            }
        },
    },
} as Api
