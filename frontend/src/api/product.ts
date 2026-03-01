import type { Nullable } from '../types/types'
import { isEmpty, isNil } from '../utils/utils'

export type ID = string

export type SearchProduct = {
    id: ID
    name: string
    manufacturer: string
}

const convertSearchProduct = (json: any): Nullable<SearchProduct> => {
    if (isEmpty(json?.id)) {
        return null
    }

    return {
        id: json.id,
        name: json?.name ?? '',
        manufacturer: json?.manufacturer ?? 'לא ידוע',
    }
}

export const convertSearchProductsResponse = (
    json: any
): Nullable<SearchProduct[]> => {
    if (!Array.isArray(json)) {
        return null
    }

    const searchProducts = json.map(convertSearchProduct)
    if (searchProducts.some((v) => isNil(v))) {
        console.error('Failed to convert search product')
        return null
    }

    return searchProducts
}
