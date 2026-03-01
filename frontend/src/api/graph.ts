import { format, isValid } from 'date-fns'
import type { Nullable } from '../types/types'
import { isEmpty, isNil } from '../utils/utils'
import { convertProduct, type Product } from './product'

type ID = string

type GraphPoint = {
    price: number
    chainId: ID
}

export type PriceGraphData = {
    [date: string]: GraphPoint[]
}

export type PriceGraphResponse = {
    graph: PriceGraphData
    product: Product
}

const convertGraphPoint = (point: any): GraphPoint => {
    return {
        price: point.price,
        chainId: point.chainId,
    }
}

export const converGraphResponse = (
    data: any
): Nullable<PriceGraphResponse> => {
    const graphData: PriceGraphData = {}

    for (const [key, dataPoints] of Object.entries(data?.graph ?? {})) {
        if (!Array.isArray(dataPoints)) {
            return null
        }

        const date = new Date(parseInt(key))
        if (!isValid(date)) {
            return null
        }

        const formattedDate = format(date, 'dd/MM/yyyy')
        for (const dataPoint of dataPoints) {
            if (isEmpty(graphData[formattedDate])) {
                graphData[formattedDate] = [convertGraphPoint(dataPoint)]
            } else {
                graphData[formattedDate].push(convertGraphPoint(dataPoint))
            }
        }
    }
    const product = convertProduct(data?.product)
    if (isNil(product)) {
        return null
    }

    return {
        product,
        graph: graphData,
    }
}
