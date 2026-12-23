import React, { useEffect, useState } from "react";

export interface StoredUser {
  id: number;
  email: string;
  full_name: string;
  role: string;
  designation?: string;
  is_active?: boolean;
}

export interface OfficeSummary {
  id: number;
  code: string;
  name: string;
  city?: string;
  state?: string;
  is_head_office?: boolean;
  is_default?: boolean;
}

export interface StoredAuth {
  accessToken: string;
  refreshToken?: string;
  tokenType?: string;
  tenantId: string;
  companyCode: string;
  tenantName: string;
  user: StoredUser;
  assignedOffices?: OfficeSummary[];
  activeOffice?: OfficeSummary | null;
  navigation?: any[];
}

const AUTH_STORAGE_KEY = "panther_tms_auth";

let _cachedAuthRaw: string | null = null;
let _cachedAuthObj: StoredAuth | null = null;
let _cachedAccessExpMs = 0;
let _cachedRefreshExpMs = 0;

function _getJwtExpMs(token: string): number {
  if (!token || typeof token !== "string") return 0;
  try {
    const parts = token.split(".");
    if (parts.length !== 3) return 0;
    const base64 = parts[1].replace(/-/g, "+").replace(/_/g, "/");
    const jsonPayload = decodeURIComponent(
      atob(base64)
        .split("")
        .map((c) => "%" + ("00" + c.charCodeAt(0).toString(16)).slice(-2))
        .join("")
    );
    const payload = JSON.parse(jsonPayload);
    return payload.exp ? payload.exp * 1000 : 0;
  } catch {
    return 0;
  }
}

export function isTokenExpired(token: string): boolean {
  if (!token || typeof token !== "string") return true;
  const expMs = _getJwtExpMs(token);
  return expMs > 0 && Date.now() >= expMs;
}

export function getStoredAuth(): StoredAuth | null {
  if (typeof window === "undefined") return null;
  try {
    const raw = localStorage.getItem(AUTH_STORAGE_KEY);
    if (!raw) {
      _cachedAuthRaw = null;
      _cachedAuthObj = null;
      return null;
    }
    let data: StoredAuth;
    if (raw === _cachedAuthRaw && _cachedAuthObj) {
      data = _cachedAuthObj;
    } else {
      data = JSON.parse(raw);
      if (!data || !data.accessToken) {
        clearStoredAuth();
        return null;
      }
      _cachedAuthRaw = raw;
      _cachedAuthObj = data;
      _cachedAccessExpMs = _getJwtExpMs(data.accessToken);
      _cachedRefreshExpMs = data.refreshToken ? _getJwtExpMs(data.refreshToken) : 0;
    }
    const now = Date.now();
    if (_cachedAccessExpMs > 0 && now >= _cachedAccessExpMs) {
      if (data.refreshToken && !(_cachedRefreshExpMs > 0 && now >= _cachedRefreshExpMs)) {
        return data; // Return data so apiClient can seamlessly refresh the token
      }
      clearStoredAuth();
      return null;
    }
    return data;
  } catch (err) {
    console.error("Failed to parse stored auth", err);
    clearStoredAuth();
    return null;
  }
}

export function setStoredAuth(data: StoredAuth): void {
  if (typeof window === "undefined") return;
  try {
    const raw = JSON.stringify(data);
    localStorage.setItem(AUTH_STORAGE_KEY, raw);
    _cachedAuthRaw = raw;
    _cachedAuthObj = data;
    _cachedAccessExpMs = _getJwtExpMs(data.accessToken);
    _cachedRefreshExpMs = data.refreshToken ? _getJwtExpMs(data.refreshToken) : 0;
    if (data.tenantId) {
      document.cookie = `panther_tenant_id=${encodeURIComponent(data.tenantId)}; path=/; max-age=2592000; SameSite=Lax`;
    }
    if (data.companyCode) {
      document.cookie = `panther_company_code=${encodeURIComponent(data.companyCode)}; path=/; max-age=2592000; SameSite=Lax`;
    }
    if (data.activeOffice?.id !== undefined && data.activeOffice?.id !== null) {
      document.cookie = `panther_office_id=${encodeURIComponent(String(data.activeOffice.id))}; path=/; max-age=2592000; SameSite=Lax`;
    } else {
      document.cookie = "panther_office_id=; path=/; expires=Thu, 01 Jan 1970 00:00:00 GMT";
    window.dispatchEvent(new CustomEvent("panther_auth_changed"));
    }
  } catch (err) {
    console.error("Failed to store auth", err);
  }
}

