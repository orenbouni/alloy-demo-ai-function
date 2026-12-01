import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

const apiAuthToken = process.env.API_AUTH_TOKEN?.trim()

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
        ...(apiAuthToken
          ? { headers: { Authorization: `Bearer ${apiAuthToken}` } }
          : {}),
      },
    },
  },
})
