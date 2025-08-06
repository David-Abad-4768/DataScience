import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";
import * as path from "path";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  resolve: {
    alias: [
      { find: "@", replacement: path.resolve(__dirname, "src") },
      { find: "events", replacement: "events" },
      {
        find: "@emotion/react",
        replacement: path.resolve(__dirname, "node_modules/@emotion/react"),
      },
      {
        find: "@emotion/styled",
        replacement: path.resolve(__dirname, "node_modules/@emotion/styled"),
      },
    ],
  },
  optimizeDeps: {
    include: ["events", "@emotion/react", "@emotion/styled"],
  },
});
