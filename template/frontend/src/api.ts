import { config } from './config'

export type TokenSource = () => Promise<string | null>
export type Item = { id: string; name: string }
export type Screen = { name: string; title: string; path: string }

export const tenantId = config.tenantId || 'demo'

/** The address of this component's API: relative to the page, which may be under a path. */
export const apiRoot = () => new URL(config.apiUrl || './', document.baseURI).href.replace(/\/$/, '')

export async function call<T>(token: TokenSource, url: string, init: RequestInit = {}): Promise<T> {
  const jwt = await token()
  const headers = new Headers(init.headers)
  if (jwt) headers.set('Authorization', `Bearer ${jwt}`)
  if (init.body) headers.set('Content-Type', 'application/json')
  const response = await fetch(url, { ...init, headers })
  if (!response.ok) throw new Error(`HTTP ${response.status}`)
  return (response.status === 204 ? undefined : await response.json()) as T
}

/** The components deployed with this one, as the gateway lists them; none when it runs alone. */
export async function screens(): Promise<Screen[]> {
  try {
    const response = await fetch('/components.json')
    return response.ok ? ((await response.json()) as { items: Screen[] }).items : []
  } catch {
    return []
  }
}
