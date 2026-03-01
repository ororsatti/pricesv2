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

export const stringToColour = (str: string) => {
    let hash = 0
    str.split('').forEach((char) => {
        hash = char.charCodeAt(0) + ((hash << 5) - hash)
    })
    let colour = '#'
    for (let i = 0; i < 3; i++) {
        const value = (hash >> (i * 8)) & 0xff
        colour += value.toString(16).padStart(2, '0')
    }
    return colour
}
