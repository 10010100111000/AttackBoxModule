import { useState } from "react";
import Head from "next/head";
import Link from "next/link";
import { signIn } from "next-auth/react";

export default function SignIn() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  async function submit(event) {
    event.preventDefault();
    setError("");
    const result = await signIn("credentials", {
      redirect: false,
      username,
      password,
      callbackUrl: `${window.location.origin}/docs`
    });
    if (result && result.ok) {
      window.location.assign(`${window.location.origin}/docs`);
      return;
    }
    setError("The account details could not be verified. Please try again.");
  }

  return (
    <>
      <Head><title>Sign in - PreviousJS</title></Head>
      <header className="topbar">
        <Link className="brand" href="/">previous<span>JS</span></Link>
        <nav><Link href="/">Home</Link><Link href="/signin">Sign in</Link></nav>
      </header>
      <main className="signin-wrap">
        <section className="signin-card">
          <div className="eyebrow">WELCOME BACK</div>
          <h1>Sign in to PreviousJS</h1>
          <p>Access your workspace, guides and project examples.</p>
          <form onSubmit={submit}>
            <label htmlFor="username">Username</label>
            <input id="username" name="username" autoComplete="username" value={username} onChange={e => setUsername(e.target.value)} required />
            <label htmlFor="password">Password</label>
            <input id="password" name="password" type="password" autoComplete="current-password" value={password} onChange={e => setPassword(e.target.value)} required />
            {error ? <div className="form-error" role="alert">{error}</div> : null}
            <button className="primary-button full-button" type="submit">Continue <span>→</span></button>
          </form>
          <div className="signin-foot">New to PreviousJS? <Link href="/">Explore the platform</Link></div>
        </section>
      </main>
    </>
  );
}
