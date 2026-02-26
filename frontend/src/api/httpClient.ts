import type { Nullable } from '../types/types'

export const HttpMethod = {
    GET: 'GET',
    POST: 'POST',
    PATCH: 'PATCH',
    DELETE: 'DELETE',
} as const

type HttpMethod = (typeof HttpMethod)[keyof typeof HttpMethod]

const serverUrl = import.meta.env.VITE_API_URL

export async function sendRequest(
    url: string,
    method: HttpMethod = HttpMethod.GET
): Promise<Nullable<any>> {
    const reqUrl = new URL(url, serverUrl)
    const res = await fetch(reqUrl, { method })

    return res.json()
}
