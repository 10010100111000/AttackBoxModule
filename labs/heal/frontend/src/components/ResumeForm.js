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
    <div className="resume-layout">
      <div className="panel resume-panel">
        <section className="form-section">
          <h2>Personal information</h2>
          <div className="field-grid">
            <label>Full name<input value={fullName} onChange={event => setFullName(event.target.value)} placeholder="Jane Doe" /></label>
            <label>Email<input type="email" value={email} onChange={event => setEmail(event.target.value)} placeholder="jane@example.com" /></label>
            <label>Phone<input value={phone} onChange={event => setPhone(event.target.value)} placeholder="+1 555 0100" /></label>
          </div>
        </section>

        <section className="form-section">
          <h2>Education</h2>
          <div className="field-grid">
            <label>School name<input value={school} onChange={event => setSchool(event.target.value)} /></label>
            <label>Degree<input value={degree} onChange={event => setDegree(event.target.value)} /></label>
          </div>
          <label>Description<textarea value={educationDescription} onChange={event => setEducationDescription(event.target.value)} rows="3" /></label>
        </section>

        <section className="form-section">
          <h2>Experience</h2>
          <div className="field-grid">
            <label>Company<input value={company} onChange={event => setCompany(event.target.value)} /></label>
            <label>Job title<input value={jobTitle} onChange={event => setJobTitle(event.target.value)} /></label>
          </div>
          <label>Description<textarea value={experienceDescription} onChange={event => setExperienceDescription(event.target.value)} rows="4" /></label>
        </section>

        <section className="form-section">
          <h2>Projects</h2>
          <label>Projects<textarea value={projects} onChange={event => setProjects(event.target.value)} rows="4" /></label>
        </section>

        <div className="actions">
          <button onClick={() => exportResume("pdf")}>Export PDF</button>
          <button className="secondary" onClick={() => exportResume("png")}>Export PNG</button>
        </div>
        <p className="status" role="status">{message}</p>
      </div>

      <aside className="panel side-panel">
        <h3>Resume information</h3>
        <p>Use this form to prepare a resume for printing or sharing.</p>
        <hr />
        <h4>Suggestions</h4>
        <ul>
          <li>Keep each section brief.</li>
          <li>List your most recent experience first.</li>
          <li>Check contact details before exporting.</li>
        </ul>
      </aside>
    </div>
  );
}
