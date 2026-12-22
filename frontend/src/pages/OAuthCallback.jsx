// src/pages/OAuthCallback.jsx
import { useEffect } from "react";
import { useSearchParams, useNavigate } from "react-router-dom";
import { saveTokens } from "../services/api"; 
import { useAuth } from "../context/AuthContext";

export default function OAuthCallback() {
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const { setUserFromToken } = useAuth();

  useEffect(() => {
    const access = params.get("access");
    const refresh = params.get("refresh");
    const next = params.get("next") || "/";

    if (access) {
      // Save tokens in CORRECT expected format
      saveTokens({ access, refresh });

      // Decode user from JWT
      setUserFromToken(access);

      // Redirect to where user was going
      navigate(next, { replace: true });
      return;
    }

    // If no token = OAuth failed
    navigate("/login?error=oauth_failed", { replace: true });
  }, [params, navigate, setUserFromToken]);

  return <p>Logging you in...</p>;
}
