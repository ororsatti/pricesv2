import type { Nullable } from '../types/types'
import { isEmpty, isNil } from '../utils/utils'

export type ID = string

export type Product = {
    id: ID
    name: string
    description: Nullable<string>
    quantity: number
    unitOfMeasure: string
    manufactureName: Nullable<string>
    manufactureCountry: Nullable<string>
}

export type SearchProduct = {
    id: ID
    name: string
    manufacturer: string
}

export const convertProduct = (json: any): Nullable<Product> => {
    if (isEmpty(json?.id)) {
        return null
    }

    return {
        id: json.id,
        name: json.name,
        description: json?.description ?? null,
        quantity: json?.quantity ?? 0,
        unitOfMeasure: json?.unitOfMeasure ?? 'unit',
        manufactureName: json?.manufactureName ?? null,
        manufactureCountry: json?.manufactureCountry ?? null,
    }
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
