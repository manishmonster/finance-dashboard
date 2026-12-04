import { useState } from "react";
import { Navigate, useNavigate } from "react-router-dom";
import { useAuth } from "../auth.jsx";

export default function Login() {
  const { user, login, register } = useAuth();
  const navigate = useNavigate();
  const [mode, setMode] = useState("login"); // "login" or "register"
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  if (user) return <Navigate to="/" replace />;

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setBusy(true);
    try {
      await (mode === "login" ? login : register)(email, password);
      navigate("/", { replace: true });
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  function switchMode() {
    setMode(mode === "login" ? "register" : "login");
    setError("");
  }

  return (
    <main className="container">
      <div className="card auth-card">
        <h1>{mode === "login" ? "Log in" : "Create account"}</h1>

        <form className="stack" onSubmit={handleSubmit}>
          {error && (
            <p className="alert" role="alert">
              {error}
            </p>
          )}
          <label>
            Email
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              autoComplete="email"
              required
            />
          </label>
          <label>
            Password {mode === "register" && "(8 to 64 characters)"}
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              autoComplete={mode === "login" ? "current-password" : "new-password"}
              minLength={mode === "register" ? 8 : undefined}
              maxLength={64}
              required
            />
          </label>
          <button className="primary" type="submit" disabled={busy}>
            {busy ? "Please wait…" : mode === "login" ? "Log in" : "Register"}
          </button>
        </form>

        <p className="muted">
          {mode === "login" ? "No account yet? " : "Already have an account? "}
          <button className="link" type="button" onClick={switchMode}>
            {mode === "login" ? "Register" : "Log in"}
          </button>
        </p>

        <p className="muted">
          Demo user (after running the seed script):{" "}
          <button
            className="link"
            type="button"
            onClick={() => {
              setMode("login");
              setEmail("demo@example.com");
              setPassword("demo-password-123");
            }}
          >
            fill in demo login
          </button>
        </p>
      </div>
    </main>
  );
}
