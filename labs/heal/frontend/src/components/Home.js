import React from "react";
import { Link } from "react-router-dom";

export default function Home({ user }) {
  const name = user?.fullname || user?.username || "there";
  return (
    <section className="panel home-panel">
      <h1>Welcome to Fast Resume Builder</h1>
      <p className="intro">Hello {name}. Manage your profile or continue building your resume.</p>
      <div className="actions">
        <Link className="action-link" to="/resume">Build your resume</Link>
        <Link className="action-link secondary-link" to="/profile">View profile</Link>
      </div>
    </section>
  );
}
