import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";
import { VitePWA } from "vite-plugin-pwa";

// On GitHub Pages the app is served under /kibbly/; locally it stays at the root.
const base = process.env.GITHUB_ACTIONS ? "/kibbly/" : "/";

export default defineConfig({
  base,
  plugins: [
    react(),
    VitePWA({
      // A new deploy replaces the old app at once: the new service worker takes over and the page
      // reloads (registration in src/main.jsx), instead of waiting for a second visit.
      registerType: "autoUpdate",
      injectRegister: false,
      workbox: { skipWaiting: true, clientsClaim: true, cleanupOutdatedCaches: true },
      includeAssets: ["icon.svg"],
      manifest: {
        name: "Kibbly",
        short_name: "Kibbly",
        description: "Knows every dog. Feeds every dog.",
        theme_color: "#FFE7F0",
        background_color: "#FFE7F0",
        display: "standalone",
        start_url: "./",
        scope: "./",
        icons: [{ src: "icon.svg", sizes: "any", type: "image/svg+xml", purpose: "any" }],
      },
    }),
  ],
  test: {
    environment: "node",
    include: ["src/**/*.test.js"],
  },
});
