import { useCallback, useState } from 'react'
import { LoadingState } from '../types/LoadingState'
import type { Nullable } from '../types/types'

type AsyncAction<T = any> = {
    run(...args: any[]): Promise<T>
    data: T
    loadingState: LoadingState
    error: unknown
}

export const useAsyncAction = <T = any,>(
    action: (...args: any[]) => Promise<T>
): AsyncAction<T> => {
    const [loadingState, setLoadingState] = useState<LoadingState>(
        LoadingState.Initial
    )
    const [error, setError] = useState<Nullable<unknown>>(null)
    const [data, setData] = useState<Nullable<T>>(null)

    const run = useCallback(
        async (...args: any[]) => {
            setLoadingState(LoadingState.Initial)
            setError(null)

            try {
                setLoadingState(LoadingState.Loading)

                const response = await action(...args)
                setData(response)

                setLoadingState(LoadingState.Done)
            } catch (e: unknown) {
                setError(e)
                setLoadingState(LoadingState.Error)
            }
        },
        [action]
    )

    return { run, data, error, loadingState }
}
