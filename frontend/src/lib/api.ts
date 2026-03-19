const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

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

function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("auth_token");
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
