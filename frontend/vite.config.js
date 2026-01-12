import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react-swc'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    watch: {
      usePolling: true
    },
    allowedHosts: [
      "localhost",
      "127.0.0.1",
      "a34be66a848d.ngrok-free.app" // 👈 твой ngrok-домен
    ]
  }
  
})
