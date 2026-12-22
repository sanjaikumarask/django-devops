import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import "../styles/auth.css";

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();

  const [form, setForm] = useState({ email: "", password: "" });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  function update(e) {
    setForm({ ...form, [e.target.name]: e.target.value });
  }

  async function submitLogin(e) {
    e.preventDefault();

    // ✅ HARD LOCK AGAINST DOUBLE SUBMIT
    if (loading) return;

    setError("");
    setLoading(true);

    try {
      const res = await login(form.email, form.password);

      // ✅ EXTRA SAFETY: NEVER REDIRECT WITHOUT TOKENS
      if (!res?.access || !res?.refresh) {
        throw new Error("Login failed");
      }

      navigate("/", { replace: true });
    } catch (err) {
      setError("Invalid email or password");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div
      className="auth-root"
      data-testid="login-page"
      role="main"
    >
      <div className="auth-card">

        <div className="auth-brand">
          <h1>MyStore</h1>
          <p>Login to continue shopping</p>
        </div>

        <form className="auth-form" onSubmit={submitLogin}>
          <div className="input-group">
            <label>Email</label>
            <input
              name="email"
              type="email"
              placeholder="you@example.com"
              value={form.email}
              onChange={update}
              required
              autoComplete="email"
            />
          </div>

          <div className="input-group">
            <label>Password</label>
            <input
              name="password"
              type="password"
              placeholder="••••••••"
              value={form.password}
              onChange={update}
              required
              autoComplete="current-password"
            />
          </div>

          <button className="auth-btn" disabled={loading}>
            {loading ? "Signing in..." : "Login"}
          </button>

          {error && <div className="auth-error">{error}</div>}
        </form>

        <div className="auth-divider">
          <span>or</span>
        </div>

        <div className="social-login">
          <a
            href="/api/auth/oauth/google/redirect/"
            className="google-btn"
          >
            Continue with Google
          </a>

          <a
            href="/api/auth/oauth/facebook/redirect/"
            className="facebook-btn"
          >
            Continue with Facebook
          </a>
        </div>

        <div className="auth-footer">
          <a href="/forgot-password">Forgot password?</a>
          <a href="/register">Create account</a>
        </div>

        <div className="auth-trust">
          🔒 Secure login powered by MyStore
        </div>
      </div>
    </div>
  );
}
