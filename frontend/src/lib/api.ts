import axios, { AxiosHeaders, type InternalAxiosRequestConfig } from "axios";

export interface TokenPair {
  access: string;
  refresh: string;
}

export class ApiError extends Error {
  status?: number;
  code?: string;
  details?: unknown;

  constructor(message: string, options: { status?: number; code?: string; details?: unknown } = {}) {
    super(message);
    this.name = "ApiError";
    this.status = options.status;
    this.code = options.code;
    this.details = options.details;
  }
}

declare module "axios" {
  interface AxiosRequestConfig {
    skipAuth?: boolean;
    skipAuthRefresh?: boolean;
  }
}

type RequestConfig = InternalAxiosRequestConfig & {
  _session?: number;
  _access?: string;
  _retried?: boolean;
};

const baseURL = (import.meta.env?.VITE_API_BASE_URL || "/api").replace(/\/+$/, "");
const storageKey = "mockmate_tokens";
const publicPaths = new Set([
  "auth/register/", "auth/login/", "auth/token/refresh/",
  "auth/password-reset/", "auth/password-reset/confirm/",
]);
const listeners = new Set<() => void>();
let session = 0;
let refreshPromise: Promise<TokenPair> | undefined;

function validTokens(value: unknown): value is TokenPair {
  if (!value || typeof value !== "object") return false;
  const tokens = value as Partial<TokenPair>;
  return typeof tokens.access === "string" && !!tokens.access &&
    typeof tokens.refresh === "string" && !!tokens.refresh;
}

function readStoredTokens(): TokenPair | null {
  try {
    const raw = sessionStorage.getItem(storageKey);
    const value: unknown = raw ? JSON.parse(raw) : null;
    return validTokens(value) ? { access: value.access, refresh: value.refresh } : null;
  } catch {
    return null;
  }
}

let tokens = readStoredTokens();

function storeTokens(value: TokenPair | null) {
  tokens = value ? { access: value.access, refresh: value.refresh } : null;
  try {
    if (tokens) sessionStorage.setItem(storageKey, JSON.stringify(tokens));
    else sessionStorage.removeItem(storageKey);
  } catch {
    // Keep the session usable in memory when browser storage is unavailable.
  }
}

export function getTokens(): TokenPair | null {
  return tokens ? { ...tokens } : null;
}

export function setTokens(value: TokenPair): void {
  if (!validTokens(value)) throw new TypeError("Expected access and refresh tokens.");
  session += 1;
  refreshPromise = undefined;
  storeTokens(value);
}

export function clearTokens(): void {
  session += 1;
  refreshPromise = undefined;
  storeTokens(null);
}

/** Subscribe to refresh failure; returns an unsubscribe function. */
export function onSessionExpired(listener: () => void): () => void {
  listeners.add(listener);
  return () => { listeners.delete(listener); };
}

function firstMessage(value: unknown): string | undefined {
  if (typeof value === "string" && value) return value;
  if (Array.isArray(value)) {
    for (const item of value) {
      const message = firstMessage(item);
      if (message) return message;
    }
  } else if (value && typeof value === "object") {
    const values = value as Record<string, unknown>;
    if ("detail" in values) {
      const message = firstMessage(values.detail);
      if (message) return message;
    }
    for (const item of Object.values(values)) {
      const message = firstMessage(item);
      if (message) return message;
    }
  }
  return undefined;
}

export function normalizeApiError(error: unknown): ApiError {
  if (error instanceof ApiError) return error;
  if (axios.isAxiosError(error)) {
    const body = error.response?.data as { error?: { code?: unknown; details?: unknown }; detail?: unknown } | undefined;
    const details = body?.error?.details ?? body?.detail;
    const status = error.response?.status;
    return new ApiError(firstMessage(details) || (status ? `Request failed (${status}).` : "Network request failed."), {
      status,
      code: typeof body?.error?.code === "string" ? body.error.code : error.code,
      details,
    });
  }
  return new ApiError(error instanceof Error ? error.message : "Request failed.");
}

