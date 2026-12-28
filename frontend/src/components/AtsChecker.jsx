import { SAMPLE_DATA } from "../constants/sampleData";

/** ATS Compatibility Audit view for scoring an uploaded resume PDF against a job specification. */
export default function AtsChecker({
  file,
  atsJobDescription,
  setAtsJobDescription,
  atsLoading,
  atsResult,
  onRunAtsCheck,
}) {
  return (
    <div className="focused-tool-container">
      <div className="tool-header">
        <div>
          <span className="tool-tag">SYSTEM COMPLIANCE</span>
          <h2>ATS Compatibility Audit</h2>
          <p>
            Verify document layout, critical keyword density, and formatting against automated Applicant Tracking Systems.
          </p>
        </div>
        <button
          type="button"
          className="sample-preset-btn"
          onClick={() => setAtsJobDescription(SAMPLE_DATA.jobDescription)}
        >
          Load Sample Spec
        </button>
      </div>

      <div className="panel">
        <div className="attached-status-banner">
          <span className="doc-pill">PDF</span>
          <div>
            <strong>{file ? file.name : "No PDF attached"}</strong>
            <p>
              {file
                ? "Document attached for ATS compliance check."
                : "Attach a PDF resume in Dashboard to run this audit."}
            </p>
          </div>
        </div>

        <form onSubmit={onRunAtsCheck} className="feature-form">
          <label>Target Job Requirements *</label>
          <textarea
            rows="6"
            required
            placeholder="Paste the target job description to check keyword alignment and compliance..."
            value={atsJobDescription}
            onChange={(e) => setAtsJobDescription(e.target.value)}
          />

          <button type="submit" disabled={atsLoading} className="primary-action-btn">
            {atsLoading ? "Auditing Compatibility..." : "Run Compliance Audit"}
          </button>
        </form>

        {atsLoading && (
          <div className="loading-state">
            <span className="spinner"></span>
            Scanning formatting, section headers, and keyword density...
          </div>
        )}
      </div>

      {atsResult && (
        <div className="panel result-panel">
          <div className="ats-score-card">
            <div className="ats-score-circle-group">
              <div className="ats-score-number">{atsResult.ats_score}</div>
              <div>
                <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
                  <span className="ats-grade-pill">Grade {atsResult.grade}</span>
                  <span style={{ fontSize: "14px", color: "#94a3b8" }}>/ 100 Overall Score</span>
                </div>
                <p style={{ fontSize: "13px", color: "#cbd5e1", marginTop: "6px" }}>
                  {atsResult.ats_score >= 80
                    ? "High likelihood of passing automated enterprise screening."
                    : atsResult.ats_score >= 65
                    ? "Acceptable baseline, but addressing missing keywords will increase callback rates."
                    : "Optimization recommended. Multiple key screening filters were not matched."}
                </p>
              </div>
            </div>

            <div className="ats-subscores-grid">
              <div className="ats-subscore-item">
                <span>Layout & Structure</span>
                <strong>{atsResult.formatting_score}%</strong>
              </div>
              <div className="ats-subscore-item">
                <span>Keyword Alignment</span>
                <strong>{atsResult.keyword_score}%</strong>
              </div>
              <div className="ats-subscore-item">
                <span>Content Quality</span>
                <strong>{atsResult.content_score}%</strong>
              </div>
            </div>
          </div>

          <div className="analysis-grid">
            <div className="analysis-card">
              <h4>Compliance Checklist</h4>
              <div className="ats-checklist-group">
                {atsResult.action_checklist.map((item, idx) => (
                  <div className="ats-checklist-item" key={idx}>
                    <span className={`priority-tag ${item.priority.toLowerCase()}`}>
                      {item.priority}
                    </span>
                    <span>{item.item}</span>
                  </div>
                ))}
              </div>
            </div>

            <div className="analysis-card">
              <h4>Missing High-Priority Keywords</h4>
              <div className="keyword-chips-container">
                {atsResult.missing_critical_keywords.map((kw, i) => (
                  <span className="keyword-chip missing" key={i}>– {kw}</span>
                ))}
              </div>

              <h4 style={{ marginTop: "18px" }}>Matched Keywords</h4>
              <div className="keyword-chips-container">
                {atsResult.matching_keywords.map((kw, i) => (
                  <span className="keyword-chip matched" key={i}>✓ {kw}</span>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
