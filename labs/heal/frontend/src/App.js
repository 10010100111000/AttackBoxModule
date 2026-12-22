import React, { useState } from "react";
import ResumeForm from "./components/ResumeForm";
import TakeSurvey from "./components/TakeSurvey";

const API_BASE_URL = "http://api.heal.ttp";

export default function App() {
  const [mode, setMode] = useState("signin");
  const [token, setToken] = useState(localStorage.getItem("resume_token") || "");
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function authenticate(event) {
    event.preventDefault();
    setError("");
    setBusy(true);
    const endpoint = mode === "signup" ? "/signup" : "/signin";
    try {
      const response = await fetch(API_BASE_URL + endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username: username, email: email, password: password })
      });
      const result = await response.json();
      if (!response.ok) throw new Error(result.errors || "Unable to sign in");
      localStorage.setItem("resume_token", result.token);
      setToken(result.token);
    } catch (failure) {
      setError(failure.message + ". Check that the application API is available.");
    } finally {
      setBusy(false);
    }
  }

  function signOut() {
    localStorage.removeItem("resume_token");
    setToken("");
    setPassword("");
  }

  return (
    <main className="page">
      <header className="topbar">
        <a className="brand" href="/">Fast Resume Builder</a>
        <nav><TakeSurvey /></nav>
      </header>

      {!token ? (
        <section className="panel auth-panel">
          <div className="eyebrow">YOUR NEXT CHAPTER STARTS HERE</div>
          <h1>{mode === "signup" ? "Create your account" : "Welcome back"}</h1>
          <p className="intro">Build a clear, professional resume and export it whenever you're ready.</p>
          <form onSubmit={authenticate}>
            {mode === "signup" && (
              <label>Username
                <input value={username} onChange={event => setUsername(event.target.value)} required autoComplete="username" />
              </label>
            )}
            <label>Email address
              <input type="email" value={email} onChange={event => setEmail(event.target.value)} required autoComplete="email" />
            </label>
            <label>Password
              <input type="password" value={password} onChange={event => setPassword(event.target.value)} required autoComplete={mode === "signup" ? "new-password" : "current-password"} />
            </label>
            <button type="submit" disabled={busy}>{busy ? "Please wait..." : mode === "signup" ? "Create account" : "Sign in"}</button>
          </form>
          {error && <p className="error" role="alert">{error}</p>}
          <button className="link-button" onClick={() => { setMode(mode === "signup" ? "signin" : "signup"); setError(""); }}>
            {mode === "signup" ? "Already have an account? Sign in" : "New here? Create an account"}
          </button>
        </section>
      ) : (
        <section className="workspace">
          <div className="workspace-heading">
            <div>
              <div className="eyebrow">YOUR WORKSPACE</div>
              <h1>Build your resume</h1>
              <p>Keep your experience organized and make a strong first impression.</p>
            </div>
            <button className="secondary" onClick={signOut}>Sign out</button>
          </div>
          <ResumeForm token={token} />
        </section>
      )}

      <footer>
        <span>Fast Resume Builder</span>
        <span>Make your next move count.</span>
      </footer>
    </main>
  );
}
