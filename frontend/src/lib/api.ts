const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  per_page: number;
}

interface ApiOptions {
  method?: string;
  body?: unknown;
  headers?: Record<string, string>;
}

interface ApiResponse<T> {
  data: T | null;
  error: string | null;
  status: number;
}

export function toNumber(value: unknown, fallback = 0): number {
  if (typeof value === "number" && Number.isFinite(value)) {
    return value;
  }

  if (typeof value === "string") {
    const parsed = Number(value);
    if (Number.isFinite(parsed)) {
      return parsed;
    }
  }

  return fallback;
}

function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("access_token");
}

function getRefreshToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("refresh_token");
}

function setTokens(accessToken: string, refreshToken: string): void {
  localStorage.setItem("access_token", accessToken);
  localStorage.setItem("refresh_token", refreshToken);
}

function removeTokens(): void {
  localStorage.removeItem("access_token");
  localStorage.removeItem("refresh_token");
}

// Auth endpoints that should NOT be retried on 401 to avoid infinite loops
const AUTH_ENDPOINTS = ["/auth/refresh", "/auth/google/callback", "/auth/google/login", "/auth/logout"];

function isAuthEndpoint(endpoint: string): boolean {
  return AUTH_ENDPOINTS.some((authEp) => endpoint.startsWith(authEp));
}

async function tryRefreshTokens(): Promise<boolean> {
  const refreshToken = getRefreshToken();
  if (!refreshToken) return false;

  try {
    const response = await fetch(`${API_URL}/auth/refresh`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh_token: refreshToken }),
    });

    if (response.ok) {
      const data = await response.json();
      if (data.access_token && data.refresh_token) {
        setTokens(data.access_token, data.refresh_token);
        return true;
      }
    }
  } catch {
    // Refresh failed
  }

  removeTokens();
  return false;
}

export async function api<T>(
  endpoint: string,
  options: ApiOptions = {}
): Promise<ApiResponse<T>> {
  const { method = "GET", body, headers = {} } = options;

  const token = getToken();
  const requestHeaders: Record<string, string> = {
    "Content-Type": "application/json",
    ...headers,
  };

  if (token) {
    requestHeaders["Authorization"] = `Bearer ${token}`;
  }

  try {
    const response = await fetch(`${API_URL}${endpoint}`, {
      method,
      headers: requestHeaders,
      body: body ? JSON.stringify(body) : undefined,
    });

    // Auto-refresh on 401 for non-auth endpoints
    if (response.status === 401 && !isAuthEndpoint(endpoint)) {
      const refreshed = await tryRefreshTokens();
      if (refreshed) {
        // Retry with new token
        const newToken = getToken();
        const retryHeaders: Record<string, string> = {
          "Content-Type": "application/json",
          ...headers,
        };
        if (newToken) {
          retryHeaders["Authorization"] = `Bearer ${newToken}`;
        }

        const retryResponse = await fetch(`${API_URL}${endpoint}`, {
          method,
          headers: retryHeaders,
          body: body ? JSON.stringify(body) : undefined,
        });

        const retryData = retryResponse.ok
          ? await retryResponse.json()
          : null;
        const retryError = retryResponse.ok
          ? null
          : (
              await retryResponse
                .json()
                .catch(() => ({ detail: "Request failed" }))
            ).detail || "Request failed";

        return {
          data: retryData as T,
          error: retryError,
          status: retryResponse.status,
        };
      }
    }

    const data = response.ok ? await response.json() : null;
    const error = response.ok
      ? null
      : (await response.json().catch(() => ({ detail: "Request failed" })))
          .detail || "Request failed";

    return { data: data as T, error, status: response.status };
  } catch {
    return { data: null, error: "Network error", status: 0 };
  }
}

export const apiClient = {
  get: <T>(endpoint: string) => api<T>(endpoint),
  post: <T>(endpoint: string, body: unknown) =>
    api<T>(endpoint, { method: "POST", body }),
  put: <T>(endpoint: string, body: unknown) =>
    api<T>(endpoint, { method: "PUT", body }),
  delete: <T>(endpoint: string) => api<T>(endpoint, { method: "DELETE" }),
};