export function clearStoredAuth(): void {
  if (typeof window === "undefined") return;
  _cachedAuthRaw = null;
  _cachedAuthObj = null;
  _cachedAccessExpMs = 0;
  _cachedRefreshExpMs = 0;
  try {
    localStorage.removeItem(AUTH_STORAGE_KEY);
    sessionStorage.removeItem("panther_sidebar_entrance_complete");
    try {
      for (const store of [localStorage, sessionStorage]) {
        for (let i = store.length - 1; i >= 0; i--) {
          const k = store.key(i);
          if (k && k.startsWith("panther_ai_")) {
            store.removeItem(k);
          }
        }
      }
    } catch {
      // ignore storage cleanup failure
    }
    document.cookie = "panther_tenant_id=; path=/; expires=Thu, 01 Jan 1970 00:00:00 GMT";
    document.cookie = "panther_company_code=; path=/; expires=Thu, 01 Jan 1970 00:00:00 GMT";
    document.cookie = "panther_office_id=; path=/; expires=Thu, 01 Jan 1970 00:00:00 GMT";
    window.dispatchEvent(new CustomEvent("panther_auth_changed"));
  } catch (err) {
    console.error("Failed to clear auth", err);
  }
}

export function getActiveOffice(): OfficeSummary | null {
  const auth = getStoredAuth();
  return auth?.activeOffice || null;
}

export function isAllOfficesSelected(office?: OfficeSummary | null): boolean {
  const target = office !== undefined ? office : getActiveOffice();
  if (!target) return false;
  return target.id === 0 || String(target.code || "").toUpperCase() === "ALL";
}

function extractReactNodeText(node: React.ReactNode): string {
  if (node === null || node === undefined || typeof node === "boolean") return "";
  if (typeof node === "string" || typeof node === "number") return String(node);
  if (Array.isArray(node)) return node.map(extractReactNodeText).join(" ");
  if (React.isValidElement(node)) {
    return extractReactNodeText((node.props as { children?: React.ReactNode })?.children);
  }
  return "";
}

const READONLY_EXACT_RE = /^(view|view\s+details|view\s+ledger|view\s+history|preview|print|download|export|export\s+selected|export\s+csv|export\s+excel|export\s+pdf|filter|search|refresh|reload|reset|close|back|cancel|discard\s+draft|clear\s+search|clear\s+filter|clear|select|previous|next|retry)$/i;
const MUTATING_LABEL_RE = /\b(create|new|add|edit|update|save|delete|remove|void|post|approve|reject|confirm|submit|sync|upload|import|settle|pay|receive|verify|activate|deactivate|reconcile|issue|dispatch|record|mark\s+as|auto-?match|ignore|allocate|generate\s+(?:irn|e-?invoice|e-?way|challan|lr|voucher|invoice|bill)|cancel\s+(?:lr|invoice|irn|challan|job|slip|voucher|payment|receipt|order|note))\b/i;

export function isMutatingActionNode(node?: React.ReactNode): boolean {
  const txt = extractReactNodeText(node).replace(/\s+/g, " ").trim();
  if (!txt) return false;
  if (READONLY_EXACT_RE.test(txt)) return false;
  return MUTATING_LABEL_RE.test(txt);
}

export function useIsAllOfficesViewOnly(): boolean {
  const [isViewOnly, setIsViewOnly] = useState<boolean>(false);

  useEffect(() => {
    const sync = () => setIsViewOnly(isAllOfficesSelected());
    sync();
    window.addEventListener("panther_office_changed", sync);
    window.addEventListener("panther_branches_updated", sync);
    window.addEventListener("storage", sync);
    return () => {
      window.removeEventListener("panther_office_changed", sync);
      window.removeEventListener("panther_branches_updated", sync);
      window.removeEventListener("storage", sync);
    };
  }, []);

  return isViewOnly;
}

const ACTIVE_FY_STORAGE_KEY = "panther_tms_active_fy";

export function getCurrentFinancialYear(refDate: Date = new Date()): string {
  const month = refDate.getMonth();
  const year = refDate.getFullYear();
  const startYear = month >= 3 ? year : year - 1;
  return `${startYear}-${String(startYear + 1).slice(-2)}`;
}

export function getFinancialYearOptions(count: number = 5): string[] {
  const now = new Date();
  const startYear = now.getMonth() >= 3 ? now.getFullYear() : now.getFullYear() - 1;
  const options: string[] = [];
  for (let i = 1; i >= -(count - 2); i--) {
    const sy = startYear + i;
    options.push(`${sy}-${String(sy + 1).slice(-2)}`);
  }
  return options;
}

