"use client";

import { useState, useEffect, useCallback } from "react";
import { type User, type AuthState, fetchUser, removeToken } from "../auth";

export function useAuth(): AuthState & { refresh: () => Promise<void>; logout: () => void } {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  const refresh = useCallback(async () => {
    setIsLoading(true);
    const u = await fetchUser();
    setUser(u);
    setIsLoading(false);
  }, []);

  const logout = useCallback(() => {
    removeToken();
    setUser(null);
    window.location.href = "/";
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  return {
    user,
    isLoading,
    isAuthenticated: !!user,
    refresh,
    logout,
  };
}
