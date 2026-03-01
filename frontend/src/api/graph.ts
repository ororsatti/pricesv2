import { format, isValid } from 'date-fns'
import type { Nullable } from '../types/types'
import { isEmpty } from '../utils/utils'

type ID = string

type GraphPoint = {
    price: number
    chainId: ID
}

export type PriceGraphData = {
    [date: string]: GraphPoint[]
}

const convertGraphPoint = (point: any): GraphPoint => {
    return {
        price: point.price,
        chainId: point.chainId,
    }
}

export const converGraphResponse = (data: any): Nullable<PriceGraphData> => {
    const response: PriceGraphData = {}

    for (const [key, dataPoints] of Object.entries(data)) {
        if (!Array.isArray(dataPoints)) {
            return null
        }

        const date = new Date(parseInt(key))
        if (!isValid(date)) {
            return null
        }

        const formattedDate = format(date, 'dd/MM/yyyy')
        for (const dataPoint of dataPoints) {
            if (isEmpty(response[formattedDate])) {
                response[formattedDate] = [convertGraphPoint(dataPoint)]
            } else {
                response[formattedDate].push(convertGraphPoint(dataPoint))
            }
        }
    }

    return response
}
