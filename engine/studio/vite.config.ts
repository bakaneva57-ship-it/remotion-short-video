// Сборка интерфейса Студии; в разработке /api и /base идут на API (tools/factory studio, порт 8765).
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: { "/api": "http://127.0.0.1:8765", "/base": "http://127.0.0.1:8765", "/files": "http://127.0.0.1:8765" },
  },
});
