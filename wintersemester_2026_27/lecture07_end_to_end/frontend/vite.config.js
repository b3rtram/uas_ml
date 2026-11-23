// Vite dev server. Every request to /api/... goes on to the Python backend on port 8000.
// For the browser it is the same server, so there are no CORS problems.
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: { proxy: { "/api": "http://127.0.0.1:8000" } },
});
