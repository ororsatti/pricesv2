import { CartesianGrid, Line, LineChart, Tooltip, XAxis, YAxis } from 'recharts'
import { useAsyncAction } from '../../../hooks/useAsyncAction'
import api from '../../../api/api'
import { useEffect } from 'react'
import { isNil, stringToColour } from '../../../utils/utils'
import { isLoading, LoadingState } from '../../../types/LoadingState'
import { format, subDays } from 'date-fns'
import { CHAIN_NAMES } from './chainNames'
import type { PriceGraphData } from '../../../api/graph'
import type { ChartData } from 'recharts/types/state/chartDataSlice'

const NOW = new Date(Date.now())

type PricePoint = { date: string } & { [key: string]: any }

type PriceGraphProps = {
    productId: string
}
export const PriceGraph = ({ productId }: PriceGraphProps) => {
    const { execute, data, loadingState } = useAsyncAction(
        api.products.getAvgPricePerChainGraph
    )

    useEffect(() => {
        if (loadingState === LoadingState.Initial) {
            execute(productId, subDays(NOW, 14), NOW)
        }
    }, [])

    if (isLoading(loadingState) || isNil(data)) {
        return 'loading...'
    }

    return (
        <div
            style={{
                width: 350,
                height: 350,
            }}
        >
            <span>עמק 400 גרם</span>
            <LineChart
                style={{ width: '100%', aspectRatio: 1.618, maxWidth: 600 }}
                responsive
                data={convertToChartData(data)}
            >
                <CartesianGrid />
                <XAxis dataKey="date" />
                <YAxis />
                {extractChainIds(data).map((chainId) => (
                    <Line
                        dataKey={chainId}
                        name={CHAIN_NAMES[chainId]}
                        stroke={stringToColour(chainId)}
                    />
                ))}
                <Tooltip />
            </LineChart>
        </div>
    )
}

const convertToChartData = (data: PriceGraphData): ChartData => {
    return Object.entries(data).map(([date, chainsData]) => {
        const point: PricePoint = { date }
        for (const chainData of chainsData) {
            point[chainData.chainId] = chainData.price
        }

        return point
    })
}

const extractChainIds = (data: PriceGraphData): string[] => {
    return Object.values(data)[0].map((point) => point.chainId)
}