export function getActiveFinancialYear(): string {
  if (typeof window === "undefined") return getCurrentFinancialYear();
  try {
    return localStorage.getItem(ACTIVE_FY_STORAGE_KEY) || getCurrentFinancialYear();
  } catch {
    return getCurrentFinancialYear();
  }
}

export function setActiveFinancialYear(fy: string): void {
  if (typeof window === "undefined") return;
  try {
    localStorage.setItem(ACTIVE_FY_STORAGE_KEY, fy);
    window.dispatchEvent(new CustomEvent("panther_fy_changed", { detail: fy }));
  } catch {
    // ignore storage errors
  }
}

export function useActiveFinancialYear(): [string, (fy: string) => void] {
  const [fy, setFyState] = useState<string>(() => getActiveFinancialYear());

  useEffect(() => {
    const sync = () => setFyState(getActiveFinancialYear());
    sync();
    window.addEventListener("panther_fy_changed", sync);
    window.addEventListener("storage", sync);
    return () => {
      window.removeEventListener("panther_fy_changed", sync);
      window.removeEventListener("storage", sync);
    };
  }, []);

  const updateFy = (nextFy: string) => {
    setActiveFinancialYear(nextFy);
    setFyState(nextFy);
  };

  return [fy, updateFy];
}

export function getAssignedOffices(): OfficeSummary[] {
  const auth = getStoredAuth();
  return auth?.assignedOffices || [];
}

export function setActiveOffice(office: OfficeSummary, forceDispatch = false): void {
  const auth = getStoredAuth();
  if (auth) {
    const prevOfficeId = auth.activeOffice?.id;
    auth.activeOffice = office;
    setStoredAuth(auth);
    if (typeof window !== "undefined" && (forceDispatch || prevOfficeId !== office.id)) {
      window.dispatchEvent(new CustomEvent("panther_office_changed", { detail: office }));
    }
  }
}

export function updateAssignedOffices(offices: OfficeSummary[]): void {
  const auth = getStoredAuth();
  if (auth) {
    auth.assignedOffices = offices;
    if (auth.activeOffice && auth.activeOffice.id !== 0 && !offices.some((o) => o.id === auth.activeOffice?.id)) {
      auth.activeOffice = offices.find((o) => o.is_default) || offices[0] || null;
    } else if (!auth.activeOffice && offices.length > 0) {
      auth.activeOffice = offices.find((o) => o.is_default) || offices[0];
    }
    setStoredAuth(auth);
    if (typeof window !== "undefined") {
      window.dispatchEvent(new CustomEvent("panther_branches_updated", { detail: offices }));
    }
  }
}

export function getStoredNavigation(): any[] | null {
  const auth = getStoredAuth();
  return auth?.navigation && auth.navigation.length > 0 ? auth.navigation : null;
}

export function updateStoredNavigation(navigation: any[]): void {
  const auth = getStoredAuth();
  if (auth) {
    auth.navigation = navigation;
    setStoredAuth(auth);
    if (typeof window !== "undefined") {
      window.dispatchEvent(new CustomEvent("panther_navigation_updated", { detail: navigation }));
    }
  }
}

export function getOfficeScopedStorageKey(base: string): string {
  const auth = getStoredAuth();
  const tenantPart = auth?.tenantId || auth?.companyCode || "default";
  const officePart = auth?.activeOffice?.id !== undefined && auth?.activeOffice?.id !== null
    ? String(auth.activeOffice.id)
    : "none";
  return `${base}:${tenantPart}:${officePart}`;
}

export function getWorkspaceUrl(path: string): string {
  const cleanPath = path.startsWith("/") ? path : `/${path}`;
  if (typeof window === "undefined") return cleanPath;
  const auth = getStoredAuth();
  if (auth?.tenantId) {
    return `/${auth.tenantId}${cleanPath}`;
  }
  const parts = window.location.pathname.split("/").filter(Boolean);
  if (parts.length > 0 && (/^[a-z0-9]{10}$/.test(parts[0]) || parts[0] === "demo123456" || parts[0] === "demo")) {
    return `/${parts[0]}${cleanPath}`;
  }
  return cleanPath;
}

