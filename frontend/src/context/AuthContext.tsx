import { createContext, useContext, useEffect, useState, type ReactNode } from "react";
import { authService } from "../features/authentication/authService";
import { ApiError, clearTokens, getTokens, logout as revokeSession, onSessionExpired, setTokens } from "../lib/api";
import type { User } from "../types/user";

interface AuthContextValue {
  user: User | null;
  isAuthenticated: boolean;
  loading: boolean;
  sessionError: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);
export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(() => Boolean(getTokens()));
  const [sessionError, setSessionError] = useState(false);

  useEffect(() => {
    if (!getTokens()) return;
    let active = true;
    authService.me().then((value) => {
      if (active) setUser(value);
    }).catch((error: unknown) => {
      if (!active) return;
      if (error instanceof ApiError && error.status === 401) clearTokens();
      else setSessionError(true);
    }).finally(() => {
      if (active) setLoading(false);
    });
    return () => { active = false; };
  }, []);

  useEffect(() => onSessionExpired(() => { setUser(null); setSessionError(false); }), []);

  const login = async (email: string, password: string) => {
    const tokens = await authService.login(email, password);
    setTokens(tokens);
    try {
      setUser(await authService.me());
      setSessionError(false);
    } catch (error) {
      clearTokens();
      throw error;
    }
  };

  const logout = async () => {
    try { await revokeSession(); }
    finally { setUser(null); setSessionError(false); }
  };

  return <AuthContext.Provider value={{ user, isAuthenticated: Boolean(user), loading, sessionError, login, register: authService.register, logout }}>{children}</AuthContext.Provider>;
}

export function useAuthContext() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuthContext must be used inside AuthProvider");
  return ctx;
}
