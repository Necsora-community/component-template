/// <reference types="vitest/config" />
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  // relative addresses: the same build works at the root of a host and under a gateway path
  base: './',
  plugins: [react()],
  // `npm run dev` with the backend of `make dev`
  server: {
    proxy: { '/api': { target: 'http://localhost:8080', rewrite: (path) => path.replace(/^\/api/, '') } },
  },
  // No inline scripts or styles: the Content-Security-Policy of the backend forbids them
  build: { assetsInlineLimit: 0 },
  test: { environment: 'jsdom' },
})
