function stripTrailingSlash(value: string): string {
  return value.replace(/\/+$/, "");
}

function ensureLeadingSlash(value: string): string {
  return value.startsWith("/") ? value : `/${value}`;
}

const rawBaseUrl = import.meta.env.VITE_API_BASE_URL?.trim() || "http://127.0.0.1:8000";
const rawPrefix = import.meta.env.VITE_API_V1_PREFIX?.trim() || "/api/v1";

export const env = {
  appName: import.meta.env.VITE_APP_NAME?.trim() || "BharatDocs AI",
  apiBaseUrl: stripTrailingSlash(rawBaseUrl),
  apiV1Prefix: stripTrailingSlash(ensureLeadingSlash(rawPrefix)),
} as const;

export function buildApiV1Url(path: string): string {
  const normalizedPath = ensureLeadingSlash(path.trim());
  return `${env.apiBaseUrl}${env.apiV1Prefix}${normalizedPath}`;
}

