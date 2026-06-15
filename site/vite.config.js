import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  base: '/problematics/',  // matches GitHub repo name — change if different
  build: {
    outDir: 'dist',
  }
})
