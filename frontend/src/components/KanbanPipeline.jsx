const PIPELINE_STAGES = ["All", "Wishlist", "Applied", "Screening", "Interview", "Offer", "Rejected"];

/** Interactive Kanban pipeline view for tracking and updating job applications across stages. */
export default function KanbanPipeline({
  applications,
  activeStageFilter,
  setActiveStageFilter,
  onOpenAddModal,
  onUpdateAppStatus,
  onPrepareInterviewForRole,
  onDeleteApplication,
}) {
  const filteredApps = applications.filter(
    (a) => activeStageFilter === "All" || a.status === activeStageFilter
  );

  return (
    <div className="focused-tool-container">
      <div className="tool-header">
        <div>
          <span className="tool-tag">PIPELINE CRM</span>
          <h2>Job Application Pipeline</h2>
          <p>Track applications across interview rounds, manage schedules, and organize your job search.</p>
        </div>
        <button
          type="button"
          className="sample-preset-btn"
          onClick={onOpenAddModal}
        >
          + Add New Application
        </button>
      </div>

      <div className="tracker-stats-bar">
        <div className="tracker-stat-pill">
          <span>Total Opportunities</span>
          <strong>{applications.length}</strong>
        </div>
        <div className="tracker-stat-pill">
          <span>Interview Stage</span>
          <strong style={{ color: "#7e22ce" }}>
            {applications.filter((a) => a.status === "Interview").length}
          </strong>
        </div>
        <div className="tracker-stat-pill">
          <span>Offers Received</span>
          <strong style={{ color: "#15803d" }}>
            {applications.filter((a) => a.status === "Offer").length}
          </strong>
        </div>
        <div className="tracker-stat-pill">
          <span>Active Funnel</span>
          <strong style={{ color: "#2563eb" }}>
            {applications.filter((a) => a.status !== "Rejected").length}
          </strong>
        </div>
      </div>

      <div className="tracker-controls">
        <div className="stage-filter-group">
          {PIPELINE_STAGES.map((stage) => {
            const count =
              stage === "All"
                ? applications.length
                : applications.filter((a) => a.status === stage).length;
            return (
              <button
                key={stage}
                type="button"
                className={`stage-filter-btn ${activeStageFilter === stage ? "active" : ""}`}
                onClick={() => setActiveStageFilter(stage)}
              >
                {stage} ({count})
              </button>
            );
          })}
        </div>
      </div>

      {filteredApps.length === 0 ? (
        <div className="panel" style={{ textAlign: "center", padding: "40px 20px" }}>
          <p style={{ color: "#64748b", fontSize: "14px", marginBottom: "16px" }}>
            No opportunities found in the <strong>{activeStageFilter}</strong> stage.
          </p>
          <button
            type="button"
            className="primary-action-btn"
            style={{ margin: "0 auto", display: "inline-block" }}
            onClick={onOpenAddModal}
          >
            Add an Application
          </button>
        </div>
      ) : (
        <div className="applications-grid">
          {filteredApps.map((appItem) => (
            <div className="app-card" key={appItem.id}>
              <div>
                <div className="app-card-header">
                  <div className="app-company-info">
                    <div className="app-avatar">
                      {appItem.company ? appItem.company.charAt(0).toUpperCase() : "J"}
                    </div>
                    <div className="app-title-group">
                      <h3>{appItem.company}</h3>
                      <p>{appItem.role}</p>
                    </div>
                  </div>
                  <span className={`app-stage-badge ${appItem.status.toLowerCase()}`}>
                    {appItem.status}
                  </span>
                </div>

                <div className="app-meta-list">
                  {appItem.location && (
                    <div className="app-meta-item">
                      <span>Location:</span> {appItem.location}
                    </div>
                  )}
                  {appItem.salary_range && (
                    <div className="app-meta-item">
                      <span>Compensation:</span> {appItem.salary_range}
                    </div>
                  )}
                  {appItem.applied_date && (
                    <div className="app-meta-item">
                      <span>Applied:</span> {appItem.applied_date}
                    </div>
                  )}
                  {appItem.next_interview_date && (
                    <div className="app-meta-item highlight">
                      <span>Interview Date:</span> {appItem.next_interview_date}
                    </div>
                  )}
                </div>

                {appItem.notes && (
                  <div className="app-notes-box">{appItem.notes}</div>
                )}
              </div>

              <div className="app-card-footer">
                <select
                  className="stage-select-dropdown"
                  value={appItem.status}
                  onChange={(e) => onUpdateAppStatus(appItem.id, e.target.value)}
                >
                  <option value="Wishlist">Wishlist</option>
                  <option value="Applied">Applied</option>
                  <option value="Screening">Screening</option>
                  <option value="Interview">Interview</option>
                  <option value="Offer">Offer</option>
                  <option value="Rejected">Rejected</option>
                </select>

                <div className="app-action-buttons">
                  <button
                    type="button"
                    className="prepare-interview-btn"
                    title="Prepare interview questions for this specific role"
                    onClick={() => onPrepareInterviewForRole(appItem)}
                  >
                    Simulate Interview
                  </button>
                  <button
                    type="button"
                    className="delete-app-btn"
                    title="Delete application"
                    onClick={() => onDeleteApplication(appItem.id)}
                  >
                    Delete
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
