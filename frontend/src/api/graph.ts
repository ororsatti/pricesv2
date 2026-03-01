import type { Nullable } from '../types/types'
import { isEmpty } from '../utils/utils'

type ID = string

type GraphPoint = {
    price: number
    chainId: ID
}

export type PriceGraph = {
    [timestamp: number]: GraphPoint[]
}

const convertGraphPoint = (point: any): GraphPoint => {
    return {
        price: point.price,
        chainId: point.chainId,
    }
}

export const converGraphResponse = (data: any): Nullable<PriceGraph> => {
    const response: PriceGraph = {}

    for (const [key, dataPoints] of Object.entries(data)) {
        if (!Array.isArray(dataPoints)) {
            return null
        }

        const timestamp = parseInt(key)
        for (const dataPoint of dataPoints) {
            if (isEmpty(response[timestamp])) {
                response[timestamp] = [convertGraphPoint(dataPoint)]
            } else {
                response[timestamp].push(convertGraphPoint(dataPoint))
            }
        }
    }

    return response
}
