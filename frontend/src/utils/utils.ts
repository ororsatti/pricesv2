import type { Nullable } from '../types/types'

export const isNil = (v: any): v is null | undefined =>
    v === null || v === undefined

export const isEmpty = (v: any) => {
    if (typeof v === 'string') {
        return v.length === 0
    }

    if (Array.isArray(v)) {
        return v.length === 0
    }

    if (typeof v === 'object') {
        return Object.keys(v).length === 0
    }

    return isNil(v)
}

export const debounce = <Args extends any[]>(
    func: (...args: Args) => void,
    timeout: number
) => {
    let timer: Nullable<number> = null
    return (...args: Args) => {
        if (!isNil(timer)) {
            clearTimeout(timer)
        }

        timer = setTimeout(() => {
            func.apply(this, args)
        }, timeout)
    }
}
