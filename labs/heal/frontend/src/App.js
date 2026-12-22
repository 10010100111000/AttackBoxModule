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
    <div className="site">
      <header className="topbar">
        <div className="container nav-inner">
          <a className="brand" href="/">Fast Resume Builder</a>
          <nav className="main-nav">
            <a href="/">Home</a>
            <TakeSurvey />
          </nav>
        </div>
      </header>

      <main className="container main-content">
        {!token ? (
          <section className="panel auth-panel">
            <h1>{mode === "signup" ? "Create your account" : "Sign in"}</h1>
            <p className="intro">Create a resume and save a copy for your next application.</p>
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
            <p className="account-switch">
              {mode === "signup" ? "Already registered?" : "Don't have an account?"}
              <button className="link-button" onClick={() => { setMode(mode === "signup" ? "signin" : "signup"); setError(""); }}>
                {mode === "signup" ? "Sign in" : "New here? Create an account"}
              </button>
            </p>
          </section>
        ) : (
          <section className="workspace">
            <div className="workspace-heading">
              <div>
                <h1>Build your resume</h1>
                <p>Enter your details below, then export your resume.</p>
              </div>
              <button className="secondary" onClick={signOut}>Sign out</button>
            </div>
            <ResumeForm token={token} />
          </section>
        )}
      </main>

      <footer className="site-footer">
        <div className="container">
          <span>Fast Resume Builder</span>
          <span>Resume creation and export service</span>
        </div>
      </footer>
    </div>
  );
}
