import React, { useState } from "react";
import axios from "axios";
import { BrowserRouter, Link, Navigate, Route, Routes, useNavigate } from "react-router-dom";
import ErrorPage from "./components/Error";
import Home from "./components/Home";
import Profile from "./components/Profile";
import ResumeForm from "./components/ResumeForm";
import TakeSurvey from "./components/TakeSurvey";

const API_BASE_URL = "http://api.heal.ttp";

function AppRoutes() {
  const [token, setToken] = useState(() => localStorage.getItem("token") || "");
  const [user, setUser] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem("user") || "null");
    } catch (_) {
      return null;
    }
  });
  const [mode, setMode] = useState("signin");
  const [fullname, setFullname] = useState("");
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const navigate = useNavigate();

  async function authenticate(event) {
    event.preventDefault();
    setError("");
    setBusy(true);
    const endpoint = mode === "signup" ? "/signup" : "/signin";
    try {
      const response = await axios.post(API_BASE_URL + endpoint, {
        fullname,
        username,
        email,
        password
      });
      localStorage.setItem("token", response.data.token);
      localStorage.setItem("user", JSON.stringify(response.data.user));
      setToken(response.data.token);
      setUser(response.data.user);
      navigate(mode === "signup" ? "/resume" : "/resume");
    } catch (failure) {
      setError(failure.response?.data?.errors || "Unable to authenticate. Check that the API is available.");
    } finally {
      setBusy(false);
    }
  }

  async function signOut() {
    try {
      if (token) {
        await axios.delete(API_BASE_URL + "/logout", {
          headers: { Authorization: "Bearer " + token }
        });
      }
    } catch (_) {
      // Clear the local session even if the API is already unavailable.
    }
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    setToken("");
    setUser(null);
    setPassword("");
    setMode("signin");
    navigate("/");
  }

  return (
    <div className="site">
      <header className="topbar">
        <div className="container nav-inner">
          <Link className="brand" to="/">Fast Resume Builder</Link>
          <nav className="main-nav">
            <Link to="/">Home</Link>
            {token && <Link to="/resume">Resume</Link>}
            {token && <Link to="/profile">Profile</Link>}
            {token && <Link to="/survey">Survey</Link>}
            {token && <button className="secondary" onClick={signOut}>Sign out</button>}
          </nav>
        </div>
      </header>

      <main className="container main-content">
        <Routes>
          <Route path="/" element={token ? <Home user={user} /> : (
            <section className="panel auth-panel">
              <h1>{mode === "signup" ? "Create your account" : "Sign in"}</h1>
              <p className="intro">Create a resume and save a copy for your next application.</p>
              <form onSubmit={authenticate}>
                {mode === "signup" && (
                  <>
                    <label>Full name
                      <input value={fullname} onChange={event => setFullname(event.target.value)} required autoComplete="name" />
                    </label>
                    <label>Username
                      <input value={username} onChange={event => setUsername(event.target.value)} required autoComplete="username" />
                    </label>
                  </>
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
          )} />
          <Route path="/resume" element={token ? <ResumeForm token={token} /> : <Navigate to="/" replace />} />
          <Route path="/profile" element={token ? <Profile token={token} /> : <Navigate to="/" replace />} />
          <Route path="/survey" element={token ? <TakeSurvey /> : <Navigate to="/" replace />} />
          <Route path="*" element={<ErrorPage />} />
        </Routes>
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

export default function App() {
  return <BrowserRouter><AppRoutes /></BrowserRouter>;
}
