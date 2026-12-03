import Head from "next/head";
import Link from "next/link";

export default function GettingStarted() {
  return (
    <>
      <Head><title>Getting started - PreviousJS</title></Head>
      <div className="docs-shell">
        <aside className="sidebar">
          <Link className="brand" href="/">previous<span>JS</span></Link>
          <div className="sidebar-label">DOCUMENTATION</div>
          <Link className="side-link" href="/docs">Overview</Link>
          <Link className="side-link active" href="/docs/content/getting-started">Getting started</Link>
          <Link className="side-link" href="/docs/content/examples">Examples</Link>
          <Link className="side-link" href="/docs/components/layout">Layout component</Link>
          <Link className="side-link" href="/docs/components/sidebar">Sidebar component</Link>
          <div className="sidebar-bottom">PreviousJS v1.4<br/>Documentation portal</div>
        </aside>
        <main className="docs-content">
          <div className="eyebrow">DOCUMENTATION / GETTING STARTED</div>
          <h1>Getting started</h1>
          <p className="docs-lead">A PreviousJS project begins with a small application entry point and a predictable folder structure.</p>
          <h2>1. Create a project</h2>
          <p>Choose a project directory, install the PreviousJS toolchain and create the initial application files.</p>
          <pre className="code-block">npm create previous@latest my-app{"\n"}cd my-app{"\n"}npm run dev</pre>
          <h2>2. Add a route</h2>
          <p>Routes are organized by page. Keep page-level concerns close to the component that renders them.</p>
          <h2>3. Run the application</h2>
          <p>The development server provides a local preview and reports compilation errors in the terminal.</p>
          <Link className="inline-link" href="/docs/content/examples">Continue to the examples →</Link>
        </main>
      </div>
    </>
  );
}
