"use client";

import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState } from "react";
import type { ReactNode } from "react";
import { useRouter } from "next/navigation";

import {
  fetchCurrentUser,
  getStoredToken,
  loginRequest,
  setUnauthorizedHandler,
  storeToken,
} from "@/utils/api";
import { homeForRole } from "@/services/dashboard";
import type { AuthUser } from "@/types/api";

interface AuthContextValue {
  user: AuthUser | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<AuthUser>;
  logout: () => void;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const router = useRouter();
  const [user, setUser] = useState<AuthUser | null>(null);
  const [loading, setLoading] = useState(true);
  const mounted = useRef(true);

  const logout = useCallback(() => {
    storeToken(null);
    setUser(null);
    router.replace("/login");
  }, [router]);

  useEffect(() => {
    mounted.current = true;
    return () => {
      mounted.current = false;
      setUnauthorizedHandler(null);
    };
  }, []);

  useEffect(() => {
    setUnauthorizedHandler(() => {
      if (mounted.current) {
        setUser(null);
        router.replace("/login");
      }
    });

    const token = getStoredToken();

    if (!token) {
      setLoading(false);
      return;
    }

    fetchCurrentUser()
      .then((current) => {
        if (mounted.current) setUser(current);
      })
      .catch(() => {
        storeToken(null);
        if (mounted.current) setUser(null);
      })
      .finally(() => {
        if (mounted.current) setLoading(false);
      });
  }, [router]);

  const login = useCallback(async (email: string, password: string) => {
    const result = await loginRequest(email, password);

    storeToken(result.access_token);
    setUser(result.user);
    return result.user;
  }, []);

  const refreshUser = useCallback(async () => {
    try {
      const current = await fetchCurrentUser();
      setUser(current);
    } catch {
      // The unauthorized handler already cleared the session.
    }
  }, []);

  const value = useMemo<AuthContextValue>(
    () => ({ user, loading, login, logout, refreshUser }),
    [user, loading, login, logout, refreshUser],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error("useAuth must be used inside AuthProvider");
  }

  return context;
}

export { homeForRole };
