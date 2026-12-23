import { getStoredAuth, setStoredAuth, clearStoredAuth, getApiBaseUrl, isAllOfficesSelected } from "./auth";

export { getApiBaseUrl };

interface ApiClientOptions extends RequestInit {
  tenantId?: string;
  companyCode?: string;
  officeId?: number | string;
  skipCache?: boolean;
  cacheTtlMs?: number;
}

interface CacheEntry {
  data: any;
  expiresAt: number;
}

const _getCache = new Map<string, CacheEntry>();
const _inflightGets = new Map<string, Promise<any>>();
const _MAX_CACHE_ENTRIES = 250;
let _refreshPromise: Promise<string | null> | null = null;

function _invalidateMutationScopes(endpoint: string): void {
  const clean = endpoint.split("?")[0];
  const preserveStable = !(
    clean.includes("/auth/") ||
    clean.includes("/profile/") ||
    clean.includes("/settings/") ||
    clean.includes("/general/") ||
    clean.includes("/misc/") ||
    clean.includes("/transport/drivers") ||
    clean.includes("/transport/company-vehicles") ||
    clean.includes("/transport/market-vehicles") ||
    clean.includes("/transport/vehicle-owners")
  );
  for (const k of Array.from(_getCache.keys())) {
    if (
      preserveStable &&
      (k.includes("/auth/navigation") ||
        k.includes("/auth/me") ||
        k.includes("/profile/branches") ||
        k.includes("/profile/company") ||
        k.includes("/settings/series"))
    ) {
      continue;
    }
    _getCache.delete(k);
  }
}

function _resolveDefaultTtlMs(endpoint: string): number {
  if (
    endpoint.includes("/profile/branches") ||
    endpoint.includes("/profile/company") ||
    endpoint.includes("/auth/navigation") ||
    endpoint.includes("/auth/me") ||
    endpoint.includes("/general/") ||
    endpoint.includes("/misc/") ||
    endpoint.includes("/transport/drivers") ||
    endpoint.includes("/transport/company-vehicles") ||
    endpoint.includes("/transport/market-vehicles") ||
    endpoint.includes("/transport/vehicle-owners") ||
    endpoint.includes("/accounts/bank-accounts")
  ) {
    return 120_000; // 2 minutes for stable masters/navigation/branches
  }
  return 10_000; // 10 seconds for list/dashboard views (deduplicates mount bursts & back-nav)
}

function _cloneResponse<T>(val: T): T {
  if (val === null || typeof val !== "object") return val;
  if (typeof structuredClone === "function") {
    try {
      return structuredClone(val);
    } catch {
      return val;
    }
  }
  return val;
}

async function _parseSuccessResponse<T>(res: Response): Promise<T> {
  if (res.status === 204 || res.status === 205) {
    return null as T;
  }
  const raw = await res.text();
  if (!raw || !raw.trim()) {
    return null as T;
  }
  const contentType = res.headers.get("content-type");
  if (contentType && contentType.includes("application/json")) {
    return JSON.parse(raw) as T;
  }
  return raw as unknown as T;
}

export function invalidateApiCache(prefix?: string): void {
  if (!prefix) {
    _getCache.clear();
    _inflightGets.clear();
    return;
  }
  for (const k of Array.from(_getCache.keys())) {
    if (k.includes(prefix)) _getCache.delete(k);
  }
  for (const k of Array.from(_inflightGets.keys())) {
    if (k.includes(prefix)) _inflightGets.delete(k);
  }
}

if (typeof window !== "undefined") {
  window.addEventListener("panther_office_changed", () => invalidateApiCache());
  window.addEventListener("panther_auth_changed", () => invalidateApiCache());
}

