import Head from "next/head";
import Link from "next/link";

export default function Home() {
  return (
    <>
      <Head>
        <title>PreviousJS - The framework for what comes next</title>
        <meta name="description" content="A modern JavaScript framework for fast, focused applications." />
      </Head>
      <header className="topbar">
        <Link className="brand" href="/">previous<span>JS</span></Link>
        <nav>
          <Link href="/signin">Sign in</Link>
          <Link className="nav-button" href="/signin">Get Started</Link>
        </nav>
      </header>
      <main className="hero">
        <div className="eyebrow">A BETTER WAY TO BUILD FOR THE WEB</div>
        <h1>Build what comes <span>next.</span></h1>
        <p className="hero-copy">PreviousJS gives your team a clear, predictable foundation for modern web applications. Focus on the product. We will take care of the rest.</p>
        <div className="hero-actions">
          <Link className="primary-button" href="/signin">Get Started <span>→</span></Link>
          <Link className="secondary-button" href="/docs">Read the Docs</Link>
        </div>
        <div className="hero-meta">
          <span><i className="dot"></i> Built for production</span>
          <span>Simple by design</span>
          <span>Developer first</span>
        </div>
        <section className="feature-grid">
          <article><div className="feature-number">01</div><h2>Predictable routing</h2><p>Organize pages and APIs with a structure your whole team understands.</p></article>
          <article><div className="feature-number">02</div><h2>Fast by default</h2><p>Ship responsive experiences without assembling a complicated toolchain.</p></article>
          <article><div className="feature-number">03</div><h2>Ready to grow</h2><p>Start small and keep the same foundations as your application evolves.</p></article>
        </section>
      </main>
      <footer className="footer"><span>© 2025 PreviousJS</span><span><Link href="/docs">Documentation</Link> · <Link href="/signin">Sign in</Link></span></footer>
    </>
  );
}
