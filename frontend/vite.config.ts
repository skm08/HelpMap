import { defineConfig, loadEnv } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, '.', '');
  const apiTarget = env.VITE_API_TARGET || 'http://localhost:8000';

  return {
    plugins: [react()],
    server: {
      host: '0.0.0.0',
      proxy: { '/api': apiTarget, '/admin': apiTarget },
    },
    build: {
      rollupOptions: {
        output: {
          manualChunks(id) {
            if (id.includes('/node_modules/leaflet') || id.includes('/node_modules/react-leaflet')) return 'map-vendor';
            if (id.includes('/node_modules/lucide-react')) return 'icons';
            if (id.includes('/node_modules/@tanstack')) return 'query-vendor';
          },
        },
      },
    },
  };
});
