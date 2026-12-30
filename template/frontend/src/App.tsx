import { ClerkProvider, SignIn, useAuth, useClerk } from '@clerk/react'
import { useCallback, useEffect, useState, type SyntheticEvent } from 'react'

import { apiRoot, call, screens, tenantId, type Item, type Screen, type TokenSource } from './api'
import { itemsPath, name, title } from './component'
import { config } from './config'

const noToken: TokenSource = () => Promise.resolve(null)

export default function App() {
  if (!config.clerkPublishableKey) return <Page token={noToken} />
  // signing in and out stays on this page, not at the root of the host
  return (
    <ClerkProvider publishableKey={config.clerkPublishableKey} afterSignOutUrl={window.location.pathname}>
      <SignedIn />
    </ClerkProvider>
  )
}

function SignedIn() {
  const { isLoaded, isSignedIn, getToken } = useAuth()
  const { signOut } = useClerk()
  const token = useCallback(() => getToken({ template: config.clerkJwtTemplate || undefined }), [getToken])
  if (!isLoaded) return <main>…</main>
  if (!isSignedIn) {
    return (
      <main>
        <SignIn routing="hash" fallbackRedirectUrl={window.location.pathname} />
      </main>
    )
  }
  return <Page token={token} onSignOut={() => void signOut()} />
}

function Page({ token, onSignOut }: { token: TokenSource; onSignOut?: () => void }) {
  const [others, setOthers] = useState<Screen[]>([])

  useEffect(() => {
    let active = true
    void screens().then((found) => {
      if (!active) return
      setOthers(found)
      // whoever signs in becomes a user of necsora-identity, when it is there
      const identity = found.find((s) => s.name === 'necsora-identity')
      if (identity && onSignOut) {
        const me = `${identity.path}v1/tenants/${encodeURIComponent(tenantId)}/me`
        call(token, me, { method: 'PUT' }).catch(() => {})
      }
    })
    return () => {
      active = false
    }
    // once per session
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token])

  return (
    <>
      <header>
        <h1>{title}</h1>
        <nav aria-label="Components">
          {others
            .filter((s) => s.name !== name)
            .map((s) => (
              <a key={s.name} href={s.path}>
                {s.title}
              </a>
            ))}
        </nav>
        {onSignOut && <button onClick={onSignOut}>Sign out</button>}
      </header>
      <main>
        <Items token={token} />
      </main>
    </>
  )
}

/** The example resource: replace it with the screens of your domain. */
function Items({ token }: { token: TokenSource }) {
  const [items, setItems] = useState<Item[]>([])
  const [draft, setDraft] = useState('')
  const [error, setError] = useState('')
  const url = `${apiRoot()}${itemsPath(tenantId)}`

  const load = useCallback(
    () =>
      call<{ items: Item[] }>(token, url)
        .then((page) => setItems(page.items))
        .catch((e: Error) => setError(e.message)),
    [token, url],
  )
  useEffect(() => {
    void load()
  }, [load])

  const change = (promise: Promise<unknown>) => {
    setError('')
    void promise.then(load).catch((e: Error) => setError(e.message))
  }
  const add = (event: SyntheticEvent) => {
    event.preventDefault()
    change(call(token, url, { method: 'POST', body: JSON.stringify({ name: draft }) }))
    setDraft('')
  }

  return (
    <section>
      <h2>Items</h2>
      {error && <p role="alert">{error}</p>}
      <form onSubmit={add}>
        <label>
          Name <input value={draft} onChange={(e) => setDraft(e.target.value)} required maxLength={200} />
        </label>
        <button type="submit">Add</button>
      </form>
      <ul>
        {items.map((item) => (
          <li key={item.id}>
            {item.name}{' '}
            <button onClick={() => change(call(token, `${url}/${item.id}`, { method: 'DELETE' }))}>Delete</button>
          </li>
        ))}
      </ul>
    </section>
  )
}
