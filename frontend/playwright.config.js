import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "e2e",
  use: {baseURL:"http://127.0.0.1:5173"},
  webServer: [
    {command:"../.venv/bin/python ../scripts/capture_server.py app.inventory:app 8001",url:"http://127.0.0.1:8001/health",reuseExistingServer:false,env:{CAPTURE_FILE:"../artifacts/e2e-inventory.jsonl",SENTRY_DSN:"",SENTRY_TRACES_SAMPLE_RATE:"1",OBSERVABILITY_MODE:"sentry"}},
    {command:"../.venv/bin/python ../scripts/capture_server.py app.main:app 8000",url:"http://127.0.0.1:8000/health",reuseExistingServer:false,env:{CAPTURE_FILE:"../artifacts/e2e-api.jsonl",SENTRY_DSN:"",SENTRY_TRACES_SAMPLE_RATE:"1",OBSERVABILITY_MODE:"sentry",INVENTORY_URL:"http://127.0.0.1:8001"}},
    {command:"npm run dev",url:"http://127.0.0.1:5173",reuseExistingServer:false,env:{VITE_API_ORIGIN:"http://127.0.0.1:8000",VITE_SENTRY_RELEASE:"toolkit@e2e",VITE_SENTRY_ENVIRONMENT:"integration",VITE_SENTRY_DSN:"https://public@browser-sentry.invalid/1"}},
  ],
});
