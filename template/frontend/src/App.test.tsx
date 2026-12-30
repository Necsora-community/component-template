import { cleanup, render, screen } from '@testing-library/react'
import { afterEach, expect, test, vi } from 'vitest'

import App from './App'
import { name } from './component'

afterEach(() => {
  cleanup()
  vi.unstubAllGlobals()
})

test('shows the items and links the other components', async () => {
  vi.stubGlobal('fetch', async (url: string) => {
    const body = url.endsWith('/components.json')
      ? {
          items: [
            { name, title: 'This one', path: '/' },
            { name: 'necsora-identity', title: 'Identity', path: '/necsora-identity/' },
          ],
        }
      : { items: [{ id: '1', name: 'First item' }] }
    return new Response(JSON.stringify(body), { status: 200 })
  })
  render(<App />)
  expect(await screen.findByText('First item')).toBeTruthy()
  expect((await screen.findByRole('link', { name: 'Identity' })).getAttribute('href')).toBe('/necsora-identity/')
  expect(screen.queryByRole('link', { name: 'This one' })).toBeNull()
})
