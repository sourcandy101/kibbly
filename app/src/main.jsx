import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "@fontsource-variable/fraunces/full.css";
import "@fontsource-variable/fraunces/full-italic.css";
// Body text uses the device's own font (SF on Apple, Segoe on Windows); Fraunces is for headings only.
import { registerSW } from "virtual:pwa-register";
import App from "./app.jsx";
import "./styles.css";

const UPDATE_CHECK_MS = 30 * 60 * 1000;

// Install the offline copy, and swap in a new deploy as soon as it exists (the page reloads by itself).
// Also look for a new deploy every 30 minutes while the app stays open.
registerSW({
  immediate: true,
  onRegisteredSW(_url, registration) {
    if (registration) setInterval(() => registration.update(), UPDATE_CHECK_MS);
  },
});

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
