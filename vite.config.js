import { defineConfig } from 'vite';
export default defineConfig({
  server: {
    proxy: {
      '/api': 'http://localhost:8787',
      '/uploads': 'http://localhost:8787',
      '/ws': { target: 'ws://localhost:8787', ws: true },
    },
  },
  build: {
    rollupOptions: { input: { main: 'index.html', admin: 'admin.html', privacy: 'privacy.html' } },
  },
  optimizeDeps: { exclude: ['@mediapipe/tasks-vision'] },
});
