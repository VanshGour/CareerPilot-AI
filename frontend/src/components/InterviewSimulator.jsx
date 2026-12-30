import { SAMPLE_DATA } from "../constants/sampleData";

/** Interactive AI Mock Interview view generating tailored questions and evaluating candidate responses. */
export default function InterviewSimulator({
  file,
  interviewJobDescription,
  setInterviewJobDescription,
  interviewLoading,
  interviewData,
  setInterviewData,
  interviewFilename,
  openPractice,
  setOpenPractice,
  userAnswers,
  setUserAnswers,
  evaluations,
  evalLoading,
  onGenerateInterview,
  onEvaluateAnswer,
}) {
  const renderQuestions = (questions, category, categoryType = "technical") => {
    if (!questions || questions.length === 0) {
      return <p className="empty-message">No questions available for this category.</p>;
    }

    return (
      <div className="analysis-card" style={{ marginBottom: "20px" }}>
        <h3 style={{ fontSize: "15px", fontWeight: "700", marginBottom: "14px", color: "#0f172a" }}>
          {category}
        </h3>

        {questions.map((item, index) => {
          const key = `${categoryType}-${index}`;
          const isPracticeOpen = openPractice[key];
          const evaluation = evaluations[key];
          const isLoading = evalLoading[key];

          return (
            <div
              className="interview-question-wrapper"
              key={index}
              style={{ marginBottom: "14px", borderBottom: "1px solid #f1f5f9", paddingBottom: "12px" }}
            >
              <details className="interview-question">
                <summary style={{ cursor: "pointer", display: "flex", alignItems: "center", gap: "10px", padding: "10px 0" }}>
                  <strong style={{ fontSize: "14px", color: "#1e293b", flex: 1 }}>
                    {index + 1}. {item.question}
                  </strong>
                  {item.topic && <span className="score-label" style={{ fontSize: "11px" }}>{item.topic}</span>}
                  {evaluation && (
                    <span
                      className={`eval-score-badge ${
                        evaluation.score >= 8 ? "high" : evaluation.score >= 6 ? "medium" : "low"
                      }`}
                      style={{ fontSize: "11px", padding: "2px 8px" }}
                    >
                      Score: {evaluation.score}/10
                    </span>
                  )}
                </summary>

                <div className="interview-answer" style={{ padding: "12px 14px", background: "#f8fafc", borderRadius: "8px", margin: "8px 0" }}>
                  <h4 style={{ fontSize: "12px", textTransform: "uppercase", color: "#64748b", letterSpacing: "0.5px" }}>
                    Recommended Talking Points
                  </h4>
                  <p style={{ fontSize: "13px", color: "#334155", margin: "6px 0 10px", lineHeight: "1.6" }}>
                    {item.sample_answer}
                  </p>

                  {item.follow_up_questions?.length > 0 && (
                    <div style={{ marginTop: "10px", borderTop: "1px dashed #e2e8f0", paddingTop: "8px" }}>
                      <h4 style={{ fontSize: "12px", textTransform: "uppercase", color: "#64748b" }}>Potential Follow-ups</h4>
                      <ul style={{ paddingLeft: "18px", fontSize: "13px", color: "#475569", margin: "4px 0" }}>
                        {item.follow_up_questions.map((q, i) => (
                          <li key={i}>{q}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              </details>

              <div style={{ marginTop: "8px" }}>
                <button
                  type="button"
                  className="interview-practice-toggle"
                  onClick={() =>
                    setOpenPractice((prev) => ({
                      ...prev,
                      [key]: !prev[key],
                    }))
                  }
                >
                  <span>{isPracticeOpen ? "Hide Response Sandbox" : "Practice Your Response"}</span>
                </button>

                {isPracticeOpen && (
                  <div className="practice-workspace" style={{ marginTop: "10px" }}>
                    <label style={{ fontSize: "12px", fontWeight: "600", color: "#334155", display: "block", marginBottom: "6px" }}>
                      Your Spoken / Written Response (Practice articulating your thoughts):
                    </label>
                    <textarea
                      className="practice-textarea"
                      placeholder="Structure your answer using STAR (Situation, Task, Action, Result)..."
                      value={userAnswers[key] || ""}
                      onChange={(e) =>
                        setUserAnswers((prev) => ({
                          ...prev,
                          [key]: e.target.value,
                        }))
                      }
                    />

                    <div style={{ display: "flex", alignItems: "center", gap: "10px", marginTop: "10px", flexWrap: "wrap" }}>
                      <button
                        type="button"
                        className="practice-submit-btn"
                        disabled={isLoading}
                        onClick={() =>
                          onEvaluateAnswer(key, item.question, categoryType, item.topic)
                        }
                      >
                        {isLoading ? "Evaluating Answer..." : "Submit for Objective Scoring"}
                      </button>

                      {evaluation && (
                        <span style={{ fontSize: "12px", color: "#16a34a", fontWeight: "600" }}>
                          Evaluated: {evaluation.score} / 10 ({evaluation.verdict})
                        </span>
                      )}
                    </div>

                    {evaluation && (
                      <div className="eval-report-card" style={{ marginTop: "12px" }}>
                        <div className="eval-score-header">
                          <div>
                            <span className="eyebrow">ASSESSMENT SCORECARD</span>
                            <h4 style={{ fontSize: "16px", color: "#0f172a", marginTop: "2px" }}>
                              {evaluation.verdict}
                            </h4>
                          </div>
                          <div className={`eval-score-number ${evaluation.score >= 8 ? "high" : evaluation.score >= 6 ? "medium" : "low"}`}>
                            {evaluation.score}<span>/10</span>
                          </div>
                        </div>

                        <div className="eval-metrics-grid">
                          <div className="eval-metric-box">
                            <span>STAR Framework</span>
                            <strong>{evaluation.star_adherence}</strong>
                          </div>
                          <div className="eval-metric-box">
                            <span>Technical Accuracy</span>
                            <strong>{evaluation.technical_accuracy}</strong>
                          </div>
                          <div className="eval-metric-box">
                            <span>Communication Tone</span>
                            <strong>{evaluation.clarity_and_tone}</strong>
                          </div>
                        </div>

                        <div className="eval-feedback-section">
                          <div className="feedback-col">
                            <h5>Effective Elements</h5>
                            <ul>
                              {evaluation.strengths?.map((s, i) => (
                                <li key={i}>{s}</li>
                              ))}
                            </ul>
                          </div>
                          <div className="feedback-col">
                            <h5>Omissions & Growth Areas</h5>
                            <ul>
                              {evaluation.missing_elements?.map((m, i) => (
                                <li key={i}>{m}</li>
                              ))}
                            </ul>
                          </div>
                        </div>

                        {evaluation.improved_version && (
                          <div className="model-answer-box">
                            <h5>Recommended Executive Phrasing</h5>
                            <p>"{evaluation.improved_version}"</p>
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                )}
              </div>
            </div>
          );
        })}
      </div>
    );
  };

  return (
    <div className="focused-tool-container">
      <div className="tool-header">
        <div>
          <span className="tool-tag">MOCK SIMULATION</span>
          <h2>Interactive Interview Simulator</h2>
          <p>Practice targeted technical, resume-based, and behavioral questions with instant STAR evaluation.</p>
        </div>
        <button
          type="button"
          className="sample-preset-btn"
          onClick={() => setInterviewJobDescription(SAMPLE_DATA.jobDescription)}
        >
          Load Sample Role
        </button>
      </div>

      <div className="panel">
        <div className="attached-status-banner">
          <span className="doc-pill">PDF</span>
          <div>
            <strong>{file ? file.name : "No PDF attached"}</strong>
            <p>
              {file
                ? "Document attached for question generation."
                : "Attach a PDF resume in Dashboard to run this simulation."}
            </p>
          </div>
        </div>

        <form onSubmit={onGenerateInterview} className="feature-form">
          <label htmlFor="interview-jd">Target Job Requirements *</label>
          <textarea
            id="interview-jd"
            rows="6"
            required
            placeholder="Paste the target job description or requirements..."
            value={interviewJobDescription}
            onChange={(e) => setInterviewJobDescription(e.target.value)}
          />

          <button type="submit" disabled={interviewLoading} className="primary-action-btn">
            {interviewLoading ? "Generating Question Set..." : "Generate Interview Practice Set"}
          </button>
        </form>

        {interviewLoading && (
          <div className="loading-state">
            <span className="spinner"></span>
            Synthesizing role requirements and candidate experience into interview questions...
          </div>
        )}
      </div>

      {interviewData && (
        <div className="panel result-panel">
          <div className="result-heading">
            <div>
              <span className="eyebrow">PRACTICE SESSION</span>
              <h3>Personalized Question Bank</h3>
              <p>Targeted for: {interviewFilename}</p>
            </div>
            <button className="secondary-button" onClick={() => setInterviewData(null)}>
              Clear
            </button>
          </div>

          <div className="interview-stats-header">
            <div>
              <strong style={{ fontSize: "14px", color: "#0f172a" }}>Interactive Response Sandbox</strong>
              <p style={{ fontSize: "12px", color: "#64748b", margin: "2px 0 0" }}>
                Expand any question and use "Practice Your Response" to receive automated feedback and scoring.
              </p>
            </div>
            <div className="eval-summary-badges">
              <div className="eval-counter-pill">
                Graded: {Object.keys(evaluations).length} Questions
              </div>
              {Object.keys(evaluations).length > 0 && (
                <div className="eval-counter-pill" style={{ color: "#16a34a", borderColor: "#bbf7d0" }}>
                  Average:{" "}
                  {(
                    Object.values(evaluations).reduce((acc, curr) => acc + (curr.score || 0), 0) /
                    Object.keys(evaluations).length
                  ).toFixed(1)}{" "}
                  / 10
                </div>
              )}
            </div>
          </div>

          {renderQuestions(interviewData.technical_questions, "Technical Competencies", "tech")}
          {renderQuestions(interviewData.resume_questions, "Experience & Project Deep Dives", "resume")}
          {renderQuestions(interviewData.hr_questions, "Behavioral & Cultural Questions", "hr")}
        </div>
      )}
    </div>
  );
}
