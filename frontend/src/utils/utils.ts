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
