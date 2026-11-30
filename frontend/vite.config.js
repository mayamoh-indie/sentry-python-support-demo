import { defineConfig } from "vite";
import { sentryVitePlugin } from "@sentry/vite-plugin";

export default defineConfig({
  build: { sourcemap: "hidden" },
  plugins: process.env.SENTRY_AUTH_TOKEN ? [sentryVitePlugin({
    org: process.env.SENTRY_ORG,
    project: process.env.SENTRY_PROJECT_FRONTEND,
    authToken: process.env.SENTRY_AUTH_TOKEN,
    release: {name: process.env.VITE_SENTRY_RELEASE, create: false, finalize: false},
    sourcemaps: {filesToDeleteAfterUpload: ["./dist/**/*.map"]},
    telemetry: false,
  })] : [],
});
