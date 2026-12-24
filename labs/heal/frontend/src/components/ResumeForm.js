import React, { useEffect, useState } from "react";
import axios from "axios";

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
  const [skills, setSkills] = useState("");
  const [languages, setLanguages] = useState("");
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let active = true;
    axios.get(API_BASE_URL + "/resume", {
      headers: { Authorization: "Bearer " + token }
    }).then(response => {
      if (!active) return;
      const profile = response.data.profile || {};
      const resume = response.data.resume || {};
      setFullName(resume.full_name || profile.fullname || "");
      setEmail(profile.email || "");
      setEducationDescription(resume.education || "");
      setExperienceDescription(resume.experience || "");
      setProjects(resume.projects || "");
      setSkills(resume.skills || "");
      setLanguages(resume.languages || "");
    }).catch(() => {
      if (active) setMessage("Unable to load saved resume information.");
    }).finally(() => {
      if (active) setLoading(false);
    });
    return () => { active = false; };
  }, [token]);

  async function exportResume(format) {
    setMessage("Preparing your document...");
    const html = "<!doctype html><html><head><meta charset='utf-8'><title>Resume</title></head><body>" +
      "<h1>" + fullName + "</h1><p>" + email + " · " + phone + "</p>" +
      "<h2>Education</h2><h3>" + degree + " — " + school + "</h3><p>" + educationDescription + "</p>" +
      "<h2>Experience</h2><h3>" + jobTitle + " — " + company + "</h3><p>" + experienceDescription + "</p>" +
      "<h2>Projects</h2><p>" + projects + "</p>" +
      "<h2>Skills</h2><p>" + skills + "</p>" +
      "<h2>Languages</h2><p>" + languages + "</p></body></html>";
    try {
      const created = await axios.post(API_BASE_URL + "/exports", {
        content: html,
        format: format
      }, {
        headers: { Authorization: "Bearer " + token }
      });
      const downloaded = await axios.get(API_BASE_URL + "/download", {
        params: { filename: created.data.filename },
        headers: { Authorization: "Bearer " + token },
        responseType: "blob"
      });
      const objectUrl = window.URL.createObjectURL(downloaded.data);
      const anchor = document.createElement("a");
      anchor.href = objectUrl;
      anchor.download = created.data.filename;
      document.body.appendChild(anchor);
      anchor.click();
      anchor.remove();
      window.URL.revokeObjectURL(objectUrl);
      setMessage("Your " + format.toUpperCase() + " is ready.");
    } catch (failure) {
      setMessage(failure.response?.data?.errors || failure.message || "Export failed");
    }
  }

  return (
    <section className="workspace">
      <div className="workspace-heading">
        <div>
          <h1>Build your resume</h1>
          <p>Enter your details below, then export your resume.</p>
        </div>
      </div>
      <div className="resume-layout">
        <div className="panel resume-panel">
          {loading && <p role="status">Loading resume information...</p>}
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
          <section className="form-section">
            <h2>Skills</h2>
            <label>Skills<textarea value={skills} onChange={event => setSkills(event.target.value)} rows="3" /></label>
          </section>
          <section className="form-section">
            <h2>Languages</h2>
            <label>Languages<textarea value={languages} onChange={event => setLanguages(event.target.value)} rows="3" /></label>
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
    </section>
  );
}
