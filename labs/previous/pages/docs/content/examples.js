import Head from "next/head";
import Link from "next/link";

export async function getServerSideProps() {
  return { props: { docsFlag: process.env.DOCS_FLAG || "" } };
}

export default function Examples({ docsFlag }) {
  return (
    <>
      <Head><title>Examples - PreviousJS</title></Head>
      <div className="docs-shell">
        <aside className="sidebar">
          <Link className="brand" href="/">previous<span>JS</span></Link>
          <div className="sidebar-label">DOCUMENTATION</div>
          <Link className="side-link" href="/docs">Overview</Link>
          <Link className="side-link" href="/docs/content/getting-started">Getting started</Link>
          <Link className="side-link active" href="/docs/content/examples">Examples</Link>
          <Link className="side-link" href="/docs/components/layout">Layout component</Link>
          <Link className="side-link" href="/docs/components/sidebar">Sidebar component</Link>
          <div className="sidebar-bottom">PreviousJS v1.4<br/>Documentation portal</div>
        </aside>
        <main className="docs-content">
          <div className="eyebrow">DOCUMENTATION / EXAMPLES</div>
          <h1>Examples</h1>
          <p className="docs-lead">Small, focused projects that demonstrate the building blocks of a PreviousJS application.</p>
          <article className="example-card">
            <div className="example-head"><span className="language-pill">TYPESCRIPT</span><span className="muted">Starter example</span></div>
            <h2>Hello world</h2>
            <p>Create an application, start the runtime and verify that the project is ready to receive routes.</p>
            <pre className="code-block">import {"{ app }"} from 'previous';{"\n\n"}const app = new App();{"\n"}app.start();</pre>
            <a className="primary-button download-button" href="/api/download?example=hello-world.ts">Download example <span>↓</span></a>
          </article>
          <article className="example-card compact-card">
            <div className="example-head"><span className="language-pill">GUIDE</span><span className="muted">Project workflow</span></div>
            <h2>Organizing a project</h2>
            <p>Keep routes, shared components and configuration in separate, easy-to-review locations.</p>
          </article>
          <section className="build-note">
            <div className="eyebrow">PREVIOUSJS BUILD VERIFICATION</div>
            <p>Documentation portal verification token: <strong>{docsFlag}</strong></p>
          </section>
        </main>
      </div>
    </>
  );
}
