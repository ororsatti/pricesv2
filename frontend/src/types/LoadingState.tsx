export const LoadingState = {
    Initial: 'initial',
    Loading: 'loading',
    Error: 'error',
    Done: 'done',
} as const

export type LoadingState = (typeof LoadingState)[keyof typeof LoadingState]

export const isLoading = (loadingState: LoadingState): boolean =>
    loadingState === LoadingState.Loading ||
    loadingState === LoadingState.Initial
