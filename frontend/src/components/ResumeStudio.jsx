import { jsPDF } from "jspdf";

const IconCheck = () => (
  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
    <polyline points="20 6 9 17 4 12" />
  </svg>
);

/** Resume Studio builder view supporting live editing, cloud persistence, and PDF export. */
export default function ResumeStudio({
  resumeData,
  setResumeData,
  user,
  savedResumes,
  saveResumeLoading,
  saveResumeSuccess,
  onSaveResumeToDb,
  onLoadResume,
}) {
  const handleDownloadResume = () => {
    if (!resumeData.name.trim()) {
      alert("Please provide your name before exporting.");
      return;
    }

    const doc = new jsPDF();
    let y = 20;
    const margin = 18;
    const pageWidth = doc.internal.pageSize.getWidth();
    const pageHeight = doc.internal.pageSize.getHeight();
    const contentWidth = pageWidth - margin * 2;

    const addText = (text, size = 10, bold = false) => {
      if (!text) return;
      doc.setFont("helvetica", bold ? "bold" : "normal");
      doc.setFontSize(size);
      const lines = doc.splitTextToSize(String(text), contentWidth);
      if (y + lines.length * 6 > pageHeight - 20) {
        doc.addPage();
        y = 20;
      }
      doc.text(lines, margin, y);
      y += lines.length * 6;
    };

    addText(resumeData.name, 18, true);
    addText([resumeData.email, resumeData.phone, resumeData.location].filter(Boolean).join(" • "));
    if (resumeData.linkedin || resumeData.github) {
      addText([resumeData.linkedin, resumeData.github].filter(Boolean).join(" • "));
    }
    y += 4;

    if (resumeData.summary) {
      addText("PROFESSIONAL SUMMARY", 12, true);
      addText(resumeData.summary);
      y += 4;
    }

    if (resumeData.degree || resumeData.college) {
      addText("EDUCATION", 12, true);
      addText([resumeData.degree, resumeData.college, resumeData.graduationYear, resumeData.cgpa].filter(Boolean).join(" • "));
      y += 4;
    }

    if (resumeData.skills) {
      addText("TECHNICAL SKILLS", 12, true);
      addText(resumeData.skills);
      y += 4;
    }

    if (resumeData.projectName || resumeData.projectDescription) {
      addText("PROJECTS", 12, true);
      if (resumeData.projectName) addText(resumeData.projectName, 11, true);
      if (resumeData.projectTech) addText(`Technologies: ${resumeData.projectTech}`);
      if (resumeData.projectDescription) addText(resumeData.projectDescription);
      y += 4;
    }

    if (resumeData.experience) {
      addText("EXPERIENCE", 12, true);
      addText(resumeData.experience);
    }

    doc.save(`${resumeData.name.replace(/\s+/g, "_")}_Resume.pdf`);
  };

  return (
    <div className="focused-tool-container">
      <div className="tool-header">
        <div>
          <span className="tool-tag">DOCUMENT STUDIO</span>
          <h2>Resume Studio & PDF Export</h2>
          <p>Design a structured, recruiter-ready resume with real-time A4 preview and client-side PDF export.</p>
        </div>
        <div style={{ display: "flex", gap: "10px" }}>
          <button
            type="button"
            className="sample-preset-btn"
            onClick={() => {
              setResumeData({
                name: "Alex Morgan",
                email: "alex.morgan@example.com",
                phone: "+1 (555) 234-5678",
                location: "San Francisco, CA",
                linkedin: "linkedin.com/in/alexmorgan",
                github: "github.com/alexmorgan",
                summary:
                  "Software Engineer with 3+ years experience building web applications in React, TypeScript, and Python. Passionate about developer tooling, API latency, and UI usability.",
                degree: "B.S. in Computer Science",
                college: "University of Technology",
                graduationYear: "2024",
                cgpa: "3.85 / 4.0",
                skills: "React, TypeScript, Python, FastAPI, PostgreSQL, Docker, Git, CI/CD, Jest",
                projectName: "Cloud Resource Monitor",
                projectTech: "React, FastAPI, Docker, WebSockets",
                projectDescription:
                  "Engineered real-time dashboard tracking server throughput and latency, supporting 10,000+ metric data points with sub-second updates.",
                experience:
                  "• Spearheaded frontend migration to React 18, enhancing rendering throughput by 25%.\n• Built RESTful API endpoints in FastAPI with SQLAlchemy and automated schema migrations.",
              });
            }}
          >
            Load Sample Profile
          </button>
        </div>
      </div>

      <div className="resume-builder-layout">
        {/* Form Panel */}
        <div className="panel resume-form-panel">
          <h3>Personal Information</h3>
          <div className="resume-form-grid">
            <input
              placeholder="Full Name"
              value={resumeData.name}
              onChange={(e) => setResumeData({ ...resumeData, name: e.target.value })}
            />
            <input
              placeholder="Email Address"
              value={resumeData.email}
              onChange={(e) => setResumeData({ ...resumeData, email: e.target.value })}
            />
            <input
              placeholder="Phone Number"
              value={resumeData.phone}
              onChange={(e) => setResumeData({ ...resumeData, phone: e.target.value })}
            />
            <input
              placeholder="Location (City, State)"
              value={resumeData.location}
              onChange={(e) => setResumeData({ ...resumeData, location: e.target.value })}
            />
            <input
              placeholder="LinkedIn URL"
              value={resumeData.linkedin}
              onChange={(e) => setResumeData({ ...resumeData, linkedin: e.target.value })}
            />
            <input
              placeholder="GitHub URL"
              value={resumeData.github}
              onChange={(e) => setResumeData({ ...resumeData, github: e.target.value })}
            />
          </div>

          <h3>Professional Summary</h3>
          <textarea
            rows="3"
            placeholder="Executive summary summarizing experience and impact..."
            value={resumeData.summary}
            onChange={(e) => setResumeData({ ...resumeData, summary: e.target.value })}
          />

          <h3>Education</h3>
          <div className="resume-form-grid">
            <input
              placeholder="Degree & Major"
              value={resumeData.degree}
              onChange={(e) => setResumeData({ ...resumeData, degree: e.target.value })}
            />
            <input
              placeholder="Institution / University"
              value={resumeData.college}
              onChange={(e) => setResumeData({ ...resumeData, college: e.target.value })}
            />
            <input
              placeholder="Graduation Year"
              value={resumeData.graduationYear}
              onChange={(e) => setResumeData({ ...resumeData, graduationYear: e.target.value })}
            />
            <input
              placeholder="CGPA / Honors"
              value={resumeData.cgpa}
              onChange={(e) => setResumeData({ ...resumeData, cgpa: e.target.value })}
            />
          </div>

          <h3>Technical Proficiencies</h3>
          <textarea
            rows="2"
            placeholder="Languages, frameworks, databases, developer tools..."
            value={resumeData.skills}
            onChange={(e) => setResumeData({ ...resumeData, skills: e.target.value })}
          />

          <h3>Featured Project</h3>
          <input
            placeholder="Project Title"
            value={resumeData.projectName}
            onChange={(e) => setResumeData({ ...resumeData, projectName: e.target.value })}
            style={{ marginBottom: "8px" }}
          />
          <input
            placeholder="Technologies Used"
            value={resumeData.projectTech}
            onChange={(e) => setResumeData({ ...resumeData, projectTech: e.target.value })}
            style={{ marginBottom: "8px" }}
          />
          <textarea
            rows="3"
            placeholder="Project architecture and measurable impact..."
            value={resumeData.projectDescription}
            onChange={(e) => setResumeData({ ...resumeData, projectDescription: e.target.value })}
          />

          <h3>Work Experience</h3>
          <textarea
            rows="4"
            placeholder="Bullet points formatted with action verbs and quantifiable results..."
            value={resumeData.experience}
            onChange={(e) => setResumeData({ ...resumeData, experience: e.target.value })}
          />
        </div>

        {/* Live Preview Panel */}
        <div className="resume-preview-panel">
          {saveResumeSuccess && (
            <div className="cloud-success-toast">
              <IconCheck /> {saveResumeSuccess}
            </div>
          )}

          <div className="preview-heading">
            <div>
              <h3>Live Document Preview</h3>
              <span>Updates in real time</span>
            </div>

            <div className="builder-actions-group">
              {user && savedResumes.length > 0 && (
                <select
                  className="load-resume-select"
                  onChange={(e) => {
                    const found = savedResumes.find((r) => r.id === Number(e.target.value));
                    if (found) onLoadResume(found);
                  }}
                  defaultValue=""
                >
                  <option value="" disabled>
                    Load Saved ({savedResumes.length})...
                  </option>
                  {savedResumes.map((r) => (
                    <option key={r.id} value={r.id}>
                      {r.title}
                    </option>
                  ))}
                </select>
              )}

              <button
                type="button"
                className="save-resume-button"
                onClick={onSaveResumeToDb}
                disabled={saveResumeLoading}
              >
                {saveResumeLoading ? "Saving..." : "Save to Cloud"}
              </button>

              <button
                type="button"
                className="download-resume-button"
                onClick={handleDownloadResume}
              >
                Download PDF
              </button>
            </div>
          </div>

          {/* A4 Paper Container */}
          <div className="resume-paper">
            <header className="resume-header">
              <h1>{resumeData.name || "Candidate Name"}</h1>
              <p>
                {[resumeData.email, resumeData.phone, resumeData.location].filter(Boolean).join(" • ")}
              </p>
              {(resumeData.linkedin || resumeData.github) && (
                <p>{[resumeData.linkedin, resumeData.github].filter(Boolean).join(" • ")}</p>
              )}
            </header>

            {resumeData.summary && (
              <div className="resume-preview-section">
                <h2>PROFESSIONAL SUMMARY</h2>
                <p>{resumeData.summary}</p>
              </div>
            )}

            {(resumeData.degree || resumeData.college) && (
              <div className="resume-preview-section">
                <h2>EDUCATION</h2>
                <h3>{resumeData.degree}</h3>
                <p>{resumeData.college}</p>
                <p>
                  {resumeData.graduationYear}
                  {resumeData.cgpa && ` • CGPA: ${resumeData.cgpa}`}
                </p>
              </div>
            )}

            {resumeData.skills && (
              <div className="resume-preview-section">
                <h2>TECHNICAL PROFICIENCIES</h2>
                <p>{resumeData.skills}</p>
              </div>
            )}

            {resumeData.projectName && (
              <div className="resume-preview-section">
                <h2>KEY PROJECTS</h2>
                <h3>{resumeData.projectName}</h3>
                {resumeData.projectTech && <p><strong>Stack:</strong> {resumeData.projectTech}</p>}
                <p>{resumeData.projectDescription}</p>
              </div>
            )}

            {resumeData.experience && (
              <div className="resume-preview-section">
                <h2>EXPERIENCE</h2>
                <p style={{ whiteSpace: "pre-line" }}>{resumeData.experience}</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
