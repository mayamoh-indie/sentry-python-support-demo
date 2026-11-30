import * as Sentry from "@sentry/browser";
import { scrub } from "./privacy.js";
import "./style.css";

const api = import.meta.env.VITE_API_ORIGIN || "http://127.0.0.1:8000";
Sentry.init({
  dsn: import.meta.env.VITE_SENTRY_DSN || "",
  environment: import.meta.env.VITE_SENTRY_ENVIRONMENT || "candidate-demo",
  release: import.meta.env.VITE_SENTRY_RELEASE || "sentry-support-demo@2.0.0",
  integrations: [Sentry.browserTracingIntegration()],
  tracesSampleRate: 1.0, // Lab only. Agree a production budget before rollout.
  tracePropagationTargets: [new RegExp(`^${api.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}/`)],
  sendDefaultPii: false,
  beforeSend: scrub,
  beforeSendTransaction: scrub,
  beforeBreadcrumb: (crumb) => ["console", "ui.click", "ui.input"].includes(crumb.category) ? null : scrub(crumb),
});

const result = document.querySelector("#result");
const button = document.querySelector("#checkout");
button.addEventListener("click", async () => {
  button.disabled = true;
  result.textContent = "Reserving synthetic inventory...";
  try {
    await Sentry.startSpan({name: "checkout.submit", op: "ui.action"}, async (span) => {
      const response = await fetch(`${api}/api/checkout`, {
        method: "POST", headers: {"Content-Type": "application/json"},
        body: JSON.stringify({quantity: 1, scenario: document.querySelector("#scenario").value}),
      });
      span?.setAttribute("business.outcome", response.ok ? "confirmed" : "failed");
      if (!response.ok) { result.textContent = `Checkout failed (${response.status}). Inspect the inventory trace.`; return; }
      result.textContent = JSON.stringify(await response.json(), null, 2);
    });
  } catch {
    Sentry.captureException(new Error("Checkout API unavailable"));
    result.textContent = "Checkout API unavailable. Check the local services.";
  } finally { button.disabled = false; }
});
document.querySelector("#browser-error").addEventListener("click", () => {
  setTimeout(() => { throw new Error("Synthetic browser checkout failure"); }, 0);
  result.textContent = "Browser error triggered. Inspect the JavaScript issue in Sentry.";
});
