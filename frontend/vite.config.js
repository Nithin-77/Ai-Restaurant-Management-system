import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  // Use esbuild instead of Rolldown for JSX parsing compatibility
  // This is experimental in Vite 8
  future: {
    rolldown: false,
  },
})