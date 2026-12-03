import Head from "next/head";
import Link from "next/link";

export default function SidebarComponent() {
  return (
    <>
      <Head><title>Sidebar component - PreviousJS</title></Head>
      <div className="docs-shell">
        <aside className="sidebar">
          <Link className="brand" href="/">previous<span>JS</span></Link>
          <div className="sidebar-label">DOCUMENTATION</div>
          <Link className="side-link" href="/docs">Overview</Link>
          <Link className="side-link" href="/docs/content/getting-started">Getting started</Link>
          <Link className="side-link" href="/docs/content/examples">Examples</Link>
          <Link className="side-link" href="/docs/components/layout">Layout component</Link>
          <Link className="side-link active" href="/docs/components/sidebar">Sidebar component</Link>
          <div className="sidebar-bottom">PreviousJS v1.4<br/>Documentation portal</div>
        </aside>
        <main className="docs-content">
          <div className="eyebrow">DOCUMENTATION / COMPONENTS / SIDEBAR</div>
          <h1>Sidebar component</h1>
          <p className="docs-lead">The sidebar component exposes a compact navigation tree for product documentation and developer guides.</p>
          <h2>Navigation items</h2>
          <p>Group related routes together and use an active state to identify the current documentation page.</p>
        </main>
      </div>
    </>
  );
}
