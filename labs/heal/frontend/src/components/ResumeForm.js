import React, { useState } from "react";

const API_BASE_URL = "http://api.heal.ttp";

export default function ResumeForm({ token }) {
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [school, setSchool] = useState("");
  const [degree, setDegree] = useState("");
  const [educationDescription, setEducationDescription] = useState("");
  const [company, setCompany] = useState("");
  const [jobTitle, setJobTitle] = useState("");
  const [experienceDescription, setExperienceDescription] = useState("");
  const [projects, setProjects] = useState("");
  const [message, setMessage] = useState("");

  async function exportResume(format) {
    setMessage("Preparing your document...");
    const html = "<!doctype html><html><head><meta charset='utf-8'><title>Resume</title></head><body>" +
      "<h1>" + fullName + "</h1><p>" + email + " · " + phone + "</p>" +
      "<h2>Education</h2><h3>" + degree + " — " + school + "</h3><p>" + educationDescription + "</p>" +
      "<h2>Experience</h2><h3>" + jobTitle + " — " + company + "</h3><p>" + experienceDescription + "</p>" +
      "<h2>Projects</h2><p>" + projects + "</p></body></html>";

    try {
      const created = await fetch(API_BASE_URL + "/exports", {
        method: "POST",
        headers: { "Content-Type": "application/json", "Authorization": "Bearer " + token },
        body: JSON.stringify({ content: html, format: format })
      });
      const result = await created.json();
      if (!created.ok) throw new Error(result.errors || "Export failed");

      const downloaded = await fetch(
        API_BASE_URL + "/download?filename=" + encodeURIComponent(result.filename),
        { headers: { "Authorization": "Bearer " + token } }
      );
      if (!downloaded.ok) throw new Error("Unable to download the export");
      const blob = await downloaded.blob();
      const objectUrl = window.URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = objectUrl;
      anchor.download = result.filename;
      document.body.appendChild(anchor);
      anchor.click();
      anchor.remove();
      window.URL.revokeObjectURL(objectUrl);
      setMessage("Your " + format.toUpperCase() + " is ready.");
    } catch (failure) {
      setMessage(failure.message);
    }
  }

  return (
    <div className="resume-grid">
      <div className="panel resume-panel">
        <div className="section-heading"><span className="step">01</span><div><h2>Personal information</h2><p>How should employers reach you?</p></div></div>
        <div className="field-grid">
          <label>Full name<input value={fullName} onChange={event => setFullName(event.target.value)} placeholder="Jane Doe" /></label>
          <label>Email<input type="email" value={email} onChange={event => setEmail(event.target.value)} placeholder="jane@example.com" /></label>
          <label>Phone<input value={phone} onChange={event => setPhone(event.target.value)} placeholder="+1 555 0100" /></label>
        </div>

        <div className="section-heading"><span className="step">02</span><div><h2>Education</h2><p>Add your academic background.</p></div></div>
        <div className="field-grid">
          <label>School name<input value={school} onChange={event => setSchool(event.target.value)} /></label>
          <label>Degree<input value={degree} onChange={event => setDegree(event.target.value)} /></label>
        </div>
        <label>Description<textarea value={educationDescription} onChange={event => setEducationDescription(event.target.value)} rows="3" /></label>

        <div className="section-heading"><span className="step">03</span><div><h2>Experience</h2><p>Show what you've worked on.</p></div></div>
        <div className="field-grid">
          <label>Company<input value={company} onChange={event => setCompany(event.target.value)} /></label>
          <label>Job title<input value={jobTitle} onChange={event => setJobTitle(event.target.value)} /></label>
        </div>
        <label>Description<textarea value={experienceDescription} onChange={event => setExperienceDescription(event.target.value)} rows="4" /></label>

        <div className="section-heading"><span className="step">04</span><div><h2>Projects</h2><p>Highlight work that makes you stand out.</p></div></div>
        <label>Projects<textarea value={projects} onChange={event => setProjects(event.target.value)} rows="4" /></label>

        <div className="actions">
          <button onClick={() => exportResume("pdf")}>Export PDF</button>
          <button className="secondary" onClick={() => exportResume("png")}>Export PNG</button>
        </div>
        <p className="status" role="status">{message}</p>
      </div>
      <aside className="panel side-panel">
        <div className="preview-icon">CV</div>
        <h3>Your resume, ready to go</h3>
        <p>Complete the sections and export a copy for your next application.</p>
        <div className="side-note"><strong>Tip</strong><span>Use concise descriptions and focus on measurable outcomes.</span></div>
      </aside>
    </div>
  );
}
