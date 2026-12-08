import Head from "next/head";
import Link from "next/link";

export default function DocsHome() {
  return (
    <>
      <Head><title>Documentation - PreviousJS</title></Head>
      <div className="docs-shell">
        <aside className="sidebar">
          <Link className="brand" href="/">previous<span>JS</span></Link>
          <div className="sidebar-label">DOCUMENTATION</div>
          <Link className="side-link active" href="/docs">Overview</Link>
          <Link className="side-link" href="/docs/content/getting-started">Getting started</Link>
          <Link className="side-link" href="/docs/content/examples">Examples</Link>
          <Link className="side-link" href="/docs/components/layout">Layout component</Link>
          <Link className="side-link" href="/docs/components/sidebar">Sidebar component</Link>
          <div className="sidebar-bottom">PreviousJS v1.4<br/>Documentation portal</div>
        </aside>
        <main className="docs-content">
          <div className="eyebrow">DOCUMENTATION / OVERVIEW</div>
          <h1>Build with confidence.</h1>
          <p className="docs-lead">Everything you need to understand the PreviousJS runtime, organize your project and ship your first application.</p>
          <div className="docs-cards">
            <Link href="/docs/content/getting-started" className="docs-card"><span className="card-icon">↗</span><h2>Getting started</h2><p>Set up a project and understand the basic application structure.</p><span className="card-link">Read guide →</span></Link>
            <Link href="/docs/content/examples" className="docs-card"><span className="card-icon">{"{}"}</span><h2>Examples</h2><p>Explore small, working examples you can download and adapt.</p><span className="card-link">Browse examples →</span></Link>
          </div>
          <section className="callout"><strong>Need a hand?</strong><p>Start with the installation guide, then use the examples as a reference for your first project.</p></section>
        </main>
      </div>
    </>
  );
}
