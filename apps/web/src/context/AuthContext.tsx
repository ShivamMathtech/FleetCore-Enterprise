import { createContext, useContext, useEffect, useMemo, useState } from "react";
import { api } from "../lib/api";
import type { AuthPayload, User } from "../types";

type AuthContextValue = {
  user: User | null;
  permissions: string[];
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
  can: (permission: string) => boolean;
};

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [permissions, setPermissions] = useState<string[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem("fleetcore_token");
    if (!token) {
      setLoading(false);
      return;
    }
    api<AuthPayload>("/auth/me")
      .then((payload) => {
        setUser(payload.user);
        setPermissions(payload.permissions);
        localStorage.setItem("fleetcore_token", payload.access_token);
      })
      .catch(() => localStorage.removeItem("fleetcore_token"))
      .finally(() => setLoading(false));
  }, []);

  const value = useMemo<AuthContextValue>(() => ({
    user,
    permissions,
    loading,
    async login(email, password) {
      const payload = await api<AuthPayload>("/auth/login", {
        method: "POST",
        body: JSON.stringify({ email, password }),
      });
      localStorage.setItem("fleetcore_token", payload.access_token);
      setUser(payload.user);
      setPermissions(payload.permissions);
    },
    logout() {
      localStorage.removeItem("fleetcore_token");
      setUser(null);
      setPermissions([]);
    },
    can(permission) {
      return permissions.includes("*") || permissions.includes(permission);
    },
  }), [user, permissions, loading]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const value = useContext(AuthContext);
  if (!value) throw new Error("useAuth must be used inside AuthProvider");
  return value;
}
