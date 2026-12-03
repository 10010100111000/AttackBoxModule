import Head from "next/head";
import Link from "next/link";

export default function LayoutComponent() {
  return (
    <>
      <Head><title>Layout component - PreviousJS</title></Head>
      <div className="docs-shell">
        <aside className="sidebar">
          <Link className="brand" href="/">previous<span>JS</span></Link>
          <div className="sidebar-label">DOCUMENTATION</div>
          <Link className="side-link" href="/docs">Overview</Link>
          <Link className="side-link" href="/docs/content/getting-started">Getting started</Link>
          <Link className="side-link" href="/docs/content/examples">Examples</Link>
          <Link className="side-link active" href="/docs/components/layout">Layout component</Link>
          <Link className="side-link" href="/docs/components/sidebar">Sidebar component</Link>
          <div className="sidebar-bottom">PreviousJS v1.4<br/>Documentation portal</div>
        </aside>
        <main className="docs-content">
          <div className="eyebrow">DOCUMENTATION / COMPONENTS / LAYOUT</div>
          <h1>Layout component</h1>
          <p className="docs-lead">The layout component provides a consistent page frame and keeps navigation separate from the active content area.</p>
          <h2>Page structure</h2>
          <p>Use a shared layout for navigation, content width and responsive behavior. Keep page-specific content in the route component.</p>
        </main>
      </div>
    </>
  );
}
