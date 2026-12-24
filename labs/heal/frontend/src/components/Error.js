import React from "react";
import { Link } from "react-router-dom";

export default function ErrorPage() {
  return (
    <section className="panel error-panel">
      <h1>Page not found</h1>
      <p>The page you requested is not available.</p>
      <Link className="action-link" to="/">Return home</Link>
    </section>
  );
}
