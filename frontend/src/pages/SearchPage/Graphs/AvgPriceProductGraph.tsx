import { CartesianGrid, Line, LineChart, Tooltip, XAxis, YAxis } from 'recharts'
import { useAsyncAction } from '../../../hooks/useAsyncAction'
import api from '../../../api/api'
import { useEffect } from 'react'
import { isNil, stringToColour } from '../../../utils/utils'
import { isLoading, LoadingState } from '../../../types/LoadingState'
import { format, subDays } from 'date-fns'
import { CHAIN_NAMES } from './chainNames'

const NOW = new Date(Date.now())

type AvgPriceGraphProps = {
    productId: string
}
export const AvgPriceGraph = ({ productId }: AvgPriceGraphProps) => {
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

    const graphData = Object.entries(data).map(([timestamp, value]) => {
        return {
            date: format(parseInt(timestamp), 'dd/MM/yyyy'),
            ...value.reduce(
                (acc, point) => {
                    acc[point.chainId] = point.price
                    return acc
                },
                {} as Record<string, number>
            ),
        }
    })

    const chainIds = Object.values(data)[0].map((point) => point.chainId)

    return (
        <div
            style={{
                width: 450,
                height: 450,
            }}
        >
            <span>עמק 400 גרם</span>
            <LineChart
                style={{ width: '100%', aspectRatio: 1.618, maxWidth: 600 }}
                responsive
                data={graphData}
            >
                <CartesianGrid />
                <XAxis dataKey="date" />
                <YAxis />
                {chainIds.map((chainId) => (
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
