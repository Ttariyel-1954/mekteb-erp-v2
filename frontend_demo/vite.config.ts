import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Dev server: http://127.0.0.1:5173/
// Build: ../app/static/demo-app/index.html (Flask static daxilində)
export default defineConfig(({ command }) => ({
  plugins: [react()],
  base: command === "build" ? "/static/demo-app/" : "/",
  server: { host: "127.0.0.1", port: 5173 },
  build: {
    outDir: "../app/static/demo-app",
    emptyOutDir: true,
    sourcemap: false,
  },
}));
