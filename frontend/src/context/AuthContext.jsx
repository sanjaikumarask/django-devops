import { createContext, useContext, useEffect, useState } from "react";
import { jwtDecode } from "jwt-decode";
import api from "../services/api";

const AuthContext = createContext(null);
export const useAuth = () => useContext(AuthContext);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [ready, setReady] = useState(false);

  /* ============================
     BOOTSTRAP CUSTOMER AUTH
  ============================ */
  useEffect(() => {
    const token = localStorage.getItem("access_token");

    if (token) {
      try {
        setUser(jwtDecode(token));
      } catch {
        localStorage.removeItem("access_token");
        localStorage.removeItem("refresh_token");
        setUser(null);
      }
    }

    setReady(true);
  }, []);

  /* ============================
     DECODE / SET USER FROM TOKEN
  ============================ */
  function setUserFromToken(access) {
    if (!access) {
      setUser(null);
      return;
    }
    try {
      setUser(jwtDecode(access));
    } catch {
      localStorage.removeItem("access_token");
      localStorage.removeItem("refresh_token");
      setUser(null);
    }
  }

  /* ============================
     CUSTOMER LOGIN (EMAIL / PASSWORD)
  ============================ */
  async function login(email, password) {
    const { data } = await api.post("token/", {
      email,
      username: email,
      password,
    });

    if (data?.access) {
      setTokens({ access: data.access, refresh: data.refresh });
    }

    return data;
  }

  /* ============================
     CUSTOMER TOKEN SETTER
  ============================ */
  function setTokens({ access, refresh }) {
    if (!access) return;

    localStorage.setItem("access_token", access);

    if (refresh) {
      localStorage.setItem("refresh_token", refresh);
    }

    setUserFromToken(access);
  }

  /* ============================
     CUSTOMER LOGOUT
  ============================ */
  function logout() {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
    setUser(null);
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        ready,
        login,
        setTokens,
        setUserFromToken,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}
