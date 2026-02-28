import { useCallback, useState } from 'react'
import { LoadingState } from '../types/LoadingState'
import type { Nullable } from '../types/types'

type AsyncAction<T, A extends any[]> = {
    execute(...args: A): Promise<void>
    data: Nullable<T>
    loadingState: LoadingState
    error: Nullable<Error>
}

export const useAsyncAction = <T, A extends any[]>(
    action: (...args: A) => Promise<T>
): AsyncAction<T, A> => {
    const [loadingState, setLoadingState] = useState<LoadingState>(
        LoadingState.Initial
    )
    const [error, setError] = useState<Nullable<Error>>(null)
    const [data, setData] = useState<Nullable<T>>(null)

    const execute = useCallback(
        async (...args: A) => {
            setError(null)

            try {
                setLoadingState(LoadingState.Loading)
                const response = await action(...args)
                setData(response)
                setLoadingState(LoadingState.Done)
            } catch (e: unknown) {
                setError(e as Error)
                setLoadingState(LoadingState.Error)
            }
        },
        [action]
    )

    return { execute, data, error, loadingState }
}
