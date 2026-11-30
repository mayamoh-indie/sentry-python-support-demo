const sensitive = new Set(["user", "email", "phone", "address", "authorization", "cookie", "cookies", "headers", "query_string", "extra", "vars", "password", "token", "secret"]);
export function scrub(value) {
  if (Array.isArray(value)) return value.map(scrub);
  if (value && typeof value === "object") return Object.fromEntries(Object.entries(value).filter(([k]) => !sensitive.has(k.toLowerCase())).map(([k, v]) => [k, scrub(k === "request" && v && typeof v === "object" ? Object.fromEntries(Object.entries(v).filter(([field]) => field !== "data")) : v)]));
  if (typeof value !== "string") return value;
  value = value.replace(/https?:\/\/[^\s]+/g, raw => {
    try { const url = new URL(raw); url.username = ""; url.password = ""; url.search = ""; url.hash = ""; return url.href; }
    catch { return "[url]"; }
  });
  return value.replace(/bearer\s+[A-Za-z0-9._~+/-]+=*/gi, "[credential]").replace(/[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}/g, "[email]");
}