export function getApiBaseUrl(): string {
  const envUrl = process.env.NEXT_PUBLIC_API_URL || process.env.NEXT_PUBLIC_API_BASE_URL;

  // 1. If explicit environment URL is configured
  if (envUrl && !envUrl.includes("yourdomain.com") && !envUrl.includes("example.com")) {
    return envUrl;
  }

  if (typeof window !== "undefined") {
    const host = window.location.hostname;
    const protocol = window.location.protocol;

    if (host.includes("localhost") || host.includes("127.0.0.1")) {
      if (process.env.NEXT_PUBLIC_USE_LOCAL_BACKEND === "true") {
        return "http://localhost:8000";
      }
      return "https://api.panthertms.com";
    }

    if (host.includes("panthertms.com") || host.includes("panthertms.in")) {
      return "https://api.panthertms.com";
    }

    const parts = host.split(".");
    if (parts.length >= 2) {
      const root = parts.slice(-2).join(".");
      if (root.includes("panthertms")) {
        return "https://api.panthertms.com";
      }
      return `${protocol}//api.${root}`;
    }
  }

  return "https://api.panthertms.com";
}

export async function login(
  companyCodeOrEmail: string,
  emailOrPass: string,
  passwordParam?: string
): Promise<StoredAuth> {
  const backendBaseUrl = getApiBaseUrl();
  const endpoint = `${backendBaseUrl}/api/v1/auth/login`;

  let companyCode = "";
  let email = "";
  let password = "";

  if (passwordParam !== undefined) {
    if (emailOrPass.includes("@")) {
      companyCode = companyCodeOrEmail;
      email = emailOrPass;
      password = passwordParam;
    } else {
      email = companyCodeOrEmail;
      password = emailOrPass;
      companyCode = passwordParam;
    }
  } else {
    // 2 parameters passed: email, password (fallback)
    email = companyCodeOrEmail;
    password = emailOrPass;
    companyCode = "DEMOLOGISTICS";
  }

  const cleanCompanyCode = companyCode.replace(/[^a-zA-Z]/g, "").toUpperCase();

  let res: Response;
  try {
    res = await fetch(endpoint, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-Company-Code": cleanCompanyCode,
      },
      body: JSON.stringify({
        company_code: cleanCompanyCode,
        email,
        password,
      }),
    });
  } catch (networkErr) {
    // Network error (CORS block, server unreachable, ERR_FAILED)
    throw new Error("Unable to connect to the server. Please check your internet connection and try again.");
  }

  if (!res.ok) {
    let errorMsg = `Login failed (${res.status})`;
    try {
      const errJson = await res.json();
      errorMsg = errJson.detail || errJson.message || errorMsg;
    } catch {
      // ignore
    }
    throw new Error(errorMsg);
  }

  const result = await res.json();
  const tenantId = result.tenant_id || "demo123456";
  const finalCode = result.company_code || cleanCompanyCode;

  let userObj: StoredUser;
  if (result.user) {
    userObj = {
      id: result.user.id || 1,
      email: result.user.email || email,
      full_name: result.user.full_name || email.split("@")[0],
      role: result.user.role || "EMPLOYEE",
      designation: result.user.designation,
      is_active: result.user.is_active ?? true,
    };
  } else {
    let decodedRole = "EMPLOYEE";
    let decodedName = email.split("@")[0];
    let decodedDesignation: string | undefined = undefined;
    if (result.access_token) {
      try {
        const parts = result.access_token.split(".");
        if (parts.length === 3) {
          const payload = JSON.parse(atob(parts[1].replace(/-/g, "+").replace(/_/g, "/")));
          if (payload.role) decodedRole = payload.role;
          if (payload.full_name) decodedName = payload.full_name;
          if (payload.designation) decodedDesignation = payload.designation;
        }
      } catch {}
    }
    userObj = {
      id: 1,
      email,
      full_name: decodedName,
      role: decodedRole,
      designation: decodedDesignation,
      is_active: true,
    };
  }

  const authData: StoredAuth = {
    accessToken: result.access_token,
    refreshToken: result.refresh_token,
    tokenType: result.token_type || "bearer",
    tenantId: tenantId,
    companyCode: finalCode,
    tenantName: result.tenant_name || result.tenant?.company_name || `${finalCode} Workspace`,
    user: userObj,
    assignedOffices: result.assigned_offices || [],
    activeOffice: result.active_office || (result.assigned_offices && result.assigned_offices[0]) || null,
    navigation: Array.isArray(result.navigation) ? result.navigation : [],
  };

  setStoredAuth(authData);
  if (typeof window !== "undefined") {
    window.dispatchEvent(new CustomEvent("panther_auth_changed", { detail: authData }));
  }
  return authData;
}
