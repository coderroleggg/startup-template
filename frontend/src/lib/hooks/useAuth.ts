"use client";

import { useState, useEffect, useCallback } from "react";
import {
  type User,
  type AuthState,
  fetchUser,
  signInWithGoogle,
  logout as authLogout,
} from "../auth";

export function useAuth(): AuthState & {
  signIn: () => Promise<void>;
  refresh: () => Promise<void>;
  logout: () => void;
} {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  const refresh = useCallback(async () => {
    setIsLoading(true);
    const u = await fetchUser();
    setUser(u);
    setIsLoading(false);
  }, []);

  const signIn = useCallback(async () => {
    await signInWithGoogle();
  }, []);

  const logout = useCallback(() => {
    authLogout();
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  return {
    user,
    isLoading,
    isAuthenticated: !!user,
    signIn,
    refresh,
    logout,
  };
}