export async function apiClient<T = any>(
  endpoint: string,
  options: ApiClientOptions = {}
): Promise<T> {
  const backendBaseUrl = getApiBaseUrl();
  const url = endpoint.startsWith("http") ? endpoint : `${backendBaseUrl}${endpoint}`;

  const storedAuth = getStoredAuth();
  let tenantId = options.tenantId || storedAuth?.tenantId;
  let companyCode = options.companyCode || storedAuth?.companyCode;

  // If not found in storedAuth, try extracting from URL path (e.g. /[tenantId]/...)
  if (!tenantId && typeof window !== "undefined") {
    const pathParts = window.location.pathname.split("/").filter(Boolean);
    if (pathParts.length > 0 && pathParts[0] !== "login" && pathParts[0] !== "signup") {
      tenantId = pathParts[0];
    }
  }

  let officeId = options.officeId !== undefined ? options.officeId : storedAuth?.activeOffice?.id;
  if (officeId === undefined && typeof window !== "undefined") {
    const match = document.cookie.match(/panther_office_id=([^;]+)/);
    if (match) {
      officeId = match[1];
    }
  }

  const headers: Record<string, string> = {
    ...((options.headers as Record<string, string>) || {}),
  };

  if (tenantId) {
    headers["X-Tenant-ID"] = tenantId;
  }
  if (companyCode) {
    headers["X-Company-Code"] = companyCode;
  }
  if (officeId !== undefined && officeId !== null && !headers["X-Office-ID"]) {
    headers["X-Office-ID"] = String(officeId);
  }

  if (storedAuth?.accessToken && !headers["Authorization"]) {
    headers["Authorization"] = `Bearer ${storedAuth.accessToken}`;
  }

  if (options.body && typeof options.body === "string" && !headers["Content-Type"]) {
    headers["Content-Type"] = "application/json";
  }

  const reqMethod = (options.method || "GET").toUpperCase();
  const userId = storedAuth?.user?.id ?? "anon";
  const cacheKey = `${tenantId || "anon"}::${userId}::${officeId ?? "all"}::${url}`;

  // ALL ISSUING OFFICES VIEW-ONLY MODE GUARD
  const normalizedOfficeHdr = String(headers["X-Office-ID"] ?? "").trim().toLowerCase();
  const isAllOffices =
    normalizedOfficeHdr === "0" ||
    normalizedOfficeHdr === "all" ||
    normalizedOfficeHdr === "consolidated" ||
    (options.officeId === undefined && isAllOfficesSelected());
  const isMutatingMethod =
    reqMethod === "POST" || reqMethod === "PUT" || reqMethod === "PATCH" || reqMethod === "DELETE";
  const isViewOnlyExempt =
    endpoint.startsWith("/api/v1/auth") ||
    endpoint.startsWith("/api/v1/control") ||
    endpoint.replace(/\/+$/, "") === "/api/v1/ai/chat";

  if (isMutatingMethod && isAllOffices && !isViewOnlyExempt) {
    const msg =
      "All Issuing Offices is in View-Only Mode. Please select a specific issuing office to create, edit, or delete records.";
    if (typeof window !== "undefined") {
      try {
        const { toast } = await import("@/lib/toast");
        toast.warning(msg);
      } catch {
        // fallback
      }
    }
    const error = new Error(msg) as Error & { status: number };
    error.status = 403;
    throw error;
  }

  // HARD RULE 0 — NO DELETION OF LRs IN PANTHER TMS
  if (reqMethod === "DELETE" && (endpoint.includes("/transport/lrs") || endpoint.match(/\/lrs(\/|$)/))) {
    const msg = "You cannot delete this LR. Deletion is not allowed in Panther TMS. Please contact your Company Admin if this LR needs correction or cancellation.";
    if (typeof window !== "undefined") {
      try {
        const { toast } = await import("@/lib/toast");
        toast.error(msg);
      } catch {
        // fallback
      }
    }
    const error = new Error(msg) as Error & { status: number };
    error.status = 403;
    throw error;
  }

  // Client-side GET cache & in-flight deduplication (avoids CORS preflights and mount storms)
  if (reqMethod === "GET" && !options.skipCache) {
    const cached = _getCache.get(cacheKey);
    if (cached && cached.expiresAt > Date.now()) {
      return _cloneResponse(cached.data) as T;
    }
    const inflight = _inflightGets.get(cacheKey);
    if (inflight) {
      return _cloneResponse(await inflight) as T;
    }
  } else if (reqMethod !== "GET") {
    // Scoped invalidation preserves navigation/branches/series caches on routine operational writes
    _invalidateMutationScopes(endpoint);
  }

  const executeFetch = async (): Promise<T> => {
    let response: Response;
    try {
      response = await fetch(url, {
        cache: options.cache || "no-store",
        ...options,
        headers,
      });
    } catch (networkErr) {
      // Network-level failure (CORS block, server down, ERR_FAILED)
      const error = new Error("Unable to connect to the server. Please check your connection and try again.") as Error & { status: number };
      error.status = 0;
      throw error;
    }

    if (!response.ok) {
      if (response.status === 401) {
        // Deduplicated token refresh so concurrent 401s share one /auth/refresh call
        if (storedAuth?.refreshToken && tenantId && !endpoint.includes("/auth/")) {
          try {
            if (!_refreshPromise) {
              _refreshPromise = (async () => {
                try {
                  const refreshRes = await fetch(`${backendBaseUrl}/api/v1/auth/refresh`, {
                    method: "POST",
                    headers: {
                      "Content-Type": "application/json",
                      "X-Tenant-ID": tenantId,
                      "X-Company-Code": companyCode || "",
                    },
                    body: JSON.stringify({ refresh_token: storedAuth.refreshToken }),
                  });
                  if (!refreshRes.ok) return null;
                  const refreshData = await refreshRes.json();
                  const updatedAuth = {
                    ...storedAuth,
                    accessToken: refreshData.access_token,
                    refreshToken: refreshData.refresh_token || storedAuth.refreshToken,
                  };
                  setStoredAuth(updatedAuth);
                  return refreshData.access_token as string;
                } catch {
                  return null;
                } finally {
                  _refreshPromise = null;
                }
              })();
            }
            const newToken = await _refreshPromise;
            if (newToken) {
              const retryHeaders = {
                ...headers,
                Authorization: `Bearer ${newToken}`,
              };
              const retryRes = await fetch(url, {
                ...options,
                headers: retryHeaders,
              });

              if (retryRes.ok) {
                return await _parseSuccessResponse<T>(retryRes);
              }
            }
          } catch {
            // Token refresh failed, proceed to logout
          }
        }

        invalidateApiCache();
        clearStoredAuth();
        if (typeof window !== "undefined" && !window.location.pathname.startsWith("/login")) {
          window.location.href = "/login";
        }
      }

      let errorDetail = `API Error ${response.status}: ${response.statusText}`;
      let errorPayload: any = null;
      try {
        const errorJson = await response.json();
        errorPayload = errorJson;

        const rawErrors = Array.isArray(errorJson.details)
          ? errorJson.details
          : Array.isArray(errorJson.detail)
          ? errorJson.detail
          : null;

        if (rawErrors && rawErrors.length > 0) {
          const messages = rawErrors.map((d: any) => {
            if (typeof d === "string") return d;
            let locPath = Array.isArray(d.loc)
              ? d.loc.filter((p: any) => p !== "body").join(" → ")
              : (d.loc || "");

            if (locPath.includes("invoice_items")) {
              locPath = locPath.replace(/invoice_items\s*→\s*(\d+)\s*→\s*([a-zA-Z0-9_]+)/g, (_: any, idx: string, field: string) => {
                const prettyField = field.replace(/_/g, " ").replace(/\b\w/g, (c: string) => c.toUpperCase());
                return `Invoice Line #${Number(idx) + 1} (${prettyField})`;
              });
            } else if (locPath) {
              locPath = locPath.replace(/_/g, " ").replace(/\b\w/g, (c: string) => c.toUpperCase());
            }

            const msg = d.msg || "Invalid value";
            return locPath ? `${locPath}: ${msg}` : msg;
          });
          errorDetail = messages.join("; ");
        } else {
          errorDetail = errorJson.detail || errorJson.message || errorDetail;
        }
      } catch {
        // response wasn't JSON
      }

      const error = new Error(errorDetail) as Error & { status: number; details?: any; data?: any };
      error.status = response.status;
      error.details = errorPayload?.details || errorPayload?.detail || null;
      error.data = errorPayload;
      throw error;
    }

    return await _parseSuccessResponse<T>(response);
  };

  if (reqMethod === "GET") {
    const promise = executeFetch().then((res) => {
      const ttl = options.cacheTtlMs ?? _resolveDefaultTtlMs(endpoint);
      if (ttl > 0) {
        if (_getCache.size >= _MAX_CACHE_ENTRIES) {
          const oldest = _getCache.keys().next().value;
          if (oldest) _getCache.delete(oldest);
        }
        _getCache.set(cacheKey, { data: res, expiresAt: Date.now() + ttl });
      }
      return res;
    }).finally(() => {
      _inflightGets.delete(cacheKey);
    });
    _inflightGets.set(cacheKey, promise);
    return _cloneResponse(await promise) as T;
  }

  return executeFetch();
}

apiClient.get = <T = any>(endpoint: string, options?: ApiClientOptions) =>
  apiClient<T>(endpoint, { ...options, method: "GET" });

apiClient.post = <T = any>(endpoint: string, body?: any, options?: ApiClientOptions) =>
  apiClient<T>(endpoint, {
    ...options,
    method: "POST",
    body: body !== undefined ? (typeof body === "string" ? body : JSON.stringify(body)) : undefined,
  });

apiClient.put = <T = any>(endpoint: string, body?: any, options?: ApiClientOptions) =>
  apiClient<T>(endpoint, {
    ...options,
    method: "PUT",
    body: body !== undefined ? (typeof body === "string" ? body : JSON.stringify(body)) : undefined,
  });

apiClient.delete = <T = any>(endpoint: string, options?: ApiClientOptions) =>
  apiClient<T>(endpoint, { ...options, method: "DELETE" });

export async function downloadAuthenticatedCsv(endpoint: string, filename: string): Promise<void> {
  const csvText = await apiClient.get<string>(endpoint, { skipCache: true });
  const blob = new Blob([csvText], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}