function unwrap(data: unknown): unknown {
  if (data && typeof data === "object" && !Array.isArray(data) &&
      Object.prototype.hasOwnProperty.call(data, "data") && Object.keys(data).length === 1) {
    return (data as { data: unknown }).data;
  }
  return data;
}

export const api = axios.create({ baseURL });
const refreshClient = axios.create({ baseURL, timeout: 15000 });

export function refreshTokens(): Promise<TokenPair> {
  if (refreshPromise) return refreshPromise;
  const current = getTokens();
  if (!current) return Promise.reject(new ApiError("No active session."));
  const startedSession = session;
  const pending = (async () => {
    try {
      const response = await refreshClient.post("/auth/token/refresh/", { refresh: current.refresh });
      const next = unwrap(response.data);
      if (!validTokens(next)) throw new ApiError("Invalid token refresh response.");
      if (session !== startedSession) throw new ApiError("Session changed during token refresh.");
      storeTokens(next);
      return { ...next };
    } catch (error) {
      if (session === startedSession) {
        clearTokens();
        for (const listener of listeners) {
          try { listener(); } catch { /* One subscriber must not prevent the others from being notified. */ }
        }
      }
      throw normalizeApiError(error);
    }
  })();
  refreshPromise = pending;
  void pending.finally(() => {
    if (refreshPromise === pending) refreshPromise = undefined;
  }).catch(() => {});
  return pending;
}

api.interceptors.request.use((config: RequestConfig) => {
  const url = config.url || "";
  if (/^(?:[a-z][a-z\d+.-]*:|\/\/)/i.test(url) || config.baseURL !== baseURL) {
    throw new ApiError("API requests must use the configured base URL.");
  }
  const path = url.split("?")[0].replace(/^\/+/, "");
  if (config.skipAuth || publicPaths.has(path)) return config;
  if (config._session !== undefined && config._session !== session) {
    throw new ApiError("Session changed before the request could be retried.");
  }
  config._session = session;
  config._access = tokens?.access;
  if (tokens) {
    config.headers = AxiosHeaders.from(config.headers);
    config.headers.set("Authorization", `Bearer ${tokens.access}`);
  }
  return config;
});

api.interceptors.response.use((response) => {
  response.data = unwrap(response.data);
  return response;
}, async (error: unknown) => {
  if (axios.isCancel(error)) throw error;
  if (!axios.isAxiosError(error)) throw normalizeApiError(error);
  const config = error.config as RequestConfig | undefined;
  if (error.response?.status !== 401 || !config || config.skipAuthRefresh ||
      config._retried || !config._access || config._session !== session) {
    throw normalizeApiError(error);
  }
  config._retried = true;
  try {
    const next = tokens && tokens.access !== config._access ? tokens : await refreshTokens();
    if (config._session !== session) throw new ApiError("Session changed before the request could be retried.");
    if ((config.url || "").split("?")[0].replace(/^\/+/, "") === "auth/logout/") {
      config.data = JSON.stringify({ refresh: next.refresh });
    }
    return await api.request(config);
  } catch (retryError) {
    throw normalizeApiError(retryError);
  }
});

/** Revoke the current refresh and access tokens, then clear local credentials even on failure. */
export async function logout(): Promise<void> {
  const startedSession = session;
  try {
    if (refreshPromise) await refreshPromise;
    if (session !== startedSession) return;
    const current = getTokens();
    clearTokens();
    if (!current) return;
    try {
      await refreshClient.post("/auth/logout/", { refresh: current.refresh }, {
        headers: { Authorization: `Bearer ${current.access}` },
      });
    } catch (error) {
      if (!axios.isAxiosError(error) || error.response?.status !== 401) throw error;
      const response = await refreshClient.post("/auth/token/refresh/", { refresh: current.refresh });
      const next = unwrap(response.data);
      if (!validTokens(next)) throw new ApiError("Invalid token refresh response.");
      await refreshClient.post("/auth/logout/", { refresh: next.refresh }, {
        headers: { Authorization: `Bearer ${next.access}` },
      });
    }
  } catch (error) {
    throw normalizeApiError(error);
  } finally {
    if (session === startedSession) clearTokens();
  }
}
