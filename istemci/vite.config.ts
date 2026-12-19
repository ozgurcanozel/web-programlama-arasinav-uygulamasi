import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    // /api/urunler → http://127.0.0.1:8000/urunler. Tarayıcı tek köken görür, CORS gerekmez.
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        rewrite: (yol) => yol.replace(/^\/api/, ''),
      },
    },
  },
})
