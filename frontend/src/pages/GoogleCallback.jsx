// src/pages/FacebookCallback.jsx

import React, { useEffect } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { saveTokens } from "../services/api";

export default function FacebookCallback() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();

  useEffect(() => {
    const access = searchParams.get("access");
    const refresh = searchParams.get("refresh");
    const next = searchParams.get("next") || "/";

    // -------------------------
    // 1) If backend returned tokens → SAVE them
    // -------------------------
    if (access) {
      saveTokens({ access, refresh });
      navigate(next, { replace: true });
      return;
    }

    // -------------------------
    // 2) No tokens → login failed
    // -------------------------
    navigate("/login?error=oauth_failed", { replace: true });
  }, [navigate, searchParams]);

  return <div style={{ padding: 20 }}>Signing you in…</div>;
}
