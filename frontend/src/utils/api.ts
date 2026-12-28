import { endpoints, STORAGE_KEYS } from "@/utils/endpoints";
import type { ResourceKey } from "@/utils/endpoints";

export class ApiError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

let unauthorizedHandler: (() => void) | null = null;

/** AuthContext registers a handler so an expired token logs the user out. */
export function setUnauthorizedHandler(handler: (() => void) | null) {
  unauthorizedHandler = handler;
}

export function getStoredToken(): string | null {
  if (typeof window === "undefined") return null;

  try {
    return window.localStorage.getItem(STORAGE_KEYS.token);
  } catch {
    return null;
  }
}

export function storeToken(token: string | null) {
  if (typeof window === "undefined") return;

  try {
    if (token) {
      window.localStorage.setItem(STORAGE_KEYS.token, token);
    } else {
      window.localStorage.removeItem(STORAGE_KEYS.token);
      window.localStorage.removeItem(STORAGE_KEYS.user);
    }
  } catch {
    // Storage can be blocked by browser privacy settings. The in-memory session still works.
  }
}

export function extractErrorMessage(payload: unknown): string {
  if (typeof payload === "string") return payload;

  if (payload && typeof payload === "object") {
    const detail = (payload as { detail?: unknown }).detail;

    if (typeof detail === "string") return detail;

    if (Array.isArray(detail)) {
      return detail
        .map((item) => {
          if (item && typeof item === "object" && "msg" in item) {
            const record = item as { loc?: unknown[]; msg?: string };
            const field = Array.isArray(record.loc) ? record.loc[record.loc.length - 1] : "";
            return field ? `${String(field)}: ${record.msg ?? "Invalid value"}` : record.msg ?? "Invalid value";
          }
          return String(item);
        })
        .join(" · ");
    }

    if (detail && typeof detail === "object") {
      return JSON.stringify(detail);
    }
  }

  return "Something went wrong. Please try again.";
}

interface RequestOptions {
  method?: "GET" | "POST" | "PATCH" | "PUT" | "DELETE";
  body?: unknown;
  auth?: boolean;
  signal?: AbortSignal;
}

/** Fetch wrapper. Adds the Bearer token to every authenticated request. */
export async function apiRequest<T>(url: string, options: RequestOptions = {}): Promise<T> {
  const { method = "GET", body, auth = true, signal } = options;
  const headers: Record<string, string> = { Accept: "application/json" };

  if (body !== undefined) {
    headers["Content-Type"] = "application/json";
  }

  if (auth) {
    const token = getStoredToken();

    if (token) {
      headers.Authorization = `Bearer ${token}`;
    }
  }

  let response: Response;

  try {
    response = await fetch(url, {
      method,
      headers,
      body: body !== undefined ? JSON.stringify(body) : undefined,
      signal,
      cache: "no-store",
    });
  } catch (error) {
    if (error instanceof DOMException && error.name === "AbortError") {
      throw error;
    }
    throw new ApiError("Cannot reach the server. Check that the backend is running.", 0);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  let payload: unknown = null;
  const text = await response.text();

  if (text) {
    try {
      payload = JSON.parse(text);
    } catch {
      payload = text;
    }
  }

  if (!response.ok) {
    if (response.status === 401 && auth) {
      storeToken(null);
      unauthorizedHandler?.();
    }

    throw new ApiError(extractErrorMessage(payload), response.status);
  }

  return payload as T;
}

/** Auth call that must not trigger the global unauthorized redirect. */
export async function loginRequest(email: string, password: string) {
  return apiRequest<import("@/types/api").LoginResponse>(endpoints.auth.login, {
    method: "POST",
    body: { email, password },
    auth: false,
  });
}

/** Read the email shown on the setup page for a token sent by email. */
export async function getPasswordSetupInfo(token: string) {
  const url = new URL(endpoints.auth.passwordSetupInfo);
  url.searchParams.set("token", token);

  return apiRequest<import("@/types/api").PasswordSetupInfo>(url.toString(), {
    auth: false,
  });
}

/** Save the new password for the account that owns the setup token. */
export async function setPasswordRequest(token: string, password: string, confirmPassword: string) {
  return apiRequest<import("@/types/api").PasswordSetupResult>(endpoints.auth.setPassword, {
    method: "POST",
    body: { token, password, confirm_password: confirmPassword },
    auth: false,
  });
}

export async function fetchCurrentUser() {
  return apiRequest<import("@/types/api").AuthUser>(endpoints.auth.me);
}

// ------------------------------------------------------------------ resource helpers

export async function listResource<T = Record<string, unknown>>(
  key: ResourceKey,
  params?: Record<string, string | number | boolean | undefined>,
): Promise<T[]> {
  const url = new URL(`${endpoints.resources[key]}/`);
  if (params) {
    for (const [name, value] of Object.entries(params)) {
      if (value !== undefined && value !== null && value !== "") {
        url.searchParams.set(name, String(value));
      }
    }
  }
  return apiRequest<T[]>(url.toString());
}

export async function createResource<T = Record<string, unknown>>(key: ResourceKey, body: unknown): Promise<T> {
  const base = endpoints.resources[key];
  return apiRequest<T>(key === "teacher-preferences" ? `${base}/` : `${base}/`, {
    method: "POST",
    body,
  });
}

export async function updateResource<T = Record<string, unknown>>(
  key: ResourceKey,
  id: number,
  body: unknown,
): Promise<T> {
  return apiRequest<T>(`${endpoints.resources[key]}/${id}`, {
    method: "PATCH",
    body,
  });
}

export async function deleteResource(key: ResourceKey, id: number): Promise<void> {
  return apiRequest<void>(`${endpoints.resources[key]}/${id}`, { method: "DELETE" });
}
