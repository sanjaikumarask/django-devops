// src/pages/FacebookCallback.jsx

import React, { useEffect } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { saveTokens } from "../services/api"; // IMPORTANT

export default function FacebookCallback() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();

  useEffect(() => {
    const access = searchParams.get("access");
    const refresh = searchParams.get("refresh");
    const next = searchParams.get("next") || "/";

    // -------------------------------
    // 1) BACKEND MUST SEND TOKENS
    // -------------------------------
    if (access) {
      saveTokens({ access, refresh });
      navigate(next, { replace: true });
      return;
    }

    // -------------------------------
    // 2) NO TOKENS = LOGIN FAILED
    // -------------------------------
    navigate("/login?error=oauth_failed", { replace: true });
  }, [navigate, searchParams]);

  return <div style={{ padding: 20 }}>Signing you in…</div>;
}
