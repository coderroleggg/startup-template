"use client";

import { apiClient, toNumber } from "./api";

export interface User {
  id: number;
  email: string;
  name: string | null;
  profile_picture: string | null;
  available_credits: number;
}

interface RawUser extends Omit<User, "available_credits"> {
  available_credits: number | string;
}

export interface AuthState {
  user: User | null;
  isLoading: boolean;
  isAuthenticated: boolean;
}

const ACCESS_TOKEN_KEY = "access_token";
const REFRESH_TOKEN_KEY = "refresh_token";

export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(ACCESS_TOKEN_KEY);
}

export function getRefreshToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(REFRESH_TOKEN_KEY);
}

export function setTokens(accessToken: string, refreshToken: string): void {
  localStorage.setItem(ACCESS_TOKEN_KEY, accessToken);
  localStorage.setItem(REFRESH_TOKEN_KEY, refreshToken);
}

export function removeTokens(): void {
  localStorage.removeItem(ACCESS_TOKEN_KEY);
  localStorage.removeItem(REFRESH_TOKEN_KEY);
}

export function isAuthenticated(): boolean {
  return !!getToken();
}

// Redirect to Google sign-in
export async function signInWithGoogle(): Promise<void> {
  const result = await apiClient.get<{ auth_url: string }>(
    "/auth/google/login"
  );
  if (result.data?.auth_url) {
    window.location.href = result.data.auth_url;
  }
}

// Exchange Google code for tokens (called from callback page)
export async function exchangeGoogleCode(
  code: string
): Promise<{ success: boolean; error?: string }> {
  const result = await apiClient.post<{
    access_token: string;
    refresh_token: string;
  }>("/auth/google/callback", { code });

  if (result.data?.access_token && result.data?.refresh_token) {
    setTokens(result.data.access_token, result.data.refresh_token);
    return { success: true };
  }

  return { success: false, error: result.error || "Authentication failed" };
}

// Refresh tokens
export async function refreshTokens(): Promise<boolean> {
  const refreshToken = getRefreshToken();
  if (!refreshToken) return false;

  const result = await apiClient.post<{
    access_token: string;
    refresh_token: string;
  }>("/auth/refresh", { refresh_token: refreshToken });

  if (result.data?.access_token && result.data?.refresh_token) {
    setTokens(result.data.access_token, result.data.refresh_token);
    return true;
  }

  removeTokens();
  return false;
}

export async function fetchUser(): Promise<User | null> {
  if (!getToken()) return null;

  const result = await apiClient.get<RawUser>("/auth/me");
  if (result.data) {
    return {
      ...result.data,
      available_credits: toNumber(result.data.available_credits),
    };
  }

  if (result.status === 401) {
    // Try refresh
    const refreshed = await refreshTokens();
    if (refreshed) {
      const retryResult = await apiClient.get<RawUser>("/auth/me");
      if (retryResult.data) {
        return {
          ...retryResult.data,
          available_credits: toNumber(retryResult.data.available_credits),
        };
      }
    }
    removeTokens();
  }

  return null;
}

export async function logout(): Promise<void> {
  try {
    await apiClient.post("/auth/logout", {});
  } catch {
    // Ignore errors on logout
  }
  removeTokens();
  window.location.href = "/";
}
