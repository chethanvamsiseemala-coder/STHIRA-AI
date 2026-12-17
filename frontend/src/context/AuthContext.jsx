
import React, {
  createContext,
  useContext,
  useEffect,
  useState,
} from "react";

import {
  getCurrentSession,
  subscribeToAuthChanges,
} from "../services/authService";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [session, setSession] = useState(null);
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let mounted = true;

    async function initializeAuth() {
      try {
        const currentSession = await getCurrentSession();

        if (mounted) {
          setSession(currentSession);
          setUser(currentSession?.user ?? null);
        }
      } catch (error) {
        console.error("Session initialization failed:", error);
      } finally {
        if (mounted) {
          setLoading(false);
        }
      }
    }

    initializeAuth();

    let unsubscribe = () => {};

    try {
      unsubscribe = subscribeToAuthChanges(
        (_event, newSession) => {
          if (!mounted) return;

          setSession(newSession);
          setUser(newSession?.user ?? null);
          setLoading(false);
        }
      );
    } catch (error) {
      console.error("Auth listener failed:", error);
    }

    return () => {
      mounted = false;
      unsubscribe();
    };
  }, []);

  const value = {
    session,
    user,
    loading,
    isAuthenticated: Boolean(session),
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error(
      "useAuth must be used inside AuthProvider."
    );
  }

  return context;
}
