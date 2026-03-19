"use client";

import { apiClient } from "./api";

export interface User {
  id: number;
  email: string;
  available_credits: number;
}

export interface AuthState {
  user: User | null;
  isLoading: boolean;
  isAuthenticated: boolean;
}

const TOKEN_KEY = "auth_token";

export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(TOKEN_KEY);
}

export function setToken(token: string): void {
  localStorage.setItem(TOKEN_KEY, token);
}

export function removeToken(): void {
  localStorage.removeItem(TOKEN_KEY);
}

export function isAuthenticated(): boolean {
  return !!getToken();
}

export async function login(
  email: string,
  password: string
): Promise<{ success: boolean; error?: string }> {
  const result = await apiClient.post<{ access_token: string }>(
    "/auth/login",
    { email, password }
  );

  if (result.data?.access_token) {
    setToken(result.data.access_token);
    return { success: true };
  }

  return { success: false, error: result.error || "Login failed" };
}

export async function register(
  email: string,
  password: string
): Promise<{ success: boolean; error?: string }> {
  const result = await apiClient.post<{ access_token: string }>(
    "/auth/register",
    { email, password }
  );

  if (result.data?.access_token) {
    setToken(result.data.access_token);
    return { success: true };
  }

  return { success: false, error: result.error || "Registration failed" };
}

export async function fetchUser(): Promise<User | null> {
  if (!getToken()) return null;

  const result = await apiClient.get<User>("/auth/me");
  if (result.data) return result.data;

  if (result.status === 401) {
    removeToken();
  }

  return null;
}

export function logout(): void {
  removeToken();
  window.location.href = "/";
}
