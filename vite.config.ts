import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
export default defineConfig({ plugins: [react()], publicDir: 'content', build: { outDir: 'dist', assetsInlineLimit: 0, chunkSizeWarningLimit: 900 } })
