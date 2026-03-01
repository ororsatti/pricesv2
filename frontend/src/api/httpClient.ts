import type { Nullable } from '../types/types'

export const HttpMethod = {
    GET: 'GET',
    POST: 'POST',
    PATCH: 'PATCH',
    DELETE: 'DELETE',
} as const

type HttpMethod = (typeof HttpMethod)[keyof typeof HttpMethod]

export async function sendRequest(
    url: string,
    method: HttpMethod = HttpMethod.GET
): Promise<Nullable<any>> {
    const reqUrl = new URL(url, import.meta.env.VITE_API_URL)
    const res = await fetch(reqUrl, { method })

    return res.json()
}
