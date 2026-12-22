// src/context/AuthContext.jsx
import React, { createContext, useEffect, useState } from "react";
import { login as loginApi, fetchMe, logoutApi } from "../api/auth";
import {
  getAccessToken,
  getRefreshToken,
  clearTokens,
} from "../api/client";

export const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [initializing, setInitializing] = useState(true);

  useEffect(() => {
    let mounted = true;

    const init = async () => {
      const access = getAccessToken();
      const refresh = getRefreshToken();

      if (!access || !refresh) {
        if (mounted) setInitializing(false);
        return;
      }

      try {
        const me = await fetchMe();

        // ✅ Enforce admin only
        if (!me.is_staff && !me.is_superuser) {
          console.warn("Non-admin token detected. Clearing.");
          clearTokens();
          if (mounted) setUser(null);
        } else {
          if (mounted) setUser(me);
        }
      } catch (err) {
        console.error("Auth init failed. Clearing tokens.", err);
        clearTokens();
        if (mounted) setUser(null);
      } finally {
        if (mounted) setInitializing(false);
      }
    };

    init();

    return () => {
      mounted = false;
    };
  }, []);

  const login = async (username, password) => {
    const { user: loggedUser } = await loginApi(username, password);

    // ✅ Enforce admin at login
    if (!loggedUser.is_staff && !loggedUser.is_superuser) {
      clearTokens();
      throw new Error("Access denied. Admins only.");
    }

    setUser(loggedUser);
  };

  const logout = async () => {
    try {
      await logoutApi();
    } catch (err) {
      console.warn("Logout API failed:", err);
    } finally {
      clearTokens();
      setUser(null);
      window.location.href = "/dashboard/login";
    }
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated: !!user,
        isAdmin: !!user && (user.is_staff || user.is_superuser),
        initializing,
        login,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};
